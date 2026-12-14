# Test: t24_graphln_grid_network_5_5_seed2

`best_val.pt` (episode 1049, validation queue 1.2137987072945524) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.258 | 1.26 (0.57) | lower |
| Speed (m/s) | 3.256 | 3.26 (2.38) | higher |
| Intersection delay (s) | 209.173 | 209.17 (176.42) | lower |
| Trip completion (veh/s) | 0.571 | 0.57 (0.77) | higher |
| Trip time (s) | 341.297 | 341.98 (315.45) | lower |
| Trip delay (s) | 235.444 | 236.30 (317.69) | lower |
