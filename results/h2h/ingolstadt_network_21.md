# T15A: ARLGOS-v2 vs Unicorn on Ingolstadt (`ingolstadt_network_21`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 0.346 | 5.539 | 227.619 | 0.949 | 296.053 | 150.000 |
| *Unicorn-single, paper Table III (PDF, reference only)* | - | *0.20* | *7.17* | *21.00* | *1.08* | *252.91* | *65.84* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_ingolstadt_network_21_seed1 | 1399 | 0.2778 | 0.287 | - |
| arlgos_labpc_ingolstadt_network_21_seed2 | 749 | 0.3921 | 0.462 | - |
| arlgos_labpc_ingolstadt_network_21_seed3 | 549 | 0.2892 | 0.290 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 146.1 |
| paper Unicorn-single | 187.1 |

**No comparison yet:** no tested Unicorn run.
