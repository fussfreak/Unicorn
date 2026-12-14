# ARLGOS-v2 on grid_network_4_4 (3 training seeds)

Each cell: mean over the 10 test seeds of that run's chosen checkpoint. Last column: mean over the
training seeds. Baseline rows and the Unicorn rerun are added by the head-to-head report (T15/T17).

| Metric | seed1 | seed2 | seed3 | Mean |
|---|---|---|---|---|
| Queue length (veh) | 0.060 | 0.060 | 0.059 | 0.060 |
| Speed (m/s) | 9.580 | 9.513 | 9.565 | 9.553 |
| Intersection delay (s) | 1.806 | 1.864 | 1.709 | 1.793 |
| Trip completion (veh/s) | 0.404 | 0.404 | 0.404 | 0.404 |
| Trip time (s) | 164.142 | 164.703 | 163.828 | 164.224 |
| Trip delay (s) | 52.338 | 52.909 | 52.041 | 52.429 |

Chosen checkpoints: seed1 ep 99 (val 0.0576), seed2 ep 99 (val 0.0588), seed3 ep 99 (val 0.0574)
