# ARLGOS-v2 on cologne_network_8 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.175 | 0.186 | 0.192 | 0.184 |
| Speed (m/s) | 8.398 | 8.283 | 8.285 | 8.322 |
| Intersection delay (s) | 1.480 | 1.078 | 1.130 | 1.229 |
| Trip completion (veh/s) | 0.559 | 0.559 | 0.560 | 0.559 |
| Trip time (s) | 91.057 | 92.414 | 92.630 | 92.034 |
| Trip delay (s) | 25.542 | 27.007 | 27.192 | 26.580 |

Chosen checkpoints: seed1 ep 1449 (val 0.1822), seed2 ep 1449 (val 0.1941), seed3 ep 1199 (val 0.1919)
