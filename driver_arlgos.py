"""ARLGOS (T14): train ARLGOS-v2 on one of Unicorn's benchmark networks.

    python driver_arlgos.py --net cologne_network_8 --seed 1
    python driver_arlgos.py --net cologne_network_8 --seed 1 --resume      # after a stop

One process, one simulation, no Ray: QMIX learns from a replay buffer, so it does not need
Unicorn's six parallel workers. Run several seeds side by side instead (arlgos/run_arlgos.ps1).

Output, in Train_MATSC/<name>/ (name defaults to arlgos_<net>_seed<k>):
    config.json            every setting, the machine, the graph's size
    train.csv              one row per training episode
    val.csv                one row per validation (greedy episodes on --val_seeds)
    model/best_val.pt      lowest validation queue (optional completion constraint at final selection)
    model/ckpt_<ep>.pt     the policy every --save_every episodes
    model/latest.pt        full training state every --latest_every episodes (for --resume)

Seeds (ROADMAP rules): training simulations draw their SUMO seed from the env's
draw_train_seed(), which never returns a test seed (1000, 1100, ..., 1900) or a validation
seed (5042-5061). Validation uses --val_seeds; the test seeds are touched only by
arlgos/eval_arlgos.py, once per configuration.

A resumed run restores the networks, optimiser, schedule, epsilon, replay buffer and all random
streams from latest.pt, and drops the log rows written after that file. It then continues exactly
as the uninterrupted run would have (arlgos/check_arlgos.py tests this).
"""
import argparse
import csv
import json
import os
import random
import sys
import time

REPO = os.path.dirname(os.path.abspath(__file__))
EARLY_STOP_MARGIN = 0.01       # T24 --early_stop: an improvement counts when it is at least 1 %


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('--net', default='cologne_network_8')
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--episodes', type=int, default=1500)
    p.add_argument('--name', default='')
    p.add_argument('--server', type=int, default=None,
                   help='worker number for SUMO files and the TraCI port; default 100 + seed')
    p.add_argument('--resume', action='store_true')
    # the model (defaults = the A1 recipe; the others are ablations)
    p.add_argument('--algo', default='qmix', choices=['qmix', 'vdn', 'iql'])
    p.add_argument('--conv', default='flow', choices=['flow', 'self_nb'])
    p.add_argument('--no_inter', action='store_true', help='drop the edges between junctions')
    p.add_argument('--no_agent_id', action='store_true', help='no junction one-hot in the Q head')
    p.add_argument('--reward', default='halting', choices=['halting', 'count'])
    p.add_argument('--lane_weight', default='max', choices=['max', 'mean'],
                   help='how a phase is described per lane: best movement (T14) or average of the '
                        'movements (T15, 2026-11-23); see env/arlgos_env.py')
    # T24 (2026-12-06) architecture options, defaults = the T14 model (models/Arlgos.py, docs/T24.md)
    p.add_argument('--mixer', default='state', choices=['state', 'graph'],
                   help='QMIX hypernetworks read the raw state (default) or the GNN junction embeddings')
    p.add_argument('--norm', default='none', choices=['none', 'layer'],
                   help='LayerNorm in the GNN layers and the Q head')
    p.add_argument('--phase_head', default='lane', choices=['lane', 'movement'],
                   help='describe a phase by the lanes (default) or the (lane, turn) movements it serves')
    p.add_argument('--phase_pressure', action='store_true',
                   help='add one learned phase pressure coefficient on existing count observations')
    p.add_argument('--flow_tolerance', type=float, default=None,
                   help='choose minimum queue within this fractional loss of maximum validation completion')
    p.add_argument('--early_stop', type=int, default=0,
                   help='T24 stopping rule, fixed in advance, validation only: stop when the best '
                        'validation queue has not improved by at least 1 %% for this many validations '
                        'in a row (0 = off, train all --episodes)')
    p.add_argument('--early_stop_min', type=int, default=0,
                   help='never stop before this many episodes')
    # T24 round 2 (2026-12-09): stabilisers of the learning, defaults = off (models/Arlgos.py)
    p.add_argument('--target_tau', type=float, default=0.0,
                   help='soft (Polyak) target update after every step with this rate, instead of the '
                        'hard copy every --target_update steps (0 = hard copy, the default)')
    p.add_argument('--ema', type=float, default=0.0,
                   help='validate, save and test an exponential moving average of the weights with '
                        'this rate per step (0 = the online weights, the default)')
    p.add_argument('--val_online', action='store_true',
                   help='with --ema: also validate the online weights (column val_online; costs a second '
                        'validation, changes nothing else). The checkpoint is still chosen on the average.')
    # A1's hyperparameters (rl_training.py defaults + run_A1.ps1)
    p.add_argument('--local_td', type=float, default=0.0,
                   help='T24 round 3: add this weight x each junction\'s own TD loss on its own reward to the '
                        'QMIX/VDN loss (credit assignment); 0 = off (default)')
    p.add_argument('--nb_reward', type=float, default=0.0,
                   help='T24 round 4: each junction\'s own TD target uses r_j + this x the mean reward of its '
                        'neighbouring junctions (MA2C spatial discount); needs --algo iql or --local_td; 0 = off')
    p.add_argument('--val_flow', action='store_true',
                   help='T24 round 4: validation also records the vehicles still waiting to enter the network '
                        'and those inside it at the end of each episode (columns pending, in_net); changes '
                        'nothing else')
    p.add_argument('--lr', type=float, default=5e-4)
    p.add_argument('--gamma', type=float, default=0.99)
    p.add_argument('--batch_size', type=int, default=32)
    p.add_argument('--memory_size', type=int, default=20000)
    p.add_argument('--target_update', type=int, default=50)
    p.add_argument('--eps_decay', type=float, default=0.82)
    p.add_argument('--eps_min', type=float, default=None,
                   help='per-junction floor; default keeps the team at A1\'s 14.3 %% (Arlgos.eps_floor)')
    p.add_argument('--pretrain_eps', type=int, default=2)
    p.add_argument('--hidden', type=int, default=128)
    p.add_argument('--mixer_embed', type=int, default=32)
    p.add_argument('--terminal_at_timeout', action='store_true',
                   help='store the last transition as terminal (A1 default before --bootstrap_timeout)')
    # validation and saving
    p.add_argument('--val_seeds', type=int, nargs='*', default=[5042, 5043, 5044, 5045, 5046])
    p.add_argument('--val_every', type=int, default=25)
    p.add_argument('--save_every', type=int, default=50)
    p.add_argument('--latest_every', type=int, default=5)
    p.add_argument('--sim_seconds', type=int, default=None,
                   help='episode length override, for smoke tests (default: the network\'s 3600 s)')
    p.add_argument('--stop_after', type=int, default=None,
                   help='stop after this many episodes as an interrupted run would, state saved '
                        '(arlgos/check_arlgos.py uses it to test --resume)')
    return p.parse_args(argv)


def atomic_save(obj, path):
    import torch
    torch.save(obj, path + '.tmp')
    os.replace(path + '.tmp', path)          # a crash mid-write leaves the previous file intact


def append_row(path, row):
    new = not os.path.exists(path)
    with open(path, 'a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(row))
        if new:
            w.writeheader()
        w.writerow(row)


def keep_rows_before(path, episode):
    """Drop log rows with episode >= `episode` (a resumed run plays them again)."""
    if not os.path.exists(path):
        return
    with open(path, newline='') as f:
        rows = [r for r in csv.DictReader(f) if int(r['episode']) < episode]
    os.remove(path)
    for r in rows:
        append_row(path, r)


def flow_choice(history, tolerance):
    """Choose once from validation only. Break queue ties in favour of earlier checkpoints."""
    peak = max(x['completion'] for x in history)
    if peak <= 0:
        raise ValueError('no trips finished in validation, cannot select a flow-qualified policy')
    return min((x for x in history if x['completion'] >= (1 - tolerance) * peak),
               key=lambda x: (x['val_queue'], x['episode']))


def main(argv=None):
    args = parse_args(argv)
    if args.flow_tolerance is not None:
        if not 0 <= args.flow_tolerance < 1 or not args.val_seeds or args.early_stop:
            raise SystemExit('--flow_tolerance needs [0,1), validation seeds and no queue-only early stop')
        args.val_flow = True
    if len(set(args.val_seeds)) != len(args.val_seeds):
        raise SystemExit('duplicate validation seed')
    os.environ['UNICORN_NET'] = args.net          # parameters.py reads it when first imported
    os.chdir(REPO)
    sys.path.insert(0, REPO)
    sys.path.insert(0, os.path.join(REPO, 'arlgos'))
    import numpy as np
    import torch
    from parameters import SUMO_PARAMS
    from env.arlgos_env import ArlgosEnv
    from env.sumo_api import traci
    from models.Arlgos import ArlgosAgent
    from runner_arlgos import run_episode

    torch.set_num_threads(1)                      # tiny networks; parallel seeds must not fight
    name = args.name or 'arlgos_{}_seed{}'.format(args.net, args.seed)
    run_dir = os.path.join(REPO, 'Train_MATSC', name)
    model_dir = os.path.join(run_dir, 'model')
    latest = os.path.join(model_dir, 'latest.pt')
    train_csv, val_csv = os.path.join(run_dir, 'train.csv'), os.path.join(run_dir, 'val.csv')
    if args.resume:
        if not os.path.exists(latest):
            raise SystemExit('{} not found: nothing to resume'.format(latest))
        cfg_path = os.path.join(run_dir, 'config.json')
        if os.path.exists(cfg_path):
            with open(cfg_path) as f:
                trained = json.load(f).get('lane_weight', 'max')
            if trained != args.lane_weight:
                raise SystemExit('{} trained with --lane_weight {}; resume it with the same value, not {}'.format(
                    name, trained, args.lane_weight))
            with open(cfg_path) as f:
                saved = json.load(f)
            for key, default in (('mixer', 'state'), ('norm', 'none'), ('phase_head', 'lane'),
                                 ('target_tau', 0.0), ('ema', 0.0), ('local_td', 0.0), ('nb_reward', 0.0),
                                 ('phase_pressure', False), ('flow_tolerance', None)):
                if saved.get(key, default) != getattr(args, key):
                    raise SystemExit('{} trained with --{} {}; resume it with the same value, not {}'.format(
                        name, key, saved.get(key, default), getattr(args, key)))
            for key, value in vars(args).items():
                if key not in ('name', 'server', 'resume', 'stop_after', 'latest_every', 'save_every') and (
                        key in saved and saved[key] != value):
                    raise SystemExit('resume changes --{} for {}'.format(key, name))
            if saved.get('demand', 'published') != SUMO_PARAMS.DEMAND:
                raise SystemExit('resume changes traffic demand')
            if 'seed_protocol' not in saved and (args.net == 'grid_network_5_5' or args.val_flow):
                raise SystemExit('legacy Grid 5x5 seed stream or flow schema: use a fresh run name')
        else:
            raise SystemExit('resume requires config.json')
    elif os.path.exists(run_dir):
        raise SystemExit('{} exists; pick another --name, or --resume'.format(run_dir))
    reserved = set(SUMO_PARAMS.TEST_SEEDS)
    clash = sorted(set(args.val_seeds) & reserved)
    if clash:
        raise SystemExit('--val_seeds {} are test seeds'.format(clash))
    os.makedirs(model_dir, exist_ok=True)

    random.seed(args.seed)
    np.random.seed(args.seed)
    server = args.server if args.server is not None else 100 + args.seed
    env = ArlgosEnv(server_number=server, test=False, reward=args.reward, lane_weight=args.lane_weight)
    env.train_rng = np.random.RandomState(args.seed)
    env.val_seeds = set(args.val_seeds)
    env.collect_flow = args.val_flow
    if args.sim_seconds:
        env.max_sumo_step = args.sim_seconds
    spec = env.graph_spec(movements=args.phase_head == 'movement', phase_pressure=args.phase_pressure)
    agent = ArlgosAgent(spec, episodes=args.episodes, seed=args.seed, algo=args.algo, conv=args.conv,
                        inter=not args.no_inter, agent_id=not args.no_agent_id, lr=args.lr,
                        gamma=args.gamma, batch_size=args.batch_size, memory_size=args.memory_size,
                        target_update=args.target_update, eps_decay=args.eps_decay, eps_min=args.eps_min,
                        pretrain_eps=args.pretrain_eps, hidden=args.hidden, mixer_embed=args.mixer_embed,
                        bootstrap_timeout=not args.terminal_at_timeout, mixer=args.mixer, norm=args.norm,
                        phase_head=args.phase_head, target_tau=args.target_tau, ema=args.ema,
                        local_td=args.local_td, nb_reward=args.nb_reward, phase_pressure=args.phase_pressure)

    start = 0
    history = []
    elapsed = 0.
    if args.resume:
        state = torch.load(latest, map_location='cpu')
        agent.load_full(state['agent'])
        random.setstate(state['rng']['random'])
        np.random.set_state(state['rng']['numpy'])
        env.train_rng.set_state(state['rng'].get('traffic', state['rng']['numpy']))
        history = state.get('flow_history', [])
        elapsed = state.get('elapsed', 0.)
        torch.set_rng_state(state['rng']['torch'])
        start = state['episode']
        keep_rows_before(train_csv, start)
        keep_rows_before(val_csv, start)
        print('[ARLGOS] resuming {} at episode {}'.format(name, start), flush=True)
    else:
        from common import machine_info
        cfg = dict(vars(args), name=name, server=server, method='ARLGOS-v2',
                   seed_protocol='isolated-v1',
                   green_s=env.green_s, yellow_s=env.yellow_s, teleport_s=env.sumo_teleport_time,
                   episode_s=env.max_sumo_step, eps_min_used=agent.eps_min,
                   n_junctions=agent.n_agents, n_nodes=agent.n_nodes, max_phases=agent.max_phases,
                   flow_edges=int(spec['a_down'].sum()), n_parameters=agent.n_parameters(),
                   n_parameters_net=agent.n_parameters_split()[0], n_parameters_mixer=agent.n_parameters_split()[1],
                   test_seeds=list(SUMO_PARAMS.TEST_SEEDS), machine=machine_info(),
                   sumo_client='libsumo' if os.environ.get('UNICORN_LIBSUMO') == '1' else 'traci',
                   demand=SUMO_PARAMS.DEMAND, fcd=SUMO_PARAMS.FCD)       # T15F: Fenglin's two switches
        with open(os.path.join(run_dir, 'config.json'), 'w') as f:
            json.dump(cfg, f, indent=1, default=str)
    print('[ARLGOS] {}: {} junctions, {} lane nodes, {} flow edges, up to {} phases, {} parameters, '
          'eps floor {:.4f}, {} s per step'.format(name, agent.n_agents, agent.n_nodes,
                                                  int(spec['a_down'].sum()), agent.max_phases,
                                                  agent.n_parameters(), agent.eps_min, env.green_s), flush=True)

    def save_latest(next_episode):
        atomic_save({'agent': agent.full_state(), 'episode': next_episode,
                     'flow_history': history, 'elapsed': elapsed + time.time() - t_start,
                     'rng': {'random': random.getstate(), 'numpy': np.random.get_state(),
                             'traffic': env.train_rng.get_state(),
                             'torch': torch.get_rng_state()}}, latest)

    # T24 stopping rule: validations since the best last improved by >= 1 %; restored on --resume
    # from val.csv, which keep_rows_before() has already cut back to the resumed episode
    stale = {'n': 0, 'ref': float('inf')}
    if args.early_stop and os.path.exists(val_csv):
        with open(val_csv, newline='') as f:
            for r in csv.DictReader(f):
                v = float(r['val_queue'])
                if v < stale['ref'] * (1 - EARLY_STOP_MARGIN):
                    stale.update(n=0, ref=v)
                else:
                    stale['n'] += 1

    def validate(ep):
        t0 = time.time()
        outs = [run_episode(env, agent, ep, train=False, seed=s) for s in args.val_seeds]
        queues = [o['queue'] for o in outs]
        mean = float(np.mean(queues))
        if mean < stale['ref'] * (1 - EARLY_STOP_MARGIN):
            stale.update(n=0, ref=mean)
        else:
            stale['n'] += 1
        star = ''
        if mean < agent.best_val:
            agent.best_val = mean
            atomic_save(dict(agent.policy_state(), episode=ep, val_queue=mean),
                        os.path.join(model_dir, 'best_val.pt'))
            star = '  -> best_val.pt'
        row = {'episode': ep, 'val_queue': round(mean, 4)}
        row.update({'queue_{}'.format(s): round(q, 4) for s, q in zip(args.val_seeds, queues)})
        if args.val_online and agent.ema_net is not None:
            # the same greedy episodes with the online weights; validation draws no random numbers
            avg, agent.ema_net = agent.ema_net, None
            try:
                online = [run_episode(env, agent, ep, train=False, seed=s)['queue'] for s in args.val_seeds]
            finally:
                agent.ema_net = avg
            row['val_online'] = round(float(np.mean(online)), 4)
            star += '  (online {:.4f})'.format(row['val_online'])
        if args.val_flow:
            for key in ('pending', 'in_net', 'entered', 'arrived', 'teleports', 'completion'):
                row[key] = float(np.mean([o[key] for o in outs]))
            if args.flow_tolerance is not None:
                entry = dict(episode=ep, val_queue=mean, completion=row['completion'])
                history.append(entry)
                atomic_save(dict(agent.policy_state(), **entry),
                            os.path.join(model_dir, 'flow_{:04d}.pt'.format(ep + 1)))
            star += '  (waiting to enter {:.0f}, inside {:.0f})'.format(row['pending'], row['in_net'])
        if args.phase_pressure:
            row['pressure_gain'] = agent.policy_net().pressure_gain.item()
        row['seconds'] = round(time.time() - t0, 1)
        append_row(val_csv, row)
        print('  [VAL] ep {}  queue {:.4f} over seeds {}{}'.format(ep, mean, args.val_seeds, star), flush=True)

    t_start, walls, trained_to = time.time(), [], start
    try:
        for ep in range(start, args.episodes):
            out = run_episode(env, agent, ep, train=True)
            agent.end_episode(ep)
            trained_to = ep + 1
            walls.append(out['seconds'])
            row = {'episode': ep, 'sumo_seed': out['seed'], 'steps': out['steps'],
                   'reward': round(out['reward'], 4), 'queue': round(out['queue'], 4),
                   'loss': round(out['loss'], 6), 'epsilon': round(agent.epsilon, 4),
                   'switch_rate': round(out['switch_rate'], 4), 'buffer': agent.memory.size,
                   'seconds': out['seconds']}
            append_row(train_csv, row)
            left = (args.episodes - ep - 1) * (sum(walls[-20:]) / len(walls[-20:]))
            print('EP {:04d}/{}  seed {}  queue {:.3f}  reward {:.2f}  loss {:.4f}  eps {:.3f}  '
                  '{:.0f} s  (about {:.1f} h of training left)'.format(
                      ep, args.episodes, out['seed'], out['queue'], out['reward'], out['loss'],
                      agent.epsilon, out['seconds'], left / 3600.0), flush=True)
            last = ep == args.episodes - 1
            if args.val_seeds and ep >= args.pretrain_eps and ((ep + 1) % args.val_every == 0 or last):
                validate(ep)
            stop_now = (args.early_stop and stale['n'] >= args.early_stop and ep + 1 >= args.early_stop_min
                        and not last)
            if stop_now:
                print('[ARLGOS] early stop at episode {}: no validation gain of 1 % in {} validations'.format(
                    ep + 1, args.early_stop), flush=True)
                last = True
            if (ep + 1) % args.save_every == 0 or last:
                atomic_save(dict(agent.policy_state(), episode=ep),
                            os.path.join(model_dir, 'ckpt_{:04d}.pt'.format(ep + 1)))
            if (ep + 1) % args.latest_every == 0 or last:
                save_latest(ep + 1)
            if stop_now:
                break
            if args.stop_after and ep + 1 >= args.stop_after and not last:
                save_latest(ep + 1)
                print('[ARLGOS] stopped after {} episodes (--stop_after)'.format(ep + 1), flush=True)
                return
    finally:
        try:
            traci.close()
        except Exception:
            pass
    selected = None
    if args.flow_tolerance is not None:
        selected = flow_choice(history, args.flow_tolerance)
        path = os.path.join(model_dir, 'flow_{:04d}.pt'.format(selected['episode'] + 1))
        atomic_save(torch.load(path, map_location='cpu'), os.path.join(model_dir, 'best_val.pt'))
    with open(os.path.join(run_dir, 'done.json.tmp'), 'w') as f:
        done = {'episodes': args.episodes, 'hours': round((elapsed + time.time() - t_start) / 3600.0, 2),
                'best_val_queue': selected['val_queue'] if selected else agent.best_val}
        if selected:
            done.update(selection=selected, peak_completion=max(x['completion'] for x in history),
                        unconstrained_min_queue=agent.best_val)
        if args.early_stop:
            done['episodes_trained'] = trained_to          # T24: < episodes when the stopping rule fired
        json.dump(done, f)
    os.replace(os.path.join(run_dir, 'done.json.tmp'), os.path.join(run_dir, 'done.json'))
    print('[ARLGOS] done: {}'.format(run_dir), flush=True)


if __name__ == '__main__':
    main()
