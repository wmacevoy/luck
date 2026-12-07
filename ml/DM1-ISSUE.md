# Issue for wmacevoy/data-mining (v1.6): posted 2026-12-07 as https://github.com/wmacevoy/data-mining/issues/4

**Title:** Field report: essential K1 in the outcome, from a two-arm experiment on luck (SE1 v1.9, DM1 v1.6-rc.1)

Written 2026-12-07 by Claude Opus 5.5 with Warren MacEvoy, from `ml/digits/dev/docs/FINDINGS.md` and
`ml/plays/dev/docs/FINDINGS.md` in the luck repository, each entry dated and observed. One project,
one day, one model family: weigh it as a single field report.

## What was run

Two questions, vendored at SE1 v1.9 and DM1 v1.6-rc.1, each its own DM1 question directory:

- **digits**: MNIST 1s and 7s, logistic regression, holdout (new writers) outside the repository,
  spent once. One label per image.
- **plays**: the 36 First Folio plays, genre verdicts from five cited judges (quarto title pages,
  the Folio, Dowden, Boas, the Riverside), three text features. No holdout.

Both read with *luck* (the book's two-tailed statistic: lucky = the observation is improbable under
the model's claim; too typical = it is more probable than the claim allows).

## Headline: the outcome itself has a degree of 0-ness

Warren's correction during the run: **the goal is 0-ness, not "is it a K0".** There are no absolutes
in reality; a K0 is a promise that one is working inside a model, which may or may not apply. So K0
and essential K1 are one scale.

- DM1/U11 reframes SE1/U10 for the *decision* (whether a result is worth acting on). Nothing reframes
  it for the *label*. The question template's outcome line asks for one outcome "written so it could
  be a query"; here the outcome was a spread of judges' verdicts, and its degree was the result.
- U11's "an AUC of 0.91 is K0" holds only inside the model that computed it (this test set stands for
  the use). How much 0-ness it has is how well that promise holds, and luck is one way to read that.
- **One label per row makes essential K1 invisible, not absent.** MNIST has one judge per image, so
  the floor of judge disagreement could not be measured at all. The plays, with up to five judges,
  gave a floor of 0.32 bits per play (0.96 on the 12 contested plays). Proposal: before an outcome
  is treated as near-K0, find a sample read by more than one judge; the datasheet's labeller
  agreement line is optional today.
- **Agreement is not independent agreement.** On the 24 plays every judge agreed on, every model read
  lucky (+12 to +25 coin tosses): the judges agree more than the cases explain, and later judges read
  earlier ones. The datasheet could ask whether labellers saw each other's labels.

## Other lessons

1. **Calibration found what accuracy hid.** The digits model chosen on validation log loss scored
   99.45% accuracy on new writers, and was overconfident by 8 coin tosses: 10 of its 12 errors were
   confident "1"s labelled 7. DM1/T1's metrics do not name calibration, and none reads both tails;
   strongly regularised models were *under*confident by thousands of coin tosses, which accuracy
   also does not show.
2. **An unrecorded group defeats DM1/F7 silently.** MNIST has no writer IDs, so validation shared
   writers with training and read the model ordinary (−4.1); the holdout's new writers read it lucky
   (+8.3). Only the set that must not be searched on honoured the grouping. DM1 could ask the plan to
   say when a grouping that matters cannot be enforced, and that validation is then optimistic.
3. **A bar that cannot fire.** The plays' BAR-1 expected luck to veto a model fitted hard to the
   Folio. The features were near chance (log loss 1.085 against ln 3 = 1.099), so no model was
   confident and the bar could not fire either way. DM1/R3 asks for a bar specific enough to be
   rejected; it could also ask whether the instrument can reach it before the run.
4. **The kind of claim decides waivers the instrument needs.** Both questions are *described* (the
   floor, in bits), measured with a fitted, searched model. `dm.py` lets a described claim set aside
   the plan and the ledger, which are exactly the records that catch overfitting to the judges. The
   template's *Not applicable* note names only predicted and explained. Should set-asides follow the
   instrument as well as the claim?
5. **A holdout cannot be fenced from a model that has read the literature**, and the planner may
   already know the outcome. Any hosted model has seen the Folio's genres. The guards used: every
   verdict built from a cited source, and the contested set defined by a rule on the table. DM1/F6
   could ask the plan to state what its writer already knows of the outcome.
6. **An agent's labels are claims.** The judges' table was built by a subagent with a citation per
   cell; the main session re-read a sample (the whole Folio Catalogue against the scan, Boas's
   passage). DM1/A3 covers an agent's counts; it could cover an agent's labels.
7. **The ledger counts rows, not decisions.** A bug fix and a holdout run rescored the same 25 digits
   configurations: 81 validation rows. Spending the holdout once on two models wrote two rows, and
   the doctor reports "spent 2 time(s)". The ledger template has no "same configuration as row n" and
   does not say whether a spending is a decision or a row.
8. **An LLM is a model like any other, and famously overconfident.** Its stated probabilities and
   its labels are claims, read with the same instruments as a fitted model's; neither is a judge's
   verdict for free. (A follow-up arm reads an LLM's genre probabilities against the plays' judges;
   results will be added here.)

## rc.1 release mechanics

`dm.py` has `RELEASE = "v1.5"`; `AGENTS.md` says "This copy is from **v1.6**" but links `tree/v1.5`
for the IDs, the index, the CHANGELOG and ADOPT; ADOPT step 2 checks out `v1.5`; every template links
`blob/v1.5`.

## The doctor (minor)

- The holdout row passed `../luck-holdout/digits/` before the directory existed, and a sibling
  directory is readable by the agent: the row checks where the line says, not that it is fenced.
- Paths in a question's `CONTRIBUTING.md` are read from the question's directory; the template does
  not say so.
- Parsers are line-shaped: "Outcome examined yet? **no**" across two lines read as `?`; a backticked
  function name on the *Holdout* line was read as a path; `KIND-n` is read after its first colon only.
  None of the messages says what was expected.
- The ledger's writer is found only among tracked files, so an uncommitted scorer reads as "appended
  from memory?".

---

# Follow-up comment for #4: posted 2026-12-07 as https://github.com/wmacevoy/data-mining/issues/4#issuecomment-7495219710

**The LLM arm, and a correction.**

Claude haiku, sonnet and opus (5.5), each asked 3 times, in a fresh session with no tools or
context, for genre probabilities on the 36 plays under two prompts: "what is it" (comedy / tragedy /
other) and "what share of these named judges says each". Read against the judges by luck; $0.47.

1. **Correction to "Agreement is not independent agreement" above.** I wrote that the judges agree
   more than the cases explain and that later judges read earlier ones. The models that know the
   plays read the agreed plays just where a right model would. The agreement is explained by the
   plays; anchoring was not shown. The text models' +12 to +25 came from weak models and from a
   reading set selected on its outcome (2, next).
2. **An instrument read against the wrong zero.** I set thresholds assuming a right model reads
   C ≈ 0. Simulating the judges from each model's own p, a right model reads −8 to −10 on the
   agreed plays and 0 to +4 on the contested ones: the split selects on the outcome, and half-ties
   luck on a few-judge multinomial is not uniform. Nothing in DM1 asked what the metric reads when
   the model is right. Proposal: before the run, the plan gives the metric's value under a model
   right by construction (a simulation is enough). A reading set chosen by its outcome is not used
   without that value.
3. **The prompt set the sign of the miscalibration.** Against 500 worlds where the model is right
   (q: share of those worlds that read less lucky):
   - Asked what a play *is*, sonnet (q 0.97, 0.98, 0.97) and opus (0.97, 0.88, 0.99) were
     overconfident. Haiku hedged and was ordinary.
   - Asked for the judges' spread, opus was *under*confident (q 0.002 to 0.07). Sonnet was
     ordinary to under, and haiku leaned over.

   Every LLM beat the text models by far: log loss per verdict 0.29 to 0.46, against 1.09. A
   stated confidence is a claim whose calibration depends on the question asked. Read it against
   outcomes, both tails (lesson 8).

Six readings, charged log₂ 6; one model family; every model has read the judges. Details:
`ml/plays/dev/docs/FINDINGS.md`, *Results, the LLM arm*; plan `PLAN_v2.md` with its departure.

---

# Second follow-up comment for #4: posted 2026-12-07 as https://github.com/wmacevoy/data-mining/issues/4#issuecomment-7496467228

**A correction to my correction, and the first arm re-read.**

1. **"Underconfident" was wrong.** In the comment above I read opus under the `judge` prompt (q 0.002
   to 0.07) as underconfident. A direct check says the opposite of hedging. Under that prompt, all three
   models put their probabilities closer to the judges' actual fractions than the sampling of two to
   five judges allows: for sonnet and opus, none of 500 worlds where the model is right came as
   close. That is the too-typical signature luck gives an overfit model, here the signature of having
   read the sources. Asserting a genre read lucky; recalling the panel read too typical.
2. **Lucky is not a direction of confidence.** Re-reading the text models of the first arm the same
   way, every one is vetoed (q = 1.000), because it is too *diffuse* for judges who agree. Luck says
   the data are improbable under the model; overconfidence is one cause and ignorance another. The
   zero moves with the model too: a right diffuse model reads about +6 on the agreed plays, and a
   right confident one about −9. This strengthens item 2 above. The metric's value under a right
   model has to be simulated for each model, not once per plan.
3. **One bar moves:** the spread-fitter, first reported inside the threshold, is vetoed once it is read
   against its own zero.

---

# Third follow-up comment for #4: posted 2026-12-07 as https://github.com/wmacevoy/data-mining/issues/4#issuecomment-7499667464

**Third note: the bars stop judging, and a doctor misfit.**

1. **The digits arm, re-read against worlds where each model is right, is centred.** Right-model
   medians fall between −1.0 and +0.4 bits, so its raw readings stand: +35 on new writers for the hard
   fit, +8 for the chosen model. The plays' moving zero came from few judges per play and a split
   that selects on the outcome. Neither applies here. Whether an instrument needs this check can't be
   told in advance; running it is cheap.
2. **The bars now report C and judge nothing** (owner's decision, 2026-12-07: *"just report the C
   without interpretation; the point is to keep the uncertainty, and maybe have some reference
   values for understanding"*). Every reading gives three things: C; the median and range of C over
   worlds where the model is right; and the counts of cases and readings, so the reader pays log₂
   of them. A fixed table gives reference values: 4.3 bits ≈ p 0.05, 20 ≈ one in a million, 21.7 ≈
   5σ, 30 ≈ where the machinery itself starts to lie. The earlier verdicts against invented
   thresholds are kept, marked superseded. DM1/R2 and the question template assume a bar that can
   veto. A described claim may have expectations to report against and no veto at all. The guide
   doesn't say whether that is a question without a bar or a bar of another kind.
3. **Doctor: a deliberate citation of an older version reads as stale.** When the bars moved to v2,
   `question citations` failed 16 + 27 citations of `Q1/BAR-n` in the v1 plan, the scorers and the
   phase 1 results. Each correctly names what phase 1 was judged by. Rewriting them to `Q2` would
   edit history to pass a check (SE1/U9). There is no way to mark a citation as intentionally of an
   earlier version, for example inside a section that says it is superseded. Left failing.
Details: `ml/digits/dev/docs/FINDINGS.md` (*re-read against right-model worlds*; *Verdicts
superseded*; *For DM1*) and both arms' `QUESTION_v2.md`, *The bar*.

---

# Fourth follow-up comment for #4: posted 2026-12-07 as https://github.com/wmacevoy/data-mining/issues/4#issuecomment-7499790111

**Doctor bug: "no holdout" counts as a holdout spending.**

`spent()` (dm.py, v1.6-rc.1) treats a ledger row as a spending when its `split` field contains the
word "holdout":

```python
if str(k).lower() == "split" and "holdout" in v:
    return True
```

A question with no holdout writes `"split": "agreed / contested by rule; no holdout"` on every row,
so `ml/plays` reports "holdout spent 23 times" when it has no holdout at all. The `holdout` key's
own check already accepts "no"; the `split` check has no such exception. Suggested fix: count a
spending from the `holdout` field only, or skip `split` text that says "no holdout".

*Erratum, posted 2026-12-07 as https://github.com/wmacevoy/data-mining/issues/4#issuecomment-7499801149: the doctor now reports "holdout spent 40 time(s)", one per plays ledger row; 23 was the count when the bug was first seen.*
