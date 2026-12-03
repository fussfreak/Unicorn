# ARLGOS-v2 vs the Unicorn paper: Arterial 4x4 (`arterial_network_4_4`)

**Queue length (primary): ARLGOS-v2 0.698 vs the paper's Unicorn-single 0.80: +12.7 %. Interval test: better. Within 10 % (the G4 "match" rule): no.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table III, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn-single

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn-single | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 0.698 | [0.691, 0.705] | 0.80 | +12.7 % | better | no non-RL rows |
| Speed (m/s) (higher is better) | 3.350 | [3.321, 3.379] | 4.21 | -20.4 % | worse | no non-RL rows |
| Intersection delay (s) (lower is better) | 329.003 | [320.394, 337.613] | 57.44 | -472.8 % | worse | no non-RL rows |
| Trip completion (veh/s) (higher is better) | 0.382 | [0.379, 0.385] | 0.54 | -29.3 % | worse | no non-RL rows |
| Trip time (s) (lower is better) | 252.680 | [240.050, 242.841] | 263.95 | +4.3 % | better | no non-RL rows |
| Trip delay (s) (lower is better) | 170.290 | [158.114, 161.001] | 112.93 | -50.8 % | worse | no non-RL rows |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 82.4 |
| IDQN (paper) | 165.6 |
| IPPO (paper) | 164.3 |
| FMA2C (paper) | 201.7 |
| CoLight (paper) | 182.1 |
| MPLight (paper) | 203.2 |
| GESA-single (paper) | 132.6 |
| GESA-multiple (paper) | 181.5 |
| Unicorn-single (paper) | 151.0 |
| Unicorn-multiple (paper) | 147.6 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **0.70** (0.40) | **3.35** (1.12) | **329.00** (372.99) | **0.38** (0.60) | **252.68** (196.25) | **170.29** (193.94) |
| ARLGOS-v2 seed1 (ep 1349) | ours, this harness | 0.52 (0.20) | 4.00 (1.04) | 348.54 (299.24) | 0.42 (0.62) | 187.02 (72.42) | 105.33 (71.57) |
| ARLGOS-v2 seed2 (ep 999) | ours, this harness | 0.54 (0.16) | 3.00 (1.10) | 600.10 (410.58) | 0.26 (0.48) | 187.70 (206.07) | 108.65 (205.62) |
| ARLGOS-v2 seed3 (ep 1299) | ours, this harness | 1.04 (0.49) | 3.05 (0.92) | 38.37 (30.27) | 0.46 (0.67) | 349.57 (225.61) | 264.64 (222.91) |
| IDQN | paper, Table III | 2.34 (1.35) | 2.11 (2.04) | 125.30 (95.75) | 0.34 (0.29) | 659.41 (791.90) | 493.84 (795.88) |
| IPPO | paper, Table III | 4.06 (2.00) | 1.07 (1.87) | 253.08 (166.95) | 0.11 (0.16) | 1653.15 (1091.73) | 1488.89 (1112.30) |
| FMA2C | paper, Table III | 3.31 (1.50) | 1.09 (0.87) | 55.82 (15.34) | 0.23 (0.19) | 1040.52 (571.78) | 838.83 (502.98) |
| CoLight | paper, Table III | 1.12 (0.55) | 3.21 (1.52) | 29.56 (15.34) | 0.53 (0.31) | 370.66 (327.93) | 188.58 (297.85) |
| MPLight | paper, Table III | 1.61 (0.70) | 2.38 (0.64) | 24.00 (7.39) | 0.52 (0.33) | 465.77 (237.69) | 262.53 (197.70) |
| GESA-single | paper, Table III | 2.48 (1.53) | 1.64 (1.40) | 212.84 (127.29) | 0.23 (0.22) | 270.64 (337.10) | 137.99 (327.14) |
| GESA-multiple | paper, Table III | 1.46 (0.71) | 2.85 (1.65) | 114.17 (74.56) | 0.45 (0.25) | 415.27 (454.05) | 233.72 (438.79) |
| **Unicorn-single** | paper, Table III | **0.80** (0.40) | **4.21** (1.66) | **57.44** (39.57) | **0.54** (0.29) | **263.95** (308.39) | **112.93** (294.57) |
| Unicorn-multiple | paper, Table III | 0.97 (0.45) | 3.72 (1.65) | 74.24 (44.46) | 0.51 (0.29) | 246.09 (290.10) | 98.49 (276.11) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: arlgos_labpc_arterial_network_4_4_seed1 (checkpoint ep 1349, val 0.4986), arlgos_labpc_arterial_network_4_4_seed2 (checkpoint ep 999, val 0.5342), arlgos_labpc_arterial_network_4_4_seed3 (checkpoint ep 1299, val 1.0206)
