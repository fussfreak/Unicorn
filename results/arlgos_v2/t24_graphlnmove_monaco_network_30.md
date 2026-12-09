# ARLGOS-v2 on monaco_network_30 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.757 | 0.619 | 0.589 | 0.655 |
| Speed (m/s) | 2.868 | 1.953 | 2.585 | 2.469 |
| Intersection delay (s) | 84.086 | 71.351 | 70.149 | 75.195 |
| Trip completion (veh/s) | 0.283 | 0.326 | 0.359 | 0.322 |
| Trip time (s) | 371.616 | 450.172 | 419.343 | 413.710 |
| Trip delay (s) | 301.522 | 381.443 | 349.964 | 344.310 |

Chosen checkpoints: seed1 ep 1199 (val 0.7389), seed2 ep 1099 (val 0.6149), seed3 ep 1499 (val 0.5492)
