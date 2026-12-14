# Test: t24_iqlmovesoft_cologne_network_8_seed2

`best_val.pt` (episode 49, validation queue 0.15435684647302902) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.151 | 0.15 (0.14) | lower |
| Speed (m/s) | 8.613 | 8.61 (0.99) | higher |
| Intersection delay (s) | 0.944 | 0.94 (1.02) | lower |
| Trip completion (veh/s) | 0.560 | 0.56 (0.75) | higher |
| Trip time (s) | 89.037 | 89.04 (53.75) | lower |
| Trip delay (s) | 23.602 | 23.60 (20.76) | lower |
