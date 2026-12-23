"""ARLGOS (T24, 2026-12-06): static per-network diagnosis for the architecture fixes.

    python arlgos/t24_diagnose.py            # -> results/T24/diagnosis.{md,json}

Reads only the map files (maps/<net>/<net>_config.json, the .rou.xml) and the lab-PC run logs
already in results/h2h/runs (val.csv, config.json, test.json). No simulation.

Per network:
  structure  junctions; incoming lanes per junction; real phases per junction; how many
             distinct junction "shapes" (lanes, phases) there are; padded phase slots
             (Pmax*J - real phases); aliased phase pairs (two phases with identical lane
             weights under ArlgosEnv's 'max' rule, arlgos/diag_junctions.py)
  demand     vehicles in the route file per hour and per incoming lane; spread of the
             per-entry flows (coefficient of variation of departures per origin edge)
  learning   from the 3 lab-PC seeds: episode of the best validation, the worst validation
             AFTER the first 100 episodes relative to the best ("collapse ratio"), the episode
             where the best-so-far first came within 5 % of the final best
  size       parameters of ARLGOS-v2, split into the agent network and the QMIX mixer
"""
import csv
import glob
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from diag_junctions import load_config, phase_audit  # noqa: E402

NETS = ['arterial_network_4_4', 'grid_network_4_4', 'grid_network_5_5', 'cologne_network_8',
        'ingolstadt_network_21', 'monaco_network_30', 'shenzhen_network_29', 'shaoxing_network_7']
LABEL = {'arterial_network_4_4': 'Arterial 4x4', 'grid_network_4_4': 'Grid 4x4', 'grid_network_5_5': 'Grid 5x5',
         'cologne_network_8': 'Cologne8', 'ingolstadt_network_21': 'Ingolstadt', 'monaco_network_30': 'Monaco',
         'shenzhen_network_29': 'Nanshan', 'shaoxing_network_7': 'Fenglin'}
def structure(net):
    cfg = load_config(net)
    audit = phase_audit(cfg)
    lanes = [len(cfg[t]['incoming_lane_list']) for t in cfg]
    phases = [len(cfg[t]['action_space']) for t in cfg]
    shapes = Counter(zip(lanes, phases))
    pmax = max(phases)
    return {'junctions': len(cfg), 'lanes': lanes, 'phases': phases, 'shapes': len(shapes),
            'top_shape_share': round(shapes.most_common(1)[0][1] / len(cfg), 2),
            'pad_share': round(1 - sum(phases) / float(pmax * len(cfg)), 2),
            'aliased_pairs': sum(len(a['aliased']) for a in audit.values()),
            'n_incoming': sum(lanes)}


def demand(net, n_incoming):
    """Read the actual worker schedule without writing anything into maps/."""
    from maps.net_simu_generator import gen_cfg_file
    if os.environ.get('UNICORN_DEMAND', 'published') == 'heldout':
        raise ValueError('this diagnosis describes the archived published-demand runs')
    origins = Counter()
    n_flow = veh = 0
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / net
        root.mkdir()
        cfg = ET.parse(gen_cfg_file(root.as_posix(), seed=5042, thread=1))
        start = float(cfg.find('time/begin').get('value')) if cfg.find('time/begin') is not None else 0.
        names = cfg.find('input/route-files').get('value').split(',')
        for name in names:
            route = root / name
            if not route.is_file():
                route = Path(REPO) / 'maps' / net / name
            for item in ET.parse(route).getroot():
                if item.tag in ('vehicle', 'trip'):
                    if not start <= float(item.get('depart')) < start + 3600:
                        continue
                    veh += 1
                    count = 1.
                elif item.tag == 'flow':
                    begin = float(item.get('begin', 0))
                    end = float(item.get('end', start + 3600))
                    span = max(0., min(end, start + 3600) - max(begin, start))
                    if span == 0:
                        continue
                    if 'number' in item.attrib:
                        count = float(item.get('number')) * span / (end - begin)
                    elif 'vehsPerHour' in item.attrib:
                        count = float(item.get('vehsPerHour')) * span / 3600
                    elif 'period' in item.attrib:
                        count = span / float(item.get('period'))
                    else:
                        count = span * float(item.attrib['probability'])
                    n_flow += 1
                else:
                    continue
                edge = item.get('from')
                if not edge and item.find('route') is not None:
                    edge = item.find('route').get('edges').split()[0]
                origins[edge or '?'] += count
    total = sum(origins.values())
    cv = None
    if len(origins) > 1 and '?' not in origins:
        cv = round(float(np.std(list(origins.values())) / np.mean(list(origins.values()))), 2)
    return dict(route_files=names, begin_s=start, nominal_vehicles=round(total, 3),
                vehicles_first_hour=round(total), per_incoming_lane=round(total / n_incoming, 1),
                flows=n_flow, trips=veh, origin_cv=cv)


def learning(net):
    out = []
    for d in sorted(glob.glob(os.path.join(REPO, 'results', 'h2h', 'runs', 'arlgos_labpc_{}_seed*'.format(net)))):
        rows = list(csv.DictReader(open(os.path.join(d, 'val.csv'))))
        ep = np.array([int(r['episode']) for r in rows])
        v = np.array([float(r['val_queue']) for r in rows])
        cfg = json.load(open(os.path.join(d, 'config.json')))
        test = json.load(open(os.path.join(d, 'test.json')))
        done = json.load(open(os.path.join(d, 'done.json')))
        best = v.min()
        bsf = np.minimum.accumulate(v)
        late = v[ep >= 100]
        out.append({'seed': cfg['seed'], 'best_ep': int(ep[v.argmin()]), 'best': round(float(best), 3),
                    'test': round(float(np.mean(test['per_seed']['queue'])), 3),
                    'first_v49': round(float(v[0]), 3),
                    'collapse_ratio': round(float(late.max() / best), 1),
                    'within5_ep': int(ep[np.argmax(bsf <= best * 1.05)]),
                    'final_over_best': round(float(v[-1] / best), 2),
                    'hours': done['hours'], 'params': cfg['n_parameters'],
                    'nodes': cfg['n_nodes'], 'state_dim': cfg['n_nodes'] * 4, 'max_phases': cfg['max_phases']})
    return out


def mixer_params(n_agents, state_dim, embed=32, hyper_hidden=64):
    """QMixer of models/Arlgos.py, counted by hand."""
    w1 = state_dim * hyper_hidden + hyper_hidden + hyper_hidden * n_agents * embed + n_agents * embed
    b1 = state_dim * embed + embed
    w2 = state_dim * hyper_hidden + hyper_hidden + hyper_hidden * embed + embed
    b2 = state_dim * embed + embed + embed + 1
    return w1 + b1 + w2 + b2


def main():
    res = {}
    for net in NETS:
        s = structure(net)
        r = {'structure': s, 'demand': demand(net, s['n_incoming']), 'learning': learning(net)}
        if r['learning']:
            l0 = r['learning'][0]
            r['mixer_params'] = mixer_params(s['junctions'], l0['state_dim'])
            r['mixer_share'] = round(r['mixer_params'] / float(l0['params']), 2)
        res[net] = r
    os.makedirs(os.path.join(REPO, 'results', 'T24'), exist_ok=True)
    with open(os.path.join(REPO, 'results', 'T24', 'diagnosis.json'), 'w') as f:
        json.dump(res, f, indent=1)
    md = ['# T24 diagnosis (worker demand + historical lab logs)', '',
          '| Network | J | lanes/junction | phases/junction | shapes | pad share | aliased | nominal veh/h | veh/lane/h | origin CV | '
          'test (3 seeds) | best ep | collapse x | within-5% ep | params | mixer share |',
          '|' + '---|' * 16]
    for net in NETS:
        r = res[net]
        s, d, L = r['structure'], r['demand'], r['learning']
        md.append('| {} | {} | {}-{} | {}-{} | {} | {:.0%} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {:.0%} |'.format(
            LABEL[net], s['junctions'], min(s['lanes']), max(s['lanes']), min(s['phases']), max(s['phases']),
            s['shapes'], s['pad_share'], s['aliased_pairs'], d.get('vehicles_first_hour'), d.get('per_incoming_lane'),
            d['origin_cv'] if d['origin_cv'] is not None else '-', ' / '.join('{:.3f}'.format(x['test']) for x in L),
            ' / '.join(str(x['best_ep']) for x in L), ' / '.join(str(x['collapse_ratio']) for x in L),
            ' / '.join(str(x['within5_ep']) for x in L), L[0]['params'], r['mixer_share']))
    md += ['', 'Nominal scheduled demand uses the worker configuration. Fractional flow totals can differ from '
           'SUMO vehicle counts. Grid 5x5 training logs predate the isolated traffic seed fix.']
    with open(os.path.join(REPO, 'results', 'T24', 'diagnosis.md'), 'w') as f:
        f.write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
