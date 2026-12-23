# T24 round 4 probes (validation only, laptop, seed 1 unless marked)

queue = mean validation queue over seeds 5042-5046 (lower is better); pending = vehicles still waiting to enter the network at the end of the hour (blocked demand); in = vehicles inside it.

Grid 5x5 used a repeating traffic seed sequence. These are historical probes only.

## arterial_network_4_4

| Variant | ep 24 | ep 49 | ep 74 | ep 99 | ep 124 | ep 149 | ep 174 | ep 199 | best |
|---|---|---|---|---|---|---|---|---|---|
| lab IQL seed 1 (queue only) |  | 1.035 |  | 1.259 |  | 1.118 |  | 1.114 | 0.995 (full run) |
| IQL (control) | 1.063 (pend 333.2, in 146.0) | 1.161 (pend 406.4, in 164.6) | 1.358 (pend 524.0, in 147.6) | 1.646 (pend 466.0, in 192.6) |  |  |  |  | 1.063 |
| IQL + nb_reward 0.5 | 1.042 (pend 369.0, in 138.4) | 1.203 (pend 413.0, in 148.8) | 1.258 (pend 423.4, in 176.6) | 1.113 (pend 374.8, in 185.2) |  |  |  |  | 1.042 |
| IQL + gamma 0.95 | 1.058 (pend 343.6, in 162.8) | 1.156 (pend 340.0, in 172.8) | 1.167 (pend 354.2, in 177.0) | 1.066 (pend 345.0, in 170.8) |  |  |  |  | 1.058 |
| IQL + nb_reward 0.5 + gamma 0.95 | 1.032 (pend 378.0, in 144.4) | 1.300 (pend 407.0, in 220.8) | 1.030 (pend 311.2, in 193.6) | 0.958 (pend 349.8, in 167.6) | 1.086 (pend 340.4, in 169.2) | 1.192 (pend 352.0, in 187.4) | 1.087 (pend 339.0, in 172.6) | 1.068 (pend 331.2, in 176.2) | 0.958 |
| IQL + nb_reward 0.5 + gamma 0.95 (seed 2) | 1.073 (pend 336.8, in 170.2) | 1.256 (pend 391.0, in 218.4) | 1.128 (pend 381.0, in 183.4) | 1.038 (pend 385.4, in 207.8) |  |  |  |  | 1.038 |

## grid_network_5_5

| Variant | ep 24 | ep 49 | ep 74 | ep 99 | ep 124 | ep 149 | ep 174 | ep 199 | best |
|---|---|---|---|---|---|---|---|---|---|
| lab IQL seed 1 (queue only) |  | 2.478 |  | 2.165 |  | 2.067 |  | 2.653 | 1.614 (full run) |
| IQL + nb_reward 0.5 + gamma 0.95 | 2.062 (pend 5.2, in 126.4) | 2.365 (pend 33.4, in 262.0) | 2.355 (pend 11.8, in 234.2) | 1.886 (pend 49.8, in 108.4) |  |  |  |  | 1.886 |
| IQL + gamma 0.95 | 2.291 (pend 14.4, in 290.0) | 2.562 (pend 69.8, in 401.0) | 1.971 (pend 19.4, in 100.8) | 2.362 (pend 52.6, in 294.4) |  |  |  |  | 1.971 |

