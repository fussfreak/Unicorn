# T15A: ARLGOS-v2 vs Unicorn on Nanshan (29 intersections; folder match assumed) (`shenzhen_network_29`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 1.114 | 7.709 | 63.398 | 2.604 | 563.214 | 362.279 |
| *Unicorn-single, paper Table IV (PDF, reference only)* | - | *0.78* | *8.27* | *31.15* | *2.85* | *540.97* | *195.04* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_shenzhen_network_29_seed1 | 49 | 0.8944 | 1.055 | - |
| arlgos_labpc_shenzhen_network_29_seed2 | 1249 | 1.0645 | 1.136 | - |
| arlgos_labpc_shenzhen_network_29_seed3 | 1499 | 1.0325 | 1.149 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 200.9 |
| paper Unicorn-single | 345.9 |

**No comparison yet:** no tested Unicorn run.
