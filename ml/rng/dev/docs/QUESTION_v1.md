# Question — v1 (draft, not yet accepted)

Whether the maximum test, read as luck and run to a conclusion, can tell today's common random
number generators from "independent and uniform", and whether it finds flaws of a known size where,
and when, the arithmetic says it should. It replaces the 2016 Max64 runs (`github.com/wmacevoy/testrng`),
whose stream reader was wrong (FINDINGS, 2026-12-08), and keeps only the idea: a statistic with an
exactly known distribution, its luck combined by the book's rule, run until it concludes.

Client: Warren MacEvoy · Date sent: 2026-12-08 · *Tell us what is wrong with it.*

**Status:** drafted by Claude Opus 5.5 on 2026-12-08 from the session's discussion. Every line is a
proposal until Warren accepts it; *(invented)* marks numbers nobody has chosen yet.

## The decision

- **Decision:** what the main text's randomness chapter claims: that luck turns a battery of
  pass/fail tests into one reading that runs to a conclusion, and what that reading can and cannot
  see. The 2016 tables leave the chapter either way.
- **What we would do if the answer came out the other way:** if a planted flaw is found far from
  where its size predicts, the luck machinery (or its use here) is wrong, and the chapter says so
  instead of claiming the test; if a null reading crosses, the generator or the reading is reported
  as found, after the reading is checked by hand.
- **DECISION-1** *(since v1)* *(judged)* The chapter replaces Max64 with this test and reports the
  2016 tables as a reading failure. Judge: Warren, on the confirmation run's ledger.

## Fundamental shape

Held by: Warren MacEvoy

- **PIPE-1** *(since v1)* *(judged)* Main-text luck only: the book's exact combiner, unmodified
  (`ml/lucklib.py`); both tails are evidence; readings are reported separately, with their count.
- **PIPE-2** *(since v1)* *(judged)* Every number the chapter uses is printed from a seed by
  `ml/rng/run.py`, each run a ledger line; numpy, scipy and Python's standard library only.
- **PIPE-3** *(since v1)* *(judged)* The unit is a *reading*: a generator and how its words are read.
  A result is never about a generator alone.
- **Says no to:** GSL and dieharder (GPL; and the question is about today's choices, not 2016's);
  generators nobody uses now; a pass/fail verdict.
- **Exceptions:** none yet.

## People in the data

None. Every number is generated.

## Bias

- **BIAS-1** *(since v1)* None measured: no person is scored and no group is named, so no bias
  measure applies (*Not applicable*). The nearest analogue, a generator family read worse than
  others, is BAR-1's per-reading report.

## Definitions

- **KIND-1** *(since v1)* The kind of claim: described (the luck of each reading at n tests), and,
  for the planted flaws, predicted (the checkpoint at which the luck crosses), checked against runs.
- **UNIT-1** *(since v1)* One reading: a stream of words from one generator and seed, read one way
  (native bits; bits reversed, so the low bits are the top; numpy's 53-bit floats).
- **TEST-1** *(since v1)* One test: the maximum M of S = 19 consecutive values on [0, N), N = 2^w,
  with luck L = P(M > m) + P(M = m)/2 under "independent and uniform", exactly (`maxluck.py`).
- **RUN-1** *(since v1)* A run reads C at n = 2^6, 2^7, ... tests and stops when |C| reaches
  30 + log₂(looks so far), or at the budget 2^28; past it, it doubles at most twice while a trend
  builds (|C| ≥ 10, three looks growing the same way).

## The bar

**No threshold, no verdict**, as in `ml/digits` Q2: each bar names what is expected and what is
reported, and the judge of DECISION-1 reads the numbers. The 30 in RUN-1 is where a run *stops*,
not a verdict: past it, look for a fault in the machinery before a finding.

- **BAR-1** *(since v1)* Expected: no null reading crosses within its budget. Reported: C, n, and
  the stop, per reading; the spread of C over the null readings is the instrument's own reference.
- **BAR-2** *(since v1)* Expected: each planted flaw read reversed crosses within one doubling of
  its predicted checkpoint (PLAN_v1), and read natively it does not cross (the maximum cannot see
  the low bit). Reported: predicted and observed checkpoint, and C.
- **BAR-3** *(since v1)* Expected: both misreadings (2016's 31 bits read as 32; MT19937's 32-bit
  words read as 64) cross at the first look. Reported: C at the first look.

## The price of each error

| Error | What it looks like here | Who pays | Relative cost |
| ----- | ----------------------- | -------- | ------------- |
| False positive | A good generator is "found" | its users, needlessly alarmed; the book | high |
| False negative | A flaw is missed | the reader who trusts the test | moderate: the planted flaws bound what is missed |

## Envelope

- **Data:** generated; up to 2^30 tests × 19 values per reading.
- **Labels:** none.
- **Compute:** about 45 minutes on two cores for the confirmation run (measured: 2–5 minutes per
  reading at 2^28 tests on one core of an AMD EPYC Milan).
- **Expert time:** Warren's, to judge DECISION-1.
- **Inference, freshness:** not applicable.

## Assumptions (K4s), read back to the client

- "We're assuming numpy's and Python's generators, as shipped in the locked environment, are what
  people use today. True?" — _not yet asked_
- "We're assuming SHAKE-256 in counter mode is indistinguishable from uniform by this test, so it
  serves as the null reference and the base for planted flaws. True?" — _not yet asked_
- "We're assuming a maximum over 19 values is a fair heir to Max64, although it sees only a word's
  top bits unless they are reversed. True?" — _not yet asked_

## Not for

- Certifying any generator: a reading that does not cross has not been shown random, only not
  found, by this statistic, within this budget.
- Cryptographic claims.

## Not applicable

| Row | Why |
| --- | --- |
| Bias, slices, people in the data | No person, group, or record about one is involved. |
| Holdout outside the repository | The data are generated; a fresh seed, drawn once and recorded in PLAN_v1 before the run, plays the holdout's part. |

## Not yet answered

- Whether the chapter keeps its second section (the luck of dieharder's own p-values, table
  `tab:dieluck`), which did not go through the 2016 reader. The 2026-12-08 draft drops it with the
  rest of the 2016 results (it is in git history before that date): it cannot be regenerated here
  without dieharder, and its Max64 column came through the reader — Warren.
