# Contributing — ml/plays

One question of the experiment in [`../README.md`](../README.md). Run everything from the repository
root, where `CLAUDE.md` loads the agreements (`AGENTS.md`, `AGENTS-DM.md`, SE1's QUICKREF).

## Run it

- **Prerequisites:** pixi; `pixi run -e test ...` gives python with numpy and scipy.
- **Raw to report:** `pixi run -e test python ml/plays/run.py` — every number, about 5 s;
  `--small` on a dozen plays; `--judges FILE` checks the code on another table without a ledger.
- **The LLM arm (PLAN_v2):** `python3 ml/plays/elicit.py` asks Claude models through `claude -p`
  (18 calls, on Warren's account; a response on disk is never asked again), then
  `pixi run -e test python ml/plays/llm.py` scores them (`--check`: no ledger).
- **Main product:** a Wild chapter's numbers, printed by a `python/` script; none yet.
- **Fetch / refresh raw data:** `data/raw/pg100.txt` from Gutenberg #100 and `data/raw/judges.csv`
  (built by hand from cited sources); both recorded in `data/raw/MANIFEST.json`.
- **Reset derived data:** none yet; raw is never deleted.

## Check it

- **The full check:** none yet.
- **The doctor:** `./dm --doctor --repo ml/plays`

## Data rules for this repository

- **Raw data:** lives in `data/raw/`, untracked and read-only, never hand-edited.
- **The ledger:** none yet; it will be `dev/docs/ledger.jsonl`, appended by the scoring code.
- **The holdout:** none (proposed; see `dev/docs/QUESTION_v1.md`, *Not applicable*). The contested plays are the reading set, and the model never trains on them.
- **Data about people:** none living; public-domain texts, published judges.
- **Training setting:** off (read from the account by `./dm --doctor`, off since 2026-11-01).
- **Clock:** UTC in the ledger.

## Where things are

- **Working set:** `ml/plays/dev/docs/` — `QUESTION_v1.md` (draft), `FINDINGS.md`; the plan, datasheets
  and ledger as each stage is reached.
