# Question — v2 (draft, not yet accepted)

How much 0-ness "comedy or tragedy" has for a play of Shakespeare's: not whether a true genre exists
that nobody wrote down, but how far the judges' disagreement stays from zero with the whole play in
hand, at the middle of the scale of essential K1 (SE1/U10). Arm B of the
experiment in `HANDOFF.md` §2; its partner is `ml/digits/`.

Client: Warren MacEvoy · Date sent: 2026-12-07 · *Tell us what is wrong with it.*

**Status:** drafted by Claude Opus 5.5 on 2026-12-07 from `HANDOFF.md` §2. Every line is a proposal
until Warren accepts it; *(invented)* marks numbers nobody has chosen yet. No outcome has been
examined: no judge's table has been built, and none may be built from memory.

**What changed from v1** (2026-12-07): DECISION-1, which now cites the digits question's v2
(`ml/digits/dev/docs/QUESTION_v2.md`, Q2/DECISION-1: luck *helps* read essentialness, where a model
of the judging can be written); and the bars, which report C and judge nothing, as in
`ml/digits/` Q2/BAR-1 to Q2/BAR-3 (Warren, 2026-12-07). Every other line is v1's, and every other ID
keeps its citation (`Q1/…`).

## The decision

- **Decision:** the same as `ml/digits/` DECISION-1. This arm supplies the middle point of the scale.
- **What we would do if the answer came out the other way:** if a text feature shrinks the judges'
  disagreement on the contested plays to nothing, genre is less essential than claimed. That is
  reported as a miss, and it is the falsifier U10 lacks.
- **DECISION-1** *(since v2)* *(judged)* As in `ml/digits/`, Q2/DECISION-1 (`ml/digits/dev/docs/QUESTION_v2.md`). Veto here: luck that does not veto a
  model fitted hard to the Folio's labels on the contested plays.

## Fundamental shape

Held by: Warren MacEvoy

- **PIPE-1, PIPE-2** as in `ml/digits/`.
- **PIPE-3** *(since v1)* *(judged)* No judge is privileged, the author included. Every judge's verdict
  enters the spread, and nothing is scored against a "true" genre.
- **PIPE-4** *(since v1)* *(judged)* Every entry in the judges' table is built from a cited source
  (page, edition, date), never from memory, an agent's included.
- **Says no to:** more knobs than the data supports (n ≈ 36); "romance" and "problem play" as a
  ground truth (they are judges' categories, recorded as verdicts).

## People in the data

None living. The texts are public domain (Project Gutenberg; Folger texts are CC BY-NC and are not
used). The judges are editors and critics, cited as published.

## Bias

- **Groups that matter:** the judges' eras (lifetime publishers, 1623, Victorian, modern), because
  later judges read earlier ones.
- **BIAS-1** *(since v1)* Not applicable as a gap between groups of people. Its analogue, judges who
  are not independent (anchoring), is a K4 below.

| Source | Present here? How we will check |
| ------ | ------------------------------- |
| Historical | Yes: every label is a judge's. That is the subject. |
| Selection, representation | The canon is itself a judgment (Pericles, the collaborations). |
| Measurement | Spelling and edition of the texts; record the edition. |
| Aggregation | — |
| Evaluation | The model is trained on plays all judges agree on, and read on the contested ones. |
| Deployment | None. |
| Unequal treatment | None. |

## Definitions

- **KIND-1** *(since v1)* The kind of claim: described. The judges' disagreement that remains with the whole play in
  hand, in bits. A predicted claim (the model's probability) is the instrument.
- **UNIT-1** *(since v1)* One play of the First Folio's 36, with *Pericles* optional.
- **OUT-1** *(since v1)* The vector of judges' verdicts for the play, from a table built from sources.
  Proposed judges: quarto title pages, the First Folio (1623), Dowden (1875), Boas (1896), one modern
  edition.
- **PRED-1** *(since v1)* Not a moment: the whole text is known. Every judge read the whole play, so
  more case information is not available, which is what makes the floor here a floor.

## The bar

**No threshold, no verdict** *(since v2)*. Every reading is reported as in `ml/digits/`
(`QUESTION_v2`, The bar): C, the median and range of C over worlds in which the model is right, and
the number of cases and readings, with the same reference values. Here the right-model reference is
not optional: on these few-judge plays a right model reads from about −10 to +6, depending on how
confident it is and on which plays are read (`PLAN_v1`, departure; FINDINGS).

- **BAR-1** *(since v2)* Expected: a model fitted to the Folio's single label shows the overfitting
  signature and gives confident verdicts on the contested plays. Reported: C, as above.
- **BAR-2** *(since v2)* Expected: a model that outputs the judges' spread reads ordinary. Reported: C,
  as above, and its closeness to the judges' observed fractions.
- **BAR-3** *(since v2)* Expected: no text feature shrinks the judges' disagreement on the contested
  plays. Reported: each feature's rank correlation with the disagreement, as `PLAN_v1` measures it.

Superseded: Q1/BAR-1 to Q1/BAR-3 (the same expectations, with luck as the veto; no threshold had been
set). FINDINGS keeps their phase 1 verdicts, marked superseded.

## The price of each error

As in `ml/digits/`.

## Envelope

- **Data:** about 36 plays; the contested ones, perhaps 6 to 10, carry the result.
- **Labels:** five or so judges per play, built by hand from sources.
- **Expert time:** Warren's, to choose the judges and the modern edition.

## Assumptions (K4s), read back to the client

- "We're assuming the judges are close enough to independent to count, knowing Boas read the Folio. True?" — _not yet asked_
- "We're assuming the outcome space (comedy, tragedy, history, romance, problem play) is fixed before scoring, though judges invented parts of it. True?" — _not yet asked_

## Not for

- Literary claims about any play's genre. The result is about judges' agreement, not about the plays.

## Not applicable

| Row | Why |
| --- | --- |
| holdout | *(proposed)* About 36 units; the contested plays are the reading set, and the model never trains on them. A holdout that can be fenced does not exist (see FINDINGS, For DM1). Every result says so. |

## Not yet answered

- The judges, and the modern edition — Warren.
- Whether *Pericles* and *The Two Noble Kinsmen* are units — Warren.
- Which features (a handful): word counts, Act 5 events — the plan.
