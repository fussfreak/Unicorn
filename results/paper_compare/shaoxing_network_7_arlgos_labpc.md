# ARLGOS-v2 vs the Unicorn paper: Fenglin (`shaoxing_network_7`)

**Queue length (primary): ARLGOS-v2 0.373 vs the paper's Unicorn-single 0.37: -0.8 %. Interval test: within noise. Within 10 % (the G4 "match" rule): yes, a match.**

Positive % = ARLGOS-v2 better. ARLGOS-v2: 3 training seed(s), each run's best-on-validation checkpoint, greedy, on test seeds 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900. Paper: Table IV, arXiv 2503.11488 v2 (HTML), Tables II-IV; v1 identical apart from CoLight rows.

## ARLGOS-v2 vs Unicorn-single

| Metric | ARLGOS-v2 | 95 % interval (mean over test seeds) | Paper Unicorn-single | ARLGOS-v2 better by | Verdict | Harness check |
|---|---|---|---|---|---|---|
| Queue length (veh) (lower is better) | 0.373 | [0.370, 0.376] | 0.37 | -0.8 % | within noise | ok |
| Speed (m/s) (higher is better) | 4.146 | [4.129, 4.163] | 3.54 | +17.1 % | better | suspect: Fixed-Time, Greedy, Max-Pressure (ours) also beats the paper |
| Intersection delay (s) (lower is better) | 14.049 | [13.545, 14.554] | 20.58 | +31.7 % | better | suspect: Fixed-Time (ours) also beats the paper |
| Trip completion (veh/s) (higher is better) | 1.211 | [1.210, 1.212] | 1.20 | +0.9 % | better | ok |
| Trip time (s) (lower is better) | 228.035 | [226.590, 229.474] | 233.45 | +2.3 % | better | suspect: Greedy, Max-Pressure (ours) also beats the paper |
| Trip delay (s) (lower is better) | 129.542 | [128.082, 130.998] | 104.55 | -23.9 % | worse | ok |

## Is this harness the paper's harness? (check added after the first results)

Trip time minus trip delay is how long the average finished trip would take with no delay at all. No controller can change it, so within one simulator setup it should be about the same in every row. A clear gap between our rows and the paper's means the two setups differ (SUMO version, vehicle or route settings), and then speed, trip time and trip delay cannot be compared with the PDF.

| Row | Trip time - trip delay (s) |
|---|---|
| ARLGOS-v2 (ours) | 98.5 |
| Fixed-Time (ours) | 97.5 |
| Greedy (ours) | 98.2 |
| Max-Pressure (ours) | 98.2 |
| GESA-single (paper) | 137.4 |
| GESA-multiple (paper) | 137.1 |
| Unicorn-single (paper) | 128.9 |
| Unicorn-multiple (paper) | 129.4 |

"Harness check: suspect" in the first table = one of our own non-learning controllers already beats the paper's Unicorn on that metric, which points to a harness difference rather than a real gain.

## Every row in the paper's format: pooled mean (std)

| Row | Source | Queue length (veh) | Speed (m/s) | Intersection delay (s) | Trip completion (veh/s) | Trip time (s) | Trip delay (s) |
|---|---|---|---|---|---|---|---|
| **ARLGOS-v2 (3 seeds pooled)** | ours, this harness | **0.37** (0.10) | **4.15** (1.46) | **14.05** (6.98) | **1.21** (1.14) | **228.03** (387.03) | **129.54** (342.22) |
| ARLGOS-v2 seed1 (ep 699) | ours, this harness | 0.37 (0.10) | 4.16 (1.46) | 13.58 (6.65) | 1.21 (1.13) | 226.72 (385.49) | 128.21 (340.23) |
| ARLGOS-v2 seed2 (ep 1349) | ours, this harness | 0.37 (0.10) | 4.13 (1.46) | 14.99 (7.41) | 1.21 (1.13) | 227.76 (388.50) | 129.33 (344.05) |
| ARLGOS-v2 seed3 (ep 249) | ours, this harness | 0.38 (0.10) | 4.15 (1.45) | 13.58 (6.75) | 1.21 (1.14) | 229.61 (387.11) | 131.08 (342.39) |
| Fixed-Time | ours, same harness and seeds | 0.73 (0.22) | 3.75 (1.46) | 14.10 (6.60) | 1.19 (1.15) | 264.52 (391.87) | 167.02 (343.68) |
| Greedy | ours, same harness and seeds | 0.51 (0.14) | 4.01 (1.59) | 32.67 (33.33) | 1.19 (1.12) | 231.42 (387.07) | 133.24 (343.26) |
| Max-Pressure | ours, same harness and seeds | 0.51 (0.14) | 4.01 (1.59) | 32.67 (33.34) | 1.19 (1.12) | 231.16 (386.69) | 133.00 (342.84) |
| GESA-single | paper, Table IV | 0.77 (0.28) | 3.76 (1.60) | 57.88 (21.72) | 1.23 (0.66) | 255.55 (391.00) | 118.14 (289.99) |
| GESA-multiple | paper, Table IV | 0.85 (0.34) | 3.91 (1.58) | 57.91 (22.95) | 1.24 (0.64) | 249.42 (381.99) | 112.36 (281.71) |
| **Unicorn-single** | paper, Table IV | **0.37** (0.08) | **3.54** (1.54) | **20.58** (6.32) | **1.20** (0.64) | **233.45** (417.07) | **104.55** (322.79) |
| Unicorn-multiple | paper, Table IV | 0.37 (0.09) | 3.56 (1.55) | 20.74 (6.98) | 1.20 (0.63) | 232.14 (408.46) | 102.72 (312.12) |

## Rule and limits (fixed before the test results)

* "better" / "worse": the paper's mean lies outside ARLGOS-v2's 95 % interval over the 10 test seeds (each averaged over training seeds); otherwise "within noise". "Match" (queue) = within 10 %.
* The PDF has no per-seed numbers, so there is no p-value against it, and its values are rounded to 2 decimals (a queue of 0.37 can be 0.365-0.375).
* The paper does not state its SUMO version, its number of training runs, or whether test actions are sampled; ARLGOS-v2 is tested greedily on SUMO 1.28. On Cologne8 SUMO 1.16 vs 1.28 moved every metric by less than 5 % (T3).
* The paper's rows are not rerun here; the supervisor's Unicorn rerun replaces them when it exists.

Runs: arlgos_labpc_shaoxing_network_7_seed1 (checkpoint ep 699, val 0.3863), arlgos_labpc_shaoxing_network_7_seed2 (checkpoint ep 1349, val 0.3833), arlgos_labpc_shaoxing_network_7_seed3 (checkpoint ep 249, val 0.3854)
