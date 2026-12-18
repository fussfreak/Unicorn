# Non-RL headroom probe

Unicorn's own non-RL controllers (`evaluator_non_rl.py` via `arlgos/version_check.py run`,
unchanged) on its 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0.

## arterial_network_4_4

Mean over the 10 seeds [95 % CI], then the pooled mean (std) over all steps or trips, as in
the paper's tables.

| Controller | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|
| Greedy | 1.14 [1.12, 1.15]<br>1.14 (0.63) | 3.44 [3.41, 3.47]<br>3.44 (1.58) | 12.35 [11.88, 12.83]<br>12.35 (7.84) | 0.53 [0.53, 0.53]<br>0.53 (0.71) | 379.67 [375.93, 383.41]<br>379.66 (267.57) | 293.00 [289.31, 296.68]<br>292.99 (266.11) |
| Max-Pressure | 1.16 [1.14, 1.18]<br>1.16 (0.61) | 3.31 [3.27, 3.34]<br>3.31 (1.51) | 11.67 [11.09, 12.24]<br>11.67 (7.49) | 0.52 [0.52, 0.52]<br>0.52 (0.71) | 389.44 [384.59, 394.29]<br>389.42 (235.40) | 302.48 [297.59, 307.38]<br>302.47 (233.93) |

## Runs

| Network | Controller | SUMO reported | Green/yellow/teleport | s per episode |
|---|---|---|---|---|
| arterial_network_4_4 | GREEDY | SUMO 1.28.0 | 15/5/-1 | 186 |
| arterial_network_4_4 | PRESSURE | SUMO 1.28.0 | 15/5/-1 | 190 |
