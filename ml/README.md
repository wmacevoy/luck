# ML: luck and essential K1

Two questions, one experiment (see `HANDOFF.md` §2 for the reasoning): how much 0-ness does the label a
classifier is trained on have? Not "is it a K0": nothing in reality is absolutely, and a K0 is a
promise that one is working inside a model that may or may not apply. The measure is the judges'
disagreement that more case information cannot lower (SE1/U10, essential K1), and luck is the check
that the model's promise still holds. Two points on that scale:

| Directory | Question | Degree of essential K1 (predicted) |
| --------- | -------- | ---------------------------------- |
| [`digits/`](digits/) | 7 or 1, MNIST then self-collected forms | small: a thin floor |
| [`plays/`](plays/)   | comedy or tragedy, the First Folio plays | middle: a floor on the contested plays |

A third directory, [`rng/`](rng/), is a separate question: the main text's randomness test (the
maximum test, read as luck and run to a conclusion) on today's common generators, replacing the 2016
Max64 runs, whose stream reader was wrong.

Each directory is one question in DM1's sense, with its own `CONTRIBUTING.md` and `dev/docs/`; check
one with `./dm --doctor --repo ml/digits` from the repository root. Start sessions at the root.

**Holdouts live outside the repository**, in `../luck-holdout/<question>/` (that is,
`~/projects/luck-holdout/`), split off before anyone explores. Raw downloads go in
`ml/<question>/data/raw/`, untracked.

**This run informs a DM1 v1.6 issue.** Every place DM1 v1.6-rc.1 did not fit, or fit only by
argument, goes into the question's `dev/docs/FINDINGS.md` under *For DM1*, dated, with what was
observed. The issue is written from those entries, not from memory.
