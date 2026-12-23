"""T24 round 4: the --nb_reward / --val_flow probes, side by side at the same episodes (validation only).

    python arlgos/t24_round4_report.py            # prints the table and writes results/T24/round4.md
Columns: validation queue (mean over seeds 5042-5046), vehicles still waiting to enter the network at the end
of the hour (pending: blocked demand) and vehicles inside it, per validation episode.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RUNS = [
    ('arterial_network_4_4', 't24p_iqltauema_arterial_network_4_4_seed1', 'IQL (control)'),
    ('arterial_network_4_4', 't24p_iqlnb05tauema_arterial_network_4_4_seed1', 'IQL + nb_reward 0.5'),
    ('arterial_network_4_4', 't24p_iqlg95tauema_arterial_network_4_4_seed1', 'IQL + gamma 0.95'),
    ('arterial_network_4_4', 't24p_iqlnb05g95tauema_arterial_network_4_4_seed1', 'IQL + nb_reward 0.5 + gamma 0.95'),
    ('arterial_network_4_4', 't24p_iqlnb05g95tauema_arterial_network_4_4_seed2', 'IQL + nb_reward 0.5 + gamma 0.95 (seed 2)'),
    ('grid_network_5_5', 't24p_iqlnb05g95tauema_grid_network_5_5_seed1', 'IQL + nb_reward 0.5 + gamma 0.95'),
    ('grid_network_5_5', 't24p_iqlg95tauema_grid_network_5_5_seed1', 'IQL + gamma 0.95'),
]
LAB = {  # lab-PC IQL seed 1 (same code, other machine): validation queue at the same episodes, for reference
    'arterial_network_4_4': 'results/T24/lab/t24_iqlsoft_arterial_network_4_4_seed1/val.csv',
    'grid_network_5_5': 'results/T24/lab/t24_iqlsoft_grid_network_5_5_seed1/val.csv',
}


def read(path):
    if not os.path.exists(path):
        return []
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def main():
    md = ['# T24 round 4 probes (validation only, laptop, seed 1 unless marked)', '',
          'queue = mean validation queue over seeds 5042-5046 (lower is better); pending = vehicles still waiting '
          'to enter the network at the end of the hour (blocked demand); in = vehicles inside it.', '']
    md += ['Grid 5x5 used a repeating traffic seed sequence. These are historical probes only.', '']
    episodes = (24, 49, 74, 99, 124, 149, 174, 199)
    for net in dict.fromkeys(n for n, _, _ in RUNS):
        md += ['## ' + net, '', '| Variant | ' + ' | '.join('ep {}'.format(e) for e in episodes) + ' | best |',
               '|---|' + '---|' * (len(episodes) + 1)]
        lab = {int(r['episode']): float(r['val_queue']) for r in read(os.path.join(REPO, LAB[net]))}
        if lab:
            md.append('| lab IQL seed 1 (queue only) | ' + ' | '.join(
                '{:.3f}'.format(lab[e]) if e in lab else '' for e in episodes)
                + ' | {:.3f} (full run) |'.format(min(lab.values())))
        for n, name, label in RUNS:
            if n != net or label is None:
                continue
            rows = {int(r['episode']): r for r in read(os.path.join(REPO, 'Train_MATSC', name, 'val.csv'))}
            if not rows:
                md.append('| {} | no local log |'.format(label) + ' |' * len(episodes))
                continue
            cells = []
            for e in episodes:
                r = rows.get(e)
                cells.append('' if r is None else '{:.3f} (pend {}, in {})'.format(
                    float(r['val_queue']), r.get('pending', '?'), r.get('in_net', '?')))
            best = min(float(r['val_queue']) for r in rows.values())
            md.append('| {} | {} | {:.3f} |'.format(label, ' | '.join(cells), best))
        md.append('')
    out = os.path.join(REPO, 'results', 'T24', 'round4.md')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(md) + '\n')
    print('\n'.join(md))
    print('wrote', out)


if __name__ == '__main__':
    main()
