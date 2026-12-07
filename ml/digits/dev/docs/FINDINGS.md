# Findings — ml/digits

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
