# Question — v2 (draft, not yet accepted)

How much 0-ness a handwritten 7-or-1 has: not whether the label is a K0, since no label is absolutely,
but how near the floor of judges' disagreement comes to zero, at the thin end of the scale of
essential K1 (SE1/U10). A K0 is a promise made inside a model, and luck is the check on whether the
model still applies; ordinary luck keeps the promise standing, and never proves it. Luck never reads
essentialness itself: it reads a claim against a model of the judging (an outcome space, judges,
a probability over their verdicts), and where no such model can be written, it has nothing to read. Arm A of the experiment in
`HANDOFF.md` §2; its partner is `ml/plays/`.

Client: Warren MacEvoy · Date sent: 2026-12-07 · *Tell us what is wrong with it.*

**Status:** drafted by Claude Opus 5.5 on 2026-12-07 from `HANDOFF.md` §2 and the session's
discussion. Every line is a proposal until Warren accepts it; *(invented)* marks numbers nobody has
chosen yet.

**What changed from v1** (2026-12-07, after both arms and the LLM arm had run): Q2/DECISION-1 and
the decision it serves. Warren's correction: *"essentialness is a quantity luck can help you read.
'luck can read it' implies there is a model behind it, for justice i don't think there is."* Luck
reads a claim inside a model; where the outcome space cannot be fixed without already giving a
verdict, as for justice (`HANDOFF.md`), the scale has an edge, and that is a finding, not a point on
the scale. Also changed, the same day: **the bars report C and judge nothing** (BAR-1 to BAR-3;
Warren: *"just report the C without interpretation; the point is to keep the uncertainty, and maybe
have some reference values for understanding"*). Every other line is v1's, and every v1 ID other
than DECISION-1 and the bars keeps its meaning and its citation (`Q1/…`). The outcomes examined so far are in each arm's FINDINGS.

## The decision

- **Decision:** whether the Wild chapters claim that luck helps read the degree of essential K1 (the
  floor of judge disagreement that more case information cannot lower) *where a model of the judging
  can be written*, and where that stops; and whether the result goes to SE1 GAPS as U10's missing
  trial (the DM1 v1.6 issue is posted: wmacevoy/data-mining#4).
- **What we would do if the answer came out the other way:** if the floor for digits is not thin, or
  luck cannot tell a model at the floor from one below it, the chapters say so and the scale is
  dropped as the thesis; the SE1/DM1 write-ups report a miss. If the reading changes more with the
  choice of outcome space or panel than between the arms, the floor is the model's, not the
  question's, and the chapters say that instead.
- **DECISION-1** *(since v2)* *(judged)* The experiment supports writing "essentialness is a
  quantity that luck can help you read, where a model of the judging can be written; where none can,
  that absence is itself the reading." Judge: Warren, on the two arms' results side by side, when both
  are in. Veto, any of:
  - a floor that does not separate the arms;
  - a luck reading that does not distinguish "at the floor" from "below it" (too typical) on data
    where the answer is known by construction, read against what a model that is right reads there
    (`ml/plays/dev/docs/PLAN_v2.md`, departure 1);
  - a floor that moves more with the outcome space or the panel chosen than between the arms.

## Fundamental shape

Held by: Warren MacEvoy

- **PIPE-1** *(since v1)* *(judged)* Main-text luck only: the book's combiner, unmodified; both tails
  are evidence; judge readings separately and pay log₂ of their count (`HANDOFF.md` §5).
- **PIPE-2** *(since v2)* *(judged)* Every number a chapter uses is printed from raw by the arm's
  scorer under `ml/` (`ml/digits/run.py`, `ml/plays/run.py`, `ml/plays/llm.py`), each run a ledger
  line, numpy/scipy only where possible. Warren, 2026-12-08: "accept ml", in place of v1's `python/`
  script beside `python/drive_kalman.py`.
- **PIPE-3** *(since v1)* *(judged)* No judge is privileged. The most 0-ness is the printed
  prompt's, itself a near-unanimous judge; the label is scored as one verdict among others.
- **Says no to:** large models and deep tuning (the claim is about labels, not accuracy); a single
  "true" label to score against.
- **Exceptions:** none yet.

## People in the data

MNIST's digits were written by NIST's writers, US Census Bureau employees and high-school students,
for NIST's character-recognition work *(to verify against NIST SD-1/SD-3 documentation)*. Using them
to study handwriting recognition is in line with that purpose. No writer is named, and MNIST carries
no writer IDs.

The self-collected forms (phase 2) are new data about volunteers: their handwriting, and their
readings of their own and others' ink. Consent, retention, and what may leave the machine are
decided before the first form is collected.

## Bias

- **Who asks about one case, and which reference class will the answer describe:** a reader of the
  book asking "is this 7 a 7?"; the answer describes the population of writers in the data, not
  handwriting in general.
- **Groups that matter:** the two writer populations MNIST mixes (Census employees, students), if
  they can be told apart *(to verify)*; in phase 2, each writer. Who said so: proposed here.
- **BIAS-1** *(since v1)* Luck of the calibration counts, per writer population, read separately (not
  combined) and charged log₂ of the count. Largest acceptable gap: *(invented)* none set; this is
  measured and reported, not passed.

| Source | Present here? How we will check |
| ------ | ------------------------------- |
| Historical | Yes: the label is a judge's verdict. Measured as "too typical" against the judges' spread. |
| Selection, representation | Two writer pools in MNIST; phase 2 volunteers are not a sample of anyone. |
| Measurement | Scanning, size-normalising and anti-aliasing changed the ink. Not checkable for MNIST. |
| Aggregation | Pooling writers hides writer-conditioning; phase 2 tests it directly. |
| Evaluation | Train and test writers are disjoint in MNIST *(to verify)*. |
| Deployment | None: nothing is deployed. |
| Unequal treatment | None: no decision about a person is made. |

## Definitions

- **KIND-1** *(since v1)* The kind of claim: described. The degree of essential K1, in bits, as the judges' disagreement
  that remains once the case is known. A predicted claim (the classifier's probability) is the
  instrument, not the result. *(See FINDINGS, For DM1: R12 has no kind for this.)*
- **UNIT-1** *(since v1)* One image of one handwritten digit, prompted as 1 or 7.
- **OUT-1** *(since v1)* Phase 1: the MNIST label, standing in for the printed prompt (a K4, below).
  Phase 2: the prompt, and each judge's reading of the ink, the writer included.
- **PRED-1** *(since v1)* The moment of reading: only the ink is known (and in phase 2's
  writer-conditioning test, the same writer's other ink).
- **FLOOR-1** *(since v1)* The floor: the entropy, in bits, of the judges' readings of one image,
  averaged over images, as case information grows. "Below the floor" means the model agrees with one
  judge more than judges agree with each other: too typical.

## The bar

**No threshold, no verdict** *(since v2)*. Each bar names what is expected and what is reported; the
judge of Q2/DECISION-1 reads the numbers. Every reading is reported as:

- **C**, in bits, as the book computes it;
- **the instrument's own reference:** the median and range of C over worlds in which the model is
  right (outcomes drawn from its own p), because a right model does not always read 0 (the plays
  arm reads −10 to +6; digits, −1.0 to +0.4);
- **what was looked at:** the number of cases and the number of readings, given as counts and not
  subtracted from C. The reader charges log₂ of them: Q1/PIPE-1's payment, made by the
  reader rather than in the report.

Reference values, for understanding only:

| bits | odds | for comparison |
| ---- | ---- | -------------- |
| 4.3 | 1 in 20 | p = 0.05 |
| 10 | 1 in 1,000 | |
| 20 | 1 in a million | |
| 21.7 | 1 in 3.5 million | 5σ, one-sided |
| 30 | 1 in a billion | about where the machinery itself (memory, labels, code) starts to lie; past it, look for a fault before a finding |

- **BAR-1** *(since v2)* Expected: a model fitted hard to the training labels reads **too typical
  in-sample and lucky on the held-out writers** (the Drive overfitting signature). Reported: C on
  each side, as above.
- **BAR-2** *(since v2)* Expected: a model that outputs a calibrated probability reads **ordinary** on
  held-out writers (calibration-bin luck, combined exactly). Reported: C, as above.
- **BAR-3** *(since v2)* Expected: the floor for 1-vs-7 is thin, and writer-conditioning shrinks the
  model's spread while its luck stays ordinary (phase 2). Reported: the floor in bits per image, and
  C, as above.

Superseded: Q1/BAR-1 to Q1/BAR-3's *(invented)* thresholds (|C| ≥ 10; |C| < 5; under 0.05 bits per
image). Phase 1 was run against them; FINDINGS keeps those verdicts, marked superseded.

## The price of each error

| Error | What it looks like here | Who pays | Relative cost |
| ----- | ----------------------- | -------- | ------------- |
| False positive | The book claims luck reads the degree of essential K1 and it does not | readers; SE1/DM1 adopt a wrong rule | high |
| False negative | A real effect is reported as a miss | the book loses its thesis | moderate: the data stays for a retry |

## Envelope

- **Data:** MNIST 1s and 7s: about 13,000 training and 2,200 test images *(to verify)*. Phase 2: a few
  writers, two days, some dozens of digits each.
- **Labels:** MNIST, one per image; phase 2, J readings per image.
- **Compute:** seconds to minutes per run on a laptop.
- **Expert time:** Warren's, for phase 2's forms and volunteers.
- **Inference:** not applicable.
- **Freshness:** not applicable.

## Assumptions (K4s), read back to the client

- "We're assuming the MNIST label is the printed prompt, and a few known MNIST label errors are
  writer slips. True?" — _not yet asked_
- "We're assuming MNIST's train and test writers are disjoint. True?" — _to verify from NIST's documentation_
- "We're assuming judges who read the same ink independently are independent judges. True?" — _not yet asked_
- "We're assuming the outcome space (1 or 7) is not itself a verdict: no judge would want a third
  answer, such as 'neither' or 'can't tell'. True?" — _not yet asked_ *(since v2)*

## Not for

- Handwriting in general, other digits, other scripts: only 1 vs 7, from these writers.
- Any claim about a person's handwriting or ability.

## Not applicable

| Row | Why |
| --- | --- |

## Not yet answered

- Phase 2: volunteers, consent, dates — Warren.
- Whether NIST's source data keeps writer identity — to verify from NIST SD-19 documentation.
- Whether the write-up treats justice as the edge of the scale (no model of the judging to promise),
  and whether that needs its own case, such as a sentencing study, read as a proxy — Warren.
  *(since v2)*
