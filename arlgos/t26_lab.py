"""T26 lab queue. Train on validation only, evaluate a frozen choice separately."""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import xml.parsers.expat  # load before libsumo on Windows
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / 'Train_MATSC'
OUT = ROOT / 'results' / 'T26'
NETS = ['grid_network_5_5', 'arterial_network_4_4', 'grid_network_4_4', 'cologne_network_8',
        'ingolstadt_network_21', 'monaco_network_30', 'shaoxing_network_7', 'shenzhen_network_29']
IQL = ['--algo', 'iql', '--target_tau', '0.0025', '--ema', '0.001']
ARMS = {'default': [], 'graphln': ['--mixer', 'graph', '--norm', 'layer'],
        'iql': IQL, 'pressure': IQL + ['--phase_pressure']}
SEEDS = (1, 2, 3)
TEST = list(range(1000, 2000, 100))
VAL = list(range(5042, 5047))


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def say(message):
    print(datetime.now().isoformat(timespec='seconds'), message, flush=True)


def plan(net, arm, seed):
    name = 't26_{}_{}_seed{}'.format(arm, net, seed)
    server = 2000 + 200 * list(ARMS).index(arm) + seed
    opts = ['--net', net, '--name', name, '--seed', str(seed), '--server', str(server),
            '--episodes', '1500', '--val_every', '50', '--val_flow', '--flow_tolerance', '0.05']
    return TRAIN / name, opts + ARMS[arm], server + 100


def verify(run, opts):
    """Reject mixed configurations, repeated traffic blocks and mismatched checkpoint records."""
    from driver_arlgos import parse_args, flow_choice
    from env.matsc import draw_train_seed
    import numpy as np
    cfg = read(run / 'config.json')
    expected = vars(parse_args(opts))
    wrong = [k for k, v in expected.items() if cfg.get(k) != v]
    if (wrong or cfg.get('seed_protocol') != 'isolated-v1' or cfg['val_seeds'] != VAL
            or cfg['test_seeds'] != TEST or cfg['episode_s'] != 3600 or cfg['demand'] != 'published'
            or cfg['machine']['sumo'] != '1.28.0' or cfg['sumo_client'] != 'libsumo'):
        raise ValueError('{} inconsistent configuration {}'.format(run.name, wrong))
    train = rows(run / 'train.csv')
    rng = np.random.RandomState(cfg['seed'])
    sequence = [int(row['sumo_seed']) for row in train]
    if (sequence != [draw_train_seed(rng, VAL) for _ in range(1500)]
            or [int(x['episode']) for x in train] != list(range(1500))):
        raise ValueError('unexpected episode stream: ' + run.name)
    vals = rows(run / 'val.csv')
    if [int(x['episode']) for x in vals] != list(range(49, 1500, 50)):
        raise ValueError('missing validation: ' + run.name)
    candidates = [dict(episode=int(v['episode']), val_queue=float(v['val_queue']),
                       completion=float(v['completion'])) for v in vals]
    selected = read(run / 'done.json')['selection']
    winner = flow_choice(candidates, cfg['flow_tolerance'])
    actual = next(v for v in candidates if v['episode'] == selected['episode'])
    if (actual['val_queue'] != winner['val_queue'] or actual['completion'] != selected['completion']
            or round(selected['val_queue'], 4) != actual['val_queue']
            or actual['completion'] < max(x['completion'] for x in candidates) * (1 - cfg['flow_tolerance'])):
        raise ValueError('unexpected checkpoint: ' + run.name)
    if (run / 'eval/test.json').exists():
        test, meta = read(run / 'eval/test.json'), read(run / 'eval/config.json')
        if (test['seeds'] != TEST or test['checkpoint_episode'] != selected['episode']
                or test['run'] != run.name or test['checkpoint'] != 'best_val.pt'
                or meta['train_config'] != cfg or meta['pipeline_check'] or meta['forced']
                or meta['episode_s'] != 3600 or len(test['flow']) != len(TEST)
                or meta['machine']['host'] != cfg['machine']['host']
                or meta['machine']['sumo'] != cfg['machine']['sumo']):
            raise ValueError('unexpected test metadata: ' + run.name)


def archive(run, target):
    """Copy only small complete records. Never copy checkpoints or simulator dumps."""
    files = ['config.json', 'train.csv', 'val.csv', 'done.json']
    if (run / 'eval/test.json').exists():
        files.extend(['eval/test.json', 'eval/config.json'])
    for name in files:
        src, dst = run / name, target / run.name / name
        dst.parent.mkdir(exist_ok=True, parents=True)
        if dst.exists() and dst.read_text(encoding='utf8') != src.read_text(encoding='utf8'):
            raise ValueError('refusing to replace a different archived record: ' + str(dst))
        if not dst.exists():
            tmp = dst.with_suffix('.tmp')
            shutil.copyfile(src, tmp)
            tmp.replace(dst)


def collect():
    for run in sorted(TRAIN.glob('t24_*')):
        if not (run.name.startswith('t24_iqlmovesoft_monaco_') or run.name.startswith('t24_localsoft_')):
            continue
        if (run / 'done.json').exists() and (run / 'eval/test.json').exists():
            archive(run, OUT / 'previous')
            say('Recovered ' + run.name)
        else:
            say('Incomplete, left untouched: ' + run.name)
    data = []
    for net in NETS:
        for arm in ARMS:
            for seed in SEEDS:
                run, opts, _ = plan(net, arm, seed)
                if not (run / 'done.json').exists():
                    continue
                verify(run, opts)
                archive(run, OUT / 'runs')
                cfg, done = read(run / 'config.json'), read(run / 'done.json')
                selected = done['selection']
                train = rows(run / 'train.csv')
                item = dict(network=net, variant=arm, seed=seed, epoch=selected['episode'],
                            val_queue=selected['val_queue'], val_completion=selected['completion'],
                            peak_completion=done['peak_completion'], min_queue=done['unconstrained_min_queue'],
                            unique_seeds=len(set(x['sumo_seed'] for x in train)),
                            parameters=cfg['n_parameters'], policy_parameters=cfg['n_parameters_net'],
                            host=cfg['machine']['host'], revision=cfg['machine']['fork_commit'],
                            hours=done['hours'], seconds_per_episode=statistics.mean(float(x['seconds']) for x in train))
                if (run / 'eval/test.json').exists():
                    test = read(run / 'eval/test.json')
                    for key, values in test['per_seed'].items():
                        item['test_' + key] = statistics.mean(values)
                    for key in ('pending', 'in_net', 'entered', 'arrived', 'teleports'):
                        item['test_' + key] = statistics.mean(x[key] for x in test['flow'])
                data.append(item)
    if data:
        tmp = OUT / 'summary.tmp'
        with tmp.open('w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for row in data for k in row)))
            w.writeheader()
            w.writerows(data)
        tmp.replace(OUT / 'summary.csv')
    say('{} complete T26 training records'.format(len(data)))


def execute(net, arm, seed, stage, dry):
    run, opts, server = plan(net, arm, seed)
    if stage == 'train':
        if (run / 'done.json').exists():
            say('Already trained ' + run.name)
            return
        command = [sys.executable, '-u', 'driver_arlgos.py'] + opts
        if (run / 'model/latest.pt').is_file():
            command.append('--resume')
        elif run.exists():
            raise RuntimeError('No recovery checkpoint. Inspect partial folder ' + str(run))
    else:
        if (run / 'eval/test.json').exists():
            say('Already tested ' + run.name)
            return
        command = [sys.executable, '-u', 'arlgos/eval_arlgos.py', '--run', str(run), '--server', str(server)]
    if dry:
        say(subprocess.list2cmdline(command))
        return
    say('Starting {} {}'.format(stage, run.name))
    log = ROOT / 'logs' / (run.name + '.' + stage + '.log')
    with log.open('ab') as f:
        subprocess.run(command, stdout=f, stderr=subprocess.STDOUT, check=True)
    say('Finished ' + run.name)


def choose_variant(records):
    """Use both pilot networks and paired training seeds. The decision uses no test metrics."""
    passed = True
    for net in NETS[:2]:
        def means(arm):
            selected = [records[net, arm, s] for s in SEEDS]
            return tuple(statistics.mean(v[k] for v in selected) for k in ('val_queue', 'completion'))
        q0, c0 = means('iql')
        q1, c1 = means('pressure')
        say('{} validation Q {:.5f} -> {:.5f}, completion {:.5f} -> {:.5f}'.format(net, q0, q1, c0, c1))
        passed &= q1 < q0 and c1 >= .95 * c0
    return 'pressure' if passed else 'iql'


def freeze(nets, arms):
    if set(nets) != set(NETS[:2]) or arms != ['iql', 'pressure']:
        raise ValueError('test stage requires the paired pilot. Use the default networks and variants.')
    records = {}
    for net in nets:
        for arm in arms:
            for seed in SEEDS:
                run, opts, _ = plan(net, arm, seed)
                verify(run, opts)
                records[net, arm, seed] = read(run / 'done.json')['selection']
    chosen = choose_variant(records)
    for net in nets:
        for seed in SEEDS:
            run, _, _ = plan(net, chosen, seed)
            if not (run / 'model/best_val.pt').is_file():
                raise RuntimeError('missing checkpoint for ' + run.name)
    OUT.mkdir(parents=True, exist_ok=True)
    choice = OUT / 'selection_pilot.txt'
    if choice.exists():
        if choice.read_text().strip() != chosen:
            raise ValueError('different variant already frozen for the pilot')
    else:
        with choice.open('x') as f:
            f.write(chosen + '\n')
    say('Frozen for both networks: ' + chosen)
    return chosen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['train', 'test', 'collect'])
    parser.add_argument('--nets', nargs='+', choices=NETS, default=NETS[:2])
    parser.add_argument('--variants', nargs='+', choices=list(ARMS), default=['iql', 'pressure'])
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if args.stage == 'test' and args.dry_run:
        say('Test plan: verify all 12 training records, freeze one variant using validation, '
            'then test the six selected policies once.')
        return
    if args.stage == 'collect':
        if not args.dry_run:
            collect()
        return
    if not args.dry_run:
        from common import sumo_binary_version
        from env.sumo_api import traci
        if sumo_binary_version()[0] != '1.28.0' or traci.__name__ != 'libsumo':
            raise RuntimeError('T26 requires the lab libsumo environment with SUMO 1.28.0')
        (ROOT / 'logs').mkdir(exist_ok=True)
    if args.stage == 'test':
        args.variants = [freeze(args.nets, args.variants)]
    for net in args.nets:
        for arm in args.variants:
            with ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(lambda seed: execute(net, arm, seed, args.stage, args.dry_run), SEEDS))
            if not args.dry_run:
                collect()
    say('Finished ' + args.stage)


if __name__ == '__main__':
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    os.environ.pop('UNICORN_NET', None)
    os.environ.update(UNICORN_DEMAND='published', UNICORN_FCD='0', UNICORN_LIBSUMO='1',
                      OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', PYTHONIOENCODING='utf-8')
    from common import use_env_sumo
    use_env_sumo()
    main()
