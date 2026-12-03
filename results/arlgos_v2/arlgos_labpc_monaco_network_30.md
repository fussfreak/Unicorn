# ARLGOS-v2 on monaco_network_30 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 1.160 | 0.919 | 0.610 | 0.896 |
| Speed (m/s) | 0.622 | 0.883 | 1.867 | 1.124 |
| Intersection delay (s) | 118.136 | 112.326 | 78.698 | 103.053 |
| Trip completion (veh/s) | 0.071 | 0.159 | 0.332 | 0.187 |
| Trip time (s) | 1021.123 | 591.441 | 338.490 | 650.351 |
| Trip delay (s) | 943.412 | 517.926 | 272.499 | 577.946 |

Chosen checkpoints: seed1 ep 1499 (val 1.1133), seed2 ep 1399 (val 0.9088), seed3 ep 1499 (val 0.5909)
