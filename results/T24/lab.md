# T24 lab-PC results (written by arlgos/t24_lab_report.py)

Lower queue is better. Each T24 run is compared with the default ARLGOS-v2 run of the SAME training seed.
Test = mean over test seeds 1000..1900 of the best-on-validation checkpoint (tested once).
Stopping rule (fixed in docs/T24.md 3.5): stop after 8 validations without a 1 % gain, never before episode 500.

## Grid 4x4: `graphln` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 0.113 | 0.119 | 0.144 | 0.125 | 0.031 |
| **test queue, graphln** | 0.105 | 0.098 | 0.117 | 0.107 | 0.019 |

**Change in mean test queue: -14.4 %** (better on 3 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 0.111 (299) | 0.117 (99) | 0.139 (849) |
| median after ep 500, default | 0.198 | 2.129 | 1.105 |
| worst after ep 500, default | 0.334 | 3.085 | 2.417 |
| stopping rule: episodes, default | 650 (same ckpt) | 500 (same ckpt) | 500 (best 0.147) |
| best (episode), graphln | 0.102 (349) | 0.098 (249) | 0.118 (799) |
| median after ep 500, graphln | 0.139 | 0.132 | 0.134 |
| worst after ep 500, graphln | 0.169 | 0.146 | 0.149 |
| stopping rule: episodes, graphln | 750 (same ckpt) | 650 (same ckpt) | 600 (best 0.120) |

| test metric (mean of seeds) | default | graphln |
|---|---|---|
| Queue (veh) | 0.125 | 0.107 |
| Speed (m/s) | 7.674 | 8.300 |
| Intersection delay (s) | 13.861 | 7.384 |
| Trip completion (veh/s) | 0.400 | 0.402 |
| Trip time (s) | 196.215 | 187.892 |
| Trip delay (s) | 84.541 | 76.154 |

Parameters: default 214914, graphln 38882. Training hours per seed (wall clock): default 22.3 / 28.9 / 27.0, graphln 27.6 / 27.6 / 27.6.

## Grid 4x4: `iqlsoft` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 0.113 | 0.119 | 0.144 | 0.125 | 0.031 |
| **test queue, iqlsoft** | 0.060 | 0.060 | 0.059 | 0.060 | 0.001 |

**Change in mean test queue: -52.3 %** (better on 3 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 0.111 (299) | 0.117 (99) | 0.139 (849) |
| median after ep 500, default | 0.198 | 2.129 | 1.105 |
| worst after ep 500, default | 0.334 | 3.085 | 2.417 |
| stopping rule: episodes, default | 650 (same ckpt) | 500 (same ckpt) | 500 (best 0.147) |
| best (episode), iqlsoft | 0.058 (99) | 0.059 (99) | 0.057 (99) |
| median after ep 500, iqlsoft | 0.065 | 0.064 | 0.064 |
| worst after ep 500, iqlsoft | 0.067 | 0.066 | 0.066 |
| stopping rule: episodes, iqlsoft | 500 (same ckpt) | 500 (same ckpt) | 500 (same ckpt) |

| test metric (mean of seeds) | default | iqlsoft |
|---|---|---|
| Queue (veh) | 0.125 | 0.060 |
| Speed (m/s) | 7.674 | 9.553 |
| Intersection delay (s) | 13.861 | 1.793 |
| Trip completion (veh/s) | 0.400 | 0.404 |
| Trip time (s) | 196.215 | 164.224 |
| Trip delay (s) | 84.541 | 52.429 |

Parameters: default 214914, iqlsoft 31873. Training hours per seed (wall clock): default 22.3 / 28.9 / 27.0, iqlsoft 10.5 / 10.5 / 10.5.

## Grid 5x5: `graphln` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 1.176 | 1.297 | 1.155 | 1.209 | 0.142 |
| **test queue, graphln** | 1.448 | 1.258 | 1.051 | 1.252 | 0.398 |

**Change in mean test queue: +3.5 %** (better on 2 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 1.157 (1499) | 1.281 (1449) | 1.095 (1449) |
| median after ep 500, default | 1.401 | 1.558 | 1.322 |
| worst after ep 500, default | 1.968 | 4.957 | 4.106 |
| stopping rule: episodes, default | 1000 (best 1.390) | 1500 (same ckpt) | 1500 (same ckpt) |
| best (episode), graphln | 1.357 (599) | 1.214 (1049) | 1.024 (999) |
| median after ep 500, graphln | 1.674 | 1.431 | 1.275 |
| worst after ep 500, graphln | 5.403 | 5.381 | 5.650 |
| stopping rule: episodes, graphln | 1000 (same ckpt) | 650 (best 1.846) | 650 (best 1.204) |

| test metric (mean of seeds) | default | graphln |
|---|---|---|
| Queue (veh) | 1.209 | 1.252 |
| Speed (m/s) | 3.052 | 3.339 |
| Intersection delay (s) | 232.757 | 234.857 |
| Trip completion (veh/s) | 0.613 | 0.582 |
| Trip time (s) | 321.948 | 337.892 |
| Trip delay (s) | 219.631 | 230.200 |

Parameters: default 202530, graphln 40034. Training hours per seed (wall clock): default 17.9 / 19.7 / 18.8, graphln 33.8 / 33.4 / 33.7.

## Grid 5x5: `iqlsoft` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 1.176 | 1.297 | 1.155 | 1.209 | 0.142 |
| **test queue, iqlsoft** | 2.405 | 1.997 | 2.317 | 2.240 | 0.409 |

**Change in mean test queue: +85.2 %** (better on 0 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 1.157 (1499) | 1.281 (1449) | 1.095 (1449) |
| median after ep 500, default | 1.401 | 1.558 | 1.322 |
| worst after ep 500, default | 1.968 | 4.957 | 4.106 |
| stopping rule: episodes, default | 1000 (best 1.390) | 1500 (same ckpt) | 1500 (same ckpt) |
| best (episode), iqlsoft | 1.614 (1449) | 1.700 (499) | 1.939 (1399) |
| median after ep 500, iqlsoft | 2.266 | 1.950 | 2.280 |
| worst after ep 500, iqlsoft | 2.663 | 2.346 | 2.707 |
| stopping rule: episodes, iqlsoft | 550 (best 2.067) | 900 (same ckpt) | 1500 (same ckpt) |

| test metric (mean of seeds) | default | iqlsoft |
|---|---|---|
| Queue (veh) | 1.209 | 2.240 |
| Speed (m/s) | 3.052 | 3.658 |
| Intersection delay (s) | 232.757 | 29.282 |
| Trip completion (veh/s) | 0.613 | 0.936 |
| Trip time (s) | 321.948 | 492.078 |
| Trip delay (s) | 219.631 | 387.213 |

Parameters: default 202530, iqlsoft 33025. Training hours per seed (wall clock): default 17.9 / 19.7 / 18.8, iqlsoft 14.3 / 14.3 / 14.3.

## Arterial 4x4: `iqlsoft` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 0.517 | 0.538 | 1.039 | 0.698 | 0.522 |
| **test queue, iqlsoft** | 1.088 | 1.169 | 1.023 | 1.093 | 0.147 |

**Change in mean test queue: +56.6 %** (better on 1 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 0.499 (1349) | 0.534 (999) | 1.021 (1299) |
| median after ep 500, default | 0.590 | 0.993 | 1.760 |
| worst after ep 500, default | 2.577 | 3.113 | 2.464 |
| stopping rule: episodes, default | 1500 (same ckpt) | 500 (best 1.577) | 500 (best 1.171) |
| best (episode), iqlsoft | 0.995 (249) | 1.074 (499) | 0.988 (449) |
| median after ep 500, iqlsoft | 1.224 | 1.169 | 1.159 |
| worst after ep 500, iqlsoft | 1.351 | 1.347 | 1.274 |
| stopping rule: episodes, iqlsoft | 650 (same ckpt) | 900 (same ckpt) | 750 (same ckpt) |

| test metric (mean of seeds) | default | iqlsoft |
|---|---|---|
| Queue (veh) | 0.698 | 1.093 |
| Speed (m/s) | 3.350 | 3.507 |
| Intersection delay (s) | 329.003 | 74.011 |
| Trip completion (veh/s) | 0.382 | 0.525 |
| Trip time (s) | 241.445 | 320.227 |
| Trip delay (s) | 159.558 | 234.890 |

Parameters: default 141186, iqlsoft 31873. Training hours per seed (wall clock): default 18.1 / 18.3 / 18.2, iqlsoft 13.4 / 13.3 / 13.3.

## Cologne8: `iqlmovesoft` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 0.175 | 0.186 | 0.192 | 0.184 | 0.017 |
| **test queue, iqlmovesoft** | 0.147 | 0.151 | 0.151 | 0.150 | 0.004 |

**Change in mean test queue: -18.7 %** (better on 3 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 0.182 (1449) | 0.194 (1449) | 0.192 (1199) |
| median after ep 500, default | 0.194 | 0.205 | 0.210 |
| worst after ep 500, default | 0.204 | 0.221 | 0.256 |
| stopping rule: episodes, default | 900 (best 0.189) | 1250 (best 0.199) | 850 (best 0.198) |
| best (episode), iqlmovesoft | 0.157 (149) | 0.154 (49) | 0.157 (349) |
| median after ep 500, iqlmovesoft | 0.170 | 0.169 | 0.170 |
| worst after ep 500, iqlmovesoft | 0.178 | 0.189 | 0.183 |
| stopping rule: episodes, iqlmovesoft | 550 (same ckpt) | 500 (same ckpt) | 500 (same ckpt) |

| test metric (mean of seeds) | default | iqlmovesoft |
|---|---|---|
| Queue (veh) | 0.184 | 0.150 |
| Speed (m/s) | 8.322 | 8.611 |
| Intersection delay (s) | 1.229 | 0.868 |
| Trip completion (veh/s) | 0.559 | 0.560 |
| Trip time (s) | 92.034 | 89.150 |
| Trip delay (s) | 26.580 | 23.711 |

Parameters: default 75138, iqlmovesoft 32033. Training hours per seed (wall clock): default 3.2 / 3.1 / 3.1, iqlmovesoft 1.5 / 1.5 / 1.5.

## Ingolstadt: `graphln` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 0.287 | 0.462 | 0.290 | 0.346 | 0.175 |
| **test queue, graphln** | 0.294 | 0.248 | 0.273 | 0.272 | 0.046 |

**Change in mean test queue: -21.5 %** (better on 2 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 0.278 (1399) | 0.392 (749) | 0.289 (549) |
| median after ep 500, default | 0.442 | 1.278 | 0.386 |
| worst after ep 500, default | 1.729 | 1.738 | 1.913 |
| stopping rule: episodes, default | 500 (best 0.479) | 1150 (same ckpt) | 950 (same ckpt) |
| best (episode), graphln | 0.280 (249) | 0.250 (1499) | 0.250 (649) |
| median after ep 500, graphln | 0.377 | 0.291 | 0.397 |
| worst after ep 500, graphln | 0.908 | 1.013 | 1.081 |
| stopping rule: episodes, graphln | 650 (same ckpt) | 500 (best 0.302) | 850 (same ckpt) |

| test metric (mean of seeds) | default | graphln |
|---|---|---|
| Queue (veh) | 0.346 | 0.272 |
| Speed (m/s) | 5.539 | 6.590 |
| Intersection delay (s) | 227.619 | 126.927 |
| Trip completion (veh/s) | 0.949 | 1.064 |
| Trip time (s) | 296.053 | 267.291 |
| Trip delay (s) | 150.000 | 121.586 |

Parameters: default 199842, graphln 39522. Training hours per seed (wall clock): default 29.1 / 33.9 / 26.5, graphln 24.1 / 23.4 / 23.1.

## Ingolstadt: `iqlsoft` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 0.287 | 0.462 | 0.290 | 0.346 | 0.175 |
| **test queue, iqlsoft** | 0.250 | 0.237 | 0.319 | 0.269 | 0.082 |

**Change in mean test queue: -22.3 %** (better on 2 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 0.278 (1399) | 0.392 (749) | 0.289 (549) |
| median after ep 500, default | 0.442 | 1.278 | 0.386 |
| worst after ep 500, default | 1.729 | 1.738 | 1.913 |
| stopping rule: episodes, default | 500 (best 0.479) | 1150 (same ckpt) | 950 (same ckpt) |
| best (episode), iqlsoft | 0.192 (799) | 0.184 (499) | 0.199 (1299) |
| median after ep 500, iqlsoft | 0.270 | 0.276 | 0.298 |
| worst after ep 500, iqlsoft | 0.431 | 0.436 | 0.509 |
| stopping rule: episodes, iqlsoft | 1200 (same ckpt) | 900 (same ckpt) | 1100 (best 0.210) |

| test metric (mean of seeds) | default | iqlsoft |
|---|---|---|
| Queue (veh) | 0.346 | 0.269 |
| Speed (m/s) | 5.539 | 7.114 |
| Intersection delay (s) | 227.619 | 208.886 |
| Trip completion (veh/s) | 0.949 | 1.049 |
| Trip time (s) | 296.053 | 231.525 |
| Trip delay (s) | 150.000 | 85.549 |

Parameters: default 199842, iqlsoft 32513. Training hours per seed (wall clock): default 29.1 / 33.9 / 26.5, iqlsoft 7.2 / 7.1 / 7.2.

## Monaco: `graphlnmove` vs default

| | seed 1 | seed 2 | seed 3 | mean | spread (max-min) |
|---|---|---|---|---|---|
| **test queue, default** | 1.160 | 0.919 | 0.610 | 0.896 | 0.550 |
| **test queue, graphlnmove** | 0.757 | 0.619 | 0.589 | 0.655 | 0.168 |

**Change in mean test queue: -26.9 %** (better on 3 of 3 seeds)

| validation | seed 1 | seed 2 | seed 3 |
|---|---|---|---|
| best (episode), default | 1.113 (1499) | 0.909 (1399) | 0.591 (1499) |
| median after ep 500, default | 1.632 | 1.186 | 0.746 |
| worst after ep 500, default | 2.458 | 2.375 | 1.085 |
| stopping rule: episodes, default | 500 (best 1.861) | 750 (best 1.706) | 1500 (same ckpt) |
| best (episode), graphlnmove | 0.739 (1199) | 0.615 (1099) | 0.549 (1499) |
| median after ep 500, graphlnmove | 1.122 | 0.974 | 0.884 |
| worst after ep 500, graphlnmove | 1.455 | 1.792 | 1.642 |
| stopping rule: episodes, graphlnmove | 850 (best 1.081) | 750 (best 1.044) | 1500 (same ckpt) |

| test metric (mean of seeds) | default | graphlnmove |
|---|---|---|
| Queue (veh) | 0.896 | 0.655 |
| Speed (m/s) | 1.124 | 2.469 |
| Intersection delay (s) | 103.053 | 75.195 |
| Trip completion (veh/s) | 0.187 | 0.322 |
| Trip time (s) | 650.351 | 413.710 |
| Trip delay (s) | 577.946 | 344.310 |

Parameters: default 183042, graphlnmove 41602. Training hours per seed (wall clock): default 18.3 / 18.1 / 16.7, graphlnmove 21.8 / 21.6 / 21.6.

