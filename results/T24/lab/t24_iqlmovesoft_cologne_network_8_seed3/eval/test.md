# Test: t24_iqlmovesoft_cologne_network_8_seed3

`best_val.pt` (episode 349, validation queue 0.15739972337482708) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.151 | 0.15 (0.15) | lower |
| Speed (m/s) | 8.584 | 8.58 (1.03) | higher |
| Intersection delay (s) | 0.810 | 0.81 (0.86) | lower |
| Trip completion (veh/s) | 0.560 | 0.56 (0.75) | higher |
| Trip time (s) | 89.531 | 89.53 (53.44) | lower |
| Trip delay (s) | 24.110 | 24.11 (22.03) | lower |
