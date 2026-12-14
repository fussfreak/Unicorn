# Test: t24_graphln_ingolstadt_network_21_seed1

`best_val.pt` (episode 249, validation queue 0.2802983349965859) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.294 | 0.29 (0.13) | lower |
| Speed (m/s) | 6.659 | 6.66 (1.23) | higher |
| Intersection delay (s) | 139.154 | 139.15 (157.71) | lower |
| Trip completion (veh/s) | 1.076 | 1.08 (1.08) | higher |
| Trip time (s) | 263.799 | 263.55 (165.76) | lower |
| Trip delay (s) | 118.065 | 117.90 (142.95) | lower |
