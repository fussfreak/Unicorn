# Test: t24_graphln_grid_network_4_4_seed3

`best_val.pt` (episode 799, validation queue 0.11765214384508989) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.117 | 0.12 (0.08) | lower |
| Speed (m/s) | 8.010 | 8.01 (1.20) | higher |
| Intersection delay (s) | 9.516 | 9.52 (5.00) | lower |
| Trip completion (veh/s) | 0.402 | 0.40 (0.73) | higher |
| Trip time (s) | 192.420 | 192.42 (84.50) | lower |
| Trip delay (s) | 80.669 | 80.67 (60.71) | lower |
