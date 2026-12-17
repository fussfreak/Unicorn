# ARLGOS-v2 on arterial_network_4_4 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 1.088 | 1.169 | 1.023 | 1.093 |
| Speed (m/s) | 3.521 | 3.368 | 3.632 | 3.507 |
| Intersection delay (s) | 26.798 | 90.342 | 104.893 | 74.011 |
| Trip completion (veh/s) | 0.532 | 0.520 | 0.523 | 0.525 |
| Trip time (s) | 331.653 | 332.727 | 296.300 | 320.227 |
| Trip delay (s) | 246.007 | 247.779 | 210.884 | 234.890 |

Chosen checkpoints: seed1 ep 249 (val 0.9948), seed2 ep 499 (val 1.0737), seed3 ep 449 (val 0.9884)
