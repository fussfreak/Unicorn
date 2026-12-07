"""ARLGOS (T24): parameter count of Unicorn (models/Unicorn.py) per network, single-network training.

    python arlgos/t24_unicorn_params.py          # -> results/T24/unicorn_params.json

Dimensions as MATSC_Env sets them with co_train off (env/matsc.py): input_dim = [max movements of
any junction, 8 features], agent_dim = number of junctions, int_vec_dim = 55. The movement count
of a junction is its number of (incoming lane, outgoing lane) links (Tls.traffic_movement_list).
Counted: the actor (ActorNet) and the critic (CriticNet), i.e. everything trained.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
NETS = ['arterial_network_4_4', 'grid_network_4_4', 'grid_network_5_5', 'cologne_network_8',
        'ingolstadt_network_21', 'monaco_network_30', 'shenzhen_network_29', 'shaoxing_network_7']


def main():
    from models.Unicorn import Unicorn
    out = {}
    for net in NETS:
        with open(os.path.join(REPO, 'maps', net, '{}_config.json'.format(net))) as f:
            cfg = json.load(f)
        moves = max(sum(len(v) for v in c['lane_links'].values()) for c in cfg.values())
        model = Unicorn(input_dim=[moves, 8], agent_dim=len(cfg), int_vec_dim=55, actor_lr=1e-4, critic_lr=2e-4)
        actor = sum(p.numel() for n, p in model.named_parameters() if n.startswith('actor'))
        total = sum(p.numel() for p in model.parameters())
        out[net] = {'max_movements': moves, 'junctions': len(cfg), 'actor': actor, 'critic': total - actor, 'total': total}
        print(net, out[net])
    os.makedirs(os.path.join(REPO, 'results', 'T24'), exist_ok=True)
    with open(os.path.join(REPO, 'results', 'T24', 'unicorn_params.json'), 'w') as f:
        json.dump(out, f, indent=1)


if __name__ == '__main__':
    main()
