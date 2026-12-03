# T15A: ARLGOS-v2 vs Unicorn on Arterial 4x4 (`arterial_network_4_4`), lab PC

Unicorn's 10 test seeds (1000, 1100, ..., 1900), 3600 s each, SUMO 1.28.0, one machine. Each cell: mean
over the test seeds of the mean over a method's training seeds. Every row is scored by the same function
(`arlgos/version_check.episode_metrics`). Lower is better except speed and completion.

| Method | Runs | Queue (veh) | Speed (m/s) | Int. delay (s) | Completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2** (greedy) | 3 | 0.698 | 3.350 | 329.003 | 0.382 | 241.445 | 159.558 |
| *Unicorn-single, paper Table III (PDF, reference only)* | - | *0.80* | *4.21* | *57.44* | *0.54* | *263.95* | *112.93* |

## Runs

| Run | Chosen checkpoint | Validation queue | Test queue (greedy) | Setup differences |
|---|---|---|---|---|
| arlgos_labpc_arterial_network_4_4_seed1 | 1349 | 0.4986 | 0.517 | - |
| arlgos_labpc_arterial_network_4_4_seed2 | 999 | 0.5342 | 0.538 | - |
| arlgos_labpc_arterial_network_4_4_seed3 | 1299 | 1.0206 | 1.039 | - |

## Harness check

Trip time minus trip delay = the average trip with no delay at all. No controller
changes it, so within one simulator setup every row should give about the same value.

| Row | Trip time - trip delay (s) |
|---|---|
| **ARLGOS-v2** (greedy) | 81.9 |
| paper Unicorn-single | 151.0 |

**No comparison yet:** no tested Unicorn run.
