# ARLGOS-v2 on grid_network_5_5 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 2.405 | 1.997 | 2.317 | 2.240 |
| Speed (m/s) | 3.581 | 3.814 | 3.580 | 3.658 |
| Intersection delay (s) | 31.339 | 24.999 | 31.507 | 29.282 |
| Trip completion (veh/s) | 0.907 | 0.981 | 0.921 | 0.936 |
| Trip time (s) | 478.175 | 498.367 | 499.693 | 492.078 |
| Trip delay (s) | 374.236 | 393.650 | 393.754 | 387.213 |

Chosen checkpoints: seed1 ep 1449 (val 1.6138), seed2 ep 499 (val 1.7000), seed3 ep 1399 (val 1.9389)
