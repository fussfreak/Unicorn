# ARLGOS-v2 on ingolstadt_network_21 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.250 | 0.237 | 0.319 | 0.269 |
| Speed (m/s) | 7.034 | 7.385 | 6.922 | 7.114 |
| Intersection delay (s) | 208.226 | 194.061 | 224.370 | 208.886 |
| Trip completion (veh/s) | 1.046 | 1.079 | 1.021 | 1.049 |
| Trip time (s) | 229.976 | 231.366 | 233.234 | 231.525 |
| Trip delay (s) | 84.163 | 85.280 | 87.205 | 85.549 |

Chosen checkpoints: seed1 ep 799 (val 0.1921), seed2 ep 499 (val 0.1841), seed3 ep 1299 (val 0.1986)
