# ARLGOS-v2 vs the Unicorn paper: Nanshan (29 intersections; folder match assumed) (`shenzhen_network_29`)

**Queue length (primary): ARLGOS-v2 1.114 vs the paper's Unicorn-single 0.78: -42.8 %. Interval test: worse. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table IV, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn-single

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn-single | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 1.114 | [0.999, 1.228] | 0.78 | -42.8 % | worse | no non-RL rows |
| Speed (m/s) (higher is better) | 7.709 | [7.613, 7.804] | 8.27 | -6.8 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 63.398 | [61.213, 65.583] | 31.15 | -103.5 % | worse | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 2.604 | [2.562, 2.646] | 2.85 | -8.6 % | worse | no non-RL rows |
| Trip time (s) (lower is better) | 563.103 | [553.765, 572.663] | 540.97 | -4.1 % | worse | no non-RL rows |
| Trip delay (s) (lower is better) | 362.119 | [353.131, 371.428] | 195.04 | -85.7 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 201.0 |
| GESA-single (paper) | 347.1 |
| GESA-multiple (paper) | 353.0 |
| Unicorn-single (paper) | 345.9 |
| Unicorn-multiple (paper) | 345.8 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **1.11** (0.80) | **7.71** (4.00) | **63.40** (32.83) | **2.60** (1.76) | **563.10** (470.71) | **362.12** (434.43) |
| ARLGOS-v2 seed1 (ep 49) | ours, this harness | 1.06 (0.80) | 7.76 (3.97) | 64.70 (33.47) | 2.63 (1.78) | 557.33 (466.34) | 355.81 (430.14) |
| ARLGOS-v2 seed2 (ep 1249) | ours, this harness | 1.14 (0.84) | 7.65 (4.03) | 65.38 (34.23) | 2.57 (1.74) | 560.85 (473.06) | 360.19 (438.11) |
| ARLGOS-v2 seed3 (ep 1499) | ours, this harness | 1.15 (0.75) | 7.71 (3.99) | 60.12 (30.41) | 2.61 (1.76) | 571.14 (472.67) | 370.38 (434.96) |
| GESA-single | paper, Table IV | 1.19 (0.97) | 7.56 (3.77) | 68.62 (32.87) | 2.59 (0.83) | 573.55 (491.33) | 226.48 (367.96) |
| GESA-multiple | paper, Table IV | 0.92 (0.70) | 7.68 (3.59) | 65.43 (30.14) | 2.68 (0.86) | 578.38 (488.55) | 225.38 (361.85) |
| **Unicorn-single** | paper, Table IV | **0.78** (0.54) | **8.27** (3.38) | **31.15** (14.20) | **2.85** (0.91) | **540.97** (453.38) | **195.04** (317.21) |
| Unicorn-multiple | paper, Table IV | 0.76 (0.53) | 8.34 (3.34) | 28.77 (12.48) | 2.87 (0.91) | 537.70 (445.90) | 191.87 (314.06) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: arlgos_labpc_shenzhen_network_29_seed1 (checkpoint ep 49, val 0.8944), arlgos_labpc_shenzhen_network_29_seed2 (checkpoint ep 1249, val 1.0645), arlgos_labpc_shenzhen_network_29_seed3 (checkpoint ep 1499, val 1.0325)
