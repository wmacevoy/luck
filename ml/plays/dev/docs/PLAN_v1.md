# Analysis plan — v1 (draft, not yet accepted)

What we will do, and how we will judge it, written **before the outcome is examined** (DM1/F6). The
question's kind (described) lets the doctor waive this plan. It is kept because the instrument is a
fitted, searched model (FINDINGS, For DM1).

Question: `QUESTION_v1` · Written: 2026-12-07, by Claude Opus 5.5, for Warren to accept · Outcome examined yet? yes, since 2026-12-07 (one run)
The judges' table is empty. *Caveat:* the agent writing this has read about
these plays, and knows roughly which are contested. The plan's contested set is defined by a rule on
the table, not by that knowledge.

## Outcome space

Each printed verdict maps to **comedy, tragedy, or other** (history, romance, problem play, a mixed
label like "tragical-historie"). The map is written in `ml/plays/outcome_map.csv` before any score,
and committed. Warren decides it, along with whether "other" is one category or several; luck is
then multinomial over the categories used. *Alternative, also to decide:* drop the Folio histories as
units, leaving a near-binary space.

## Split

- **Agreed plays:** every judge who gives a verdict gives the same mapped one. **Contested plays:** at
  least two mapped verdicts differ. Defined by this rule on the table, once it is filled; the sets are
  recorded in the ledger before any model is fitted.
- **Training:** agreed plays only, with leave-one-play-out for every score on them.
- **Reading set:** the contested plays. The model never trains on them.
- **Holdout:** none (QUESTION_v1, *Not applicable*). Every result says "no holdout; n = …".
- **Exception (the Folio-matcher, Q1/BAR-1):** fitted to the Folio's verdicts on *all* plays, the hard
  fit the bar expects luck to veto. Its in-sample and leave-one-out readings are both reported.

## Metric and baseline

- **Primary metric: luck of the judges' verdicts given the model**, per play: with J judges and the
  model's probabilities p over the categories, the judges' counts are multinomial(J, p); luck from the
  exact pmf (`luck_from_logpmf`, `python/lethean.py`). Plays combine by the book's rule. Read
  separately for agreed and contested plays, charged log₂ 2.
- **Too typical** here means the model's p sits closer to one judge than the judges sit to each other:
  a multinomial count more probable than the model's own spread allows.
- **Second metric** (DM1/F9): accuracy against the Folio alone, the "match" the experiment argues
  against. Reported, never chosen on.
- **Baseline:** the base rate over agreed plays, the same p for every play. Scored on 2026-12-07:
  LOO log loss 1.180; luck +24.7 (agreed), +2.0 (contested).
- **The essential test (Q1/BAR-3):** for each feature, the rank correlation between the feature and
  the judges' entropy on the contested plays. n is under ten, so this can only veto a strong claim;
  its luck is reported.
- **Interval:** luck itself; no seeds (the fits are deterministic).

## Slices

| Slice | Why it matters | Expected *n* |
| ----- | -------------- | ------------ |
| agreed / contested | the two readings the bars are about | ~26 / ~8 *(guess)* |
| plays with a quarto title page | the only lifetime judge | about half |

## Search budget

- **Features:** at most two per model (n ≈ 26 agreed): candidates, in order, (1) share of Act 5 lines
  with marriage or wedding words, (2) count of deaths in Act 5 stage directions, (3) share of lines in
  prose. The word lists are written before the texts are read, in `ml/plays/features.py`.
- **Model:** multinomial logistic, lightly regularised, one strength fixed in advance (not tuned).
- **Configurations:** the 3 single features and 3 pairs, plus the baseline and the Folio-matcher:
  **8**, each logged. The best is reported as "best of 8", charged log₂ 8 = 3 coin tosses.

## Missing data

| Input | Why missing | Treatment |
| ----- | ----------- | --------- |
| a judge's verdict | the judge did not treat the play (no quarto) | absent; J varies by play, and luck uses that play's J |
| act markers | the edition has none | the feature uses the last fifth of lines; recorded per play |

## Ledger and code

- `ml/plays/run.py` (to be written, numpy/scipy only): texts and judges' table to report, every number
  printed. Appends one line per scored configuration to `ml/plays/dev/docs/ledger.jsonl`.
- Small before large (DM1/T13): first on a dozen plays to check the code.

## Departures

Warren said "go ahead with the experiment" on 2026-12-07 without settling the open choices; the
drafted defaults were used: outcome space comedy / tragedy / other, the 36 Folio plays, the
proposed judges. All departures below were decided before any luck was read on the real table.

- 2026-12-07 — **the modern judge is the Riverside (2nd ed., 1997)**: the Norton 3rd edition's
  contents could not be reached; the Oxford is arranged by date, not genre.
- 2026-12-07 — **Dowden is the 1879 "New Edition" of his primer**, where "Romances" appears; the
  1877 first edition was not found online, and *Mind and Art* does not use the term as a group.
- 2026-12-07 — **Troilus's Folio verdict is its heading ("THE TRAGEDIE OF")**: it is absent from the
  Catalogue. Recorded as a Folio verdict, a different kind from the other 35.
- 2026-12-07 — **a spread-fitter is added** (Q1/BAR-2): multinomial logistic on the judges' vote
  fractions, every play, leave-one-out, with the best feature set. Training only on agreed plays
  cannot produce a spread.
- 2026-12-07 — **a hard Folio-matcher is added** (Q1/BAR-1): the same model with L2 at 10⁻⁶, read
  in-sample, beside the planned lightly regularised one.
- 2026-12-07 — **Spearman luck is Monte Carlo above n = 8** (200,000 permutations); exact
  enumeration of 12! orderings is not feasible.
- 2026-12-07 — **units need at least two verdicts**; every play has the Folio and the Riverside, so
  this drops none.
- 2026-12-07, after the run — **every configuration re-read against worlds where it is right**
  (PLAN_v2, departure 1, which found that the combined C is not centred on 0 for a right model on
  sets selected by their outcome). For each configuration, judges are drawn 500 times from its own p
  (same J per play) and **q** is the share of worlds whose combined C is below the observed (ties
  half): over all the plays it gives a p for, and on agreed and contested with the split re-applied
  in each world. Checked first: with data drawn from the model, q came out near uniform (mean 0.44
  to 0.50 over 60 worlds). A full re-run appends a new set of ledger rows for the same
  configurations; the fits are deterministic and their numbers do not change.

Configurations: 6 feature sets, the baseline, the Folio-matcher (lightly regularised, LOO and
in-sample, and hard in-sample), the spread-fitter: 10 readings in the ledger, charged log₂ of their
count when a best is named.
