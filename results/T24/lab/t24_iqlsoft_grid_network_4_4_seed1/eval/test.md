# Test: t24_iqlsoft_grid_network_4_4_seed1

`best_val.pt` (episode 99, validation queue 0.0575682918395574) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.060 | 0.06 (0.06) | lower |
| Speed (m/s) | 9.580 | 9.58 (1.24) | higher |
| Intersection delay (s) | 1.806 | 1.81 (1.43) | lower |
| Trip completion (veh/s) | 0.404 | 0.40 (0.74) | higher |
| Trip time (s) | 164.142 | 164.14 (59.80) | lower |
| Trip delay (s) | 52.338 | 52.34 (32.20) | lower |
