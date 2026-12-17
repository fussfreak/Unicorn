# Test: t24_iqlsoft_arterial_network_4_4_seed1

`best_val.pt` (episode 249, validation queue 0.9947786998616875) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.088 | 1.09 (0.52) | lower |
| Speed (m/s) | 3.521 | 3.52 (1.43) | higher |
| Intersection delay (s) | 26.798 | 26.80 (22.55) | lower |
| Trip completion (veh/s) | 0.532 | 0.53 (0.70) | higher |
| Trip time (s) | 331.653 | 331.51 (254.23) | lower |
| Trip delay (s) | 246.007 | 245.86 (252.21) | lower |
