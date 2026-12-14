# Test: t24_graphln_grid_network_4_4_seed2

`best_val.pt` (episode 249, validation queue 0.09803336791147996) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.098 | 0.10 (0.08) | lower |
| Speed (m/s) | 8.525 | 8.53 (1.25) | higher |
| Intersection delay (s) | 4.897 | 4.90 (2.50) | lower |
| Trip completion (veh/s) | 0.403 | 0.40 (0.73) | higher |
| Trip time (s) | 184.248 | 184.25 (73.45) | lower |
| Trip delay (s) | 72.495 | 72.50 (47.91) | lower |
