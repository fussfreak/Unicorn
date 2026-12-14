# Test: t24_graphln_ingolstadt_network_21_seed3

`best_val.pt` (episode 649, validation queue 0.2501864593728662) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.273 | 0.27 (0.11) | lower |
| Speed (m/s) | 6.700 | 6.70 (1.58) | higher |
| Intersection delay (s) | 46.996 | 47.00 (78.45) | lower |
| Trip completion (veh/s) | 1.035 | 1.04 (1.08) | higher |
| Trip time (s) | 269.981 | 270.05 (175.96) | lower |
| Trip delay (s) | 125.457 | 125.53 (151.26) | lower |
