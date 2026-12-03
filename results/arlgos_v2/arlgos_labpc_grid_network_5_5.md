# ARLGOS-v2 on grid_network_5_5 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 1.176 | 1.297 | 1.155 | 1.209 |
| Speed (m/s) | 2.583 | 2.897 | 3.675 | 3.052 |
| Intersection delay (s) | 358.721 | 189.778 | 149.773 | 232.757 |
| Trip completion (veh/s) | 0.535 | 0.622 | 0.682 | 0.613 |
| Trip time (s) | 286.381 | 358.060 | 321.404 | 321.948 |
| Trip delay (s) | 181.908 | 256.805 | 220.181 | 219.631 |

Chosen checkpoints: seed1 ep 1499 (val 1.1574), seed2 ep 1449 (val 1.2814), seed3 ep 1449 (val 1.0949)
