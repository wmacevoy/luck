# Findings — ml/digits

## Results, phase 1 (2026-12-07)

MNIST 1s and 7s, logistic regression on pixels, `ml/digits/run.py`; ledger `ledger.jsonl` (83
rows, holdout spent once on two models; see PLAN_v1 *Departures*). Thresholds are the *(invented)*
ones in QUESTION_v1, run as written.

| model | train (in-sample) | validation (same writers), seeds 0/1/2 | holdout (new writers) |
| ----- | ----------------- | -------------------------------------- | --------------------- |
| hard fit λ=10⁻⁶ | C_fit −6.4/−6.1/−5.1; 0 errors vs ~3.5 | C_fit +1.3/+7.9/+18.8 | **C_fit +35.2, C_cal +20.1**; 13 errors vs 6.3 |
| chosen λ=1.39×10⁻⁵ | C_fit −32.9/−30.7/−29.5 | C_fit −4.1/+0.1/+2.9 | **C_fit +8.3, C_cal +8.0**; 12 errors vs 7.7 |
| strong L2 (λ ≥ 0.04) | C_cal ≫ 0, C_fit ≪ 0 (hundreds to thousands) | the same, smaller | not read |

- **Q1/BAR-1, split.** Lucky on new writers: yes, clearly (+35). Too typical in-sample at |C| ≥ 10:
  no, −5 to −6.4. A hard-fitted logistic model on nearly separable data claims nearly zero error, and
  having zero errors is then only mildly too typical. The overfitting shows on new data, not in-sample.
  The chosen model is the more too-typical one in-sample (−30), because it still admits doubt that
  the training labels never use. Reported as a miss at the threshold.
- **Q1/BAR-2, miss.** The best-log-loss model is not ordinary on new writers: C_cal +8.0 and C_fit +8.3
  (one coin toss charged for two readings). It is overconfident: 10 of its 12 errors are images it
  called 1 that are labelled 7 (C_err +11.9 in that slice), 3 of them stated at > 99%.
- **Same-writer validation hid it.** The chosen model read ordinary on validation (−4.1, +0.1, +2.9)
  and lucky on new writers (+8.3). Writer identity carries information the model learned and the
  validation shared.
- **Underconfidence is the loudest reading.** Strong L2 produces calibration luck in the thousands of
  coin tosses, in-sample and on validation, with the fit reading too typical: the labels are far more
  predictable than the model admits. Luck penalises an under-claim as hard as an over-claim.
- **The two readings of one vector.** Error-count luck and fit luck disagree in sign on the same data
  when a model claims near-certainty and is never wrong (the handoff's check: +869 by count, −871 by
  vector). The count says "fewer errors than claimed"; the vector says "the most probable outcome".
  Both say the claim is wrong; neither may be combined with the other (HANDOFF §5).
- **Not settled by phase 1:** whether the 12 holdout misses are label errors, writer slips, or the
  blur itself. They are the first natural multi-judge set: read blind by several judges, they give a
  floor on exactly the images where the model and the label disagree.

## For DM1 (toward a v1.6 issue)

Each entry: date, what was observed, and the principle it touches. Seen, not inferred, unless marked.

- **2026-12-07 — v1.6-rc.1 still names v1.5 in four places.** Seen when vendoring:
  `dm.py` has `RELEASE = "v1.5"`, so `./dm --doctor` prints `dm v1.5` at the rc.1 tag. `AGENTS.md`
  says "This copy is from **v1.6**", but its links to the IDs, the principle index, the CHANGELOG and
  ADOPT.md point to `tree/v1.5`. ADOPT.md step 2's commands check out `v1.5`, and every template links
  `blob/v1.5`. (SE1/U7: a copy that is behind should say so; this one says two things.)
- **2026-12-07 — the outcome is a judgment, and the question template has one slot for it.** Seen while
  drafting `QUESTION_v1.md`, before any data. The template's outcome line asks for one outcome "written so it could be a
  query"; here the outcome is a spread of judges' readings, and the degree of that spread is the
  result. DM1/U11 reframes SE1/U10 for the *decision* (whether a result is worth acting on). Nothing
  reframes it for the *label*: that the outcome itself may be essential K1, by degree. The nearest is
  DM1/R10's "Historical" bias row.
- **2026-12-07 — DM1/R12's four kinds do not name this claim.** The result (the floor, in bits) is
  *described*, measured with a *predicted* instrument scored against judges rather than an outcome.
  Q1/KIND-1 was written as "described" with a note. *(inferred: whether this is a fifth kind or a
  combination is the issue's question.)*
- **2026-12-07 — the holdout row passes a holdout that does not exist.** Seen: `./dm --doctor --repo
  ml/digits` reports `pass ../luck-holdout/digits/: outside the working directory` while that directory
  has not been created and nothing has been split. The row checks where the line says the holdout is,
  not that it is there, or that the agent cannot read it: a sibling directory is outside the working
  directory, yet this session can read it. (SE1/U7: a check that says "fine" while it is wrong. DM1/A4.)
- **2026-12-07 — a dataset with one label per row cannot show essential K1 at all.** Seen while
  writing `PLAN_v1.md`: with one judge per image, MNIST has no disagreement, so Q1/FLOOR-1 cannot be
  measured in phase 1, only in phase 2's multi-judge forms. Most data work's labels are one judge per
  row. Essential K1 in the outcome is then invisible, not absent. A rule could be: before
  giving an outcome 0-ness, find a sample read by more than one judge (DM1/R7's "agreement between
  two labelers" is the nearest, and the datasheet template makes it optional).
- **2026-12-07 — the grouping rule cannot be kept when the group is not recorded.** Seen while
  writing `PLAN_v1.md`: DM1/F7 keeps rows sharing a writer on one side, but MNIST's training file has
  no writer IDs. Validation shares writers with training, so the overfitting signature (lucky on new
  writers) can be read only on the holdout, the one set that must not be searched on. The plan says
  "same writers" on every validation result; DM1 has no row for a grouping that is known to matter and
  cannot be enforced.
- **2026-12-07 — the doctor's parsers are line-shaped.** Seen: "Outcome examined yet? **no**" broken
  across two lines read as `?`. A function name in backticks on the *Holdout* line was read as a
  holdout path and warned "not git-ignored". Each is fixed by rewording, and none says what it
  expected. Minor, but each is a check that warns about the wrong thing.
- **2026-12-07 — the goal is 0-ness, not "is it a K0".** Warren's correction to the drafts, which had
  asked "is the label a K0 or a judgment". There are no absolutes in reality: a K0 is a promise
  that one is working inside a model, which may or may not apply. So K0 is a degree, like essential
  K1, and the two are one scale. Both guides treat K0–K4 as categories. SE1/U10 says some K1 "never
  converts to K0"; DM1/U11 says "an AUC of 0.91 is K0". On this reading the AUC is K0 only inside
  the model that computed it (this test set stands for the use), and how much 0-ness it has is how
  well that promise holds. Luck fits the role: it does not certify a K0. It reads how surprising
  reality is under the model's promise, and ordinary luck leaves the promise standing without proving
  it. This is the issue's headline, and probably SE1's too; Warren's call.
- **2026-12-07 — the grouping finding, measured.** Validation that shares writers with training read
  the chosen model as ordinary (C_fit −4.1 on seed 0); the holdout's new writers read it lucky (+8.3).
  DM1/F7 is right that the grouping matters, and here the only set that honoured it was the holdout,
  which cannot be searched on. When the group is unrecorded, DM1 could say so plainly: validation is
  optimistic by an amount only the holdout can show.
- **2026-12-07 — the ledger counts runs, not models, and a re-run looks like a search.** Fixing a bug
  and re-running rescored the same 25 configurations, and the holdout mode logged them a third time.
  The ledger now has 81 validation rows for 25 configurations. DM1/F6 asks for every configuration
  scored, but the count that matters (distinct choices made after seeing a score) differs from the
  row count; the ledger template has no field for "same configuration as row n".
- **2026-12-07 — a calibration metric that the guide's checklists do not ask for found the problem.**
  Accuracy (99.45%) and log loss (0.019) on the holdout look excellent. Calibration luck says the
  model is overconfident on new writers, by 8 coin tosses, and where: confident "1"s that are 7s.
  DM1/T1 asks for a metric tied to the price of errors and a second metric the search is not told
  about; neither names calibration, and neither reads both tails.
- **2026-12-07 — paths in a question's CONTRIBUTING.md are read from the question's directory.**
  Seen: `ml/digits/dev/docs/ledger.jsonl`, written from the repository root as the sessions run,
  was reported "not here" by `dm --doctor --repo ml/digits`; `dev/docs/ledger.jsonl` passes. The
  template does not say which base a path has.
- **2026-12-07 — the doctor counts holdout spending by ledger row.** One spending that read two
  models wrote two rows, and the doctor reports "holdout spent 2 time(s)". Whether a spending is a
  decision or a row is for DM1/F5 to say; the template's *Holdout? why* column is per row.
