# Test: t24_graphln_grid_network_5_5_seed3

`best_val.pt` (episode 999, validation queue 1.024217913204063) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.051 | 1.05 (0.42) | lower |
| Speed (m/s) | 3.502 | 3.50 (2.38) | higher |
| Intersection delay (s) | 344.100 | 344.10 (319.45) | lower |
| Trip completion (veh/s) | 0.544 | 0.54 (0.75) | higher |
| Trip time (s) | 293.616 | 294.35 (278.37) | lower |
| Trip delay (s) | 181.473 | 182.19 (276.34) | lower |
