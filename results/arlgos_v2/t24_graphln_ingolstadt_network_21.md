# ARLGOS-v2 on ingolstadt_network_21 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.294 | 0.248 | 0.273 | 0.272 |
| Speed (m/s) | 6.659 | 6.410 | 6.700 | 6.590 |
| Intersection delay (s) | 139.154 | 194.630 | 46.996 | 126.927 |
| Trip completion (veh/s) | 1.076 | 1.082 | 1.035 | 1.064 |
| Trip time (s) | 263.799 | 268.092 | 269.981 | 267.291 |
| Trip delay (s) | 118.065 | 121.237 | 125.457 | 121.586 |

Chosen checkpoints: seed1 ep 249 (val 0.2803), seed2 ep 1499 (val 0.2503), seed3 ep 649 (val 0.2502)
