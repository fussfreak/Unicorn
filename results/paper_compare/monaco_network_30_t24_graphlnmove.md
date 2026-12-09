# ARLGOS-v2 vs the Unicorn paper: Monaco (`monaco_network_30`)

**Queue length (primary): ARLGOS-v2 0.655 vs the paper's Unicorn 0.74: +11.5 %. Interval test: better. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table II, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 0.655 | [0.599, 0.711] | 0.74 | +11.5 % | better | no non-RL rows |
| Speed (m/s) (higher is better) | 2.469 | [2.395, 2.542] | 2.97 | -16.9 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 75.195 | [71.775, 78.616] | 112.54 | +33.2 % | better | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 0.322 | [0.312, 0.333] | 0.35 | -7.9 % | worse | no non-RL rows |
| Trip time (s) (lower is better) | 416.045 | [390.899, 436.521] | 341.16 | -22.0 % | worse | no non-RL rows |
| Trip delay (s) (lower is better) | 346.678 | [321.804, 366.815] | 222.39 | -55.9 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 69.4 |
| Fixed-Time (paper) | 186.6 |
| Greedy (paper) | 152.3 |
| Max-Pressure (paper) | 152.8 |
| IQLD (paper) | 119.7 |
| IA2C (paper) | 120.5 |
| MA2C (paper) | 175.8 |
| AttendLight (paper) | 138.4 |
| HeteroLight (paper) | 131.8 |
| Unicorn (paper) | 118.8 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **0.65** (0.41) | **2.47** (2.52) | **75.20** (48.57) | **0.32** (0.56) | **416.04** (476.04) | **346.68** (474.61) |
| ARLGOS-v2 seed1 (ep 1199) | ours, this harness | 0.76 (0.54) | 2.87 (3.43) | 84.09 (58.02) | 0.28 (0.53) | 372.27 (499.70) | 302.19 (496.70) |
| ARLGOS-v2 seed2 (ep 1099) | ours, this harness | 0.62 (0.31) | 1.95 (1.41) | 71.35 (40.70) | 0.33 (0.57) | 450.76 (447.43) | 382.01 (447.00) |
| ARLGOS-v2 seed3 (ep 1499) | ours, this harness | 0.59 (0.31) | 2.58 (2.22) | 70.15 (43.99) | 0.36 (0.59) | 419.05 (479.40) | 349.68 (478.29) |
| Fixed-Time | paper, Table II | 2.09 (1.25) | 1.69 (1.83) | 66.41 (53.36) | 0.26 (0.24) | 652.17 (531.78) | 465.60 (484.56) |
| Greedy | paper, Table II | 2.08 (1.40) | 2.41 (3.04) | 87.82 (63.38) | 0.20 (0.21) | 529.68 (615.31) | 377.37 (577.15) |
| Max-Pressure | paper, Table II | 2.01 (1.33) | 2.42 (3.01) | 85.71 (61.90) | 0.21 (0.21) | 545.64 (608.07) | 392.80 (571.18) |
| IQLD | paper, Table II | 1.97 (1.16) | 0.81 (1.09) | 137.34 (48.19) | 0.11 (0.14) | 640.61 (743.76) | 520.90 (714.63) |
| IA2C | paper, Table II | 1.88 (1.12) | 2.14 (2.76) | 86.80 (48.27) | 0.22 (0.20) | 482.28 (555.51) | 361.73 (527.91) |
| MA2C | paper, Table II | 1.54 (0.78) | 1.60 (1.45) | 53.34 (28.88) | 0.28 (0.20) | 632.63 (505.03) | 456.80 (462.69) |
| AttendLight | paper, Table II | 1.46 (1.05) | 3.38 (3.58) | 69.41 (56.94) | 0.37 (0.25) | 484.66 (503.37) | 346.26 (475.15) |
| HeteroLight | paper, Table II | 1.22 (0.76) | 3.45 (3.84) | 102.56 (73.40) | 0.34 (0.23) | 383.87 (483.26) | 252.11 (459.32) |
| **Unicorn** | paper, Table II | **0.74** (0.37) | **2.97** (3.21) | **112.54** (67.46) | **0.35** (0.24) | **341.16** (489.55) | **222.39** (465.94) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: t24_graphlnmove_monaco_network_30_seed1 (checkpoint ep 1199, val 0.7389), t24_graphlnmove_monaco_network_30_seed2 (checkpoint ep 1099, val 0.6149), t24_graphlnmove_monaco_network_30_seed3 (checkpoint ep 1499, val 0.5492)
