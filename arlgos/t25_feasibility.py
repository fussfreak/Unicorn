# T25 feasibility check (read-only; changes no training code).
# Run (unicorn_libsumo env, SUMO_HOME set, PYTHONPATH empty, UNICORN_LIBSUMO=1): python arlgos/t25_feasibility.py 90
# Loads the frozen Cologne8 IQL probe, replays validation seed 5042 for N decisions, then for the busiest junction
# prints Q-values, Integrated Gradients of the decision margin, a counterfactual and a neighbour-message ablation.
"""T25 feasibility: one real decision of the frozen Cologne8 IQL probe -> Q, IG attribution, counterfactual."""
import json, os, sys, math
from collections import OrderedDict
REPO = r'E:\ARLGOS\Unicorn'; HERE = os.path.join(REPO, 'arlgos')
os.chdir(REPO); sys.path.insert(0, REPO); sys.path.insert(0, HERE)
import numpy as np, torch
from common import use_env_sumo
from env.arlgos_env import ArlgosEnv
from models.Arlgos import ArlgosAgent, arch_kwargs
use_env_sumo(); torch.set_num_threads(1)
run = os.path.join(REPO, 'Train_MATSC', 't24p_iqlmovetauema_cologne_network_8_seed1')
cfg = json.load(open(os.path.join(run, 'config.json')))
env = ArlgosEnv.from_run_config(cfg, 977, test=False)
arch = arch_kwargs(cfg)
spec = env.graph_spec(movements=arch['phase_head'] == 'movement', phase_pressure=cfg.get('phase_pressure', False))
agent = ArlgosAgent(spec, episodes=1, seed=0, algo=cfg['algo'], conv=cfg['conv'], inter=not cfg['no_inter'],
                    agent_id=not cfg['no_agent_id'], hidden=cfg['hidden'], mixer_embed=cfg['mixer_embed'], **arch)
ck = torch.load(os.path.join(run, 'model', 'best_val.pt'), map_location='cpu'); agent.load_policy(ck)
net = agent.policy_net(); net.eval()
print('checkpoint episode', ck.get('episode'), 'val', ck.get('val_queue'))
obs = env.flat_obs(env.reset_seeded(5042)); cur = env.current_phases()
STEPS = int(sys.argv[1]) if len(sys.argv) > 1 else 90
for s in range(STEPS):
    a = agent.greedy(obs, cur)
    nxt, _, done, _ = env.step(OrderedDict((t, int(a[j])) for j, t in enumerate(env.rl_tls_list)))
    obs, cur = env.flat_obs(nxt), env.current_phases()
x = torch.from_numpy(obs).unsqueeze(0); c = torch.from_numpy(cur).unsqueeze(0)
q = net.masked(net(x, c))[0].detach()
node_agent = np.array(spec['node_agent'])
# pick the junction with the most waiting cars
load = [obs[node_agent == j, 0].sum() for j in range(len(env.rl_tls_list))]
j = int(np.argmax(load)); t = env.rl_tls_list[j]
real = spec['phase_mask'][j].astype(bool)
qs = q[j][torch.from_numpy(real)]
order = torch.argsort(q[j], descending=True); p1, p2 = int(order[0]), int(order[1])
print('junction', j, t, 'showing phase', int(cur[j]), 'phases', env.tls_dict[t].valid_phase_list)
print('Q', [round(float(v), 4) for v in q[j]], 'choose', p1, 'runner-up', p2, 'margin', round(float(q[j, p1] - q[j, p2]), 4))
lanes = [i for i in range(len(node_agent)) if node_agent[i] == j]
for i in lanes:
    print('  lane', spec['node_lane'][i], 'x', np.round(obs[i], 3), 'w(p1)', spec['phase_w'][j, p1, i], 'w(p2)', spec['phase_w'][j, p2, i])
# Integrated gradients of the margin w.r.t. the count channel of ALL nodes, baseline: empty roads (count 0)
def margin(xx):
    qq = net(xx, c.expand(xx.shape[0], -1))
    return qq[:, j, p1] - qq[:, j, p2]
base = x.clone(); base[..., 0] = 0.0
K = 64; alphas = torch.linspace(0, 1, K + 1)[1:].view(-1, 1, 1)
path = (base + alphas * (x - base)).requires_grad_(True)
g = torch.autograd.grad(margin(path).sum(), path)[0].mean(0)
ig = ((x - base)[0] * g)[:, 0].detach().numpy()
with torch.no_grad():
    full, empty = float(margin(x)), float(margin(base))
print('IG completeness: sum', round(ig.sum(), 4), ' vs margin(x)-margin(empty)', round(full - empty, 4))
top = np.argsort(-np.abs(ig))[:6]
for i in top:
    print('  IG lane', spec['node_lane'][i], 'junction', int(node_agent[i]), 'own' if node_agent[i] == j else 'NEIGHBOUR', round(float(ig[i]), 4), 'count', round(float(obs[i, 0]) * 10, 1))
# counterfactual: remove vehicles from the top own lane until the decision flips
own_top = [i for i in top if node_agent[i] == j][0]
for k in range(0, int(round(obs[own_top, 0] * 10)) + 1):
    xx = x.clone(); xx[0, own_top, 0] = max(0.0, obs[own_top, 0] - k / 10)
    with torch.no_grad():
        a2 = int(net.masked(net(xx, c))[0, j].argmax())
    if a2 != p1:
        print('counterfactual: with', k, 'fewer vehicles on', spec['node_lane'][own_top], 'the choice becomes phase', a2); break
else:
    print('counterfactual: emptying', spec['node_lane'][own_top], 'does not change the choice')
# neighbour influence: cut up/down relations into this junction's lanes
with torch.no_grad():
    saved = net.rels.clone()
    for r in (1, 2):
        net.rels[r][lanes, :] = 0.0
    q2 = net.masked(net(x, c))[0, j]; net.rels.copy_(saved)
print('without neighbour messages: Q', [round(float(v), 4) for v in q2], 'choice', int(q2.argmax()))
env.terminate() if hasattr(env, 'terminate') else None
