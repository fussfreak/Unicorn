# Test: t24_iqlsoft_grid_network_5_5_seed2

`best_val.pt` (episode 499, validation queue 1.7000295475530933) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.997 | 2.00 (1.33) | lower |
| Speed (m/s) | 3.814 | 3.81 (2.24) | higher |
| Intersection delay (s) | 24.999 | 25.00 (20.07) | lower |
| Trip completion (veh/s) | 0.981 | 0.98 (0.98) | higher |
| Trip time (s) | 498.367 | 498.34 (425.61) | lower |
| Trip delay (s) | 393.650 | 393.65 (408.08) | lower |
