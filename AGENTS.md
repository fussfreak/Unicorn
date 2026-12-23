# Benchmark working rules

This is the benchmark fork on `t24-architecture`. Read the sibling ARLGOS project's AGENTS.md, docs/T26.md and latest research log if available.

- The user's reproduced UNICORN results on the lab PC are the reference. Use `arlgos/inspect_reproduction.py` on the sweep_eval folder. Preserve originals and separate per-run, summary, robustness and perturbed scenarios.
- Use `arlgos/run_t26.ps1` for new lab runs. Keep training and evaluation separate. Do not run the old paper comparison workflow for new experiments.
- Keep experiments lightweight and optional. Preserve the default model. Use identical observations, rewards, training budgets, simulator settings and traffic seeds in paired experiments. Report acting parameters separately from training totals.
- Limit benchmark training to 1,500 episodes per seed. Use independent traffic RNGs, training seeds 1–3, validation 5042–5046, reserved 5042–5061 and test 1000 through 1900 by 100. Select on validation only. Test a frozen policy once and report all six metrics, completion and flow diagnostics.
- Lab PC for long runs. Laptop for checks and short diagnostics. Run `arlgos/check_fork.py` in both SUMO clients and `arlgos/check_t26.py`. Never overwrite old runs or alter the supervisor's files. Leave Git commits and pushes to the user.
