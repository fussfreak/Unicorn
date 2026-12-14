# Test: t24_graphln_ingolstadt_network_21_seed2

`best_val.pt` (episode 1499, validation queue 0.25032302116707805) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.248 | 0.25 (0.08) | lower |
| Speed (m/s) | 6.410 | 6.41 (1.27) | higher |
| Intersection delay (s) | 194.630 | 194.63 (157.24) | lower |
| Trip completion (veh/s) | 1.082 | 1.08 (1.06) | higher |
| Trip time (s) | 268.092 | 268.10 (196.61) | lower |
| Trip delay (s) | 121.237 | 121.24 (177.08) | lower |
