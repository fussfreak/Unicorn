# T15A: ARLGOS-v2 vs Unicorn on Monaco (`monaco_network_30`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 0.896 | 1.124 | 103.053 | 0.187 | 650.351 | 577.946 |
| *Unicorn, paper Table II (PDF, reference only)* | - | *0.74* | *2.97* | *112.54* | *0.35* | *341.16* | *222.39* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_monaco_network_30_seed1 | 1499 | 1.1133 | 1.160 | - |
| arlgos_labpc_monaco_network_30_seed2 | 1399 | 0.9088 | 0.919 | - |
| arlgos_labpc_monaco_network_30_seed3 | 1499 | 0.5909 | 0.610 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 72.4 |
| paper Unicorn | 118.8 |

**No comparison yet:** no tested Unicorn run.
