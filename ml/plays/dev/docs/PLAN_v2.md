# Analysis plan — v2 (draft, not yet accepted)

PLAN_v1 holds for everything not named here. v2 adds one instrument: **an LLM's genre
probabilities**, read against the same judges with the same luck. Warren approved the new data source
on 2026-12-07 ("experiment on a new data source"), after the remark that "llms are famously
overconfident". The plays arm lacked a confident model (FINDINGS, Results); an LLM is one.

Question: `QUESTION_v1` · Written: 2026-12-07, by Claude Opus 5.5, for Warren to accept · Outcome examined yet? yes, since 2026-12-07 (18 calls)
The judges' table *has* been examined (PLAN_v1). *Caveat:* the models read below have read the
literature the judges belong to; this measures their confidence, not their independence (FINDINGS,
For DM1, item 5).

## Source

`DATASHEET-llm.md`. Two prompts, fixed before any call, in `ml/plays/prompts/`:

- **`judge.txt`** (sha256 25ac5483a36a…): the probability that a judge drawn at random from the
  panel that printed a verdict on the play puts it in each category. The panel is named. A calibrated
  answer here *is* the judges' spread: the 0-ness question.
- **`genre.txt`** (sha256 cf3168bc840f…): "your probability that it is a comedy, a tragedy, or
  other". The "is it a K0" question: it asks for the genre as if it had one.

Models: `haiku`, `sonnet`, `opus` (Claude Code aliases; the canonical ID is recorded from each
response). Each (model, prompt) is asked **3 times**, in a fresh `claude -p` session in an empty
temporary directory, with no tools, no MCP, no settings and the system prompt "You are a helpful
assistant.": 18 calls. All 36 plays in one call, in the order of the prompt.

## Split

- **Holdout:** none (QUESTION_v1, *Not applicable*), as PLAN_v1. Every result says "no holdout; n = 36".

## Metric

As PLAN_v1: luck of the judges' counts under the model's p, per play, combined, read separately on
the 24 agreed and 12 contested plays; log loss per verdict beside it. A stated probability under
**0.001** is floored there and the vector renormalised (a stated 0.00 means under 0.005, not
impossible); the number of floored cells is reported. A play missing from a response, or a response
that is not JSON, is reported and dropped, not repaired.

**Readings:** 3 models × 2 prompts = 6, charged log₂ 6 = 2.6 coin tosses when a best is named.
**Spread:** each reading is the median C over its 3 asks; the range is reported (the seed spread,
DM1/F7; the sampling temperature is not under our control).

## Predictions (written before any call; thresholds *(invented)*, superseded by departure 3)

- **P1, overconfidence:** `genre` reads lucky on the contested plays, **C ≥ +5**, for every model.
  *Counts against:* any model with C < +5 there.
- **P2, asking for the spread helps:** for every model, `judge` reads less lucky than `genre` on the
  contested plays. *Counts against:* any model where it does not.
- **P3, an anchored judge:** on the agreed plays, `judge` reads **|C| < 5**: it shares the judges'
  consensus, where every text model read +12 to +25. *Counts against:* |C| ≥ 5.
- **Not predicted:** whether `judge` is calibrated on the contested plays (C within ±5). Reported.

## Ledger and code

- `ml/plays/elicit.py`: makes the calls; each response is kept verbatim in
  `data/raw/llm/<prompt>-<model>-<k>.json` (read-only, in `data/raw/llm/MANIFEST.json`). Re-running
  makes no call whose response exists.
- `ml/plays/llm.py`: scores every response; one ledger row per (model, prompt), with the per-ask C.
- Small before large (DM1/T13): one `haiku` / `judge` call first, to check the parsing.

## Departures

- 2026-12-07, **1: the thresholds assumed a right model reads about 0, and it does not.** Found
  after the 18 calls were scored, before any write-up. Simulating the judges from each model's own p
  (same number of judges per play), a *right* model reads −8 to −10 on the agreed plays and 0 to +4 on
  the contested ones. Two causes: the split selects plays on their outcome, and half-ties luck on a
  few-judge multinomial is not uniform when one outcome dominates, so the book's combiner, unmodified,
  is not centred on 0. Added, as the reading the predictions are judged by beside the planned one:
  **q**, the fraction of 500 right-model worlds whose combined C over all 36 plays (no split) is below
  the observed one; q near 1 is overconfident, near 0 underconfident. The planned readings are kept
  and reported. The six ledger rows before this have no q; six rows after it re-score the same 18
  responses.
- 2026-12-07, **2: q's direction is not a confidence direction; closeness added.** Departure 1 read
  q ≈ 1 as overconfident and q ≈ 0 as underconfident. Re-reading PLAN_v1 showed diffuse text models
  at q ≈ 1 too: lucky means only that the data are improbable under the model. So each response is
  also read by **closeness**: the mean total variation between its p and the judges' observed
  fractions, against worlds where it is right (share of those worlds closer). Near 0 means p matches
  the observed spread more exactly than the judges' own sampling allows: the too-typical signature
  of having fitted, or read, the outcome. Six more ledger rows re-score the same 18 responses.
- 2026-12-07, **3: C is reported, not judged.** Warren: *"just report the C without interpretation;
  the point is to keep the uncertainty, and maybe have some reference values for understanding"*
  (`ml/digits/` Q2/BAR-1 to Q2/BAR-3; `ml/plays/` QUESTION_v2). P1 to P3's thresholds (C ≥ +5,
  |C| < 5) no longer decide anything. Each reading is reported with the right-model median and range
  (departure 1), closeness (departure 2), and the counts (36 plays, 6 readings, 3 asks each). The P1
  to P3 verdicts in FINDINGS stay, marked superseded. No response was re-scored for this.
