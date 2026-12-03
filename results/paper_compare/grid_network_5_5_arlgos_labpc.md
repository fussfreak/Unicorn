# ARLGOS-v2 vs the Unicorn paper: Grid 5x5 (`grid_network_5_5`)

**Queue length (primary): ARLGOS-v2 1.209 vs the paper's Unicorn 0.95: -27.3 %. Interval test: worse. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table II, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 1.209 | [1.164, 1.255] | 0.95 | -27.3 % | worse | no non-RL rows |
| Speed (m/s) (higher is better) | 3.052 | [2.961, 3.142] | 5.01 | -39.1 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 232.757 | [220.270, 245.245] | 11.66 | -1896.2 % | worse | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 0.613 | [0.599, 0.627] | 1.03 | -40.5 % | worse | no non-RL rows |
| Trip time (s) (lower is better) | 323.210 | [313.950, 329.947] | 321.34 | -0.6 % | within noise | no non-RL rows |
| Trip delay (s) (lower is better) | 221.066 | [211.709, 227.554] | 137.02 | -61.3 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 102.1 |
| Fixed-Time (paper) | 245.7 |
| Greedy (paper) | 283.4 |
| Max-Pressure (paper) | 302.0 |
| IQLD (paper) | 207.2 |
| IA2C (paper) | 214.2 |
| MA2C (paper) | 211.4 |
| AttendLight (paper) | 211.5 |
| HeteroLight (paper) | 214.6 |
| Unicorn (paper) | 184.3 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **1.21** (0.46) | **3.05** (1.63) | **232.76** (221.49) | **0.61** (0.79) | **323.21** (290.89) | **221.07** (283.89) |
| ARLGOS-v2 seed1 (ep 1499) | ours, this harness | 1.18 (0.39) | 2.58 (1.32) | 358.72 (291.26) | 0.54 (0.76) | 286.43 (225.85) | 181.96 (213.10) |
| ARLGOS-v2 seed2 (ep 1449) | ours, this harness | 1.30 (0.47) | 2.90 (1.36) | 189.78 (153.88) | 0.62 (0.81) | 357.23 (360.31) | 255.96 (350.81) |
| ARLGOS-v2 seed3 (ep 1449) | ours, this harness | 1.15 (0.51) | 3.68 (1.93) | 149.77 (118.61) | 0.68 (0.81) | 321.05 (260.13) | 219.93 (259.18) |
| Fixed-Time | paper, Table II | 3.16 (1.57) | 2.03 (1.56) | 29.34 (17.65) | 0.62 (0.54) | 657.67 (551.72) | 411.95 (428.68) |
| Greedy | paper, Table II | 2.65 (1.72) | 3.27 (2.42) | 42.09 (38.05) | 0.86 (0.41) | 546.96 (429.35) | 263.59 (325.64) |
| Max-Pressure | paper, Table II | 2.79 (1.76) | 2.93 (2.19) | 39.17 (37.50) | 0.82 (0.42) | 572.43 (404.92) | 270.41 (292.18) |
| IQLD | paper, Table II | 3.51 (2.24) | 2.36 (2.12) | 95.92 (74.70) | 0.58 (0.39) | 492.71 (439.87) | 285.46 (368.77) |
| IA2C | paper, Table II | 3.94 (2.29) | 1.52 (1.09) | 81.49 (48.96) | 0.40 (0.26) | 760.47 (510.71) | 546.28 (446.36) |
| MA2C | paper, Table II | 2.83 (1.49) | 2.14 (1.06) | 38.44 (23.92) | 0.65 (0.38) | 595.30 (432.10) | 383.86 (346.76) |
| AttendLight | paper, Table II | 3.37 (2.71) | 3.22 (2.55) | 62.89 (46.97) | 0.85 (0.37) | 569.80 (491.76) | 358.32 (426.50) |
| HeteroLight | paper, Table II | 1.57 (1.18) | 4.55 (2.29) | 22.18 (16.94) | 1.03 (0.49) | 443.30 (351.48) | 228.67 (283.31) |
| **Unicorn** | paper, Table II | **0.95** (0.78) | **5.01** (2.34) | **11.66** (7.64) | **1.03** (0.64) | **321.34** (255.23) | **137.02** (197.18) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: arlgos_labpc_grid_network_5_5_seed1 (checkpoint ep 1499, val 1.1574), arlgos_labpc_grid_network_5_5_seed2 (checkpoint ep 1449, val 1.2814), arlgos_labpc_grid_network_5_5_seed3 (checkpoint ep 1449, val 1.0949)
