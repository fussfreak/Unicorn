# T15A: ARLGOS-v2 vs Unicorn on Cologne (`cologne_network_8`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 0.184 | 8.322 | 1.229 | 0.559 | 92.034 | 26.580 |
| *Unicorn-single, paper Table III (PDF, reference only)* | - | *0.14* | *8.35* | *0.67* | *0.56* | *89.98* | *8.25* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_cologne_network_8_seed1 | 1449 | 0.1822 | 0.175 | - |
| arlgos_labpc_cologne_network_8_seed2 | 1449 | 0.1941 | 0.186 | - |
| arlgos_labpc_cologne_network_8_seed3 | 1199 | 0.1919 | 0.192 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 65.5 |
| paper Unicorn-single | 81.7 |

**No comparison yet:** no tested Unicorn run.
