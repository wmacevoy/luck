# Plan — v1 (draft, not yet accepted)

Written **before the outcome is examined** (DM1/F6).

Question: `QUESTION_v1` · Written: 2026-12-08, by Claude Opus 5.5, for Warren to accept · Outcome examined yet? no (development seed 0 only)

## The split

The data are generated, so the split is by seed:

- **Development:** seed 0, budget 2^20 tests. Run as often as the code changes; every run is a ledger
  line.
- **Confirmation:** seed **8885294927195619753**, drawn once on 2026-12-08 with Python's `secrets`
  module and written here before any run used it. Budget 2^28. Run once, from a committed tree
  (the ledger's `commit` has no `+dirty`). A second confirmation run needs a reason in FINDINGS and
  a new seed. The sequential-seed readings use this seed and the 63 after it.

## The holdout

- **Holdout:** the confirmation seed above, kept in this file; nothing is stored, the seed
  regenerates it. Read only by `run.py --seed 8885294927195619753`, which writes every reading to
  the ledger. **Spent once**, from a committed tree, after the development runs, for DECISION-1.

## The readings (33)

| Kind | Readings |
| ---- | -------- |
| null | PCG64, PCG64DXSM, MT19937, Philox, SFC64 (numpy): native, reversed, float53. Python's `random`: native, reversed. SHAKE-256: native, reversed. MT19937 legacy (`np.random.seed(i)`), 64 seeds interleaved: native, reversed. PCG64 (`default_rng(i)`), 64 seeds interleaved: native, reversed. |
| planted | SHAKE-256 with bit 0 set with probability q = 1, 0.51, 0.501, 0.5003: native, reversed. |
| misread | SHAKE-256, 31 bits read as 32. MT19937's 32-bit words read as 64. |

## The metric

C, in bits, of the combined luck of n tests (`maxluck.combine_r2`, the book's combiner), at each
checkpoint 2^k; the stop and its reason (RUN-1).

## The baseline

- **Baseline:** SHAKE-256, chosen 2026-12-08. SHAKE-256 (a cryptographic hash in counter mode, from the standard library): the null reference.
The spread of C over every null reading at the confirmation budget is reported beside each one.

## Predictions, made before the confirmation run

Printed by `run.py --predict` (2026-12-08), from E[r²] under each flaw, computed exactly
(`maxluck.flawed_top_bit_E_r2`), and the expected C = combined luck at R2 = n(1 + E[r²] − 1):

| Planted reading | E[r²] − 1 | Predicted crossing | Expected C there |
| --------------- | --------- | ------------------ | ---------------- |
| bit 0 stuck (q = 1), reversed | −0.654 | 2^7 | −41.3 |
| q = 0.51, reversed | −0.0290 | 2^17 | −44.8 |
| q = 0.501, reversed | −0.00297 | 2^24 | −57.8 |
| q = 0.5003, reversed | −0.000891 | 2^27 | −42.9 |
| every planted flaw, native | ≈ 0 | none | |
| both misreadings | | 2^6 (first look) | |
| every null reading | 0 | none | |

**What would count against the claim:** a null reading that crosses; a planted reversed reading
that crosses more than one doubling from its prediction, or never; a planted native reading that
crosses; a misreading that does not cross at the first look. With z near 6 at the crossing and
noise of about 1 in z, missing by more than one doubling needs noise of about 2.5 to 3 in z: a
chance under 1% per planted reading *(estimated from the normal approximation, not measured)*.

## Slices

None: each reading is reported on its own.

## Departures

None yet.
