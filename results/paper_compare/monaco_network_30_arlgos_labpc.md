# ARLGOS-v2 vs the Unicorn paper: Monaco (`monaco_network_30`)

**Queue length (primary): ARLGOS-v2 0.896 vs the paper's Unicorn 0.74: -21.1 %. Interval test: worse. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table II, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 0.896 | [0.872, 0.921] | 0.74 | -21.1 % | worse | no non-RL rows |
| Speed (m/s) (higher is better) | 1.124 | [1.080, 1.168] | 2.97 | -62.2 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 103.053 | [101.067, 105.039] | 112.54 | +8.4 % | better | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 0.187 | [0.179, 0.196] | 0.35 | -46.4 % | worse | no non-RL rows |
| Trip time (s) (lower is better) | 493.883 | [627.992, 672.710] | 341.16 | -44.8 % | worse | no non-RL rows |
| Trip delay (s) (lower is better) | 424.345 | [555.827, 600.064] | 222.39 | -90.8 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 69.5 |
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
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **0.90** (0.49) | **1.12** (1.27) | **103.05** (43.34) | **0.19** (0.45) | **493.88** (574.82) | **424.34** (569.79) |
| ARLGOS-v2 seed1 (ep 1499) | ours, this harness | 1.16 (0.55) | 0.62 (1.19) | 118.14 (43.50) | 0.07 (0.26) | 1018.20 (809.20) | 940.54 (808.50) |
| ARLGOS-v2 seed2 (ep 1399) | ours, this harness | 0.92 (0.41) | 0.88 (1.09) | 112.33 (42.11) | 0.16 (0.40) | 588.31 (618.13) | 514.91 (611.63) |
| ARLGOS-v2 seed3 (ep 1499) | ours, this harness | 0.61 (0.31) | 1.87 (1.18) | 78.70 (32.60) | 0.33 (0.57) | 337.19 (386.73) | 271.23 (383.58) |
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

Runs: arlgos_labpc_monaco_network_30_seed1 (checkpoint ep 1499, val 1.1133), arlgos_labpc_monaco_network_30_seed2 (checkpoint ep 1399, val 0.9088), arlgos_labpc_monaco_network_30_seed3 (checkpoint ep 1499, val 0.5909)
