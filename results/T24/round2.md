# T24 round 2: learning-rule stabilisers, paired laptop probes

Written by `arlgos/t24_round2_report.py`. Validation seeds 5042-5046 only (lower queue is better).
`val` = the deployed weights (the averaged weights when `--ema` is on); `online` = the online
weights of the same run (`--val_online`), i.e. the soft target alone. Loss = mean Huber TD loss
per training episode: a loss that keeps growing means the Q-values diverge.

## Grid 4x4 seed 3, default model: does the learning rule alone stop the collapse?

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_default_grid_network_4_4_seed3` | default | 214914 | 100 | 49: 1.510 / 99: 1.919 | - | 1.5102 (ep 49) | - | 88.6 | 88.6 |
| `t24p_tauema_grid_network_4_4_seed3` | --target_tau 0.0025 --ema 0.001 | 214914 | 100 | 49: 0.120 / 99: 0.092 | 49: 0.111 / 99: 0.092 | 0.0924 (ep 99) | 0.0925 (ep 99) | 0.0257 | 0.00665 |
Paired, same episode budget (validations up to episode 99): best 1.5102 vs 0.0924 (-93.9 %).
Context only (lab PC, another machine, default model, same seed): best 0.1468 up to episode 99; whole 1500-episode run: best 0.1386, last validation 0.3972.

## Grid 4x4 seed 3, light mixer + LayerNorm: do the stabilisers add anything?

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_graphln_grid_network_4_4_seed3` | --mixer graph --norm layer | 38882 | 128 | 24: 0.296 / 49: 0.168 / 74: 0.177 / 99: 0.140 / 124: 0.106 | - | 0.1063 (ep 124) | - | 0.0577 | 0.000754 |
| `t24p_graphlntauema_grid_network_4_4_seed3` (running) | --mixer graph --norm layer --target_tau 0.0025 --ema 0.001 | 38882 | 19 | - | - | - | - | 0.0585 | 0.00119 |

## Cologne8 seed 1, light mixer + movement head: no harm on a stable network?

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_graphmove_cologne_network_8_seed1` | --mixer graph --phase_head movement | 38402 | 500 | 49: 0.206 / 99: 0.182 / 149: 0.171 / 199: 0.194 / 249: 0.201 / 299: 0.184 / 349: 0.173 / 399: 0.190 / 449: 0.183 / 499: 0.218 | - | 0.1708 (ep 149) | - | 0.00808 | 0.00128 |
| `t24p_graphmovetauema_cologne_network_8_seed1` | --mixer graph --phase_head movement --target_tau 0.0025 --ema 0.001 | 38402 | 500 | 49: 0.183 / 99: 0.183 / 149: 0.179 / 199: 0.177 / 249: 0.181 / 299: 0.185 / 349: 0.199 / 399: 0.187 / 449: 0.190 / 499: 0.188 | 49: 0.200 / 99: 0.195 / 149: 0.195 / 199: 0.189 / 249: 0.187 / 299: 0.212 / 349: 0.204 / 399: 0.193 / 449: 0.192 / 499: 0.216 | 0.1769 (ep 199) | 0.1870 (ep 249) | 0.0037 | 0.00115 |
Paired, same episode budget (validations up to episode 499): best 0.1708 vs 0.1769 (+3.6 %).
Context only (lab PC, another machine, default model, same seed): best 0.1900 up to episode 499; whole 1500-episode run: best 0.1822, last validation 0.1881.

## Grid 4x4 seed 3, with the stabilisers: default mixer vs light mixer without LayerNorm

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_tauema_grid_network_4_4_seed3` | --target_tau 0.0025 --ema 0.001 | 214914 | 100 | 49: 0.120 / 99: 0.092 | 49: 0.111 / 99: 0.092 | 0.0924 (ep 99) | 0.0925 (ep 99) | 0.0257 | 0.00665 |
| `t24p_graphtauema_grid_network_4_4_seed3` | --mixer graph --target_tau 0.0025 --ema 0.001 | 38242 | 125 | 24: 0.222 / 49: 0.180 / 74: 0.163 / 99: 0.145 / 124: 0.138 | 24: 0.239 / 49: 0.210 / 74: 0.195 / 99: 0.140 / 124: 0.152 | 0.1378 (ep 124) | 0.1399 (ep 99) | 0.00198 | 0.00074 |
Paired, same episode budget (validations up to episode 99): best 0.0924 vs 0.1449 (+56.8 %).
Context only (lab PC, another machine, default model, same seed): best 0.1468 up to episode 99; whole 1500-episode run: best 0.1386, last validation 0.3972.

## Cologne8 seed 1, with the stabilisers + movement head: light mixer vs default mixer

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_graphmovetauema_cologne_network_8_seed1` | --mixer graph --phase_head movement --target_tau 0.0025 --ema 0.001 | 38402 | 500 | 49: 0.183 / 99: 0.183 / 149: 0.179 / 199: 0.177 / 249: 0.181 / 299: 0.185 / 349: 0.199 / 399: 0.187 / 449: 0.190 / 499: 0.188 | 49: 0.200 / 99: 0.195 / 149: 0.195 / 199: 0.189 / 249: 0.187 / 299: 0.212 / 349: 0.204 / 399: 0.193 / 449: 0.192 / 499: 0.216 | 0.1769 (ep 199) | 0.1870 (ep 249) | 0.0037 | 0.00115 |
| `t24p_movetauema_cologne_network_8_seed1` | --phase_head movement --target_tau 0.0025 --ema 0.001 | 76322 | 500 | 49: 0.179 / 99: 0.176 / 149: 0.172 / 199: 0.168 / 249: 0.176 / 299: 0.175 / 349: 0.176 / 399: 0.177 / 449: 0.174 / 499: 0.174 | 49: 0.171 / 99: 0.175 / 149: 0.183 / 199: 0.171 / 249: 0.170 / 299: 0.176 / 349: 0.177 / 399: 0.185 / 449: 0.181 / 499: 0.173 | 0.1675 (ep 199) | 0.1698 (ep 249) | 0.0111 | 0.0012 |
Paired, same episode budget (validations up to episode 499): best 0.1769 vs 0.1675 (-5.3 %).
Context only (lab PC, another machine, default model, same seed): best 0.1900 up to episode 499; whole 1500-episode run: best 0.1822, last validation 0.1881.

## Round 3, Grid 4x4 seed 3, with the stabilisers: QMIX (mean reward) vs IQL (own reward, no mixer)

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_tauema_grid_network_4_4_seed3` | --target_tau 0.0025 --ema 0.001 | 214914 | 100 | 49: 0.120 / 99: 0.092 | 49: 0.111 / 99: 0.092 | 0.0924 (ep 99) | 0.0925 (ep 99) | 0.0257 | 0.00665 |
| `t24p_iqltauema_grid_network_4_4_seed3` (running) | --algo iql --target_tau 0.0025 --ema 0.001 | 31873 | 101 | 49: 0.059 / 99: 0.057 | 49: 0.059 / 99: 0.058 | 0.0569 (ep 99) | 0.0580 (ep 99) | 0.00203 | 0.00151 |
Paired, same episode budget (validations up to episode 99): best 0.0924 vs 0.0569 (-38.4 %).
Context only (lab PC, another machine, default model, same seed): best 0.1468 up to episode 99; whole 1500-episode run: best 0.1386, last validation 0.3972.

## Round 3, Cologne8 seed 1, movement head + stabilisers: QMIX vs IQL

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_movetauema_cologne_network_8_seed1` | --phase_head movement --target_tau 0.0025 --ema 0.001 | 76322 | 500 | 49: 0.179 / 99: 0.176 / 149: 0.172 / 199: 0.168 / 249: 0.176 / 299: 0.175 / 349: 0.176 / 399: 0.177 / 449: 0.174 / 499: 0.174 | 49: 0.171 / 99: 0.175 / 149: 0.183 / 199: 0.171 / 249: 0.170 / 299: 0.176 / 349: 0.177 / 399: 0.185 / 449: 0.181 / 499: 0.173 | 0.1675 (ep 199) | 0.1698 (ep 249) | 0.0111 | 0.0012 |
| `t24p_iqlmovetauema_cologne_network_8_seed1` | --phase_head movement --algo iql --target_tau 0.0025 --ema 0.001 | 32033 | 500 | 49: 0.162 / 99: 0.159 / 149: 0.169 / 199: 0.155 / 249: 0.152 / 299: 0.180 / 349: 0.157 / 399: 0.162 / 449: 0.169 / 499: 0.174 | 49: 0.167 / 99: 0.165 / 149: 0.194 / 199: 0.156 / 249: 0.156 / 299: 0.165 / 349: 0.167 / 399: 0.172 / 449: 0.182 / 499: 0.175 | 0.1521 (ep 249) | 0.1556 (ep 249) | 0.0195 | 0.00774 |
Paired, same episode budget (validations up to episode 499): best 0.1675 vs 0.1521 (-9.2 %).
Context only (lab PC, another machine, default model, same seed): best 0.1900 up to episode 499; whole 1500-episode run: best 0.1822, last validation 0.1881.

## Round 3, Grid 4x4 seed 3, with the stabilisers: QMIX vs QMIX + 0.5 x per-junction TD loss (--local_td)

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_tauema_grid_network_4_4_seed3` | --target_tau 0.0025 --ema 0.001 | 214914 | 100 | 49: 0.120 / 99: 0.092 | 49: 0.111 / 99: 0.092 | 0.0924 (ep 99) | 0.0925 (ep 99) | 0.0257 | 0.00665 |
| `t24p_localtauema_grid_network_4_4_seed3` | --local_td 0.5 --target_tau 0.0025 --ema 0.001 | 214914 | 100 | 49: 0.060 / 99: 0.059 | 49: 0.063 / 99: 0.062 | 0.0592 (ep 99) | 0.0621 (ep 99) | 0.00921 | 0.00208 |
Paired, same episode budget (validations up to episode 99): best 0.0924 vs 0.0592 (-35.9 %).
Context only (lab PC, another machine, default model, same seed): best 0.1468 up to episode 99; whole 1500-episode run: best 0.1386, last validation 0.3972.

## Round 3, Cologne8 seed 1, movement head + stabilisers: QMIX vs QMIX + --local_td 0.5

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_movetauema_cologne_network_8_seed1` | --phase_head movement --target_tau 0.0025 --ema 0.001 | 76322 | 500 | 49: 0.179 / 99: 0.176 / 149: 0.172 / 199: 0.168 / 249: 0.176 / 299: 0.175 / 349: 0.176 / 399: 0.177 / 449: 0.174 / 499: 0.174 | 49: 0.171 / 99: 0.175 / 149: 0.183 / 199: 0.171 / 249: 0.170 / 299: 0.176 / 349: 0.177 / 399: 0.185 / 449: 0.181 / 499: 0.173 | 0.1675 (ep 199) | 0.1698 (ep 249) | 0.0111 | 0.0012 |
| `t24p_localmovetauema_cologne_network_8_seed1` | --phase_head movement --local_td 0.5 --target_tau 0.0025 --ema 0.001 | 76322 | 500 | 49: 0.159 / 99: 0.159 / 149: 0.165 / 199: 0.165 / 249: 0.176 / 299: 0.166 / 349: 0.191 / 399: 0.169 / 449: 0.167 / 499: 0.170 | 49: 0.160 / 99: 0.160 / 149: 0.189 / 199: 0.182 / 249: 0.167 / 299: 0.198 / 349: 0.183 / 399: 0.161 / 449: 0.163 / 499: 0.167 | 0.1592 (ep 99) | 0.1596 (ep 49) | 0.0273 | 0.00549 |
Paired, same episode budget (validations up to episode 499): best 0.1675 vs 0.1592 (-5.0 %).
Context only (lab PC, another machine, default model, same seed): best 0.1900 up to episode 499; whole 1500-episode run: best 0.1822, last validation 0.1881.

## Round 3, Cologne8 seed 1, extended towards 1500 episodes: light mixer + movement head, without vs with the stabilisers

| run | flags | params | episodes | validation curve | online-weights curve | best val | best online | loss max | loss last |
|---|---|---|---|---|---|---|---|---|---|
| `t24p_graphmove_cologne_network_8_seed1` | --mixer graph --phase_head movement | 38402 | 500 | 49: 0.206 / 99: 0.182 / 149: 0.171 / 199: 0.194 / 249: 0.201 / 299: 0.184 / 349: 0.173 / 399: 0.190 / 449: 0.183 / 499: 0.218 | - | 0.1708 (ep 149) | - | 0.00808 | 0.00128 |
| `t24p_graphmovetauema_cologne_network_8_seed1` | --mixer graph --phase_head movement --target_tau 0.0025 --ema 0.001 | 38402 | 500 | 49: 0.183 / 99: 0.183 / 149: 0.179 / 199: 0.177 / 249: 0.181 / 299: 0.185 / 349: 0.199 / 399: 0.187 / 449: 0.190 / 499: 0.188 | 49: 0.200 / 99: 0.195 / 149: 0.195 / 199: 0.189 / 249: 0.187 / 299: 0.212 / 349: 0.204 / 399: 0.193 / 449: 0.192 / 499: 0.216 | 0.1769 (ep 199) | 0.1870 (ep 249) | 0.0037 | 0.00115 |
Paired, same episode budget (validations up to episode 499): best 0.1708 vs 0.1769 (+3.6 %).
Context only (lab PC, another machine, default model, same seed): best 0.1900 up to episode 499; whole 1500-episode run: best 0.1822, last validation 0.1881.
