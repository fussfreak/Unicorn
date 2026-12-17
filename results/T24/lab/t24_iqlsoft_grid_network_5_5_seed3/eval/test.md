# Test: t24_iqlsoft_grid_network_5_5_seed3

`best_val.pt` (episode 1399, validation queue 1.9389436749769158) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 2.317 | 2.32 (1.51) | lower |
| Speed (m/s) | 3.580 | 3.58 (2.33) | higher |
| Intersection delay (s) | 31.507 | 31.51 (26.03) | lower |
| Trip completion (veh/s) | 0.921 | 0.92 (0.95) | higher |
| Trip time (s) | 499.693 | 498.64 (427.46) | lower |
| Trip delay (s) | 393.754 | 392.69 (411.53) | lower |
