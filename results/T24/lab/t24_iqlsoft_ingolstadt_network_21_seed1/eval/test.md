# Test: t24_iqlsoft_ingolstadt_network_21_seed1

`best_val.pt` (episode 799, validation queue 0.19210567781921317) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 0.250 | 0.25 (0.19) | lower |
| Speed (m/s) | 7.034 | 7.03 (1.83) | higher |
| Intersection delay (s) | 208.226 | 208.23 (207.18) | lower |
| Trip completion (veh/s) | 1.046 | 1.05 (1.06) | higher |
| Trip time (s) | 229.976 | 229.90 (122.59) | lower |
| Trip delay (s) | 84.163 | 84.19 (97.05) | lower |
