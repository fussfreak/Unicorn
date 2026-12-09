# ARLGOS-v2 on grid_network_5_5 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 1.448 | 1.258 | 1.051 | 1.252 |
| Speed (m/s) | 3.259 | 3.256 | 3.502 | 3.339 |
| Intersection delay (s) | 151.298 | 209.173 | 344.100 | 234.857 |
| Trip completion (veh/s) | 0.632 | 0.571 | 0.544 | 0.582 |
| Trip time (s) | 378.763 | 341.297 | 293.616 | 337.892 |
| Trip delay (s) | 273.683 | 235.444 | 181.473 | 230.200 |

Chosen checkpoints: seed1 ep 599 (val 1.3572), seed2 ep 1049 (val 1.2138), seed3 ep 999 (val 1.0242)
