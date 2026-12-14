# Test: t24_graphln_grid_network_5_5_seed1

`best_val.pt` (episode 599, validation queue 1.3571929824561404) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.448 | 1.45 (0.69) | lower |
| Speed (m/s) | 3.259 | 3.26 (2.20) | higher |
| Intersection delay (s) | 151.298 | 151.30 (151.63) | lower |
| Trip completion (veh/s) | 0.632 | 0.63 (0.78) | higher |
| Trip time (s) | 378.763 | 379.22 (370.39) | lower |
| Trip delay (s) | 273.683 | 274.16 (366.32) | lower |
