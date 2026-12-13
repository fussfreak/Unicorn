"""T24: lab-PC results of the architecture fixes against the default ARLGOS-v2 runs.

Reads, for every network that has a T24 lab run:
  * T24 runs:      results/T24/lab/t24_<variant>_<net>_seed<k>/{config.json, val.csv, done.json, eval/test.json}
                   (copied from the lab PC's Train_MATSC, which git does not track)
  * default runs:  results/h2h/runs/arlgos_labpc_<net>_seed<k>/{config.json, val.csv, done.json, test.json}
and writes results/T24/lab.md:
  1. test queue per seed (the best-on-validation checkpoint, tested once on seeds 1000..1900);
  2. validation: best value, its episode, and how unstable the curve is after episode 500;
  3. the stopping rule fixed in advance in docs/T24.md 3.5 (K = 8 validations without a 1 % gain,
     at least 500 episodes), applied after the fact to val.csv exactly as driver_arlgos.py would;
  4. the other test metrics (means over the 3 seeds);
  5. parameters and training hours (wall clock; runs that shared the PC are slower).
Usage: python arlgos/t24_lab_report.py [--out results/T24/lab.md]
"""
import argparse
import csv
import json
import os
import re
import statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(ROOT, 'results', 'T24', 'lab')
DEFAULT = os.path.join(ROOT, 'results', 'h2h', 'runs')
NETS = ['grid_network_4_4', 'grid_network_5_5', 'arterial_network_4_4', 'cologne_network_8',
        'ingolstadt_network_21', 'monaco_network_30', 'shenzhen_network_29', 'shaoxing_network_7']
SHORT = {'grid_network_4_4': 'Grid 4x4', 'grid_network_5_5': 'Grid 5x5', 'arterial_network_4_4': 'Arterial 4x4',
         'cologne_network_8': 'Cologne8', 'ingolstadt_network_21': 'Ingolstadt', 'monaco_network_30': 'Monaco',
         'shenzhen_network_29': 'Nanshan', 'shaoxing_network_7': 'Fenglin'}
METRICS = [('queue', 'Queue (veh)'), ('speed', 'Speed (m/s)'), ('delay', 'Intersection delay (s)'),
           ('completion', 'Trip completion (veh/s)'), ('trip_time', 'Trip time (s)'), ('trip_delay', 'Trip delay (s)')]
K, MARGIN, MIN_EP = 8, 0.01, 500          # docs/T24.md 3.5, fixed before the lab runs


def load(run_dir, test_name):
    j = lambda p: json.load(open(os.path.join(run_dir, p)))
    with open(os.path.join(run_dir, 'val.csv'), newline='') as f:
        val = [(int(r['episode']), float(r['val_queue'])) for r in csv.DictReader(f)]
    return {'cfg': j('config.json'), 'done': j('done.json'), 'test': j(test_name), 'val': val}


def stop_rule(val):
    """Episode count at which --early_stop 8 --early_stop_min 500 would end training (driver_arlgos.py)."""
    n, ref = 0, float('inf')
    for ep, v in val:
        if v < ref * (1 - MARGIN):
            n, ref = 0, v
        else:
            n += 1
        if n >= K and ep + 1 >= MIN_EP and ep + 1 < 1500:
            return ep + 1
    return 1500


def summary(r):
    val = r['val']
    best_ep, best = min(val, key=lambda x: x[1])
    late = [v for ep, v in val if ep >= 499]
    stop = stop_rule(val)
    seen = [(ep, v) for ep, v in val if ep < stop]
    s_ep, s_best = min(seen, key=lambda x: x[1])
    return {'test': st.mean(r['test']['per_seed']['queue']), 'best': best, 'best_ep': best_ep,
            'late_med': st.median(late), 'late_max': max(late), 'stop': stop, 'stop_best': s_best,
            'stop_same': s_ep == best_ep, 'hours': r['done']['hours'], 'params': r['cfg'].get('n_parameters'),
            'metrics': {m: st.mean(r['test']['per_seed'][m]) for m, _ in METRICS}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'results', 'T24', 'lab.md'))
    args = ap.parse_args()
    runs = {}
    for name in sorted(os.listdir(LAB)):
        m = re.match(r't24_(\w+?)_(%s)_seed(\d+)$' % '|'.join(NETS), name)
        if m and os.path.exists(os.path.join(LAB, name, 'eval', 'test.json')):
            runs.setdefault((m.group(2), m.group(1)), {})[int(m.group(3))] = summary(load(os.path.join(LAB, name), 'eval/test.json'))
    out = ['# T24 lab-PC results (written by arlgos/t24_lab_report.py)', '',
           'Lower queue is better. Each T24 run is compared with the default ARLGOS-v2 run of the SAME training seed.',
           'Test = mean over test seeds 1000..1900 of the best-on-validation checkpoint (tested once).',
           'Stopping rule (fixed in docs/T24.md 3.5): stop after %d validations without a %d %% gain, never before episode %d.'
           % (K, MARGIN * 100, MIN_EP), '']
    for (net, var), seeds in sorted(runs.items(), key=lambda x: (NETS.index(x[0][0]), x[0][1])):
        d = {}
        for k in seeds:
            p = os.path.join(DEFAULT, 'arlgos_labpc_%s_seed%d' % (net, k))
            if os.path.exists(os.path.join(p, 'test.json')):
                d[k] = summary(load(p, 'test.json'))
        ks = sorted(seeds)
        out += ['## %s: `%s` vs default' % (SHORT[net], var), '',
                '| | ' + ' | '.join('seed %d' % k for k in ks) + ' | mean | spread (max-min) |',
                '|---|' + '---|' * (len(ks) + 2)]

        def row(label, src, key, fmt='%.3f'):
            vals = [src[k][key] for k in ks if k in src]
            if len(vals) < len(ks):
                return '| %s | (missing) |' % label
            return '| %s | %s | %s | %s |' % (label, ' | '.join(fmt % v for v in vals), fmt % st.mean(vals),
                                             fmt % (max(vals) - min(vals)))
        out += [row('**test queue, default**', d, 'test'), row('**test queue, %s**' % var, seeds, 'test')]
        if len(d) == len(ks):
            dm, vm = st.mean(d[k]['test'] for k in ks), st.mean(seeds[k]['test'] for k in ks)
            better = sum(seeds[k]['test'] < d[k]['test'] for k in ks)
            out += ['', '**Change in mean test queue: %+.1f %%** (better on %d of %d seeds)' % (100 * (vm / dm - 1), better, len(ks))]
        out += ['', '| validation | ' + ' | '.join('seed %d' % k for k in ks) + ' |', '|---|' + '---|' * len(ks)]
        for label, src in (('default', d), (var, seeds)):
            if len(src) < len(ks):
                continue
            out.append('| best (episode), %s | %s |' % (label, ' | '.join('%.3f (%d)' % (src[k]['best'], src[k]['best_ep']) for k in ks)))
            out.append('| median after ep 500, %s | %s |' % (label, ' | '.join('%.3f' % src[k]['late_med'] for k in ks)))
            out.append('| worst after ep 500, %s | %s |' % (label, ' | '.join('%.3f' % src[k]['late_max'] for k in ks)))
            out.append('| stopping rule: episodes, %s | %s |' % (label, ' | '.join(
                '%d (%s)' % (src[k]['stop'], 'same ckpt' if src[k]['stop_same'] else 'best %.3f' % src[k]['stop_best']) for k in ks)))
        out += ['', '| test metric (mean of seeds) | default | %s |' % var, '|---|---|---|']
        for m, label in METRICS:
            if len(d) == len(ks):
                out.append('| %s | %.3f | %.3f |' % (label, st.mean(d[k]['metrics'][m] for k in ks), st.mean(seeds[k]['metrics'][m] for k in ks)))
        p0 = d[ks[0]]['params'] if d else None
        out += ['', 'Parameters: default %s, %s %s. Training hours per seed (wall clock): default %s, %s %s.' % (
            p0, var, seeds[ks[0]]['params'],
            ' / '.join('%.1f' % d[k]['hours'] for k in ks if k in d), var,
            ' / '.join('%.1f' % seeds[k]['hours'] for k in ks)), '']
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    open(args.out, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out))
    print('wrote', args.out)


if __name__ == '__main__':
    main()
