# Test: t24_iqlsoft_grid_network_4_4_seed2

`best_val.pt` (episode 99, validation queue 0.058778526970954356) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.060 | 0.06 (0.06) | lower |
| Speed (m/s) | 9.513 | 9.51 (1.25) | higher |
| Intersection delay (s) | 1.864 | 1.86 (1.29) | lower |
| Trip completion (veh/s) | 0.404 | 0.40 (0.73) | higher |
| Trip time (s) | 164.703 | 164.70 (60.25) | lower |
| Trip delay (s) | 52.909 | 52.91 (32.06) | lower |
