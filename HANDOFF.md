# Handoff — 2026-12-07

From a laptop session (Claude Opus 5.5 with Warren) to a fresh cloud session. Read this whole file
before acting. The laptop's Claude memory does not travel; everything it held that matters is in
§5. Delete this file once its three tasks are done or moved into the repository's working set.

**Order of work, as Warren asked:** (1) vendor the software-engineering (SE1) and data-mining (DM1)
guides into this repository; (2) the ML experiment on luck and *essential K1*; (3) the write-up as
Wild chapters. Each needs Warren's decisions at the points marked **Decide**.

---

## 0. State of the repository when this was written

- `master` at `e7c109e` was pushed. After it, this session wrote, uncommitted:
  - `normal.tex` — paragraph "Landing at the top" (asymmetry: luck accumulates from any single
    experiment, unluck needs all of them; in low dimensions landing at the top is not
    extraordinary).
  - `wild/drive.tex` (new, `ch:drive`) and `wild/main.tex` (new Part "Driving Luck") — the first
    Drive chapter, "Driving luck: tuning without overfitting". Lead: **luck explains overfitting**
    (too typical in-sample, lucky on new data) **and points to the cure**.
  - `python/drive_kalman.py` (new) — every number in `drive.tex`. `python3 python/drive_kalman.py`
    for the scenarios, `... dose` for the dose-response table.
  - `HANDOFF.md` (this file).
  If those are not on `master` in your clone, stop and ask Warren; they exist only on the laptop.
- **Warren's own uncommitted work stays out of every commit:** `cpp/*` (btluck, btwalk, the
  `*_luck_test` sources and binaries), `scilab/mnluck.sci`, `R/1`, `R/climate-2.R`, `summary.tex`,
  `snart.pdf`, `.viki/`, `.vikiignore`, `claude-resume`. They may not be in your clone at all.
- Build: `./build.sh` (pixi + tectonic) → `pdfs/main.pdf`, `pdfs/wild.pdf` (Wild was 46 pages,
  clean). Tests: `pixi run -e test test`. See `CLAUDE.md`.

## 1. Task 1 — vendor SE1 and DM1

Follow SE1's `ADOPT.md` step 1–2 and DM1's README "Teams adopting it". Public repos:
`https://github.com/wmacevoy/software-engineering`, `https://github.com/wmacevoy/data-mining`.

Sketch (check ADOPT.md at the chosen release first; it is the authority, not this):

```sh
git clone --depth 1 --branch <SE1 tag> https://github.com/wmacevoy/software-engineering.git /tmp/se1
git clone --depth 1 --branch <DM1 tag> https://github.com/wmacevoy/data-mining.git /tmp/dm1
mkdir -p vendor/se1 vendor/dm1
cp -r /tmp/se1/{guide,README.md,GLOSSARY.md,CHECKLISTS.md,LICENSE,AGENTS.md,QUICKREF.md} vendor/se1/
cp -r /tmp/dm1/{guide,README.md,GLOSSARY.md,CHECKLISTS.md,LICENSE,AGENTS.md,templates} vendor/dm1/
cp vendor/se1/AGENTS.md AGENTS.md ; cp vendor/dm1/AGENTS.md AGENTS-DM.md
cp /tmp/se1/{se,se.ps1,se.py} . ; cp /tmp/dm1/{dm,dm.ps1,dm.py} .      # if Warren wants the doctors
```

Then add imports to the **existing** `CLAUDE.md` (keep its content; it is this repo's guide):
`@AGENTS.md`, `@AGENTS-DM.md`, `@vendor/se1/QUICKREF.md`. Do not edit the vendored copies; local
rules go in `CLAUDE.md`, which wins where they disagree.

**Decide (Warren):**
- **Releases.** Latest tags seen: SE1 **v1.9**, DM1 **v1.5**. DM1 v1.5's AGENTS.md *extends SE1
  v1.8*. Vendoring SE1 v1.9 beside it is a mismatch `dm --doctor` reports. Options: SE1 v1.8 to
  match DM1, or v1.9 and accept the row. Re-check tags; there may be newer ones.
- **Training setting** — ADOPT.md says the owner decides it before any agent reads the code (SE1/O8).
- **Scope.** This is a book plus numerical backends, not a product. Which of the working set
  (`dev/docs/`, requirements, queue, check command, definition of done) applies is Warren's call.
  The likely fit: DM1's project layout for the ML experiment only (one run is one project:
  `dm --doctor --repo <dir>`), with its question, plan, ledger, datasheets.
- **Phrase test** (ADOPT step 2): after the imports, a *fresh* session must quote a phrase only
  AGENTS.md holds without opening a file. Run it where the agents run.

**Caution about my reading.** The laptop's `../data-mining` checkout was on branch
`field-report-1` (2026-11-02), older than v1.5, and I cited DM1 principles from it (U4, U6, U8, F4–F9,
R2, R10, T9, H6, O11). Re-read them at the vendored release before citing; IDs or text may have
moved. SE1 was read at v1.9 (U1–U7, U10, GAPS "Decided without a trial: essential K1").

## 2. Task 2 — the ML experiment

### The idea (Warren's, sharpened in discussion)

MNIST-style training leaves out uncertainty: one person's 1 can be someone else's 7, or the same
person's on another day. Optimizing for *match* is wrong, akin to ML for "justice". In SE1 terms
(**SE1/U10, essential K1**): some K1 never converts to K0; a proxy taken for K0 is K3; "a proxy may
veto, only the judge may pass". U10 is *decided without a trial* (SE1 GAPS.md); its falsifier:
"across projects, no proxy is found that judges reject once it is optimized hard."

Warren's distinctions, which organize the experiment (in the order he made them):

- **7 vs 1:** a true version is claimed to exist in the writer's head when they wrote it; the ink
  lost some of it.
- **Justice:** nobody has a true version, **nor can they**.
- **Shakespeare, author included:** minds do not (cannot) know themselves. Had Shakespeare labelled
  a play himself, that label would be one more judge's verdict. **There is no K0 to be found
  anywhere.**
- **Settled 2026-12-07: they are all essential K1, by degrees.** Justice and friendship are the
  real blur. The digit is not a K0 behind a lossy channel: its nearest thing to K0 is the printed
  prompt on the form, a judge so widely agreed with that it is *almost* K0. So essentialness is a
  **quantity**, not a category, and the experiment measures it at two points on the scale.

| | 7 or 1 | comedy or tragedy | justice, friendship |
|---|---|---|---|
| degree of essential K1 | small: the blur is thin | middle: most plays agreed, a few blurred | the real blur |
| nearest thing to K0 | the printed prompt (a near-unanimous judge) | none; the author's label is one more judge | none |
| more case information | shrinks the spread, down to a small floor | leaves the spread on contested plays (every judge read the whole play) | — |
| log loss converges on | the spread of verdicts, nearly one-hot | the judges' spread | — |
| luck can | veto, and pass *up to the small degree* | veto; passes only where judges agree | veto |
| in the experiment | arm A | arm B | motivation, not an arm |

**Measuring the degree** (proposed in discussion, untried): the degree of essential K1 is the
judges' disagreement that remains once the case is fully known, in bits — the floor that more case
information cannot lower. Luck supplies the check that a model has reached the floor and not gone
below it (below it is too typical: the model agrees with one judge more than judges agree with each
other). This turns SE1/U10 from a category into a measurement, and gives it a falsifier that can
fire: a K1 thought essential whose floor goes to zero as case information grows. The two arms are
U10's missing trial at two degrees: for digits the proxy should nearly convert, luck staying
ordinary down to a thin floor; for Shakespeare luck should veto the hard-optimized proxy on the
contested plays, whose floor does not move with more case information. Report the two floors side by
side; the write-up's thesis is the scale, not a dichotomy.

### How luck reads a classifier (main-text luck, no variants — see §5)

- **Calibration counts:** bin by stated confidence; hits vs expected is binomial luck per bin;
  combine with the book's exact combiner (`sec:combine-exact` in `normal.tex`). Discrete counts
  with big atoms make the radius translation approximate — enumerate exactly where cheap (the tea
  chapter does).
- **Judges' votes:** per item, k of J judges vs the model's p → binomial (or multinomial) luck;
  combine exactly.
- **Worked check, computed:** a model that says 99% on 60,000 training items and is never wrong
  predicted ~600 errors, saw 0: exact binomial luck **C ≈ +869** (log₂ P(K=0) = −870). Lucky
  against its own claim.
- Two-tailed, as always: **lucky** = surer than reality supports; **too typical** = agrees with the
  recorded labels more than judges agree with each other (learned the judge, not the case — the
  "historical bias" row of DM1/R10, made measurable). Ordinary luck earns a look; only the judge
  passes.

### Arm A — 7 vs 1 (thin blur)

1. **MNIST, 1s and 7s only.** NIST forms prompted the digits, so the label approximates intent
   (*verify*; a few known MNIST label errors are probably writer slips — the "label = intent"
   assumption is a K4, write it down). Train and test writers are disjoint. Readings: the Drive
   overfitting signature against intent labels (too typical in-sample, lucky on held-out), and
   calibration-bin luck. MNIST has no writer IDs, so no writer-conditioning test here. (NIST's
   source data may keep writer identity — *verify* before relying on it.)
2. **Self-collected forms, tea-chapter style** (needs Warren and volunteers): a few writers, two
   days, prompted 1s and 7s, some written fast. Intent known by construction. Enables: writer
   conditioning (prediction: knowing the writer shrinks uncertainty while luck stays ordinary);
   same-person-different-days; **the writer as a blind reader of their own shuffled ink weeks later**
   — the one case where the head that held the truth is also a judge.
3. **Where the digit's nearest K0 lives** (Warren confirmed 2026-12-07): not in the writer's
   self-knowledge — minds cannot know themselves — but in the **printed prompt** on the form,
   external and fixed before the pen moved. The prompt is still a judge, only a near-unanimous one;
   the digit is essential K1 to a small degree. The writer-as-blind-reader test measures whether the
   ink carries the prompt back to its own author. A writer slip (prompted 7, wrote 1) is the prompt
   and the ink disagreeing; label with the prompt and count the slips as part of the floor.

### Arm B — comedy vs tragedy (middle blur)

- Units: the 36 First Folio plays (+ *Pericles* optionally). Public-domain texts (Project Gutenberg;
  Folger texts are CC BY-NC).
- Judges, a handful of fixed classifications: quarto title pages (lifetime), First Folio (1623),
  Dowden (romances, 1875), Boas ("problem plays", 1896), one modern edition. **Every entry must be
  built from sources, not memory.** Recalled from the discussion, all *to verify*: Troilus — 1609
  quarto preface "comedy", title page "Historie", Folio "Tragedie" yet absent from the catalogue;
  Cymbeline among the Folio tragedies; Tempest and Winter's Tale Folio comedies, later romances;
  Measure for Measure, All's Well, Troilus as Boas's problem plays; Richard III titled "Tragedy" but
  placed in Histories. Epigraph candidate: Polonius, *Hamlet* II.ii, "tragical-comical-historical-
  pastoral".
- **No judge is privileged, the author included.** Minds do not (cannot) know themselves, so even
  a label in Shakespeare's own hand would be one more verdict in the spread, not a K0 to score
  against. Where an author's or a lifetime label exists (the quarto title pages, chosen by
  publishers, are the nearest), it enters as a judge like the others. Never fit or score against a
  "true" genre: there is none to find. The write-up should say this outright — it is what
  separates the arms more sharply than "nobody wrote it down".
- Model: very few knobs (n is tiny — the Drive chapter's measurements-per-knob point): a handful of
  word counts or ending features (Act 5 weddings vs bodies), trained only on plays all judges agree
  on.
- Readings: (i) fitted to the Folio's single label — expect the overfitting signature and confident
  verdicts on the contested plays; (ii) luck against the judges' spread — prediction: vetoes the
  Folio-matcher, a model that outputs the spread reads ordinary; (iii) the essential test — does any
  text feature shrink judge disagreement on contested plays?
- Name the K4s: judges are not independent (Boas read the Folio) — the anchoring echo; the outcome
  space itself is a judgment ("romance", "problem play" were added by judges); luck will be a few
  bits (small data, honest).

### Process (DM1 applies to this part)

- Write the question and the **plan before looking at outcomes** (DM1/F6), including the predictions
  above, so a miss is reported as a miss. Keep a ledger of every scored configuration. Split off
  held-out writers first (DM1/F5).
- Keep code beside the existing pattern: `python/` scripts that print every number a chapter uses,
  numpy/scipy only if possible (pixi `test` env has numpy, scipy, sympy). Downloads go in an
  untracked data directory; record where and when.

## 3. Task 3 — the write-up

Two Wild chapters, the digits arm and the Shakespeare arm, adjacent, in the voice of the existing
chapters (`wild/tea.tex` is the model: a story, small data, exact enumeration, the design is part of
the model). Placement: after Drive, in Part "Driving Luck" (Warren, 2026-12-08), since both lean on its
overfitting result; `wild/main.tex` has the two includes, commented until the chapters exist. If the trial result is clean, a finding for SE1 GAPS (U10's trial)
is a separate decision in the other repository, Warren's.

## 4. Smaller open items offered earlier, not requested

- A forgetting-factor variant of the ideal drive in `drive_kalman.py` (the ideal was slowest after
  the jump — precision vs tracking).
- `wild/orienteering.tex`: the |C| = 100 / ECC sentence; the Google DRAM-errors paper suggests a
  threshold nearer |C| ≈ 30.
- A ties caveat in `normal.tex` "Combining Luck Exactly" (large tie sets make the radius
  translation approximate; enumerate).
- Retiring `R/.venv` (`R/environment.yml`) for the pixi `test` env.

## 5. Settled decisions (the laptop's memory, carried here)

Warren settled these; flag any code or prose that drifts from them.

- **Both tails are evidence.** Negative C is *unlucky / too typical*, not "no surprise": C = −30 is
  "uncomfortably boring", as much evidence against the model as C = +30.
- **C ≈ how many coin tosses in a row** (heads = lucky +, tails = unlucky −). Not a log-likelihood
  ratio.
- **The combiner is the main book's rule, unmodified.** Translate each luck to a radius
  R_k = √qchisq(L_k, d_k), add R² in quadrature, read L from the χ² CDF; work in the upper tail for
  lucky cases. No directional combiners — they make the result not luck. An unlucky reading pulls
  the joint back toward normal; many make it too typical.
- **χ² luck in Wild is main-text luck:** for goodness of fit L ≈ CDF[χ²_{d−1}](t), p = 1 − L.
- **Judge readings separately and pay log₂(number of readings)** rather than combining a lucky and a
  too-typical reading (they cancel; see "Landing at the top").
- **Toolchain:** pixi + tectonic + matplotlib (vector PDFs from `python/figures.py`; Warren, 2026-12-08, replacing TikZ/pgfplots). Python and R are the two backends; Scilab and Maxima were ported and removed the same day. No Asymptote, no latexmk-only steps, no apt TeX
  Live. Figures in `graphics/`, drawn by `python/figures.py`.
- **Wild structure:** opens with the tea chapter (`ch:tea`); Part "Reading Luck" starts with trials
  (`ch:trials`, numbers from `python/lethean.py`); Part "Driving Luck" holds `ch:drive`.
- **Vocabulary:** K0–K4 and IDs like SE1/U10 are from Warren's guides, not ML jargon ("K1" is the
  known unknown, not KL).
- **Working style:** Warren decides scope and semantics; report mispredictions plainly (the drive
  chapter states where the ideal did worse than expected); commit or push only when asked.
