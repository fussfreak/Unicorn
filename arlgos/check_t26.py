"""Offline regression tests of the T26 lab records and reproduction import."""
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import inspect_reproduction as source
import t26_lab as lab

sys.path.insert(0, str(lab.ROOT))
os.environ.pop('UNICORN_NET', None)
import numpy as np
from driver_arlgos import parse_args
from env.matsc import draw_train_seed
from t24_diagnose import demand


def check_sweep(tmp):
    folder = tmp / 'sweep_eval'
    folder.mkdir()
    raw = b'method,seed,queue\r\nUNICORN,1,0.5\r\n'
    (folder / 'results_per_run.csv').write_bytes(raw)
    (folder / 'results_per_run_grid4x4.csv').write_bytes(raw)
    (folder / 'results_summary_grid4x4.csv').write_text('name;mean\nUNICORN;0.5\n')
    (folder / 'robustness_summary.csv').write_text('name,scenario\nUNICORN,closures\n')
    (folder / 'other.csv').write_text('unrelated')
    before = {p.name: p.read_bytes() for p in folder.iterdir()}
    for _ in range(2):
        tables = source.inventory(folder, tmp / 'out')
        assert len(tables) == 4 and tables['results_per_run.csv']['rows'] == 1
        assert tables['results_per_run_grid4x4.csv']['suffix'] == 'grid4x4'
    assert len(list((tmp / 'out').glob('*/manifest.json'))) == 1
    assert before == {p.name: p.read_bytes() for p in folder.iterdir()}


def check_records():
    paired = {(net, arm, seed): dict(val_queue=.5 if arm == 'iql' else .4, completion=1.)
              for net in lab.NETS[:2] for arm in ('iql', 'pressure') for seed in lab.SEEDS}
    assert lab.choose_variant(paired) == 'pressure'
    paired[lab.NETS[1], 'pressure', 3]['completion'] = .6
    assert lab.choose_variant(paired) == 'iql'
    paired[lab.NETS[1], 'pressure', 3].update(completion=1., val_queue=1.2)
    assert lab.choose_variant(paired) == 'iql'
    run, opts, _ = lab.plan('grid_network_5_5', 'pressure', 1)
    run.mkdir(parents=True)
    cfg = dict(vars(parse_args(opts)), machine=dict(host='fixture', sumo='1.28.0', fork_commit='fixture'),
               seed_protocol='isolated-v1', demand='published', episode_s=3600, sumo_client='libsumo',
               test_seeds=lab.TEST, n_parameters=33026, n_parameters_net=33026)
    (run / 'config.json').write_text(json.dumps(cfg))
    rng = np.random.RandomState(1)
    seeds = [draw_train_seed(rng, lab.VAL) for _ in range(1500)]
    with (run / 'train.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['episode', 'sumo_seed', 'seconds'])
        writer.writerows((i, s, 2) for i, s in enumerate(seeds))
    with (run / 'val.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['episode', 'val_queue', 'completion'])
        writer.writerows((i, .1 if i == 49 else .5, .2 if i == 49 else 1.) for i in range(49, 1500, 50))
    done = dict(selection=dict(episode=99, val_queue=.5, completion=1.), hours=1.,
                peak_completion=1., unconstrained_min_queue=.1)
    (run / 'done.json').write_text(json.dumps(done))
    lab.collect()
    lab.collect()
    assert lab.rows(lab.OUT / 'summary.csv')[0]['epoch'] == '99'
    train = run / 'train.csv'
    train.write_text(train.read_text().replace('0,98539,', '0,1000,', 1))
    try:
        lab.verify(run, opts)
    except ValueError as exc:
        assert 'episode stream' in str(exc)
    else:
        raise AssertionError('missed a reserved seed')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        check_sweep(tmp)
        with patch.object(lab, 'TRAIN', tmp / 'train'), patch.object(lab, 'OUT', tmp / 'results'):
            check_records()
        grid = demand('grid_network_5_5', 150)
        assert grid['nominal_vehicles'] == 3681.25 and grid['flows'] == 84
    print('T26 offline checks passed')
