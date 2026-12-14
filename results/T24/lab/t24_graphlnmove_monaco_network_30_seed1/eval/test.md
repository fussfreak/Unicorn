# Test: t24_graphlnmove_monaco_network_30_seed1

`best_val.pt` (episode 1199, validation queue 0.7389387716114243) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.757 | 0.76 (0.54) | lower |
| Speed (m/s) | 2.868 | 2.87 (3.43) | higher |
| Intersection delay (s) | 84.086 | 84.09 (58.02) | lower |
| Trip completion (veh/s) | 0.283 | 0.28 (0.53) | higher |
| Trip time (s) | 371.616 | 372.27 (499.70) | lower |
| Trip delay (s) | 301.522 | 302.19 (496.70) | lower |
