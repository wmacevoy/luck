# Datasheet — MNIST, 1s and 7s only

Where this data came from and what it means (DM1/D13). Phase 1 of `QUESTION_v1`. Phase 2's
self-collected forms get their own datasheet when that stage is reached.

## Origin

- **Source:** MNIST (LeCun, Cortes, Burges), four IDX files: train images and labels, test images and
  labels. The original host, yann.lecun.com, has been unreliable; the fetch uses a public mirror and
  records its URL and the SHA-256 of each file. *(The mirror is chosen in the fetch script and
  written here.)* · **License / terms:** CC BY-SA 3.0 as commonly stated *(to verify at the mirror)*.
- **Collected by, of whom, for what purpose:** NIST, for character recognition: Special Database 3
  (Census Bureau employees) and Special Database 1 (high-school students). MNIST re-mixed them, so
  each MNIST split holds both populations, and a writer is on one side only *(to verify: LeCun's
  page states about 250 writers per split, disjoint)*.
- **Pulled:** once, by `ml/digits/fetch.py` (to be written); raw IDX files into `ml/digits/data/raw/`,
  except the test files, which go to `../luck-holdout/digits/` and are filtered there.
- **Revisions:** none expected; the files are fixed. The checksum shows a change.
- **Excluded before it reached us:** NIST's forms were segmented, and the digits size-normalised to
  20×20, anti-aliased, and centred by centre of mass in 28×28. Whatever the writer did outside the
  box, and the ink's original resolution, are gone. Which forms and writers NIST and MNIST left out is
  not documented *(inferred)*. We exclude every digit but 1 and 7.
- **This sheet:** written by Claude Opus 5.5 on 2026-12-07, before any file was downloaded; every line
  is from memory of the MNIST documentation and marked *(to verify)* where it matters. **What would
  show it wrong:** the fetch script asserts the file sizes and counts below; they have not run.

## People

- **Is any row about a person, or linkable to one?** Each image is one person's handwriting. No
  writer ID or name is in MNIST. Linking back through NIST's databases is not attempted.
- **Consent and permitted uses:** NIST collected the forms for recognition research, which this is.
  **Retention:** raw files kept untracked, deletable at any time.

## Columns

| Column | Meaning | Units / clock | Sentinels and defaults | Knowable at | Absent / late / wrong / lying |
| ------ | ------- | ------------- | ---------------------- | ----------- | ----------------------------- |
| image | 28×28 grey levels of one digit | 0 to 255, 0 = background | none | reading time (Q1/PRED-1) | wrong: segmentation cut or merged strokes |
| label | the digit the dataset says this is | 0 to 9; we keep 1 and 7 | none | after the fact: the prompt, or a later labeller *(to verify which)* | lying in the sense that matters here: a judge's verdict standing in for the prompt (Q1/OUT-1) |
| index | position in the file | 0-based | none | always | the only identity a row has |

Expected counts *(to verify; asserted by the fetch)*: train, 6,742 ones and 6,265 sevens; test, 1,135
ones and 1,028 sevens.

## Labels

- **Applied by, under which instructions (version):** NIST, from the form's printed prompt with
  correction *(to verify: whether the label is the prompt or a reviewer's reading)*. This is the K4 in
  `QUESTION_v1`.
- **Agreement between two labelers, on a sample:** not published for MNIST. Published lists of
  likely label errors exist (e.g. Northcutt et al., 2021, *Pervasive label errors in test sets*) and
  are themselves judges' verdicts. They are not used to fix labels; they may be used as one more judge.
- **A proxy for:** the printed prompt, the label with the most 0-ness a digit has, and still a judge's (`HANDOFF.md` §2).

## Known problems

- None recorded yet.
