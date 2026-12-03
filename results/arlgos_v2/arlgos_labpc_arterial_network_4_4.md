# ARLGOS-v2 on arterial_network_4_4 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.517 | 0.538 | 1.039 | 0.698 |
| Speed (m/s) | 3.997 | 3.001 | 3.052 | 3.350 |
| Intersection delay (s) | 348.539 | 600.100 | 38.371 | 329.003 |
| Trip completion (veh/s) | 0.421 | 0.263 | 0.461 | 0.382 |
| Trip time (s) | 187.004 | 187.777 | 349.556 | 241.445 |
| Trip delay (s) | 105.313 | 108.733 | 264.627 | 159.558 |

Chosen checkpoints: seed1 ep 1349 (val 0.4986), seed2 ep 999 (val 0.5342), seed3 ep 1299 (val 1.0206)
