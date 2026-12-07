# ML: luck and essential K1

Two questions, one experiment (see `HANDOFF.md` §2 for the reasoning): is the label a classifier is
trained on a K0, or a judgment that more case information cannot settle (SE1/U10, essential K1), and
by how much? Two points on that scale:

| Directory | Question | Degree of essential K1 (predicted) |
| --------- | -------- | ---------------------------------- |
| [`digits/`](digits/) | 7 or 1, MNIST then self-collected forms | small: a thin floor |
| [`plays/`](plays/)   | comedy or tragedy, the First Folio plays | middle: a floor on the contested plays |

Each directory is one question in DM1's sense, with its own `CONTRIBUTING.md` and `dev/docs/`; check
one with `./dm --doctor --repo ml/digits` from the repository root. Start sessions at the root.

**Holdouts live outside the repository**, in `../luck-holdout/<question>/` (that is,
`~/projects/luck-holdout/`), split off before anyone explores. Raw downloads go in
`ml/<question>/data/raw/`, untracked.

**This run informs a DM1 v1.6 issue.** Every place DM1 v1.6-rc.1 did not fit, or fit only by
argument, goes into the question's `dev/docs/FINDINGS.md` under *For DM1*, dated, with what was
observed. The issue is written from those entries, not from memory.
