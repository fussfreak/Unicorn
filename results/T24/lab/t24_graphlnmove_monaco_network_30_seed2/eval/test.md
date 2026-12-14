# Test: t24_graphlnmove_monaco_network_30_seed2

`best_val.pt` (episode 1099, validation queue 0.614858152641131) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.619 | 0.62 (0.31) | lower |
| Speed (m/s) | 1.953 | 1.95 (1.41) | higher |
| Intersection delay (s) | 71.351 | 71.35 (40.70) | lower |
| Trip completion (veh/s) | 0.326 | 0.33 (0.57) | higher |
| Trip time (s) | 450.172 | 450.76 (447.43) | lower |
| Trip delay (s) | 381.443 | 382.01 (447.00) | lower |
