# Analysis plan — v1 (draft, not yet accepted)

What we will do, and how we will judge it, written **before the outcome is examined** (DM1/F6). The
question's kind (described) lets the doctor waive this plan. It is kept because the instrument is a
fitted, searched model (FINDINGS, For DM1).

Question: `QUESTION_v1` · Written: 2026-12-07, by Claude Opus 5.5, for Warren to accept · Outcome examined yet? no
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
- **Exception (the Folio-matcher, BAR-1):** fitted to the Folio's verdicts on *all* plays, the hard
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
- **Baseline:** the base rate over agreed plays, the same p for every play.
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

- _none yet_
