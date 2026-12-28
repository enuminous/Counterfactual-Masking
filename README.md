# COUNTERFACTUAL-MASKING-001 — Recursive and Iterative Experiment Series

Run `python3 run_series.py` (Python standard library only). Outputs and SHA-256 manifest are written to `results/`.

## Series
1. **Exact overlap:** exhaustively enumerate all warning/failure bitsets for n=0..10 and verify `max(0,a+f-n) <= h <= min(a,f)` and the uniqueness criterion.
2. **Two-pump intervention channel:** enumerate repair-none, Peach-only, Plum-only, both. A single-pump repair plus aggregate running count distinguishes the two one-failure histories; repairing both masks them.
3. **Spare-information sweep:** n=2..9, all nontrivial untreated failure counts, all repair budgets. Enumerate candidate latent failure sets after observing only the total running count; compute worst-/best-case information.
4. **Iterative noisy batch:** paired warnings/failures under positive, independent, negative and rare-event dependence. Compare paired hits with aggregate sharp bounds.
5. **Randomized intervention:** generate untreated potential outcomes first, then randomize repairs. Compare simulator-known prevented failures with post-repair observed failures.
6. **Recursive provenance:** distinguish independent verification from self-notes and conclusion inheritance.
7. **Recursive scaling:** geometrically increase trial count and vary warning/failure marginals.
8. **Sequential monitoring:** accumulate evidence in fixed batches and record descriptive confidence intervals. This is not a calibrated sequential hypothesis test.

## Important interpretation
Two spare parts do not inherently provide less information than one. If the evaluator chooses to repair both pumps, the total running count is always two and the histories remain indistinguishable. If the evaluator repairs only Peach, the total is two when Peach was the untreated failure and one when Plum was. Spare capacity can be used in an information-destroying way, but does not force that policy.

## Limits
All results are synthetic. The simulator knows potential outcomes by construction; a real evaluator does not. No result establishes predictive validity, causal effect, calibration, lead time, or superiority of a self-model over a conventional monitor. The upstream Lean source was inspected but not compiled in this run.
