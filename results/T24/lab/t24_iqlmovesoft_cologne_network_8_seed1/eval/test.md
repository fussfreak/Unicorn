# Test: t24_iqlmovesoft_cologne_network_8_seed1

`best_val.pt` (episode 149, validation queue 0.1568464730290456) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.147 | 0.15 (0.14) | lower |
| Speed (m/s) | 8.636 | 8.64 (1.02) | higher |
| Intersection delay (s) | 0.851 | 0.85 (0.99) | lower |
| Trip completion (veh/s) | 0.560 | 0.56 (0.75) | higher |
| Trip time (s) | 88.882 | 88.88 (53.44) | lower |
| Trip delay (s) | 23.422 | 23.42 (20.80) | lower |
