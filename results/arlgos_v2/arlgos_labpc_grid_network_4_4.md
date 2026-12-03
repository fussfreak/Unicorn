# ARLGOS-v2 on grid_network_4_4 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.113 | 0.119 | 0.144 | 0.125 |
| Speed (m/s) | 7.886 | 7.915 | 7.221 | 7.674 |
| Intersection delay (s) | 14.360 | 4.537 | 22.685 | 13.861 |
| Trip completion (veh/s) | 0.401 | 0.401 | 0.398 | 0.400 |
| Trip time (s) | 189.591 | 194.619 | 204.435 | 196.215 |
| Trip delay (s) | 77.912 | 82.909 | 92.804 | 84.541 |

Chosen checkpoints: seed1 ep 299 (val 0.1113), seed2 ep 99 (val 0.1173), seed3 ep 849 (val 0.1386)
