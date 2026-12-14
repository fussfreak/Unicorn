# Test: t24_graphln_grid_network_4_4_seed1

`best_val.pt` (episode 349, validation queue 0.10249827109266944) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.105 | 0.11 (0.09) | lower |
| Speed (m/s) | 8.364 | 8.36 (1.23) | higher |
| Intersection delay (s) | 7.737 | 7.74 (4.37) | lower |
| Trip completion (veh/s) | 0.402 | 0.40 (0.73) | higher |
| Trip time (s) | 187.008 | 187.01 (78.94) | lower |
| Trip delay (s) | 75.298 | 75.30 (56.08) | lower |
