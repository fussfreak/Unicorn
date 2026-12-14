# ARLGOS-v2 on cologne_network_8 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.147 | 0.151 | 0.151 | 0.150 |
| Speed (m/s) | 8.636 | 8.613 | 8.584 | 8.611 |
| Intersection delay (s) | 0.851 | 0.944 | 0.810 | 0.868 |
| Trip completion (veh/s) | 0.560 | 0.560 | 0.560 | 0.560 |
| Trip time (s) | 88.882 | 89.037 | 89.531 | 89.150 |
| Trip delay (s) | 23.422 | 23.602 | 24.110 | 23.711 |

Chosen checkpoints: seed1 ep 149 (val 0.1568), seed2 ep 49 (val 0.1544), seed3 ep 349 (val 0.1574)
