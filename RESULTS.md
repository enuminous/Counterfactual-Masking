# COUNTERFACTUAL-MASKING-001 — Batch Report

**Run date:** 2026-12-28  
**Seed:** 20261228 (intervention simulation uses 20261229; sequential trace uses 20261230)  
**Runtime:** Python standard library; deterministic replay  
**Scope:** synthetic mathematical and simulation experiments, not empirical system testing.

## Executive result

The batch passed the exact finite checks. The decisive finding in the two-pump case is that **the information value comes from the intervention policy, not the number of spare parts**. Repairing exactly one named pump and observing the total running count identifies which of the two pumps was the untreated failure. Repairing both (or neither) does not.

This corrects the earlier conversational claim that a one-pump repair plus an aggregate total could not distinguish the two histories.

## Experiment results

### E1 — Exact overlap enumeration

- Enumerated **1,398,101** labelled warning/failure-set pairs for all `n = 0..10`.
- Checked **506** marginal-count cases.
- All observed overlap sets exactly matched `max(0, a+f-n) .. min(a,f)`.
- The uniqueness criterion matched in all cases: overlap is uniquely determined iff `a=0`, `a=n`, `f=0`, or `f=n`.
- **PASS**.

### E2 — Two-pump intervention channel

| Chosen replay action | Total if Peach fails untreated | Total if Plum fails untreated | Identifies history? |
|---|---:|---:|---|
| Repair neither | 1 | 1 | No |
| Repair Peach only | 2 | 1 | **Yes** |
| Repair Plum only | 1 | 2 | **Yes** |
| Repair both | 2 | 2 | No |

The evaluator's extra replay can settle the puzzle: repair either one pump, not both, and observe the total. The original one-bit observation “did Peach fail untreated?” remains the smallest direct observation; the controlled intervention is an indirect one-bit measurement under the guaranteed-repair assumptions.

### E3 — Spare-budget sweep

Enumerated every latent failure set for `n=2..9`, every nonzero/non-total untreated failure count, and each repair budget from zero through `n`. **276** parameter rows were produced.

For the two-pump, one-failure case:
- one targeted repair gives **1.0 bit** of worst-case information and uniquely identifies the history;
- repairing both gives **0.0 bits** and leaves both histories possible.

For larger systems, an aggregate count after repairing a subset generally identifies how many failures were in the repaired subset, not which individual components failed. Candidate-set sizes and information bounds are in `spare_information_sweep.csv`.

### E4 — Iterative noisy monitoring batch

Four 20,000-trial synthetic dependence scenarios were run. Paired records revealed the actual warning/failure overlap; aggregate warning and failure totals only bounded it.

| Scenario | Warnings | Untreated failures | Paired hits | Aggregate-compatible hit range | Precision |
|---|---:|---:|---:|---:|---:|
| Positive association | 16,131 | 16,131 | 16,131 | 12,262–16,131 | 1.000 |
| Independent | 10,075 | 10,108 | 5,050 | 183–10,075 | 0.501 |
| Negative association | 4,057 | 15,943 | 0 | 0–4,057 | 0.000 |
| Rare event | 1,964 | 2,043 | 217 | 0–1,964 | 0.110 |

These are designed synthetic couplings, not measured monitor performance. They demonstrate that identical marginal counts can be compatible with radically different warning quality.

### E5 — Randomized intervention / hidden potential outcomes

Three 50,000-trial batches generated untreated failure states before randomized repairs. Because the simulator knows every potential untreated outcome, it can count prevented failures; a real evaluator cannot observe those counterfactuals for repaired units.

| Failure probability | Repair assignment probability | Repairs | Latent untreated failures | Observed failures after repair | Simulator-known prevented |
|---:|---:|---:|---:|---:|---:|
| 0.05 | 0.25 | 12,582 | 2,443 | 1,832 | 611 |
| 0.20 | 0.50 | 24,904 | 9,855 | 4,970 | 4,885 |
| 0.50 | 0.50 | 25,153 | 25,066 | 12,483 | 12,583 |

This is a pedagogical potential-outcomes simulation. The simulator's latent labels are not available in real deployment. Randomization supports population-level causal estimation under design assumptions; it does not reveal each repaired unit's individual counterfactual.

### E6 — Recursive provenance cases

The batch classified:
- separate evaluator with no inherited reasoning: independent evidence channel;
- same agent checking its own note: self-consistency, not independent verification;
- second agent receiving a conclusion: computationally separate but informationally dependent;
- fresh agent receiving only the problem: candidate independent replication, subject to disclosure-history checks.

This is a protocol classification, not a simulation of cognition.

### E7 — Recursive scaling grid

Geometrically increased trial count from 2 through 128 and varied warning/failure marginals, producing **214** parameter rows. This confirms the exact overlap bounds scale with `n`; it does not imply performance scaling of any monitor.

### E8 — Sequential monitoring trace

Produced **500** cumulative batches (100 through 50,000 trials) under a fixed synthetic positive-association generator. The first descriptive 95% Wald interval excluding 0.5 occurred at batch 100. Because this is repeated peeking with an ordinary interval, the stopping point is **not** a valid confirmatory sequential-test result. A follow-on experiment should use a prespecified alpha-spending or confidence-sequence method.

## What this batch establishes

1. Aggregate marginals do not generally identify warning/failure overlap.
2. Pairing warning records with untreated outcomes preserves information that marginal totals discard.
3. Intervention choice can either reveal or mask latent failures.
4. A successful intervention's observed survival is not, by itself, proof that the warning was correct.
5. Rechecking an inherited note is not independent verification.

## What it does not establish

- No evidence that an EFMW self-model outperforms a conventional monitor.
- No empirical predictive validity, lead-time advantage, calibration, or causal effect for any real system.
- No proof that every real intervention can be randomized or replayed safely.
- No independent Lean compilation. The upstream `Alarm.lean` source was inspected; this Python batch separately checked its finite combinatorial claims by exhaustive enumeration.

## Reproduction

```bash
python3 run_series.py
```

All CSVs, `summary.json`, and `SHA256SUMS` are in `results/`.
