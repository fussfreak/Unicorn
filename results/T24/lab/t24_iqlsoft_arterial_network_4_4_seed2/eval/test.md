# Test: t24_iqlsoft_arterial_network_4_4_seed2

`best_val.pt` (episode 499, validation queue 1.0737119640387276) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.169 | 1.17 (0.61) | lower |
| Speed (m/s) | 3.368 | 3.37 (1.52) | higher |
| Intersection delay (s) | 90.342 | 90.34 (95.40) | lower |
| Trip completion (veh/s) | 0.520 | 0.52 (0.70) | higher |
| Trip time (s) | 332.727 | 332.22 (302.09) | lower |
| Trip delay (s) | 247.779 | 247.27 (301.29) | lower |
