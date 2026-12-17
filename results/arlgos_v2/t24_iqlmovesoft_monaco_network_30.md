# ARLGOS-v2 on monaco_network_30 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 1.339 | 1.444 | 1.201 | 1.328 |
| Speed (m/s) | 3.597 | 3.722 | 3.615 | 3.645 |
| Intersection delay (s) | 65.702 | 68.144 | 58.687 | 64.178 |
| Trip completion (veh/s) | 0.343 | 0.315 | 0.431 | 0.363 |
| Trip time (s) | 357.941 | 368.280 | 461.737 | 395.986 |
| Trip delay (s) | 284.460 | 293.036 | 388.065 | 321.854 |

Chosen checkpoints: seed1 ep 749 (val 1.3497), seed2 ep 299 (val 1.2959), seed3 ep 499 (val 1.1145)
