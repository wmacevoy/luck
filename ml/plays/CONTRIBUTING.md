# Contributing — ml/plays

One question of the experiment in [`../README.md`](../README.md). Run everything from the repository
root, where `CLAUDE.md` loads the agreements (`AGENTS.md`, `AGENTS-DM.md`, SE1's QUICKREF).

## Run it

- **Prerequisites:** pixi; `pixi run -e test ...` gives python with numpy and scipy.
- **Raw to report:** none yet.
- **Main product:** a Wild chapter's numbers, printed by a `python/` script; none yet.
- **Fetch / refresh raw data:** none yet.
- **Reset derived data:** none yet; raw is never deleted.

## Check it

- **The full check:** none yet.
- **The doctor:** `./dm --doctor --repo ml/plays`

## Data rules for this repository

- **Raw data:** lives in `ml/plays/data/raw/`, untracked and read-only, never hand-edited.
- **The ledger:** none yet; it will be `ml/plays/dev/docs/ledger.jsonl`, appended by the scoring code.
- **The holdout:** none (proposed; see `dev/docs/QUESTION_v1.md`, *Not applicable*). The contested plays are the reading set, and the model never trains on them.
- **Data about people:** none living; public-domain texts, published judges.
- **Training setting:** off (read from the account by `./dm --doctor`, off since 2026-11-01).
- **Clock:** UTC in the ledger.

## Where things are

- **Working set:** `ml/plays/dev/docs/` — `QUESTION_v1.md` (draft), `FINDINGS.md`; the plan, datasheets
  and ledger as each stage is reached.
