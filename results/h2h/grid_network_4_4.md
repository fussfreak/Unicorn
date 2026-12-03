# T15A: ARLGOS-v2 vs Unicorn on Grid 4x4 (`grid_network_4_4`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 0.125 | 7.674 | 13.861 | 0.400 | 196.215 | 84.541 |
| *Unicorn-single, paper Table III (PDF, reference only)* | - | *0.06* | *9.32* | *1.39* | *0.40* | *165.38* | *26.03* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_grid_network_4_4_seed1 | 299 | 0.1113 | 0.113 | - |
| arlgos_labpc_grid_network_4_4_seed2 | 99 | 0.1173 | 0.119 | - |
| arlgos_labpc_grid_network_4_4_seed3 | 849 | 0.1386 | 0.144 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 111.7 |
| paper Unicorn-single | 139.3 |

**No comparison yet:** no tested Unicorn run.
