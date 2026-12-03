# T15A: ARLGOS-v2 vs Unicorn on Fenglin (`shaoxing_network_7`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 0.373 | 4.146 | 14.049 | 1.211 | 228.032 | 129.540 |
| *Unicorn-single, paper Table IV (PDF, reference only)* | - | *0.37* | *3.54* | *20.58* | *1.20* | *233.45* | *104.55* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_shaoxing_network_7_seed1 | 699 | 0.3863 | 0.370 | - |
| arlgos_labpc_shaoxing_network_7_seed2 | 1349 | 0.3833 | 0.372 | - |
| arlgos_labpc_shaoxing_network_7_seed3 | 249 | 0.3854 | 0.377 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 98.5 |
| paper Unicorn-single | 128.9 |

**No comparison yet:** no tested Unicorn run.
