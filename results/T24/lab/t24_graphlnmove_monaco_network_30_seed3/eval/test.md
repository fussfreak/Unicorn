# Test: t24_graphlnmove_monaco_network_30_seed3

`best_val.pt` (episode 1499, validation queue 0.5492215111280925) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.589 | 0.59 (0.31) | lower |
| Speed (m/s) | 2.585 | 2.58 (2.22) | higher |
| Intersection delay (s) | 70.149 | 70.15 (43.99) | lower |
| Trip completion (veh/s) | 0.359 | 0.36 (0.59) | higher |
| Trip time (s) | 419.343 | 419.05 (479.40) | lower |
| Trip delay (s) | 349.964 | 349.68 (478.29) | lower |
