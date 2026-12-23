"""ARLGOS-v2 for arbitrary signalised networks (ROADMAP T14).

The A1 recipe (ARLGOS repo: arlgos_model.py, marl.py, rl_training.py), with the two pieces that
were hard-wired to the 3-junction corridor made general:

  graph      A1: 12 cameras, a fixed 12 x 12 adjacency.
             here: one node per incoming lane, built from the network (env/arlgos_env.py
             graph_spec), with three kinds of neighbour instead of one:
               nb    the other lanes of the same junction         (A1's intersection block)
               up    lanes whose traffic arrives here next        (the platoon that is coming)
               down  lanes this lane's traffic goes to next       (the storage it needs)

  layer      A1 (--gnn_conv self_nb):  h_i' = relu( W_self h_i + W_nb mean_{j in N(i)} h_j )
             here ('flow', default):   h_i' = relu( W_self h_i + W_nb mean_nb h_j
                                                    + W_up mean_up h_j + W_down mean_down h_j )
             The own-features matrix W_self is what made A1 work (arm A0 without it collapsed
             to fixed-time). 'flow' keeps it and gives each neighbour kind its own matrix, so
             "a queue upstream of me" and "a queue beside me" are different inputs. conv
             'self_nb' is A1's layer exactly, on the union of the three neighbour sets.

  head       A1: 7 Q-values per junction (green durations), junctions told apart by a one-hot.
             here: one Q-value per (junction, phase), from ONE network shared by all junctions
             and all phases:
               e_p = weighted mean of the embeddings of the lanes phase p serves
               c   = mean of the embeddings of all the junction's lanes
               Q_j(p) = MLP([e_p, c, is p showing now?, one-hot(j)])
             A junction with 2 phases and one with 8 use the same weights; padded phases are
             masked out of every argmax and every random draw. This is Unicorn's idea of
             describing a phase by what it serves (its G_p vector, paper Eq. 2), used for
             Q-values instead of policy logits.

  learning   unchanged from A1: QMIX (Rashid et al. 2018) with double-Q targets,
               Q_tot = f_s(Q_1(a_1), ..., Q_J(a_J)),  dQ_tot/dQ_j >= 0,
             f's weights produced from the global state s (every node's features) by
             hypernetworks, trained on the team reward with a Huber loss:
               y = r + gamma * f_s'^-( Q_j^-(s', argmax_a Q_j(s', a)) )
             Monotonic f means the team's best joint action is every junction's own argmax.

T24 (2026-12-06): three architecture options, each behind a flag, defaults unchanged
(docs/T24.md has the diagnosis behind each):

  mixer='graph'      the hypernetworks read the GNN's own junction embeddings c_j instead of the
                     raw flattened state (N x 4 numbers). w1_j comes from c_j through ONE small
                     network shared by all junctions; b1, w2, b2 from the mean of the c_j.
                       Q_tot = w2(c_bar) . elu( sum_j |w1(c_j)| Q_j + b1(c_bar) ) + b2(c_bar)
                     Monotonic in every Q_j as before. Its size no longer grows with the number of
                     lanes: about 6 k parameters instead of 60-180 k (73-85 % of the default model).
  norm='layer'       LayerNorm on every GNN layer's sum (before the ReLU) and on both hidden layers
                     of the Q head. Keeps activations bounded when the traffic leaves the states
                     seen so far (gridlock), the known cure for TD divergence in deep Q-nets.
  phase_head='movement'
                     a phase is described by the MOVEMENTS it serves, not the lanes. A movement is
                     (incoming lane l, turn direction d in {straight, left, right, u-turn, other}),
                     read from the .net.xml. Its embedding is u_m = relu(W_u h_l + D[d]), and
                       e_p = sum_m g_{p,m} u_m / sum_m g_{p,m}        (g = 1 for G, 0.5 for g)
                     Two phases that give green to different turns of the same lane (aliased under
                     the lane description: 6 pairs on Cologne8, 20 on Monaco) now differ. The
                     inputs are unchanged: the direction of a turn is map structure, like phase_w.

T24 round 2 (2026-12-09): two stabilisers of the LEARNING, not the architecture, each behind a
flag, defaults unchanged (no extra parameters in the deployed model):

  target_tau > 0     soft (Polyak) target update after every gradient step,
                       theta^- <- (1 - tau) theta^- + tau theta
                     instead of copying theta into theta^- every target_update steps. With the
                     default hard copy every 50 steps the target is never more than 50 steps old,
                     so y chases Q almost step for step (close to online Q-learning, which can
                     diverge with function approximation). tau = 0.0025 makes the target an
                     average over about 1 / tau = 400 steps.
  ema > 0            the DEPLOYED policy is an exponential moving average of the online weights,
                       theta_bar <- (1 - ema) theta_bar + ema theta     (after every gradient step)
                     Training still acts with theta (epsilon-greedy); validation, the saved
                     checkpoints and so the test use theta_bar. Averaging the iterates removes the
                     step-to-step churn of the greedy policy (validation jumping between
                     checkpoints), the classical Polyak-Ruppert remedy for SGD noise.

T24 round 3 (2026-12-11): credit assignment, behind a flag, default unchanged (no parameters):

  local_td > 0       QMIX/VDN learn Q_tot from the MEAN reward of all J junctions, so one junction's
                     own effect is about 1/J of its target (J = 16-30 on the losing networks). Add
                     each junction's own TD error on its own reward (the IQL loss on the same heads):
                       L = L_mix + local_td * mean_j Huber(Q_j(s, a_j), r_j + gamma Q_j^-(s', a_j*))
                     with a_j* = argmax of the online Q_j (double Q, as for L_mix). The same reward
                     values and the same model; only the training target gains a per-junction term.
"""
import copy

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

CONVS = ('flow', 'self_nb')
ALGOS = ('qmix', 'vdn', 'iql')
MIXERS = ('state', 'graph')            # T24
NORMS = ('none', 'layer')              # T24
PHASE_HEADS = ('lane', 'movement')     # T24
N_DIRS = 5                             # straight, left, right, u-turn, other (env MOVE_DIRS)
HIDDEN_DIM = 32            # A1's GNN widths
OUT_DIM = 32
N_LAYERS = 2
HEAD_HIDDEN = 128          # A1's Q-network width
MIXER_EMBED = 32
A1_TEAM_EXPLORE = 1.0 - 0.95 ** 3      # chance that any of A1's 3 agents explores at eps 0.05


def row_normalise(a):
    """Rows that sum to 1 (a mean over the neighbours); all-zero rows stay zero."""
    d = a.sum(axis=1, keepdims=True)
    return a / np.where(d > 0, d, 1.0)


class ArlgosNet(nn.Module):
    """Graph encoder + phase-generic Q head. forward(x, cur) -> Q of shape (B, J, Pmax).

    x   : (B, N, f_dyn) node features from ArlgosEnv.observe(), in node order
    cur : (B, J) long, the phase each junction is showing
    """

    def __init__(self, spec, conv='flow', inter=True, agent_id=True, hidden=HIDDEN_DIM, out_dim=OUT_DIM,
                 n_layers=N_LAYERS, head_hidden=HEAD_HIDDEN, norm='none', phase_head='lane', phase_pressure=False):
        super(ArlgosNet, self).__init__()
        if conv not in CONVS:
            raise ValueError('conv must be one of {}, got {!r}'.format(CONVS, conv))
        if norm not in NORMS:
            raise ValueError('norm must be one of {}, got {!r}'.format(NORMS, norm))
        if phase_head not in PHASE_HEADS:
            raise ValueError('phase_head must be one of {}, got {!r}'.format(PHASE_HEADS, phase_head))
        self.norm, self.phase_head = norm, phase_head
        if phase_pressure:
            if not inter or 'phase_pressure' not in spec:
                raise ValueError('phase_pressure needs inter-junction edges and a pressure graph')
            self.register_buffer('pressure_map', torch.tensor(spec['phase_pressure'], dtype=torch.float32),
                                 persistent=False)
            # Start with the control policy. TD learning sets the shared gain.
            self.pressure_gain = nn.Parameter(torch.zeros(()))
        self.out_dim = out_dim
        self.conv, self.inter, self.agent_id = conv, bool(inter), bool(agent_id)
        self.n_nodes = int(spec['a_nb'].shape[0])
        self.n_agents, self.max_phases = [int(v) for v in spec['phase_mask'].shape]
        zero = np.zeros_like(spec['a_up'])
        up, down = (spec['a_up'], spec['a_down']) if self.inter else (zero, zero)
        if conv == 'flow':
            rels = [row_normalise(spec['a_nb']), row_normalise(up), row_normalise(down)]
        else:
            rels = [row_normalise(np.clip(spec['a_nb'] + up + down, 0.0, 1.0))]
        # buffers, not parameters, and not saved: the graph is rebuilt from the map
        self.register_buffer('rels', torch.tensor(np.stack(rels), dtype=torch.float32), persistent=False)
        self.register_buffer('phase_pool', torch.tensor(row_normalise_last(spec['phase_w']), dtype=torch.float32),
                             persistent=False)
        self.register_buffer('phase_mask', torch.tensor(spec['phase_mask'], dtype=torch.bool), persistent=False)
        pool = np.zeros((self.n_agents, self.n_nodes), dtype=np.float32)
        pool[spec['node_agent'], np.arange(self.n_nodes)] = 1.0
        self.register_buffer('junction_pool', torch.tensor(row_normalise(pool), dtype=torch.float32),
                             persistent=False)
        self.register_buffer('static', torch.tensor(spec['static'], dtype=torch.float32), persistent=False)

        in_dim = int(spec['f_dyn']) + int(spec['static'].shape[1])
        dims = [in_dim] + [hidden] * (n_layers - 1) + [out_dim]
        # bias-free, as every A1 run was
        self.self_layers = nn.ModuleList([nn.Linear(dims[i], dims[i + 1], bias=False) for i in range(n_layers)])
        self.rel_layers = nn.ModuleList([
            nn.ModuleList([nn.Linear(dims[i], dims[i + 1], bias=False) for _ in range(len(rels))])
            for i in range(n_layers)])
        head_in = 2 * out_dim + 1 + (self.n_agents if self.agent_id else 0)
        if norm == 'layer':
            # T24: created after the default layers, so the default's initial weights are untouched
            self.gnn_norms = nn.ModuleList([nn.LayerNorm(dims[i + 1]) for i in range(n_layers)])
            self.head = nn.Sequential(nn.Linear(head_in, head_hidden), nn.LayerNorm(head_hidden), nn.ReLU(),
                                      nn.Linear(head_hidden, head_hidden), nn.LayerNorm(head_hidden), nn.ReLU(),
                                      nn.Linear(head_hidden, 1))
        else:
            self.head = nn.Sequential(nn.Linear(head_in, head_hidden), nn.ReLU(),
                                      nn.Linear(head_hidden, head_hidden), nn.ReLU(),
                                      nn.Linear(head_hidden, 1))
        if phase_head == 'movement':
            if 'move_node' not in spec:
                raise ValueError("phase_head='movement' needs env.graph_spec(movements=True)")
            self.register_buffer('move_node', torch.tensor(spec['move_node'], dtype=torch.long), persistent=False)
            self.register_buffer('move_dir', torch.tensor(spec['move_dir'], dtype=torch.long), persistent=False)
            self.register_buffer('move_pool', torch.tensor(row_normalise_last(spec['phase_move_w']),
                                                           dtype=torch.float32), persistent=False)
            self.move_lane = nn.Linear(out_dim, out_dim, bias=False)       # W_u
            self.move_dir_emb = nn.Embedding(N_DIRS, out_dim)               # D[d]
            nn.init.normal_(self.move_dir_emb.weight, std=0.1)               # same scale as the lane embeddings

    def node_embeddings(self, x):
        """(B, N, out_dim): one embedding per incoming lane."""
        h = torch.cat([x, self.static.unsqueeze(0).expand(x.shape[0], -1, -1)], dim=-1)
        for k, (self_layer, rel_layers) in enumerate(zip(self.self_layers, self.rel_layers)):
            z = self_layer(h)
            for r, layer in enumerate(rel_layers):
                z = z + torch.matmul(self.rels[r], layer(h))      # mean over that neighbour kind
            if self.norm == 'layer':
                z = self.gnn_norms[k](z)
            h = F.relu(z)
        return h

    def forward(self, x, cur, return_junction=False):
        h = self.node_embeddings(x)
        b = h.shape[0]
        if self.phase_head == 'movement':
            u = F.relu(self.move_lane(h[:, self.move_node]) + self.move_dir_emb(self.move_dir))   # (B, M, D)
            e = torch.einsum('jpm,bmd->bjpd', self.move_pool, u)   # what each phase serves, by movement
        else:
            e = torch.einsum('jpn,bnd->bjpd', self.phase_pool, h)      # what each phase serves
        c = torch.einsum('jn,bnd->bjd', self.junction_pool, h)     # the whole junction
        showing = F.one_hot(cur, self.max_phases).to(h.dtype).unsqueeze(-1)
        parts = [e, c.unsqueeze(2).expand(-1, -1, self.max_phases, -1), showing]
        if self.agent_id:
            ids = torch.eye(self.n_agents, dtype=h.dtype, device=h.device)
            parts.append(ids.view(1, self.n_agents, 1, self.n_agents).expand(b, -1, self.max_phases, -1))
        q = self.head(torch.cat(parts, dim=-1)).squeeze(-1)
        if hasattr(self, 'pressure_gain'):
            # Efficient Pressure-inspired residual using only the observed count channel.
            q = q + self.pressure_gain * torch.einsum('jpn,bn->bjp', self.pressure_map, x[:, :, 0])
        if return_junction:
            return q, c
        return q

    def masked(self, q):
        """q with the padded phases at -inf, so no argmax can pick one."""
        return q.masked_fill(~self.phase_mask.unsqueeze(0), float('-inf'))


def junction_neighbours(spec):
    """(J, J) row-normalised: 1/deg(j) where junctions j != k share an up/down lane link, else 0."""
    node_agent = np.asarray(spec['node_agent'])
    j_count = int(spec['phase_mask'].shape[0])
    p = np.zeros((j_count, len(node_agent)), dtype=np.float64)
    p[node_agent, np.arange(len(node_agent))] = 1.0
    link = np.asarray(spec['a_up']) + np.asarray(spec['a_down'])
    a = (p @ link @ p.T) > 0
    a = np.logical_or(a, a.T)
    np.fill_diagonal(a, False)
    return row_normalise(a.astype(np.float32))


def row_normalise_last(w):
    """(J, P, N) phase weights -> each phase's weights sum to 1 (zero rows stay zero)."""
    d = w.sum(axis=-1, keepdims=True)
    return w / np.where(d > 0, d, 1.0)


class QMixer(nn.Module):
    """QMIX's monotonic mixing network, as in ARLGOS marl.py.

    qs : (B, J) chosen-action values;  s : (B, state_dim) global state.
    abs() on the hypernetworks' outputs makes every mixing weight non-negative, which is what
    gives dQ_tot/dQ_j >= 0.
    """

    def __init__(self, n_agents, state_dim, embed=MIXER_EMBED, hyper_hidden=64):
        super(QMixer, self).__init__()
        self.n_agents, self.embed = n_agents, embed
        self.hyper_w1 = nn.Sequential(nn.Linear(state_dim, hyper_hidden), nn.ReLU(),
                                      nn.Linear(hyper_hidden, n_agents * embed))
        self.hyper_b1 = nn.Linear(state_dim, embed)
        self.hyper_w2 = nn.Sequential(nn.Linear(state_dim, hyper_hidden), nn.ReLU(),
                                      nn.Linear(hyper_hidden, embed))
        self.hyper_b2 = nn.Sequential(nn.Linear(state_dim, embed), nn.ReLU(), nn.Linear(embed, 1))

    def forward(self, qs, s):
        b = qs.size(0)
        w1 = torch.abs(self.hyper_w1(s)).view(b, self.n_agents, self.embed)
        b1 = self.hyper_b1(s).view(b, 1, self.embed)
        hidden = F.elu(torch.bmm(qs.view(b, 1, self.n_agents), w1) + b1)
        w2 = torch.abs(self.hyper_w2(s)).view(b, self.embed, 1)
        b2 = self.hyper_b2(s).view(b, 1, 1)
        return (torch.bmm(hidden, w2) + b2).view(b)


class GraphQMixer(nn.Module):
    """T24 (--mixer graph): QMIX's mixer with the hypernetworks reading the junction embeddings.

    qs : (B, J) chosen-action values;  c : (B, J, D) junction embeddings from ArlgosNet.
    w1_j = |f1(c_j)| per junction from one shared network (so the mixer works for any J and its
    size does not grow with the network); b1, w2, b2 from the mean embedding c_bar. abs() keeps
    every mixing weight non-negative, so dQ_tot/dQ_j >= 0 as in QMixer.
    """

    def __init__(self, in_dim=OUT_DIM, embed=MIXER_EMBED, hyper_hidden=32):
        super(GraphQMixer, self).__init__()
        self.embed = embed
        self.hyper_w1 = nn.Sequential(nn.Linear(in_dim, hyper_hidden), nn.ReLU(), nn.Linear(hyper_hidden, embed))
        self.hyper_b1 = nn.Linear(in_dim, embed)
        self.hyper_w2 = nn.Sequential(nn.Linear(in_dim, hyper_hidden), nn.ReLU(), nn.Linear(hyper_hidden, embed))
        self.hyper_b2 = nn.Sequential(nn.Linear(in_dim, embed), nn.ReLU(), nn.Linear(embed, 1))

    def forward(self, qs, c):
        b = qs.size(0)
        g = c.mean(dim=1)
        w1 = torch.abs(self.hyper_w1(c))                                  # (B, J, E)
        b1 = self.hyper_b1(g).view(b, 1, self.embed)
        hidden = F.elu(torch.bmm(qs.view(b, 1, -1), w1) + b1)
        w2 = torch.abs(self.hyper_w2(g)).view(b, self.embed, 1)
        b2 = self.hyper_b2(g).view(b, 1, 1)
        return (torch.bmm(hidden, w2) + b2).view(b)


class VDNMixer(nn.Module):
    def forward(self, qs, s):
        return qs.sum(dim=-1)


class Replay(object):
    """Transition replay in fixed numpy arrays (A1: a deque of 20000 transitions)."""
    FIELDS = ('obs', 'cur', 'act', 'rew', 'obs2', 'cur2', 'done')

    def __init__(self, capacity, n_nodes, f_dyn, n_agents):
        self.capacity, self.size, self.ptr = int(capacity), 0, 0
        self.obs = np.zeros((capacity, n_nodes, f_dyn), dtype=np.float32)
        self.obs2 = np.zeros((capacity, n_nodes, f_dyn), dtype=np.float32)
        self.cur = np.zeros((capacity, n_agents), dtype=np.int64)
        self.cur2 = np.zeros((capacity, n_agents), dtype=np.int64)
        self.act = np.zeros((capacity, n_agents), dtype=np.int64)
        self.rew = np.zeros((capacity, n_agents), dtype=np.float32)     # one per junction
        self.done = np.zeros((capacity,), dtype=np.float32)

    def add(self, obs, cur, act, rew, obs2, cur2, done):
        i = self.ptr
        self.obs[i], self.cur[i], self.act[i], self.rew[i] = obs, cur, act, rew
        self.obs2[i], self.cur2[i], self.done[i] = obs2, cur2, float(done)
        self.ptr = (i + 1) % self.capacity
        self.size = min(self.size + 1, self.capacity)

    def sample(self, idx):
        return tuple(torch.from_numpy(getattr(self, f)[idx]) for f in self.FIELDS)

    def state(self):
        d = {f: getattr(self, f)[:self.size].copy() for f in self.FIELDS}
        d.update(size=self.size, ptr=self.ptr, capacity=self.capacity)
        return d

    def load(self, d):
        if d['capacity'] != self.capacity:
            raise ValueError('replay capacity {} != {}'.format(d['capacity'], self.capacity))
        self.size, self.ptr = int(d['size']), int(d['ptr'])
        for f in self.FIELDS:
            getattr(self, f)[:self.size] = d[f]


class ArlgosAgent(object):
    """The learner: A1's RLAgent (rl_training.py) for the phase-generic network.

    Defaults are A1's own values (rl_training.py's argparse defaults plus run_A1.ps1's flags);
    nothing here was tuned on a benchmark network. The one rule that had to change is the
    exploration floor, see eps_floor().
    """

    def __init__(self, spec, episodes, seed=0, algo='qmix', conv='flow', inter=True, agent_id=True,
                 lr=5e-4, gamma=0.99, batch_size=32, memory_size=20000, target_update=50,
                 eps_decay=0.82, eps_min=None, pretrain_eps=2, hidden=HEAD_HIDDEN,
                 mixer_embed=MIXER_EMBED, grad_clip=1.0, bootstrap_timeout=True, mixer='state', norm='none',
                 phase_head='lane', target_tau=0.0, ema=0.0, local_td=0.0, nb_reward=0.0, phase_pressure=False):
        if not (0.0 <= float(target_tau) < 1.0 and 0.0 <= float(ema) < 1.0):
            raise ValueError('target_tau and ema must be in [0, 1), got {} and {}'.format(target_tau, ema))
        if float(local_td) < 0.0 or (float(local_td) > 0.0 and algo == 'iql'):
            raise ValueError('local_td must be >= 0 and needs a mixer (qmix or vdn); got {} with {}'.format(
                local_td, algo))
        self.local_td = float(local_td)
        if float(nb_reward) < 0.0 or (float(nb_reward) > 0.0 and algo != 'iql' and float(local_td) == 0.0):
            raise ValueError('nb_reward must be >= 0 and needs a per-junction TD loss (iql, or local_td > 0); '
                             'got {} with {} and local_td {}'.format(nb_reward, algo, local_td))
        self.nb_reward = float(nb_reward)
        if algo not in ALGOS:
            raise ValueError('algo must be one of {}, got {!r}'.format(ALGOS, algo))
        if mixer not in MIXERS:
            raise ValueError('mixer must be one of {}, got {!r}'.format(MIXERS, mixer))
        if mixer == 'graph' and algo != 'qmix':
            raise ValueError("mixer='graph' is a QMIX mixer; algo is {!r}".format(algo))
        self.mixer_kind = mixer
        torch.manual_seed(seed)
        self.algo, self.gamma, self.batch_size = algo, float(gamma), int(batch_size)
        self.target_update, self.grad_clip = int(target_update), float(grad_clip)
        self.eps_decay, self.pretrain_eps = float(eps_decay), int(pretrain_eps)
        self.bootstrap_timeout = bool(bootstrap_timeout)
        self.net = ArlgosNet(spec, conv=conv, inter=inter, agent_id=agent_id, head_hidden=hidden, norm=norm,
                             phase_head=phase_head, phase_pressure=phase_pressure)
        self.tgt = copy.deepcopy(self.net)
        self.n_agents, self.max_phases, self.n_nodes = self.net.n_agents, self.net.max_phases, self.net.n_nodes
        self.f_dyn = int(spec['f_dyn'])
        self.eps_min = float(eps_min) if eps_min is not None else self.eps_floor(self.n_agents)
        self.n_phases = spec['phase_mask'].sum(axis=1).astype(np.int64)        # real phases per junction
        params = list(self.net.parameters())
        self.mixer = self.tgt_mixer = None
        if algo == 'qmix' and mixer == 'graph':
            self.mixer = GraphQMixer(in_dim=self.net.out_dim, embed=mixer_embed)
        elif algo == 'qmix':
            self.mixer = QMixer(self.n_agents, self.n_nodes * self.f_dyn, embed=mixer_embed)
        elif algo == 'vdn':
            self.mixer = VDNMixer()
        if self.mixer is not None:
            self.tgt_mixer = copy.deepcopy(self.mixer)
            params += list(self.mixer.parameters())
        for p in list(self.tgt.parameters()) + (list(self.tgt_mixer.parameters()) if self.tgt_mixer else []):
            p.requires_grad_(False)
        self.params = params
        self.target_tau, self.ema = float(target_tau), float(ema)
        # T24 round 2: the averaged policy (a copy; deepcopy draws no random numbers, so the default
        # run is unchanged when ema = 0 because nothing is created)
        self.ema_net = None
        if self.ema > 0:
            self.ema_net = copy.deepcopy(self.net)
            for p in self.ema_net.parameters():
                p.requires_grad_(False)
        # T24 round 4: neighbouring junctions (any up/down lane link between them), row-normalised. A buffer of
        # the agent, not of the network: nothing is saved and nothing random is drawn, so nb_reward 0 = default.
        self.nb_w = None
        if self.nb_reward > 0:
            self.nb_w = torch.tensor(junction_neighbours(spec), dtype=torch.float32)
        self.opt = torch.optim.Adam(params, lr=lr)
        self.sched = torch.optim.lr_scheduler.CosineAnnealingLR(self.opt, T_max=int(episodes), eta_min=1e-5)
        self.memory = Replay(memory_size, self.n_nodes, self.f_dyn, self.n_agents)
        self.rng = np.random.RandomState(seed)        # exploration and replay sampling only
        self.epsilon, self.steps = 1.0, 0
        self.best_val = float('inf')

    @staticmethod
    def eps_floor(n_agents):
        """Per-junction exploration floor that keeps the TEAM's exploration at A1's level.

        A1: 3 junctions, each random with probability 0.05, so some junction explores in
        1 - 0.95^3 = 14.3 % of decisions. With 16 junctions at 0.05 each that would be 56 %:
        the team reward would be judged under a random partner most of the time. Solving
        1 - (1 - eps)^J = 14.3 % gives eps = 0.05 for J = 3 and 0.0096 for J = 16.
        """
        return 1.0 - (1.0 - A1_TEAM_EXPLORE) ** (1.0 / n_agents)

    # -- acting ------------------------------------------------------------------------
    def policy_net(self):
        """The network that is validated, saved and tested: the average with --ema, else the online one."""
        return self.ema_net if self.ema_net is not None else self.net

    def q_values(self, obs, cur, net=None):
        net = self.policy_net() if net is None else net
        with torch.no_grad():
            q = net(torch.from_numpy(obs).unsqueeze(0), torch.from_numpy(cur).unsqueeze(0))
            return net.masked(q)[0]

    def greedy(self, obs, cur, net=None):
        """Greedy actions of the deployed policy (validation and test), or of `net`."""
        return self.q_values(obs, cur, net).argmax(dim=-1).numpy().astype(np.int64)

    def act(self, obs, cur, episode):
        """Per-junction epsilon-greedy over that junction's real phases (A1: select_action).
        The first pretrain_eps episodes are fully random. Always the online network."""
        random_all = episode < self.pretrain_eps
        actions = np.zeros(self.n_agents, dtype=np.int64) if random_all else self.greedy(obs, cur, self.net)
        for j in range(self.n_agents):
            if random_all or self.rng.random_sample() < self.epsilon:
                actions[j] = self.rng.randint(self.n_phases[j])
        return actions

    # -- learning ----------------------------------------------------------------------
    def learn(self, episode):
        """One gradient step on a replay batch (A1: train_step). Returns the loss."""
        if episode < self.pretrain_eps or self.memory.size < self.batch_size:
            return 0.0
        idx = self.rng.randint(0, self.memory.size, size=self.batch_size)
        obs, cur, act, rew, obs2, cur2, done = self.memory.sample(idx)
        if self.mixer_kind == 'graph':
            return self._learn_graph_mixer(obs, cur, act, rew, obs2, cur2, done)
        q = self.net(obs, cur).gather(2, act.unsqueeze(2)).squeeze(2)                 # (B, J)
        with torch.no_grad():
            best = self.net.masked(self.net(obs2, cur2)).argmax(dim=2, keepdim=True)  # online picks
            qn = self.tgt(obs2, cur2).gather(2, best).squeeze(2)                      # target scores
        if self.mixer is None:                  # iql: every junction on its own reward
            loss = F.smooth_l1_loss(q, self._own_reward(rew) + self.gamma * qn * (1 - done).unsqueeze(1))
        else:
            q_tot = self.mixer(q, obs.reshape(obs.shape[0], -1))
            with torch.no_grad():
                y = rew.mean(dim=1) + self.gamma * (1 - done) * self.tgt_mixer(
                    qn, obs2.reshape(obs2.shape[0], -1))
            loss = F.smooth_l1_loss(q_tot, y)
            if self.local_td > 0:
                loss = loss + self.local_td * self._local_loss(q, qn, rew, done)
        return self._step(loss)

    def _local_loss(self, q, qn, rew, done):
        """T24 round 3: every junction's own TD loss on its own reward (the IQL loss)."""
        return F.smooth_l1_loss(q, self._own_reward(rew) + self.gamma * qn * (1 - done).unsqueeze(1))

    def _own_reward(self, rew):
        """T24 round 4 (--nb_reward a): the reward a junction's own TD target uses,
            r~_j = r_j + a * mean_{k neighbour of j} r_k,
        MA2C's spatially discounted reward (Chu et al. 2019). The same per-junction rewards, only the
        credit is spread to the neighbours: a junction now pays for the queues it sends to (or holds
        back from) the junctions next to it. a = 0 is plain IQL, unchanged."""
        if self.nb_w is None:
            return rew
        return rew + self.nb_reward * torch.matmul(rew, self.nb_w.t())

    def _step(self, loss):
        self.opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.params, self.grad_clip)
        self.opt.step()
        self.steps += 1
        if self.target_tau > 0:
            self._polyak(self.tgt, self.net, self.target_tau)
            if self.tgt_mixer is not None:
                self._polyak(self.tgt_mixer, self.mixer, self.target_tau)
        elif self.steps % self.target_update == 0:
            self.sync_targets()
        if self.ema_net is not None:
            self._polyak(self.ema_net, self.net, self.ema)
        return float(loss.item())

    @staticmethod
    def _polyak(avg, src, tau):
        """avg <- (1 - tau) avg + tau src, parameter by parameter (T24 round 2)."""
        with torch.no_grad():
            for pa, ps in zip(avg.parameters(), src.parameters()):
                pa.mul_(1.0 - tau).add_(ps, alpha=tau)

    def _learn_graph_mixer(self, obs, cur, act, rew, obs2, cur2, done):
        """learn() for --mixer graph: the same double-Q QMIX target, with the mixers reading the
        junction embeddings of their own network (online for Q_tot, target for y)."""
        q_all, c = self.net(obs, cur, return_junction=True)
        q = q_all.gather(2, act.unsqueeze(2)).squeeze(2)                               # (B, J)
        with torch.no_grad():
            best = self.net.masked(self.net(obs2, cur2)).argmax(dim=2, keepdim=True)
            qn_all, c2 = self.tgt(obs2, cur2, return_junction=True)
            qn = qn_all.gather(2, best).squeeze(2)
            y = rew.mean(dim=1) + self.gamma * (1 - done) * self.tgt_mixer(qn, c2)
        loss = F.smooth_l1_loss(self.mixer(q, c), y)
        if self.local_td > 0:
            loss = loss + self.local_td * self._local_loss(q, qn, rew, done)
        return self._step(loss)

    def sync_targets(self):
        self.tgt.load_state_dict(self.net.state_dict())
        if self.tgt_mixer is not None:
            self.tgt_mixer.load_state_dict(self.mixer.state_dict())

    def end_episode(self, episode):
        if episode >= self.pretrain_eps:
            self.epsilon = max(self.eps_min, self.epsilon * self.eps_decay)
            self.sched.step()

    # -- saving ------------------------------------------------------------------------
    def policy_state(self):
        """What evaluation needs. With --ema, 'net' is the averaged network: the one validated,
        so eval_arlgos.py tests exactly what was chosen on validation, with no change there."""
        return {'net': self.policy_net().state_dict(),
                'mixer': self.mixer.state_dict() if self.mixer is not None else None}

    def load_policy(self, state):
        self.net.load_state_dict(state['net'])
        if self.mixer is not None and state.get('mixer') is not None:
            self.mixer.load_state_dict(state['mixer'])

    def full_state(self):
        """Everything needed to continue training exactly where it stopped."""
        s = {'policy': self.policy_state(), 'tgt': self.tgt.state_dict(),
             'tgt_mixer': self.tgt_mixer.state_dict() if self.tgt_mixer is not None else None,
             'opt': self.opt.state_dict(), 'sched': self.sched.state_dict(),
             'epsilon': self.epsilon, 'steps': self.steps, 'best_val': self.best_val,
             'rng': self.rng.get_state(), 'memory': self.memory.state()}
        if self.ema_net is not None:          # policy['net'] is the average; keep the online one too
            s['online_net'] = self.net.state_dict()
        return s

    def load_full(self, state):
        self.load_policy(state['policy'])
        if self.ema_net is not None:
            if 'online_net' not in state:
                raise ValueError('this state was saved without --ema; resume it without --ema')
            self.ema_net.load_state_dict(state['policy']['net'])
            self.net.load_state_dict(state['online_net'])
        elif 'online_net' in state:
            raise ValueError('this state was saved with --ema; resume it with the same --ema')
        self.tgt.load_state_dict(state['tgt'])
        if self.tgt_mixer is not None:
            self.tgt_mixer.load_state_dict(state['tgt_mixer'])
        self.opt.load_state_dict(state['opt'])
        self.sched.load_state_dict(state['sched'])
        self.epsilon, self.steps, self.best_val = state['epsilon'], state['steps'], state['best_val']
        self.rng.set_state(state['rng'])
        self.memory.load(state['memory'])

    def n_parameters(self):
        return sum(p.numel() for p in self.params)

    def n_parameters_split(self):
        """T24: (agent network, mixer) parameter counts."""
        net = sum(p.numel() for p in self.net.parameters())
        return net, self.n_parameters() - net


ARCH_DEFAULTS = {'mixer': 'state', 'norm': 'none', 'phase_head': 'lane'}


def arch_kwargs(cfg):
    """The T24 architecture options of a run, from its config.json (older runs: the defaults)."""
    arch = {k: cfg.get(k, v) for k, v in ARCH_DEFAULTS.items()}
    if cfg.get('phase_pressure'):
        arch['phase_pressure'] = True
    return arch
