# Findings — ml/plays

## Results (2026-12-07)

36 Folio plays; judges: quarto title pages (18 plays), First Folio (36), Dowden 1879 (3), Boas 1896
(4), Riverside 1997 (36); outcome map comedy / tragedy / other fixed before scoring. `ml/plays/run.py`,
ledger `ledger.jsonl` (11 rows), no holdout (QUESTION_v1). Departures in PLAN_v1.

**The floor.** By the rule, 24 plays are agreed and 12 contested: All's Well, Cymbeline, Hamlet,
3 Henry VI, King Lear, Measure for Measure, Richard II, Richard III, The Merchant of Venice, The
Tempest, The Winter's Tale, Troilus. The judges' disagreement is **0.32 bits per play** over all 36,
**0.96 bits** on the contested 12 (the most possible is 1.58). Every judge read the whole play, so no
further case information is available: this is a floor by construction, and it is itself relative
to the judges and the outcome map chosen (0-ness is a promise inside a model, here this one).

| config (best features: wed+prose, by LOO log loss) | LOO log loss | agreed (d=24) | contested (d=12) |
| --- | --- | --- | --- |
| baseline (base rate) | 1.180 | C +24.7 | +2.0 |
| best of 6 feature sets (wed+prose) | 1.085 | +20.2 | −1.4 |
| Folio-matcher, LOO / in-sample / hard in-sample | — | +18.1 / +12.0 / +12.2 | +1.0 / −0.1 / +1.7 |
| spread-fitter (LOO, all plays) | — | +16.6 | −3.3 |

- **The instrument is too weak for Q1/BAR-1 and Q1/BAR-2 as designed.** The three text features predict
  genre barely better than a uniform guess (log loss 1.085 against ln 3 = 1.099); the Folio-matcher
  agrees with the Folio on 39% of plays, leave-one-out. A model that cannot be confident cannot be
  vetoed for confidence: the Folio-matcher reads ordinary on the contested plays even fitted hard.
  Q1/BAR-1 did not fire, and the reason is power, not luck. Reported as a miss.
- **Q1/BAR-2:** the spread-fitter reads −3.3 on the contested plays: on the too-typical side, inside
  the |C| < 5 used for digits (no threshold was set for plays). *Superseded:* read against a right
  model's own zero it is vetoed (see the re-read below).
- **Q1/BAR-3 held, weakly:** no feature tracks the judges' disagreement on the contested plays
  (Spearman ρ −0.21, −0.22, −0.06; luck −0.3, −0.5, −3.5). With these features the falsifier had
  little power, so this supports "genre is essential K1 at the middle" only as far as these features
  go.
- **The judges agree more than any text model can explain.** On the 24 agreed plays, every model
  reads lucky, +12 to +25: unanimous verdicts are improbable under a model that spreads probability.
  Either the judges see what these features miss, or they read each other: the anchoring K4
  (Boas read the Folio; the Riverside read everyone). The multinomial reading assumes independent
  judges; luck is where that assumption shows.

## Results, the LLM arm (2026-12-07, PLAN_v2)

Claude haiku, sonnet and opus (`claude-*-5-5`), each asked 3 times with each of two prompts, in a
fresh `claude -p` with no tools or project context: 18 responses, none dropped, $0.47. `llm.py`, 12
ledger rows (6 planned, 6 re-scored after departure 1). Six readings: charge log₂ 6 = 2.6 coin
tosses to any best. No holdout; n = 36 plays.

**The instrument first (PLAN_v2, departure 1).** A model that is *right* reads −8 to −10 on the agreed
plays and 0 to +4 on the contested ones, by simulation from its own p: the split selects on the
outcome, and half-ties luck on a two-to-five-judge multinomial is not uniform when one outcome
dominates. So the planned thresholds (C ≥ +5, |C| < 5) were set against the wrong zero. The reading
that is fair is **q**: where the observed combined C over all 36 plays falls among 500 worlds in
which the model's p is right (uniform if the model is right; near 1 lucky, near 0 too typical).
*Corrected the same day (PLAN_v2, departure 2):* q's direction is not a confidence direction. A
diffuse model facing unanimous judges also reads lucky (PLAN_v1 re-read, below). So each response is
also read by **closeness**: how near its p sits to the judges' observed fractions, as the share of
right-model worlds that come closer.

| prompt | model | log loss / verdict | q (three asks) | share of right worlds closer | reads |
| --- | --- | --- | --- | --- | --- |
| genre ("what is it") | haiku | 0.46 | 0.48, 0.57, 0.69 | 0.07, 0.46, 0.43 | ordinary |
| | sonnet | 0.42 | 0.97, 0.98, 0.97 | 0.79, 0.89, 0.82 | lucky, and farther from the judges than a right model: overconfident |
| | opus | 0.44 | 0.97, 0.88, 0.99 | 0.88, 0.83, 0.95 | the same |
| judge ("what share of judges") | haiku | 0.36 | 0.98, 0.89, 0.71 | 0.07, 0.00, 0.00 | too close to the judges, with stated zeros that read lucky |
| | sonnet | **0.29** | 0.35, 0.07, 0.06 | 0.00, 0.00, 0.00 | **too close to the judges** |
| | opus | 0.30 | 0.008, 0.002, 0.07 | 0.00, 0.00, 0.00 | **too close to the judges**: too typical |

Beside them: the base rate scored 1.18, the best text model 1.085 (PLAN_v1).

- **"Famously overconfident" held for the two larger models asked what the genre *is*:** both read
  luckier than about 97% of the worlds where they are right, on every ask. Haiku, asked the same,
  hedged (no stated zeros at all) and read ordinary. The effect is modest: about one ask in thirty
  of a right model reads that lucky, and six readings were made.
- **Asked for the judges' spread, every model reproduced it too exactly.** Told the panel and asked
  what share of it says each genre, all three put p closer to the judges' actual fractions than the
  sampling of two to five judges allows: no right-model world came as close for sonnet or opus. That
  is the too-typical signature the book reads as overfitting (Drive), here the signature of having
  read the sources. *Corrected the same day:* this was first written, and posted on the issue, as
  "underconfident: spread its probability wider than the judges do"; that was wrong. The prompt set
  which tail: asserting a genre read lucky, recalling the panel read too typical. Haiku's stated
  zeros (175 under `judge`, none under `genre`) make a few plays read lucky while the rest match.
- **Planned predictions, as written:** P1 (genre, contested C ≥ +5 for every model) **missed**:
  haiku +4.3 (sonnet +8.2, opus +9.4); and a right model reads about +4 there, so the threshold was
  weak anyway. P2 (judge less lucky than genre on contested, every model) **held**: +2.6 < +4.3,
  −3.6 < +8.2, −5.5 < +9.4. P3 (judge, agreed |C| < 5) **missed**: −6.7, −6.9, −8.1; a right model
  reads −7.6 to −8.7 there, so the miss is the instrument's, not the model's.
- **Correction to Results above, and to the posted issue (wmacevoy/data-mining#4):** the agreed
  plays reading +12 to +25 under the text models was offered as possibly "the judges read each
  other". The models that know the plays read the agreed plays where a right model does (agreed C
  within a coin toss or two of the simulation). The judges' agreement is explained by the plays,
  given a model that knows them; anchoring is not needed and was not shown. Part of the +12 to +25 is
  also the split selecting on the outcome.
- **Contamination:** every model has read the judges. This measures how a model reports its
  confidence about a consensus it was trained on, not an independent judgment.

What it changed: PLAN_v2 departures 1 and 2; the scorer reads q and closeness; the anchoring claim
is withdrawn (correction posted on the issue); the "underconfident" reading is withdrawn (second correction posted on
the issue); PLAN_v1 re-read, next.

## Results, PLAN_v1 re-read against right-model worlds (2026-12-07)

Every PLAN_v1 configuration, read against 500 worlds where its own p is right (PLAN_v1, departure of
2026-12-07; first checked: data drawn from a model give q near uniform). `run.py`, 11 more ledger
rows re-scoring the same deterministic fits.

| config | all 36: C (right-model median) q | agreed: C (right) q | contested: C (right) q |
| --- | --- | --- | --- |
| baseline | +22.6 (−0.5) 1.000 | +24.7 (+6.9) 1.000 | +2.0 (−7.4) 1.000 |
| wed / death / prose | +18.1 / +20.9 / +16.7 (≈ −0.4) 1.000 | +22.4 / +25.3 / +20.0 (≈ +6.5) 1.000 | −0.4 / −0.2 / +0.3 (≈ −6.4) 1.000 |
| wed+death / wed+prose / death+prose | +19.4 / +15.5 / +20.2 (≈ −0.4) 1.000 | +24.7 / +20.2 / +25.4 (≈ +6.1) 1.000 | −1.3 / −1.4 / −1.1 (≈ −5.7) 0.98 to 1.00 |
| Folio-matcher LOO / in-sample / hard | +15.7 / +9.6 / +11.2 (≈ −0.5) 1.000 / 0.998 / 1.000 | +18.1 / +12.0 / +12.2 | +1.0 / −0.1 / +1.7; hard: q 0.86 |
| spread-fitter | +11.4 (−0.4) 1.000 | +16.6 (+6.5) 0.99 | −3.3 (−6.5) 0.92 |

- **For a diffuse model the selection runs the other way:** a right base-rate model reads about +6
  on the agreed plays and −6 on the contested ones, because a unanimous panel is improbable under a
  spread-out p. (A confident model gave −8 to −10 and 0 to +4, PLAN_v2.) The zero depends on the
  model; that is why each reading needs its own simulation.
- **Every text model is vetoed** (q = 1.000 over all 36, C +10 to +23 against a right-model ≈ 0).
  The judges are far more concentrated per play than these models allow. "The judges agree more
  than the text models explain" stands, about +6 of the +12 to +25 being the split. The cause is
  the models' ignorance of the plays (the LLMs explain the agreement), not, as far as shown,
  anchoring.
- **Q1/BAR-1, unchanged in substance:** every model is vetoed overall, so luck does not single out
  the Folio-matcher; on the contested plays the hard fit is not vetoed (q 0.86). Still no power.
- **Q1/BAR-2 now misses:** the spread-fitter is not ordinary (q 1.000 overall, 0.92 contested). It
  was first reported as −3.3, "inside |C| < 5"; read against its own zero, it is vetoed with the
  rest. Q1/BAR-3 (Spearman) is not affected.

What it changed: PLAN_v1's bars re-read; Q1/BAR-2 moves from "inside the threshold" to missed.

## Verdicts superseded: C reported, not judged (2026-12-07)

Warren: *"just report the C without interpretation; the point is to keep the uncertainty, and maybe
have some reference values for understanding"* (QUESTION_v2, The bar; PLAN_v2, departure 3). Every
verdict above is **superseded** and kept as the record of what was judged and when: Q1/BAR-1 ("a
miss", "no power"), Q1/BAR-2 ("inside the threshold", then "now misses"), Q1/BAR-3 ("held, weakly"),
and P1 to P3 ("missed", "held", "missed"). "Vetoed", "overconfident" and "too typical" above stand
as descriptions of the q and closeness beside them, not as verdicts. The tables above already report
what Q2/BAR-1 to Q2/BAR-3 ask for: C, the right-model median, and q; the counts are 36 plays (24
agreed, 12 contested), 11 PLAN_v1 configurations, and 6 LLM readings of 3 asks each. Nothing was
re-run.

What it changed: QUESTION_v2's bars; PLAN_v2 departure 3.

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
- **2026-12-07 — a bar that cannot fire.** Q1/BAR-1 assumed a model strong enough to be confident on
  the contested plays. The features are near chance, so the bar could not fire either way, and
  nothing in the plan checked that before the run. DM1/R3 asks for a bar "specific enough to be
  rejected"; it could also ask whether the instrument can reach it (power, or the baseline's
  distance from the bar), before the run. Here the baseline (DM1/T1) is what showed it, after.
- **2026-12-07 — labeller agreement is not independent agreement.** DM1/R7 and the datasheet ask for
  "agreement between two labelers". Here agreement is high and partly inherited (later judges read
  earlier ones). A datasheet could ask whether the labellers saw each other's labels. *Corrected the
  same day:* luck against the text models showed more agreement than *those models* explain; the LLM
  arm shows it is explained by the plays, so this entry no longer has evidence of anchoring here,
  only the known history (Boas read the Folio).
- **2026-12-07 — an instrument read against the wrong zero.** PLAN_v2's thresholds assumed a right
  model reads C ≈ 0; a simulation from the model's own p showed −8 to −10 on a set selected by its
  outcome. DM1/F4 and F6 guard the search; nothing asked what the metric reads when the model is
  right. DM1 could ask a plan, before the run, for the metric's value under a model that is right
  by construction (a simulation is enough), and forbid sets chosen on the outcome as reading sets
  without it.
- **2026-12-07 — the prompt set the sign of an LLM's miscalibration.** The same model was
  overconfident asked what a play *is*, and too close to the judges' actual spread asked what share
  of judges say so: recall, read as too typical. (First written as "underconfident": corrected.) DM1/A3
  treats an agent's output as a claim; a model's stated confidence is a claim whose calibration
  depends on the question asked, and needs reading against outcomes, both tails.
- **2026-12-07 — an agent built the outcome table, and only a sample was re-read.** The judges'
  table was built by a subagent with a citation per cell; the main session re-read the Folio
  Catalogue (all 35 rows, against the scan) and Boas's passage. The quarto, Dowden and Riverside
  cells rest on the subagent's reading. DM1/A3 (an agent's count is a claim) applies to an agent's
  labels too: the datasheet records what was re-read.
- **2026-12-07 — two arms, two different failures of the same instrument.** Digits had a strong model
  and one judge per row (no floor to measure); plays had many judges and a weak model (a floor, no
  power). The scale of 0-ness needs both at once: several judges per row and a model good enough
  to be confident.
