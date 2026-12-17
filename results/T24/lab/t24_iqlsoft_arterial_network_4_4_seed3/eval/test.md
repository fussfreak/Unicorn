# Test: t24_iqlsoft_arterial_network_4_4_seed3

`best_val.pt` (episode 449, validation queue 0.9883730982019363) on seeds [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900], greedy, 3600 s episodes.

| Metric | Mean over seeds | Pooled mean (std), as the paper reports | Better |
|---|---|---|---|
| Queue length (veh) | 1.023 | 1.02 (0.49) | lower |
| Speed (m/s) | 3.632 | 3.63 (1.49) | higher |
| Intersection delay (s) | 104.893 | 104.89 (113.56) | lower |
| Trip completion (veh/s) | 0.523 | 0.52 (0.69) | higher |
| Trip time (s) | 296.300 | 296.26 (248.24) | lower |
| Trip delay (s) | 210.884 | 210.84 (246.09) | lower |
