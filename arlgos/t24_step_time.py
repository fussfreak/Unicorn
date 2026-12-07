"""ARLGOS (T24): time of one gradient step (learn()) and one decision (greedy()) per variant, CPU,
1 thread, no SUMO (shapes from the map configs, as arlgos/t24_compute.py).

    python arlgos/t24_step_time.py      # -> results/T24/step_time.json
"""
import json
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from t24_compute import shape_spec  # noqa: E402

VARIANTS = [('default', {}), ('graph', {'mixer': 'graph'}), ('graph+layer', {'mixer': 'graph', 'norm': 'layer'}),
            ('graph+movement', {'mixer': 'graph', 'phase_head': 'movement'}),
            ('graph+layer+movement', {'mixer': 'graph', 'norm': 'layer', 'phase_head': 'movement'})]


def main(nets=('cologne_network_8', 'grid_network_4_4'), steps=150):
    from models.Arlgos import ArlgosAgent
    torch.set_num_threads(1)
    out = {}
    for net in nets:
        with open(os.path.join(REPO, 'maps', net, '{}_config.json'.format(net))) as f:
            spec = shape_spec(json.load(f))[0]
        out[net] = {}
        for name, kw in VARIANTS:
            ag = ArlgosAgent(spec, episodes=10, seed=0, pretrain_eps=0, **kw)
            obs = np.random.rand(ag.n_nodes, 4).astype(np.float32)
            cur = np.zeros(ag.n_agents, dtype=np.int64)
            for _ in range(64):
                ag.memory.add(obs, cur, cur, np.zeros(ag.n_agents, np.float32), obs, cur, False)
            ag.learn(1)
            t0 = time.perf_counter()
            for _ in range(steps):
                ag.learn(1)
            learn_ms = (time.perf_counter() - t0) / steps * 1e3
            t0 = time.perf_counter()
            for _ in range(steps):
                ag.greedy(obs, cur)
            act_ms = (time.perf_counter() - t0) / steps * 1e3
            out[net][name] = {'learn_ms': round(learn_ms, 2), 'act_ms': round(act_ms, 3), 'params': ag.n_parameters()}
            print(net, name, out[net][name], flush=True)
    with open(os.path.join(REPO, 'results', 'T24', 'step_time.json'), 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
