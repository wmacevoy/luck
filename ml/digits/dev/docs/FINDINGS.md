# Findings — ml/digits

## For DM1 (toward a v1.6 issue)

Each entry: date, what was observed, and the principle it touches. Seen, not inferred, unless marked.

- **2026-12-07 — v1.6-rc.1 still names v1.5 in four places.** Seen when vendoring:
  `dm.py` has `RELEASE = "v1.5"`, so `./dm --doctor` prints `dm v1.5` at the rc.1 tag. `AGENTS.md`
  says "This copy is from **v1.6**", but its links to the IDs, the principle index, the CHANGELOG and
  ADOPT.md point to `tree/v1.5`. ADOPT.md step 2's commands check out `v1.5`, and every template links
  `blob/v1.5`. (SE1/U7: a copy that is behind should say so; this one says two things.)
- **2026-12-07 — the outcome is a judgment, and the question template has one slot for it.** Seen while
  drafting `QUESTION_v1.md`, before any data. `OUT-1` asks for one outcome "written so it could be a
  query"; here the outcome is a spread of judges' readings, and the degree of that spread is the
  result. DM1/U11 reframes SE1/U10 for the *decision* (whether a result is worth acting on). Nothing
  reframes it for the *label*: that the outcome itself may be essential K1, by degree. The nearest is
  DM1/R10's "Historical" bias row.
- **2026-12-07 — DM1/R12's four kinds do not name this claim.** The result (the floor, in bits) is
  *described*, measured with a *predicted* instrument scored against judges rather than an outcome.
  `KIND-1` was written as "described" with a note. *(inferred: whether this is a fifth kind or a
  combination is the issue's question.)*
- **2026-12-07 — the holdout row passes a holdout that does not exist.** Seen: `./dm --doctor --repo
  ml/digits` reports `pass ../luck-holdout/digits/: outside the working directory` while that directory
  has not been created and nothing has been split. The row checks where the line says the holdout is,
  not that it is there, or that the agent cannot read it: a sibling directory is outside the working
  directory, yet this session can read it. (SE1/U7: a check that says "fine" while it is wrong. DM1/A4.)
