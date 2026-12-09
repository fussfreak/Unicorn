# ARLGOS-v2 vs the Unicorn paper: Ingolstadt (`ingolstadt_network_21`)

**Queue length (primary): ARLGOS-v2 0.272 vs the paper's Unicorn-single 0.20: -35.8 %. Interval test: worse. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table III, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn-single

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn-single | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 0.272 | [0.242, 0.301] | 0.20 | -35.8 % | worse | no non-RL rows |
| Speed (m/s) (higher is better) | 6.590 | [6.375, 6.804] | 7.17 | -8.1 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 126.927 | [99.977, 153.876] | 21.00 | -504.4 % | worse | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 1.064 | [1.047, 1.082] | 1.08 | -1.4 % | within noise | no non-RL rows |
| Trip time (s) (lower is better) | 267.199 | [262.199, 272.382] | 252.91 | -5.6 % | worse | no non-RL rows |
| Trip delay (s) (lower is better) | 121.503 | [117.344, 125.828] | 65.84 | -84.5 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 145.7 |
| IDQN (paper) | 209.5 |
| IPPO (paper) | 199.3 |
| FMA2C (paper) | 209.8 |
| CoLight (paper) | 186.4 |
| MPLight (paper) | 207.6 |
| GESA-single (paper) | 223.6 |
| GESA-multiple (paper) | 188.6 |
| Unicorn-single (paper) | 187.1 |
| Unicorn-multiple (paper) | 187.1 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **0.27** (0.11) | **6.59** (1.37) | **126.93** (149.30) | **1.06** (1.08) | **267.20** (179.99) | **121.50** (157.91) |
| ARLGOS-v2 seed1 (ep 249) | ours, this harness | 0.29 (0.13) | 6.66 (1.23) | 139.15 (157.71) | 1.08 (1.08) | 263.55 (165.76) | 117.90 (142.95) |
| ARLGOS-v2 seed2 (ep 1499) | ours, this harness | 0.25 (0.08) | 6.41 (1.27) | 194.63 (157.24) | 1.08 (1.06) | 268.10 (196.61) | 121.24 (177.08) |
| ARLGOS-v2 seed3 (ep 649) | ours, this harness | 0.27 (0.11) | 6.70 (1.58) | 47.00 (78.45) | 1.04 (1.08) | 270.05 (175.96) | 125.53 (151.26) |
| IDQN | paper, Table III | 0.37 (0.09) | 5.45 (0.83) | 48.49 (19.00) | 1.06 (0.49) | 380.30 (538.60) | 170.77 (520.62) |
| IPPO | paper, Table III | 1.48 (0.60) | 2.65 (1.95) | 108.82 (43.65) | 0.62 (0.33) | 931.60 (937.90) | 732.29 (919.47) |
| FMA2C | paper, Table III | 0.77 (0.20) | 4.93 (0.72) | 17.55 (5.10) | 1.05 (0.46) | 396.89 (275.15) | 187.06 (207.61) |
| CoLight | paper, Table III | 0.45 (0.18) | 5.41 (1.79) | 45.20 (22.64) | 0.99 (0.45) | 381.20 (438.26) | 194.84 (410.22) |
| MPLight | paper, Table III | 1.63 (0.50) | 2.22 (1.04) | 93.99 (26.55) | 0.57 (0.32) | 882.31 (858.22) | 674.73 (838.57) |
| GESA-single | paper, Table III | 1.15 (0.43) | 2.29 (1.32) | 187.24 (81.44) | 0.58 (0.40) | 587.41 (597.63) | 363.79 (552.99) |
| GESA-multiple | paper, Table III | 0.09 (0.04) | 5.96 (1.27) | 61.41 (45.83) | 1.02 (0.58) | 283.56 (228.15) | 94.93 (198.87) |
| **Unicorn-single** | paper, Table III | **0.20** (0.07) | **7.17** (1.47) | **21.00** (14.05) | **1.08** (0.47) | **252.91** (194.46) | **65.84** (154.93) |
| Unicorn-multiple | paper, Table III | 0.19 (0.06) | 7.50 (0.91) | 23.09 (11.33) | 1.11 (0.48) | 247.01 (210.70) | 59.93 (182.77) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: t24_graphln_ingolstadt_network_21_seed1 (checkpoint ep 249, val 0.2803), t24_graphln_ingolstadt_network_21_seed2 (checkpoint ep 1499, val 0.2503), t24_graphln_ingolstadt_network_21_seed3 (checkpoint ep 649, val 0.2502)
