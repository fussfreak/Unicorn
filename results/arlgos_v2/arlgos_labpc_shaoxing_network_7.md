# ARLGOS-v2 on shaoxing_network_7 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.370 | 0.372 | 0.377 | 0.373 |
| Speed (m/s) | 4.164 | 4.125 | 4.149 | 4.146 |
| Intersection delay (s) | 13.576 | 14.988 | 13.584 | 14.049 |
| Trip completion (veh/s) | 1.211 | 1.208 | 1.215 | 1.211 |
| Trip time (s) | 226.723 | 227.760 | 229.613 | 228.032 |
| Trip delay (s) | 128.214 | 129.327 | 131.079 | 129.540 |

Chosen checkpoints: seed1 ep 699 (val 0.3863), seed2 ep 1349 (val 0.3833), seed3 ep 249 (val 0.3854)
