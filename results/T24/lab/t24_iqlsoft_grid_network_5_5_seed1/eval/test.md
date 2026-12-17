# Test: t24_iqlsoft_grid_network_5_5_seed1

`best_val.pt` (episode 1449, validation queue 1.6138060941828258) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 2.405 | 2.41 (1.70) | lower |
| Speed (m/s) | 3.581 | 3.58 (2.43) | higher |
| Intersection delay (s) | 31.339 | 31.34 (30.60) | lower |
| Trip completion (veh/s) | 0.907 | 0.91 (0.96) | higher |
| Trip time (s) | 478.175 | 477.54 (424.02) | lower |
| Trip delay (s) | 374.236 | 373.67 (407.30) | lower |
