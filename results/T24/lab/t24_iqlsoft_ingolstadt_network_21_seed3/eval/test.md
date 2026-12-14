# Test: t24_iqlsoft_ingolstadt_network_21_seed3

`best_val.pt` (episode 1299, validation queue 0.19861862492777982) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.319 | 0.32 (0.29) | lower |
| Speed (m/s) | 6.922 | 6.92 (2.18) | higher |
| Intersection delay (s) | 224.370 | 224.37 (229.41) | lower |
| Trip completion (veh/s) | 1.021 | 1.02 (1.05) | higher |
| Trip time (s) | 233.234 | 231.81 (127.75) | lower |
| Trip delay (s) | 87.205 | 86.03 (100.81) | lower |
