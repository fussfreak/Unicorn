# T24 round 4 probes (validation only, seed 1, laptop)

queue = mean validation queue over seeds 5042-5046 (lower is better); pending = vehicles still waiting to enter the network at the end of the hour (blocked demand); in = vehicles inside it.

## arterial_network_4_4

| Variant | ep 24 | ep 49 | ep 74 | ep 99 | best |
|---|---|---|---|---|---|
| lab IQL seed 1 (queue only) |  | 1.035 |  | 1.259 | |
| IQL (control) | 1.063 (pend 333.2, in 146.0) | 1.161 (pend 406.4, in 164.6) | 1.358 (pend 524.0, in 147.6) | 1.646 (pend 466.0, in 192.6) | 1.063 |
| IQL + nb_reward 0.5 | 1.042 (pend 369.0, in 138.4) | 1.203 (pend 413.0, in 148.8) | 1.258 (pend 423.4, in 176.6) | 1.113 (pend 374.8, in 185.2) | 1.042 |
| IQL + gamma 0.95 | 1.058 (pend 343.6, in 162.8) | 1.156 (pend 340.0, in 172.8) | 1.167 (pend 354.2, in 177.0) | 1.066 (pend 345.0, in 170.8) | 1.058 |
| IQL + nb_reward 0.5 + gamma 0.95 | 1.032 (pend 378.0, in 144.4) | 1.300 (pend 407.0, in 220.8) | 1.030 (pend 311.2, in 193.6) | 0.958 (pend 349.8, in 167.6) | 0.958 |

## grid_network_5_5

| Variant | ep 24 | ep 49 | ep 74 | ep 99 | best |
|---|---|---|---|---|---|
| lab IQL seed 1 (queue only) |  | 2.478 |  | 2.165 | |
| IQL + gamma 0.95 | 2.291 (pend 14.4, in 290.0) | 2.562 (pend 69.8, in 401.0) | 1.971 (pend 19.4, in 100.8) | 2.362 (pend 52.6, in 294.4) | 1.971 |

