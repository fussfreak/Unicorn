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
import json
import os
import re
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from diag_junctions import load_config, phase_audit  # noqa: E402

NETS = ['arterial_network_4_4', 'grid_network_4_4', 'grid_network_5_5', 'cologne_network_8',
        'ingolstadt_network_21', 'monaco_network_30', 'shenzhen_network_29', 'shaoxing_network_7']
LABEL = {'arterial_network_4_4': 'Arterial 4x4', 'grid_network_4_4': 'Grid 4x4', 'grid_network_5_5': 'Grid 5x5',
         'cologne_network_8': 'Cologne8', 'ingolstadt_network_21': 'Ingolstadt', 'monaco_network_30': 'Monaco',
         'shenzhen_network_29': 'Nanshan', 'shaoxing_network_7': 'Fenglin'}
PAPER = {'arterial_network_4_4': 0.80, 'grid_network_4_4': 0.06, 'grid_network_5_5': 0.95,
         'cologne_network_8': 0.14, 'ingolstadt_network_21': 0.20, 'monaco_network_30': 0.74,
         'shenzhen_network_29': 0.78, 'shaoxing_network_7': 0.37}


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
    main = os.path.join(REPO, 'maps', net, '{}.rou.xml'.format(net))
    rou = [main] if os.path.exists(main) else sorted(glob.glob(os.path.join(REPO, 'maps', net, '*.rou.xml')))
    if not rou:
        return {}
    text = open(rou[0], encoding='utf-8', errors='ignore').read()
    origins = Counter()
    veh = 0
    tags = re.findall(r'<(?:vehicle|trip)\b[^>]*>', text)
    deps = [re.search(r'\bdepart="([\d.]+)"', t) for t in tags]
    t0 = min([float(d.group(1)) for d in deps if d] or [0.0])           # Cologne8 starts at 25200 s
    for tag, dep in zip(tags, deps):                                     # departures in the first hour
        if dep and float(dep.group(1)) < t0 + 3600:
            veh += 1
            src = re.search(r'\b(?:from|route)="([^"]+)"', tag)
            origins[src.group(1) if src else '?'] += 1
    flows = re.findall(r'<flow\b[^>]*>', text)
    n_flow = 0.0
    for f in flows:
        def attr(k):
            m = re.search(r'\b{}="([^"]+)"'.format(k), f)
            return m.group(1) if m else None
        b, e = float(attr('begin') or 0), float(attr('end') or 3600)
        if attr('number'):
            n = float(attr('number'))
        elif attr('vehsPerHour'):
            n = float(attr('vehsPerHour')) * (e - b) / 3600.0
        elif attr('period'):
            n = (e - b) / float(attr('period'))
        elif attr('probability'):
            n = float(attr('probability')) * (e - b)
        else:
            n = 0.0
        if b < 3600:
            n_flow += n * min(1.0, (3600 - b) / max(e - b, 1))
            origins[attr('from') or attr('route') or '?'] += n
    total = veh + n_flow
    cv = float(np.std(list(origins.values())) / np.mean(list(origins.values()))) if len(origins) > 1 else float('nan')
    return {'vehicles_first_hour': int(round(total)), 'per_incoming_lane': round(total / n_incoming, 1),
            'flows': len(flows), 'trips': veh, 'origin_cv': round(cv, 2)}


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
    md = ['# T24 diagnosis (static + lab-PC logs)', '',
          '| Network | J | lanes/junction | phases/junction | shapes | pad share | aliased | veh/h | veh/lane/h | origin CV | '
          'test (3 seeds) | paper | best ep | collapse x | within-5% ep | params | mixer share |',
          '|' + '---|' * 17]
    for net in NETS:
        r = res[net]
        s, d, L = r['structure'], r['demand'], r['learning']
        md.append('| {} | {} | {}-{} | {}-{} | {} | {:.0%} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {:.0%} |'.format(
            LABEL[net], s['junctions'], min(s['lanes']), max(s['lanes']), min(s['phases']), max(s['phases']),
            s['shapes'], s['pad_share'], s['aliased_pairs'], d.get('vehicles_first_hour'), d.get('per_incoming_lane'),
            d.get('origin_cv'), ' / '.join('{:.3f}'.format(x['test']) for x in L), PAPER[net],
            ' / '.join(str(x['best_ep']) for x in L), ' / '.join(str(x['collapse_ratio']) for x in L),
            ' / '.join(str(x['within5_ep']) for x in L), L[0]['params'], r['mixer_share']))
    with open(os.path.join(REPO, 'results', 'T24', 'diagnosis.md'), 'w') as f:
        f.write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
