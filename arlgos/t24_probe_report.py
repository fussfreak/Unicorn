"""ARLGOS (T24): laptop probes against their controls, on validation only (5042-5046).

    python arlgos/t24_probe_report.py          # -> results/T24/probes.{md,json}

A probe is the first N episodes of a 1500-episode run (driver_arlgos.py --stop_after N). Its
control is the default model with the same training seed:
  Cologne8 seed 1   the laptop's 1500-episode run Train_MATSC/arlgos_cologne_network_8_seed1
                    (same machine, same SUMO client), cut to the probe's episodes
  Grid 4x4 seed 3   the lab PC's run results/h2h/runs/arlgos_labpc_grid_network_4_4_seed3
                    (the laptop cannot afford a second 2-hour control; the machines differ, so
                    the two runs are not step-for-step identical, see docs/T24.md)
Compared only at the episodes both validated (the controls validated every 50), so a probe that
validated more often gets no extra draws at the best. Parameter counts from config.json; seconds
per training episode from train.csv. Nothing here reads a test seed.
"""
import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TRAIN = os.path.join(REPO, 'Train_MATSC')
CONTROLS = {
    ('cologne_network_8', 1): os.path.join(TRAIN, 'arlgos_cologne_network_8_seed1'),
    ('grid_network_4_4', 3): os.path.join(REPO, 'results', 'h2h', 'runs', 'arlgos_labpc_grid_network_4_4_seed3'),
}
PROBES = ['t24p_graph_cologne_network_8_seed1', 't24p_graphln_grid_network_4_4_seed3',
          't24p_graphmove_cologne_network_8_seed1', 't24p_graphlnmove_cologne_network_8_seed1']


def read_val(run):
    path = os.path.join(run, 'val.csv')
    if not os.path.exists(path):
        return {}
    with open(path, newline='') as f:
        return {int(r['episode']): float(r['val_queue']) for r in csv.DictReader(f)}


def train_seconds(run, upto):
    path = os.path.join(run, 'train.csv')
    if not os.path.exists(path):
        return None
    with open(path, newline='') as f:
        s = [float(r['seconds']) for r in csv.DictReader(f) if int(r['episode']) < upto]
    return float(np.mean(s)) if s else None


def summary(val, eps):
    v = np.array([val[e] for e in eps])
    if not len(v):
        return {}
    best = float(v.min())
    bsf = np.minimum.accumulate(v)
    late = v[np.array(eps) >= 100]
    return {'best': round(best, 4), 'best_ep': int(eps[int(v.argmin())]), 'last': round(float(v[-1]), 4),
            'worst_after_100': round(float(late.max()), 4) if len(late) else None,
            'collapse': round(float(late.max() / best), 2) if len(late) else None,
            'within5_ep': int(eps[int(np.argmax(bsf <= best * 1.05))]),
            'curve': {int(e): round(float(val[e]), 4) for e in eps}}


def main():
    out = {}
    for name in PROBES:
        run = os.path.join(TRAIN, name)
        cfg_path = os.path.join(run, 'config.json')
        if not os.path.exists(cfg_path):
            continue
        with open(cfg_path) as f:
            cfg = json.load(f)
        ctrl_dir = CONTROLS[(cfg['net'], cfg['seed'])]
        with open(os.path.join(ctrl_dir, 'config.json')) as f:
            ccfg = json.load(f)
        pv, cv = read_val(run), read_val(ctrl_dir)
        reached = max(pv) + 1 if pv else 0
        eps = sorted(e for e in pv if e in cv)
        marker = os.path.join(run, 'probe_done.json')
        status = json.load(open(marker, encoding='utf-8-sig')) if os.path.exists(marker) else {'status': 'running'}
        out[name] = {
            'net': cfg['net'], 'seed': cfg['seed'], 'flags': {k: cfg.get(k) for k in ('mixer', 'norm', 'phase_head')},
            'status': status, 'validated_to': reached,
            'params': cfg['n_parameters'], 'params_ctrl': ccfg['n_parameters'],
            'params_mixer': cfg.get('n_parameters_mixer'),
            'train_s_per_ep': train_seconds(run, reached), 'train_s_per_ep_ctrl': train_seconds(ctrl_dir, reached),
            'control': os.path.relpath(ctrl_dir, REPO).replace('\\', '/'),
            'probe': summary(pv, eps), 'ctrl': summary(cv, eps),
            'probe_all_val': {int(e): round(float(q), 4) for e, q in sorted(pv.items())},
        }
    os.makedirs(os.path.join(REPO, 'results', 'T24'), exist_ok=True)
    with open(os.path.join(REPO, 'results', 'T24', 'probes.json'), 'w') as f:
        json.dump(out, f, indent=1)
    md = ['# T24 laptop probes (validation 5042-5046 only)', '',
          '| Probe | flags | episodes | params (ctrl) | s/ep (ctrl) | best val (ctrl) | best ep (ctrl) | worst after ep 100 (ctrl) | within 5 % ep (ctrl) |',
          '|---|---|---|---|---|---|---|---|---|']
    for name, r in out.items():
        p, c = r['probe'], r['ctrl']
        if not p:
            continue
        fl = ' '.join('{}={}'.format(k, v) for k, v in r['flags'].items() if v not in (None, 'state', 'none', 'lane'))
        s_ep = '{:.1f} ({})'.format(r['train_s_per_ep'], '{:.1f}'.format(r['train_s_per_ep_ctrl']) if r['train_s_per_ep_ctrl'] else 'n/a')
        md.append('| {} | {} | {} ({}) | {:,} ({:,}) | {} | **{:.4f}** ({:.4f}) | {} ({}) | {} ({}) | {} ({}) |'.format(
            name, fl, r['validated_to'], r['status'].get('status'), r['params'], r['params_ctrl'], s_ep,
            p['best'], c['best'], p['best_ep'], c['best_ep'], p['worst_after_100'], c['worst_after_100'],
            p['within5_ep'], c['within5_ep']))
    md += ['', 'Curves at the shared validation episodes (probe / control):', '']
    for name, r in out.items():
        if r['probe']:
            md.append('* {}: '.format(name) + ', '.join('{}: {} / {}'.format(e, q, r['ctrl']['curve'][e])
                                                       for e, q in r['probe']['curve'].items()))
    with open(os.path.join(REPO, 'results', 'T24', 'probes.md'), 'w') as f:
        f.write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
