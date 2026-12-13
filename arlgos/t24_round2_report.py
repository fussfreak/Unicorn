"""T24 round 2 (laptop, 2026-12-09): paired probe table for the learning-rule stabilisers.

Reads Train_MATSC/t24p_*/{val.csv,train.csv,config.json} and writes results/T24/round2.md:
per probe, the validation curve (validation seeds 5042-5046 only), the online-weights curve when
--val_online was on, and the training loss (Huber TD loss, mean per episode) so divergence shows.

    python arlgos/t24_round2_report.py
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, 'Train_MATSC')
OUT = os.path.join(ROOT, 'results', 'T24', 'round2.md')

# (control, treatment, what the pair tests)
PAIRS = [
    ('t24p_default_grid_network_4_4_seed3', 't24p_tauema_grid_network_4_4_seed3',
     'Grid 4x4 seed 3, default model: does the learning rule alone stop the collapse?'),
    ('t24p_graphln_grid_network_4_4_seed3', 't24p_graphlntauema_grid_network_4_4_seed3',
     'Grid 4x4 seed 3, light mixer + LayerNorm: do the stabilisers add anything?'),
    ('t24p_graphmove_cologne_network_8_seed1', 't24p_graphmovetauema_cologne_network_8_seed1',
     'Cologne8 seed 1, light mixer + movement head: no harm on a stable network?'),
    ('t24p_tauema_grid_network_4_4_seed3', 't24p_graphtauema_grid_network_4_4_seed3',
     'Grid 4x4 seed 3, with the stabilisers: default mixer vs light mixer without LayerNorm'),
    ('t24p_graphmovetauema_cologne_network_8_seed1', 't24p_movetauema_cologne_network_8_seed1',
     'Cologne8 seed 1, with the stabilisers + movement head: light mixer vs default mixer'),
    # round 3 (2026-12-11): credit assignment (IQL = no mixer, each junction on its own reward)
    ('t24p_tauema_grid_network_4_4_seed3', 't24p_iqltauema_grid_network_4_4_seed3',
     'Round 3, Grid 4x4 seed 3, with the stabilisers: QMIX (mean reward) vs IQL (own reward, no mixer)'),
    ('t24p_movetauema_cologne_network_8_seed1', 't24p_iqlmovetauema_cologne_network_8_seed1',
     'Round 3, Cologne8 seed 1, movement head + stabilisers: QMIX vs IQL'),
    ('t24p_tauema_grid_network_4_4_seed3', 't24p_localtauema_grid_network_4_4_seed3',
     'Round 3, Grid 4x4 seed 3, with the stabilisers: QMIX vs QMIX + 0.5 x per-junction TD loss (--local_td)'),
    ('t24p_movetauema_cologne_network_8_seed1', 't24p_localmovetauema_cologne_network_8_seed1',
     'Round 3, Cologne8 seed 1, movement head + stabilisers: QMIX vs QMIX + --local_td 0.5'),
    # round 3: the extended runs (does the stabilised run keep improving past the probe budget?)
    ('t24p_graphmove_cologne_network_8_seed1', 't24p_graphmovetauema_cologne_network_8_seed1',
     'Round 3, Cologne8 seed 1, extended towards 1500 episodes: light mixer + movement head, without vs with the stabilisers'),
]

# the lab-PC default run of the same network and seed (another machine: context only, never a paired test)
LAB_DEFAULT = {'grid_network_4_4': 'arlgos_labpc_grid_network_4_4_seed{}',
               'cologne_network_8': 'arlgos_labpc_cologne_network_8_seed{}'}


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def flags(cfg):
    out = []
    if cfg.get('mixer', 'state') != 'state':
        out.append('--mixer ' + cfg['mixer'])
    if cfg.get('norm', 'none') != 'none':
        out.append('--norm ' + cfg['norm'])
    if cfg.get('phase_head', 'lane') != 'lane':
        out.append('--phase_head ' + cfg['phase_head'])
    if cfg.get('algo', 'qmix') != 'qmix':
        out.append('--algo ' + cfg['algo'])
    if float(cfg.get('local_td', 0) or 0) > 0:
        out.append('--local_td {:g}'.format(cfg['local_td']))
    if float(cfg.get('target_tau', 0) or 0) > 0:
        out.append('--target_tau {:g}'.format(cfg['target_tau']))
    if float(cfg.get('ema', 0) or 0) > 0:
        out.append('--ema {:g}'.format(cfg['ema']))
    return ' '.join(out) or 'default'


def _running(name):
    """True while a driver process for this run exists (Windows; False when that cannot be checked)."""
    try:
        import subprocess
        out = subprocess.run(['powershell', '-NoProfile', '-Command',
                              "Get-CimInstance Win32_Process -Filter \"Name = 'python.exe'\" | "
                              "ForEach-Object { $_.CommandLine }"], capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return False
    return any(line.split('--name ', 1)[1].split()[0] == name
               for line in out.splitlines() if 'driver_arlgos' in line and '--name ' in line)


def best_upto(val, last_ep):
    rows = [r for r in val if int(r['episode']) <= last_ep]
    return min(float(r['val_queue']) for r in rows) if rows else None


def lab_reference(cfg):
    fmt = LAB_DEFAULT.get(cfg.get('net'))
    if not fmt:
        return None
    val = read_csv(os.path.join(ROOT, 'results', 'h2h', 'runs', fmt.format(cfg.get('seed')), 'val.csv'))
    return val or None


def summary(name):
    d = os.path.join(RUNS, name)
    cfg_path = os.path.join(d, 'config.json')
    if not os.path.exists(cfg_path):
        return None
    with open(cfg_path) as f:
        cfg = json.load(f)
    val = read_csv(os.path.join(d, 'val.csv'))
    train = read_csv(os.path.join(d, 'train.csv'))
    losses = [float(r['loss']) for r in train if r.get('loss') not in (None, '')]
    best = min(val, key=lambda r: float(r['val_queue'])) if val else None
    online = [r for r in val if r.get('val_online') not in (None, '')]
    best_on = min(online, key=lambda r: float(r['val_online'])) if online else None
    return dict(
        name=name, flags=flags(cfg), params=cfg.get('n_parameters'),
        episodes=len(train), done=any(f.startswith('probe_done') for f in os.listdir(d)) and not _running(name),
        val=val,
        curve=' / '.join('{}: {:.3f}'.format(r['episode'], float(r['val_queue'])) for r in val),
        online=' / '.join('{}: {:.3f}'.format(r['episode'], float(r['val_online'])) for r in online),
        best='{:.4f} (ep {})'.format(float(best['val_queue']), best['episode']) if best else '-',
        best_online='{:.4f} (ep {})'.format(float(best_on['val_online']), best_on['episode']) if best_on else '-',
        loss_max='{:.3g}'.format(max(losses)) if losses else '-',
        loss_last='{:.3g}'.format(losses[-1]) if losses else '-',
    )


def main():
    lines = ['# T24 round 2: learning-rule stabilisers, paired laptop probes',
             '',
             'Written by `arlgos/t24_round2_report.py`. Validation seeds 5042-5046 only (lower queue is better).',
             '`val` = the deployed weights (the averaged weights when `--ema` is on); `online` = the online',
             'weights of the same run (`--val_online`), i.e. the soft target alone. Loss = mean Huber TD loss',
             'per training episode: a loss that keeps growing means the Q-values diverge.', '']
    for ctrl, treat, what in PAIRS:
        lines += ['## ' + what, '',
                  '| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |',
                  '|---|---|---|---|---|---|---|---|---|---|']
        for name in (ctrl, treat):
            s = summary(name)
            if s is None:
                lines.append('| `{}` | not run yet | | | | | | | | |'.format(name))
                continue
            lines.append('| `{name}`{star} | {flags} | {params} | {episodes} | {curve} | {online} | {best} | {best_online} | {loss_max} | {loss_last} |'
                         .format(star='' if s['done'] else ' (running)', **{k: (v if v not in (None, '') else '-') for k, v in s.items() if k != 'val'}))
        a, b = summary(ctrl), summary(treat)
        if a and b and a['val'] and b['val']:
            common = min(int(a['val'][-1]['episode']), int(b['val'][-1]['episode']))
            ba, bb = best_upto(a['val'], common), best_upto(b['val'], common)
            lines.append('Paired, same episode budget (validations up to episode {}): best {:.4f} vs {:.4f} '
                         '({:+.1f} %).'.format(common, ba, bb, 100.0 * (bb - ba) / ba))
            with open(os.path.join(RUNS, treat, 'config.json')) as f:
                ref = lab_reference(json.load(f))
            if ref:
                lines.append('Context only (lab PC, another machine, default model, same seed): best {:.4f} up to '
                             'episode {}; whole 1500-episode run: best {:.4f}, last validation {:.4f}.'.format(
                                 best_upto(ref, common), common, best_upto(ref, 10 ** 6), float(ref[-1]['val_queue'])))
        lines.append('')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print('\n'.join(lines))
    print('\nwrote', OUT)


if __name__ == '__main__':
    main()
