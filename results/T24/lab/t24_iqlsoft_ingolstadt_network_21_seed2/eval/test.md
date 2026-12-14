# Test: t24_iqlsoft_ingolstadt_network_21_seed2

`best_val.pt` (episode 499, validation queue 0.1841010557277168) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.237 | 0.24 (0.17) | lower |
| Speed (m/s) | 7.385 | 7.39 (1.54) | higher |
| Intersection delay (s) | 194.061 | 194.06 (177.14) | lower |
| Trip completion (veh/s) | 1.079 | 1.08 (1.07) | higher |
| Trip time (s) | 231.366 | 230.31 (133.17) | lower |
| Trip delay (s) | 85.280 | 84.44 (110.03) | lower |
