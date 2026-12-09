# ARLGOS-v2 on grid_network_4_4 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.105 | 0.098 | 0.117 | 0.107 |
| Speed (m/s) | 8.364 | 8.525 | 8.010 | 8.300 |
| Intersection delay (s) | 7.737 | 4.897 | 9.516 | 7.384 |
| Trip completion (veh/s) | 0.402 | 0.403 | 0.402 | 0.402 |
| Trip time (s) | 187.008 | 184.248 | 192.420 | 187.892 |
| Trip delay (s) | 75.298 | 72.495 | 80.669 | 76.154 |

Chosen checkpoints: seed1 ep 349 (val 0.1025), seed2 ep 249 (val 0.0980), seed3 ep 799 (val 0.1177)
