# ARLGOS-v2 vs the Unicorn paper: Grid 4x4 (`grid_network_4_4`)

**Queue length (primary): ARLGOS-v2 0.125 vs the paper's Unicorn-single 0.06: -108.4 %. Interval test: worse. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table III, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn-single

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn-single | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 0.125 | [0.124, 0.126] | 0.06 | -108.4 % | worse | no non-RL rows |
| Speed (m/s) (higher is better) | 7.674 | [7.642, 7.706] | 9.32 | -17.7 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 13.861 | [12.684, 15.037] | 1.39 | -897.2 % | worse | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 0.400 | [0.400, 0.401] | 0.40 | +0.0 % | within noise | no non-RL rows |
| Trip time (s) (lower is better) | 196.197 | [195.629, 196.801] | 165.38 | -18.6 % | worse | no non-RL rows |
| Trip delay (s) (lower is better) | 84.523 | [84.052, 85.031] | 26.03 | -224.7 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 111.7 |
| IDQN (paper) | 135.9 |
| IPPO (paper) | 136.7 |
| FMA2C (paper) | 143.6 |
| CoLight (paper) | 138.6 |
| MPLight (paper) | 139.6 |
| GESA-single (paper) | 137.7 |
| GESA-multiple (paper) | 137.2 |
| Unicorn-single (paper) | 139.3 |
| Unicorn-multiple (paper) | 139.6 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **0.13** (0.07) | **7.67** (1.29) | **13.86** (13.15) | **0.40** (0.74) | **196.20** (88.03) | **84.52** (67.18) |
| ARLGOS-v2 seed1 (ep 299) | ours, this harness | 0.11 (0.06) | 7.89 (1.23) | 14.36 (8.17) | 0.40 (0.73) | 189.59 (85.34) | 77.91 (65.26) |
| ARLGOS-v2 seed2 (ep 99) | ours, this harness | 0.12 (0.08) | 7.92 (1.21) | 4.54 (1.83) | 0.40 (0.74) | 194.62 (75.88) | 82.91 (46.54) |
| ARLGOS-v2 seed3 (ep 849) | ours, this harness | 0.14 (0.06) | 7.22 (1.32) | 22.68 (16.84) | 0.40 (0.74) | 204.43 (100.57) | 92.80 (83.77) |
| IDQN | paper, Table III | 0.10 (0.06) | 9.06 (1.15) | 11.50 (12.28) | 0.41 (0.39) | 178.25 (162.20) | 42.37 (156.08) |
| IPPO | paper, Table III | 0.06 (0.05) | 9.44 (0.78) | 1.69 (0.67) | 0.42 (0.36) | 164.30 (56.60) | 27.57 (23.11) |
| FMA2C | paper, Table III | 0.31 (0.20) | 5.53 (0.81) | 21.74 (5.36) | 0.41 (0.36) | 284.58 (151.57) | 140.95 (118.08) |
| CoLight | paper, Table III | 0.07 (0.05) | 9.03 (0.83) | 1.68 (0.83) | 0.42 (0.39) | 170.41 (59.50) | 31.80 (23.62) |
| MPLight | paper, Table III | 0.08 (0.07) | 8.74 (0.92) | 2.12 (1.06) | 0.42 (0.42) | 177.01 (63.39) | 37.42 (27.57) |
| GESA-single | paper, Table III | 0.07 (0.07) | 9.29 (0.96) | 2.91 (2.55) | 0.42 (0.40) | 169.27 (64.99) | 31.61 (37.31) |
| GESA-multiple | paper, Table III | 0.06 (0.05) | 9.58 (0.91) | 1.41 (1.00) | 0.42 (0.41) | 162.62 (57.26) | 25.37 (23.28) |
| **Unicorn-single** | paper, Table III | **0.06** (0.05) | **9.32** (1.05) | **1.39** (0.86) | **0.40** (0.43) | **165.38** (58.16) | **26.03** (21.97) |
| Unicorn-multiple | paper, Table III | 0.07 (0.06) | 9.11 (1.05) | 1.96 (1.15) | 0.40 (0.42) | 169.72 (60.97) | 30.13 (26.64) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: arlgos_labpc_grid_network_4_4_seed1 (checkpoint ep 299, val 0.1113), arlgos_labpc_grid_network_4_4_seed2 (checkpoint ep 99, val 0.1173), arlgos_labpc_grid_network_4_4_seed3 (checkpoint ep 849, val 0.1386)
