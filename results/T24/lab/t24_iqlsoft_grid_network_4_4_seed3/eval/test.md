# Test: t24_iqlsoft_grid_network_4_4_seed3

`best_val.pt` (episode 99, validation queue 0.057395401106500696) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.059 | 0.06 (0.06) | lower |
| Speed (m/s) | 9.565 | 9.57 (1.23) | higher |
| Intersection delay (s) | 1.709 | 1.71 (1.25) | lower |
| Trip completion (veh/s) | 0.404 | 0.40 (0.74) | higher |
| Trip time (s) | 163.828 | 163.83 (59.54) | lower |
| Trip delay (s) | 52.041 | 52.04 (31.16) | lower |
