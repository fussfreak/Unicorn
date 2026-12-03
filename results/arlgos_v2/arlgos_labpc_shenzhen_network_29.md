# ARLGOS-v2 on shenzhen_network_29 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 1.055 | 1.136 | 1.149 | 1.114 |
| Speed (m/s) | 7.761 | 7.654 | 7.710 | 7.709 |
| Intersection delay (s) | 64.698 | 65.381 | 60.116 | 63.398 |
| Trip completion (veh/s) | 2.634 | 2.567 | 2.612 | 2.604 |
| Trip time (s) | 557.786 | 560.551 | 571.304 | 563.214 |
| Trip delay (s) | 356.281 | 359.967 | 370.590 | 362.279 |

Chosen checkpoints: seed1 ep 49 (val 0.8944), seed2 ep 1249 (val 1.0645), seed3 ep 1499 (val 1.0325)
