# Findings — ml/plays

## For DM1 (toward a v1.6 issue)

Each entry: date, what was observed, and the principle it touches. Seen, not inferred, unless marked.

- **2026-12-07 — a holdout cannot be fenced from a model that has read the literature.** Seen while
  drafting `QUESTION_v1.md`. DM1/F5 and DM1/A4 fence the holdout as a file or a person. The judges'
  verdicts on the contested plays (the Folio's placements, Boas's problem plays) are in any hosted
  model's training data, so the agent has seen the holdout before the first session. The guard used
  here is Q1/PIPE-4: every entry is built from a cited source, never from memory. DM1 has no rule for
  outcomes the agent already knows.
- **2026-12-07 — calling the claim "described" lets the doctor waive the plan and the ledger.**
  Seen in `dm.py` (`SET_ASIDE`): a described claim may set aside the plan, the holdout, the ledger, and
  the model card. The QUESTION template's *Not applicable* note names only predicted and explained,
  so the first draft here wrongly said a described claim could not set the holdout aside. The point
  for DM1: this claim is described, but its instrument is a fitted model searched over
  configurations, the case F4/F6 exist for. Its kind permits exactly the waivers that would hide
  overfitting to the judges. Here the plan and ledger are kept anyway. *(inferred: whether the
  set-asides should follow the instrument, not only the claim.)*
- **2026-12-07 — the doctor reads the kind from one place.** Seen: `question_kind` takes the first
  line of `KIND-n` after its first colon. "Described: the degree…" failed as naming no kind. Minor, but
  a failure whose message did not say where it looked.
- **2026-12-07 — the agent wrote the plan already knowing roughly which rows are contested.** Seen
  while writing `PLAN_v1.md`. DM1/F6's "before the outcome is examined" assumes the outcome can be
  unseen. Here the planner's training already saw it. The guard: the contested set is defined by a
  rule on the cited table, and the plan says what the planner knew. DM1 could ask the plan to state
  what its writer already knows of the outcome.
