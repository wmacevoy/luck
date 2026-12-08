# Findings — ml/rng

Newest first. Each entry ends with what it changed.

## 2026-12-08 — the confirmation run crashed on a seed too large for legacy seeding

`np.random.RandomState(seed)` refuses seeds of 2^32 or more; the confirmation seed has 63 bits, and
the development seed (0) never showed it. 18 readings had finished. **Changed:** `run.py` maps the
legacy base seed into range and records which code made each line before any line is written
(PLAN_v1, *Departures*); `--resume` finishes a run without repeating a reading. A seed at the top
of its range belongs in the code check, not only in the confirmation run.

## 2026-12-08 — numpy's floats are the top 53 bits of the same word

On seed 0 at 2^12 tests, every 64-bit numpy generator read the same C natively and as `float53`
(PCG64 +0.3 and +0.3; SFC64 −0.9 and −0.9): `Generator.random()` is the word shifted right by 11,
and the maximum depends only on the top bits. MT19937, which builds a float from two 32-bit words,
read differently (+0.8 and −3.1). So for a 64-bit generator the two readings are one, counted twice.
**Changed:** nothing in the runs (both stay, reported side by side); the chapter must not count
them as independent evidence.

## 2026-12-08 — the 2016 runs measured their reader, not most of their generators

Observed by Claude Opus 5.5, from the code and a run; not yet reviewed by a person.

- **The reader.** `testrng/src/rng_dieharder` (github.com/wmacevoy/testrng, last commit
  2016-10-11) runs `dieharder -g <gen> -o -t 1000000` in a loop and pipes the text through
  `src/dieharder_to_binary.c`, which has `#define BITS 31`: it keeps the low 31 bits of every
  number and packs them end to end into 32-bit words.
- **What the generators promise.** Every GSL generator's range, printed with GSL 2.9 (conda-forge)
  on 2026-12-08 by a 20-line C program against `gsl_rng_types_setup()` (since removed with GSL:
  GPL, Warren's decision the same day): ranlux, ranlux389, ranlxs0–2, ranmar, zuf give 24 bits;
  slatec 22; uni 15; knuthran 30; ran3 integers 0..10^9 (not a power of two). R's Knuth TAOCP
  generators give 30 bits *(recalled, not checked)*.
- **So:** packed as 31 bits, those generators' streams carry 1 to 16 bits that are always zero (or,
  for ran3, uneven) in every word, and any test finds that in seconds. In the chapter's
  `tab:maxluck` those generators are rows the table marks "lucky", among them **ranlxs2**, which
  is designed to be strong. Only 9 of the 22 rows (borosh13, rand, coveyou, r250, random8-bsd,
  random8-glibc2, transputer, vax, waterman14) promise 31 or 32 bits, and for the 32-bit ones the
  reader also drops a bit per word, shifting every word's bits by one more place than the last.
- **Also:** the loop restarts dieharder without `-S`, so each million numbers came from a new seed
  that was not kept; the runs cannot be regenerated. *(Inferred from the script; the dieharder logs
  in testrng/dh show a fresh random seed per run.)*
- **Not checked:** that `dieharder -o` printed each generator's raw integer (dieharder is not
  installed here). If it scaled them to 32 bits instead, the zero bits would sit elsewhere, and
  the conclusion (the reader, not the generator, was measured) would still need this rerun.

**Changed:** this arm (QUESTION_v1): the test is kept and its reading is made explicit and
tested; two misreadings, including 2016's, are planted on purpose (BAR-3). The 2016 tables leave
the chapter. An issue on wmacevoy/testrng says the repository is flawed and replaced.

## For DM1

- **2026-12-08 — a holdout that costs nothing.** DM1 treats the holdout as a finite, spendable set
  kept outside the repository (F5). For generated data, a fresh seed drawn once and written in the
  plan before the run does the holdout's work at no cost, and nothing needs to live outside the
  repository. `./dm --doctor`'s holdout row does not fit; this question sets it aside in QUESTION_v1,
  *Not applicable*, with that reason.
- **2026-12-08 — the reading is part of the data.** The 2016 failure was neither the data nor the
  model but how bytes became numbers: a datasheet row ("units") the reader assumed. DM1/R6 asks for
  units per column; for a stream, the unit is the number of random bits per word, and it belongs
  in the datasheet with the same weight.
