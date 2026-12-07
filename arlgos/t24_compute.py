"""ARLGOS (T24): compute per decision, ARLGOS-v2 (each T24 option) vs Unicorn's actor.

    python arlgos/t24_compute.py           # -> results/T24/compute.json   (unicorn env, torch 1.13)

One "decision" = choosing the phase of every junction of the network once (one RL step).
  ARLGOS-v2: one forward pass of ArlgosNet on the whole graph (the QMIX mixer is used in
             training only, never to act).
  Unicorn:   one forward pass of ActorNet on all junctions (the critic is training only).
Multiply-accumulates (MACs) are counted by torch.profiler (with_flops; flops / 2) over every
matrix product, batch 1, CPU. No SUMO: the shapes come from the map configs. ArlgosNet's graph
products are dense (N x N), as the code runs them. The movement head is counted with one movement
per lane-to-lane link (an upper bound: ArlgosEnv merges the links of one turn).
"""
import json
import os
import sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
NETS = ['arterial_network_4_4', 'grid_network_4_4', 'grid_network_5_5', 'cologne_network_8',
        'ingolstadt_network_21', 'monaco_network_30', 'shenzhen_network_29', 'shaoxing_network_7']


def macs(fn):
    with torch.no_grad(), torch.profiler.profile(with_flops=True) as prof:
        fn()
    return sum(e.flops or 0 for e in prof.key_averages()) / 2.0


def shape_spec(cfg):
    tls = list(cfg)
    lanes = [len(cfg[t]['incoming_lane_list']) for t in tls]
    n, j = sum(lanes), len(tls)
    pmax = max(len(cfg[t]['action_space']) for t in tls)
    node_agent = np.repeat(np.arange(j), lanes)
    links = [sum(len(v) for v in cfg[t]['lane_links'].values()) for t in tls]
    m = sum(links)
    a = np.ones((n, n), np.float32)
    mask = np.zeros((j, pmax), np.float32)
    for k, t in enumerate(tls):
        mask[k, :len(cfg[t]['action_space'])] = 1
    return {'a_nb': a, 'a_up': a, 'a_down': a, 'node_agent': node_agent,
            'phase_w': np.ones((j, pmax, n), np.float32), 'phase_mask': mask,
            'static': np.ones((n, 1), np.float32), 'f_dyn': 4,
            'move_node': np.repeat(np.arange(n), 1)[np.arange(m) % n], 'move_dir': np.zeros(m, np.int64),
            'phase_move_w': np.ones((j, pmax, m), np.float32)}, n, j, pmax, max(links)


def main():
    from models.Arlgos import ArlgosNet
    from models.Unicorn import ActorNet
    torch.set_num_threads(1)
    out = {}
    for net in NETS:
        with open(os.path.join(REPO, 'maps', net, '{}_config.json'.format(net))) as f:
            cfg = json.load(f)
        spec, n, j, pmax, max_moves = shape_spec(cfg)
        x, cur = torch.rand(1, n, 4), torch.zeros(1, j, dtype=torch.long)
        row = {'nodes': n, 'junctions': j, 'max_phases': pmax}
        for name, kw in (('default', {}), ('layer', {'norm': 'layer'}), ('movement', {'phase_head': 'movement'})):
            m = ArlgosNet(spec, **kw).eval()
            row['arlgos_' + name] = macs(lambda: m(x, cur))
        actor = ActorNet(input_dim=[max_moves, 8], agent_dim=j, int_vec_dim=55).eval()
        state = torch.rand(1, j, max_moves, 8)
        phase = torch.rand(j, pmax, max_moves)
        intv = torch.rand(j, pmax, 55)
        mask = torch.zeros(j, pmax)
        h = torch.zeros(1, j, 256)
        row['unicorn_actor'] = macs(lambda: actor(state, phase, intv, mask, h, 1))
        out[net] = row
        print(net, {k: (round(v / 1e6, 2) if isinstance(v, float) else v) for k, v in row.items()})
    os.makedirs(os.path.join(REPO, 'results', 'T24'), exist_ok=True)
    with open(os.path.join(REPO, 'results', 'T24', 'compute.json'), 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
