# Contributing — ml/digits

One question of the experiment in [`../README.md`](../README.md). Run everything from the repository
root, where `CLAUDE.md` loads the agreements (`AGENTS.md`, `AGENTS-DM.md`, SE1's QUICKREF).

## Run it

- **Prerequisites:** pixi; `pixi run -e test ...` gives python with numpy and scipy.
- **Raw to report:** `pixi run -e test python ml/digits/run.py` — fits and reads every validation
  number, about 80 s; `--small` checks the code in 3 s; `--holdout WHY` spends the holdout (refuses a
  second time without `--again WHY`).
- **Main product:** the numbers in `dev/docs/FINDINGS.md`, *Results*; a Wild chapter's, later.
- **Fetch / refresh raw data:** `pixi run -e test python ml/digits/fetch.py` — MNIST from the
  ossci-datasets mirror; records URL, time and SHA-256 in each directory's `MANIFEST.json`.
- **Reset derived data:** `rm -r ml/digits/data/derived`, then fetch again; raw is never deleted.

## Check it

- **The full check:** none yet.
- **The doctor:** `./dm --doctor --repo ml/digits`

## Data rules for this repository

- **Raw data:** lives in `data/raw/`, untracked and read-only, never hand-edited.
- **The ledger:** `dev/docs/ledger.jsonl`, appended by the scoring code in run.py, one line per configuration scored.
- **The holdout:** `../luck-holdout/digits/` (outside the repository): the MNIST test-set 1s and 7s, split off by the fetch script before anyone explores. Read only by the scoring code, at a decision, and logged in the ledger.
- **Data about people:** MNIST: anonymous writers, no IDs. Phase 2 forms: volunteers' handwriting and readings; consent and what may leave this machine are decided before the first form.
- **Training setting:** off (read from the account by `./dm --doctor`, off since 2026-11-01).
- **Clock:** UTC in the ledger.

## Where things are

- **Working set:** `ml/digits/dev/docs/` — `QUESTION_v1.md` (draft), `FINDINGS.md`; the plan, datasheets
  and ledger as each stage is reached.
