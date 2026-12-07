# Analysis plan — v1 (draft, not yet accepted)

What we will do, and how we will judge it, written **before the outcome is examined** (DM1/F6). This
plan covers phase 1 (MNIST); phase 2 (self-collected forms) gets its own version when its forms
exist, because its design is part of its model.

Question: `QUESTION_v1` · Written: 2026-12-07, by Claude Opus 5.5, for Warren to accept · Outcome examined yet? yes, since 2026-12-07 (validation, then the holdout once)
No data has been downloaded and no model fitted.

## What phase 1 can and cannot show

MNIST has one label per image and no writer IDs. So phase 1 tests **Q1/BAR-1** (the overfitting
signature) and **Q1/BAR-2** (a calibrated model reads ordinary). It **cannot measure Q1/FLOOR-1**:
with one judge per image there is no disagreement to have a floor. The floor (Q1/BAR-3) is phase 2's.
Phase 1 is the scale's instrument check: luck must read a hard-fitted model as too typical in-sample
and lucky on new writers, before it is trusted to read a floor.

## Split

- **Grouping:** rows sharing a writer should stay on one side, and **within MNIST's training file
  they cannot**: there are no writer IDs (FINDINGS, For DM1). So:
- **Train / validation:** MNIST's training 1s and 7s, split 5:1 at random with a fixed seed. Train and
  validation share writers; validation measures fit to *these* writers, not new ones. It is used to
  choose among configurations, and every result that cites it says "same writers".
- **Holdout:** MNIST's test 1s and 7s, new writers *(to verify)*, in `../luck-holdout/digits/`,
  written there by the fetch script, never by hand. Read only by the scoring script's holdout step. **Spent once**, to read the final pair of models (the hardest-fitted and the calibrated one)
  for Q1/BAR-1 and Q1/BAR-2; that reading is logged in the ledger with the decision it served. A second
  spending is a departure, logged below.
- **Time:** not applicable; MNIST has no time.

## Metric and baseline

- **Primary metric: luck, two-tailed, in coin tosses C** (`HANDOFF.md` §5), read two ways:
  1. **Calibration luck.** Bin images by the model's stated probability of "7" into 10 equal-width
     bins. In each bin, the count of 7s against the model's predicted probabilities is a Poisson
     binomial; its luck comes from the exact pmf with `luck_from_logpmf` (`python/lethean.py`),
     enumerated exactly. Bins combine by the book's rule (`sec:combine-exact`): each bin's luck to a
     radius, R² added, read from χ²_d. Empty bins are dropped from d.
  2. **Fit luck.** The total log-probability the model gives the labels, against its own distribution
     of that total (sum of independent Bernoulli log-probabilities: exact by convolution on a grid, or
     the normal approximation with its error stated). "Too typical" (C ≪ 0) means the labels fit
     better than the model's own claim allows.
  The two readings are reported separately and charged log₂ 2 = 1 coin toss (`HANDOFF.md` §5), not
  combined.
- **Second metric**, the one the search is not told about (DM1/F9): **log loss and accuracy**. The
  search's knob (regularisation) is chosen on validation log loss; luck is read after, never used to
  choose.
- **Baseline:** the prior, P(7) = training share of 7s, for every image. Scored on 2026-12-07:
  validation log loss 0.693, accuracy 0.515, C_cal −1.3, C_fit +0.9 (seed 0). Its calibration luck should be ordinary by construction on train, which checks the code.
- **Interval:** luck is itself the interval; additionally, three seeds for the train/validation
  split, all reported.

## Slices

Chosen now (DM1/T9):

| Slice | Why it matters | Expected *n* (test) |
| ----- | -------------- | ------------------- |
| true 1s, true 7s | a model can be calibrated overall and lucky on one class | ~1,135 / ~1,028 |
| stated confidence > 0.99 | where "lucky" lives: claimed certainty | most of the set |
| ink quartile (sum of grey) | thin, fast strokes are where 1 and 7 meet | ~540 each |

Each slice is a separate reading, charged log₂ of the number of readings.

## Search budget

- **Model family:** logistic regression on the 784 pixels (scaled 0 to 1), fitted by scipy's L-BFGS.
  Small, and enough to overfit 13,000 images in 784 dimensions.
- **Tuning:** L2 strength over 8 values, log-spaced from 10⁻⁶ (nearly unregularised: the hard fit)
  to 10². Three seeds. **24 configurations**, plus the baseline.
- **Calibration:** none beyond the fit. If the best-log-loss model reads lucky, one temperature
  scaling on validation is allowed: 1 more configuration, logged.
- **Not tried:** neural networks, augmentation, other features. A departure if added.

## Missing data

| Input | Why missing | Treatment |
| ----- | ----------- | --------- |
| none | MNIST is complete | the fetch asserts the counts |

## Ledger and code

- `ml/digits/run.py` (to be written; numpy/scipy only), one command from raw to report: fetch if
  absent, filter, split, fit, score, print every number. It appends one line per scored configuration
  to `ml/digits/dev/docs/ledger.jsonl`: time (UTC), configuration, split, seed, raw SHA-256, commit,
  metrics, holdout yes/no and why.
- Small before large (DM1/T13): first run on 500 images per class to check the code, then full size.

## Departures

Warren said "go ahead with the experiment" on 2026-12-07 without changing the drafts; the plan and the
*(invented)* thresholds in QUESTION_v1 were run as written, except:

- 2026-12-07 — **true-class slices replaced by predicted-class slices**, before any run: slicing by
  the true label conditions on the outcome, so the error count in it is not Poisson binomial under
  the model. Outcome not seen.
- 2026-12-07 — **log-safe combiner.** The first full run (ledger rows 1–27) read C_cal = +inf for the
  underconfident models: `lethean.combine` underflows past about C = 1000. `ml/lucklib.py` now
  inverts the radius with `ndtri_exp` and uses an asymptotic χ² tail; it agrees with `lethean` where
  both are finite. Validation readings had been seen; the holdout had not.
- 2026-12-07 — **the hard fit fitted hard.** In rows 1–27, L-BFGS-B's default tolerance stopped
  λ = 10⁻⁶ after 66 iterations, regularising it by early stopping. Rows 28–54 use ftol 10⁻¹⁵, gtol
  10⁻¹⁰ (356 iterations). Validation readings had been seen; the change makes the run match the plan's
  "nearly unregularised", and the choice of λ did not move (1.39×10⁻⁵ both times).
- 2026-12-07 — **the holdout reads the seed-0 models** as fitted on 5/6 of the training images, not a
  refit on all of them. Decided before the holdout was read.

- 2026-12-07 — **the holdout run re-logged validation.** `run.py --holdout` refits everything before
  reading the holdout, so it appended rows 55–81, identical to 28–54 (deterministic). Rows 82–83 are
  the holdout's single spending. The code now logs validation only without `--holdout`.
- 2026-12-07, after the holdout — **readings re-read against right-model worlds** (`run.py
  --right`), after ml/plays found that luck's zero moves with the model (plays PLAN_v2, departures 1
  and 2). For the prior, the hard fit and the chosen model (seed 0), on training and validation:
  labels drawn 300 times from Bernoulli(p_i), the model's own p, and **q** is the share of worlds
  whose C is below the observed (ties half). The holdout is not read again: a right-model world needs
  only p, but p on the holdout needs its images, and reading them is a stop-and-ask (DM1/F5); whether
  the holdout readings need it is judged from what training and validation show. One ledger row; the
  search is refitted, deterministically, and not re-logged.

Count: 83 ledger rows before the re-read; 24 distinct fits plus the baseline, three seeds, scored on validation in three
runs (one with a stopping bug, one repeated); the holdout spent once, on two models.
