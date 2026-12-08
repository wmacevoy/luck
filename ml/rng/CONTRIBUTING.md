# Contributing — ml/rng

The randomness chapter's test (`randomness.tex`): the maximum test, read as luck, run to a
conclusion on today's common generators. Run everything from the repository root, where
`CLAUDE.md` loads the agreements.

## Run it

- **Prerequisites:** pixi; `pixi install --locked -e test` gives the locked python, numpy, scipy.
- **Predictions:** `pixi run -e test python ml/rng/run.py --predict` — PLAN_v1's table.
- **Code check:** `pixi run -e test python ml/rng/run.py --small` — every reading to 2^12 tests on seed 2^63 − 1, a
  few seconds, no ledger.
- **Development:** `pixi run -e test python ml/rng/run.py --seed 0 --budget 20` — about a minute.
- **Raw to report:** `pixi run -e test python ml/rng/run.py --seed 8885294927195619753` — once, from
  a committed tree; about 45 minutes on two cores.
- **Main product:** the confirmation run's ledger lines, and from them the chapter's table.
- **The chapter's table:** `pixi run -e test python ml/rng/run.py --tex 8885294927195619753` writes
  `graphics/rng-table.tex` from the ledger.
- **Reset:** nothing derived is kept; a run regenerates everything from its seed.

## Check it

- **Tests:** `pixi run -e test python ml/rng/test_maxluck.py` (also in `make test`).
- **The doctor:** `./dm --doctor --repo ml/rng`

## Data rules for this repository

- **Raw data:** none; every number is generated from a seed in the ledger.
- **The ledger:** `dev/docs/ledger.jsonl`, appended by `run.py`, one line per reading run, with
  seed, budget, checkpoints, numpy and scipy versions, the `pixi.lock` hash and the commit.
- **The holdout:** the confirmation seed in PLAN_v1, run once (QUESTION_v1, *Not applicable*).
- **Data about people:** none.
- **Clock:** UTC in the ledger.

## Where things are

- **Working set:** `dev/docs/` — `QUESTION_v1.md`, `PLAN_v1.md` (drafts), `FINDINGS.md`, `ledger.jsonl`.
- **Code:** `maxluck.py` (the test, pure functions), `run.py` (generators, readings, runs, ledger).
