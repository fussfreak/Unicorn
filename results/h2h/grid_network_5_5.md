# T15A: ARLGOS-v2 vs Unicorn on Grid 5x5 (`grid_network_5_5`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 1.209 | 3.052 | 232.757 | 0.613 | 321.948 | 219.631 |
| *Unicorn, paper Table II (PDF, reference only)* | - | *0.95* | *5.01* | *11.66* | *1.03* | *321.34* | *137.02* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_grid_network_5_5_seed1 | 1499 | 1.1574 | 1.176 | - |
| arlgos_labpc_grid_network_5_5_seed2 | 1449 | 1.2814 | 1.297 | - |
| arlgos_labpc_grid_network_5_5_seed3 | 1449 | 1.0949 | 1.155 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 102.3 |
| paper Unicorn | 184.3 |

**No comparison yet:** no tested Unicorn run.
