# ARLGOS-v2 on ingolstadt_network_21 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.287 | 0.462 | 0.290 | 0.346 |
| Speed (m/s) | 5.611 | 4.790 | 6.216 | 5.539 |
| Intersection delay (s) | 242.843 | 265.834 | 174.179 | 227.619 |
| Trip completion (veh/s) | 0.901 | 0.917 | 1.030 | 0.949 |
| Trip time (s) | 293.602 | 328.916 | 265.643 | 296.053 |
| Trip delay (s) | 146.677 | 182.636 | 120.686 | 150.000 |

Chosen checkpoints: seed1 ep 1399 (val 0.2778), seed2 ep 749 (val 0.3921), seed3 ep 549 (val 0.2892)
