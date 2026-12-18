# Review of the proofs in the main text of *Luck*

Reviewed 2026-12-17 by Claude Fable 5.2 at Warren MacEvoy's request, against `master` at `6c98f53`.
Scope: `proofs.tex` line by line, and every mathematical claim the other main-text chapters make
(`introduction`, `normal`, `chi2`, `multinomial`, `computation`, `randomness`, `conclusion`,
`reference`). `wild/` was not reviewed. The review itself is in `review/`; the
repairs made afterwards are listed under *Status*.

## Status, 2026-12-17 (later the same day)

Warren asked for the repairs to be made in the book. They are in the working tree, uncommitted;
`./build.sh main` passes `tools/check_log.py`, and `make test-python` passes. The findings below
describe the text **before** the repairs (commit `6c98f53`), and so do checks F1–Q3; checks E1–E9
cover every number and statement the repairs added.

| finding | what was done |
|---|---|
| 1 | `proofs.tex` theorem "Best of luck" is restated and proved: no score that depends on `p(·)` alone is closer to uniform (Kolmogorov and Wasserstein-2), luck is the unique such increasing score, and the ½, ¼, ¼ example shows what the theorem does not say. The Introduction and Conclusion now state it in one sentence and point there. |
| 2 | `reference.tex`: `L = 2|F − ½|`, in the opening note and the Cauchy entry. |
| 3 | `proofs.tex` "Infinite and continuous spaces" is replaced by the tie-breaking proof of *Repairs* (b), with interval uniformity added. "Luck more generally" says when the order exists and that it depends on the coordinates. |
| 4 | `normal.tex` Summary: the bound is replaced by the exact reading and Warren's cutoff for a statistical proof, `|C| > 100`, with the `z_L` one observation needs. The same cutoff is stated in the Introduction's coin-luck section. |
| 5 | `proofs.tex` "Two tools" now pairs the closed form with the exact radius of "Combining Luck Exactly", and says what `erf⁻¹(2L−1)` is and is not. `reference.tex` and the Conclusion's margin note follow. |
| 6 | `chi2.tex`: a paragraph says `L[χ²_k]` is the luck of a `χ²`-distributed observation and that counts have the multinomial luck. The two die exercises now ask for the luck of the counts (0.44 and 0.0009; exactly 0.3907 and 0.0014) and for the contrast with `L[χ²₅](t)`. |
| 7–20 | each fixed as described, except the tabular column spec at `introduction.tex:98` (cosmetic, left alone). |

Warren then set two lines, now in the Introduction's coin-luck section and the Normal Summary:
`|C| > 30` is a pragmatic proof ("that is a binary star"), `|C| > 100` a statistical proof ("this
number is prime", for cryptography). `randomness.tex` stops its runs at 30 plus the price of
looking, which is the pragmatic line; it and `conclusion.tex` now say "pragmatic proof" for that.
The new theorem "Best of luck" and the
general-space proof are checked numerically (B2, E1–E3) and by hand, not in Lean.

After the review, at Warren's direction, the main text was also rearranged: Multinomial now comes
before χ², with a "Sixteen peas" example (exact against approximate luck) moved in from
`wild/chi2.tex`; `normal.tex` gains "What to publish" (`C` and `d_f`; keep `z_N` if the model may
be recalibrated); and Wild's chapter reports `C` and `d_f` in place of an effective statistic.
Checks E8–E9 cover the numbers involved. File-and-line references in the findings below are to the
text before any of this.

**2026-12-18.** OpenAI Codex then reviewed the branch independently (23 findings; it confirmed the
new proofs, the peas table and the die exercises). The agreed fixes are in: "Best of luck" notes
that zero-probability outcomes are fixed by the order, not the distances; "Two tools" no longer
says "only"; the randomness chapter states how far its price of looking falls short; and Wild's
mortgage, dice, orienteering and climate chapters were corrected. The Normal chapter also gained
the shell radius `ρ_d`, an arrow on the vector `z_L`, and "How to combine" (closed form, with a
direction, numerically, or `d = 1`). Check E10 covers the exponential case.

## Verdict

The core of the book is sound. Every theorem in `proofs.tex` that has a proof is **true as stated
for finite spaces**, and the worked numbers in the text are right almost everywhere. The problems
are around the core:

1. Two claims are **false as printed**: that luck is the *only* / *best possible* uniformizing
   score (finding 1), and the reference chapter's formula for symmetric distributions, which is
   `1 − L` (finding 2).
2. The extension to **infinite and continuous spaces is not proved** by the argument given; the
   statements are true, and a short proof that covers every case at once is in *Repairs* (finding 3).
3. The **tail bound** in the Normal chapter's Summary does not hold for an exactly normal model
   unless the dimension is very large: at `Z = 10`, not until `d_f` is past 10,000 (finding 4).
4. The newer passages (`proofs.tex` "Two tools", `reference.tex`) **contradict** `normal.tex` on
   what to do with `erf⁻¹(2L−1)`, and `chi2.tex`'s exercises contradict `multinomial.tex` on which
   luck a table of counts has (findings 5, 6).
5. A dozen slips: signs, a wrong constant, stale cross-references (findings 7–20).

## How it was checked

| | what | where |
|---|---|---|
| **Machine-proved** | Range, Lucky, Unlucky, `E(L) = 1/2`, the exact second moment `E(L²) = 1/3 − E(|ω|²)/12`, the variance algebra, and a counterexample to "Best of luck". Lean 4.37 + Mathlib; no `sorry`, standard axioms only. | `review/lean/LuckProofs.lean` |
| **Computed** | 52 claims about the text as it was (plus 7 about the repairs): exact rational arithmetic on 404 finite spaces with ties, exact enumeration, sympy, quadrature, and three seeded simulations. 36 hold, 16 fail as printed. | `review/check_claims.py` |
| **Read only** | The logic of each proof, by hand. Where a finding rests on reading alone it says *(by hand)*. | this file |

IDs like `F3` or `N10` below are lines of the script's output. The script exits nonzero if any
observation disagrees with what this file says, so the two cannot drift apart.

```
pixi run -e test python review/check_claims.py      # 5 seconds
cd review/lean && lake exe cache get && lake build  # fetches Mathlib (7.6 GB, untracked) once
```

## `proofs.tex`, theorem by theorem

| theorem | statement | proof as written |
|---|---|---|
| Range of Luck | true — Lean `range`, F1 | correct |
| Lucky values | true — Lean `lucky`, F2 | correct |
| Unlucky values | true — Lean `unlucky`, F2 | correct |
| `E(L) = 1/2` | true — Lean `expected_luck`, F3. Needs only `Σp = 1`. | correct for finite spaces (via the next theorem) |
| Smooth uniformity | true for finite spaces — F6 | correct, with a sign slip in two lines (finding 7) |
| Best of luck | **false as worded** — Lean `Counterexample`, B1, B3 | no proof is given (finding 1) |
| Moments | true for `p ≥ 2` — F5; exactly for `p = 2` — Lean `second_moment`, F4 | correct; the proof text says `p ≥ 1`, which is too weak (finding 8) |
| Interval uniformity | true, and the bound is attained — F7 | correct *(by hand)* |
| Asymptotic normality of `z_L` | true — T1 (sup distance to `N(0,½)` falls as `N^-½`) | correct; two nits (finding 9) |
| `E(ℓ) = L`, variance of `ℓ` | true — C1, C3, C4, Lean `variance_algebra` | correct, with `n² + n` for `n² − n` in two lines (finding 10) |
| Infinite and continuous spaces | true | **the argument does not prove it** (finding 3) |

## Findings

### Would change what a reader concludes

**1. Luck is not the unique, or the best, uniformizing score — as the claim is worded.**
`introduction.tex:80` ("there can be no better ... no other functional of the probability space
alone with smaller error bounds"), `:268`, `proofs.tex:120-133` ("the only choice that leads to a
second-order error"), `conclusion.tex:11` ("best-in-class").
Take three outcomes with probabilities ½, ¼, ¼. Luck scores them ¼, ¾, ¾. The score ⅕, ⅘, ⅘ is
also constant on ties, also increasing as probability falls, also has mean exactly ½, and its
second-moment error is 1/150 against luck's 1/48 (Lean `Counterexample`). The Gauss nodes
½ ± 1/(2√3) are exact for `L`, `L²` and `L³` (B1). Even the worst case over all `f` with
`|f''| ≤ 1` is smaller at ½ ± 0.27 than at luck's ½ ± 0.25 (B3). Exactness for linear `f` is one
equation in as many unknowns as there are classes, so it cannot single out the midpoints.
What *is* true, and is a stronger sentence than the one printed: see *Repairs* (a).

**2. `reference.tex:5` and `:69` (Cauchy) give `1 − L` for symmetric unimodal densities.**
The text has `L(x) = 1 − 2|F(x) − ½|`; that is the two-sided p-value. Luck is `L(x) = 2|F(x) − ½|`,
which is what `introduction.tex` derives for the normal (`erf|x−μ|/√(2Σ)`). At the mode the printed
formula gives 1 and luck is 0 (Q1).

**3. `proofs.tex:327-334`: the passage to infinite and continuous spaces is not a proof.**
"Expectation and measure are continuous in the space of probability measures" is the step that
fails: `L` and `sup|ω|` are not continuous in the measure. The uniform distribution on `N` points
has `L ≡ ½` and `|ω| = 1`; an arbitrarily small perturbation that breaks the ties has `L` spread
over `(0,1)` and `|ω| ≤ 1/N + δ`. So neither side of the inequalities passes to a limit *(by
hand)*. The three statements are nevertheless true in general; *Repairs* (b) proves them directly,
for every space at once, with a sharper constant.
The general definition at `proofs.tex:4-24` also needs two sentences: "not comparable" is only an
equivalence when the limit in (`eq:less`) exists (it need not, and it is `0/0` off the support);
and the limit depends on the metric, so in a continuous space luck depends on the coordinates
chosen — it is not "a functional of the probability space alone". Finding 6 is this fact showing up.

**4. `normal.tex:278`: "`|z_L| > Z` should happen in less than `e^(−Z²)/(Z√π)` of cases ... a
statistical proof (likelihood `O(10⁻⁴⁵)`) at `Z = 10` with as little as one observation."**
The bound is right for a variable that is exactly `N(0,½)` (N9). `z_L` of a normal outcome is not:
its upper tail is heavier, to leading order by `exp(Z³/(3√d_f))` when `Z ≪ √d_f`. `P(z_L > 10)` is `9×10⁻²⁷` at `d_f = 1`,
`2×10⁻³⁷` at `d_f = 100`, and still `2×10⁻⁴⁴` at `d_f = 10,000`, against the bound's `2×10⁻⁴⁵`;
only at `d_f = 10⁶` is it under the bound (N10). This is the mistake "Working in the tails" (`normal.tex:188-194`) warns about, made in the
other tail: read the tail from the exact `L`, not from `L_N`. `proofs.tex:172` also misquotes the
bound as `(2Z/√π)e^(−Z²)`, which is not a bound at all for small `Z` (N11).

**5. `proofs.tex:206-214` ("Two tools") and `reference.tex` contradict `normal.tex` on `erf⁻¹(2L−1)`.**
- `proofs.tex:209`: "for any observation from a continuous distribution, the exact luck is
  uniformly distributed". False for the continuous uniform, where `L ≡ ½`, as `reference.tex`
  itself says. The hypothesis is `max|ω| = 0` (T3).
- The paragraph calls `z = erf⁻¹(2L−1)` and the closed-form `z_L` "a pair" that agree in the limit,
  and `reference.tex:5` tells the reader to "convert to z-luck" with it. They agree only in
  distribution, for large `d_f`. For `d_f = 1` the closed-form `z_L = |Z| − √½` is never below
  −0.707, while `erf⁻¹(2L−1)` is below it 16% of the time (T4); `normal.tex:190` shows that feeding
  the second into (`eq:zl-combine-n`) reads an unlucky experiment as lucky. The radius that
  combines is `R_k² = CDF⁻¹[χ²_{d_k}](L_k)` (`normal.tex`, "Combining Luck Exactly"), and that
  section makes "Two tools" unnecessary: it handles any model with no CLT (N8).
- `conclusion.tex:5`'s margin note, "we invoke an unproven generalization of the central limit
  theorem that evidently works", is stale for the same reason: the normal case is proved, the
  general case is shown false in "Two tools" (T2 confirms: variance 0.2, not 0.5, for uniform
  coordinates), and the exact rule needs neither.

**6. `chi2.tex:208-210` and `multinomial.tex:51` give different lucks to the same die counts.**
For the broken generator's counts (8,8,8,7,7,7), `chi2.tex` reads `L[χ²₅](0.2) = 0.9721`,
"surprisingly lucky"; (`eq:multinomial-approx-luck`) reads `CDF[χ²₅](0.2) = 0.0009`, far too
typical (X5). Both are correct lucks, of different observations: the first treats the statistic
`t` as the outcome, the second the counts. The book should say which one a reader with counts
should use; if it is the second, the exercises in `chi2.tex` need other data or other answers.
In the first of them, 0.7422 is in any case `1 − L`: `L[χ²₅](3.933) = 0.2578` (X6).

### Slips

| # | where | what | check |
|---|---|---|---|
| 7 | `proofs.tex:110-111` | `= Σ p f(L) − ε` and `= E(f(L)) − ε` should be `+ ε`; the theorem's statement and (`eq:midpointerror`) are right | F4 |
| 8 | `proofs.tex:139` | "with `p ≥ 1`" should be `p ≥ 2`: for `1 < p < 2`, `f''` is unbounded at 0 | by hand |
| 9 | `proofs.tex:174-204` | `O(N^-½)` is `O_p`; the theorem allows unequal dimensions but cites (`eq:zl-combine-n`), which is the equal-dimension form (the general one is unnumbered, in the Normal chapter's Summary) | by hand |
| 10 | `proofs.tex:289`, `:297` | `(n² + n) p pᵀ` should be `(n² − n) p pᵀ`; the lines after use the right value | C1, C2 |
| 11 | `proofs.tex:161-165` | The Taylor expansion of the log of the integrand in (`eq:normal-luck-as-integral`) gives the shift `√(n−1)`, not `√n`. And `√(n−½)` need not rest on "numerical experimentation": `E(R) = √(n−½) + n^(−3/2)/16 + …` | N12, N3, N2 |
| 12 | `multinomial.tex:15` | Poisson rates are `N pᵢ`, not `pᵢ` | M2 |
| 13 | `multinomial.tex:32` | the density integrates to `N^((n−1)/2)`; the root needs `N^(n−1)` | M1 |
| 14 | `introduction.tex:78` | `|ω| = 0` "for the ... beta" fails for Beta(1,1), the uniform | I7 |
| 15 | `introduction.tex:138` | margin has `b − a + ε`; the property and theorem have `− ε` | by hand |
| 16 | `reference.tex:84` | "Empirical": by the book's definition every sample point has mass `1/n`, so all tie at `L = ½`. The rank is a rank of *model* probabilities — `computation.tex`'s `ℓ(x)` — so it is not model-free | Q2 |
| 17 | `reference.tex:22` | "variance > mean is the geometric tell": with the pmf given (`k ≥ 1`) only when `p < ½` | Q3 |
| 18 | `reference.tex:32` | "chapter multinomial gives the recursive form": it gives none | by hand |
| 19 | `reference.tex:59`, table | Chi-square "luck via the cdf ... closed" contradicts `chi2.tex` (conjugate point, no closed form) | by hand |
| 20 | `reference.tex:80` | level sets of a mixture are not unions of the components' level sets | by hand |

Typos seen on the way: `proofs.tex:9` `B_ε` for `B_r`; `:122` "error error"; `:165` "is has a";
`introduction.tex:98` nine column specs for seven columns.

### Confirmed correct

Eight-coins table, its moments and coin-lucks (I1–I3); every exercise solution in the Introduction,
including `n = 167,212` (I4–I6); the spherical integral (N1); `√(n−½)` beats `√n` by 4× from `n = 4`
(N2); `|L_N − L| < 0.01` exactly from `d_f = 22` (N4); the ±3 shell (N5); every number in "Landing at
the top" and "Working in the tails" (N6, N7); exact combining is calibrated (N8); the computation
example's `L`, `nluck`, `sd` and `z` (C5); the conjugate point and its Newton iteration on 2,793
points, `k` from 2.5 to 1000 (X1, X2); the χ² approximation, max error 0.030 / 0.007 / 0.002 at
`k` = 10 / 100 / 1000 (X3); the maximum test's luck and the planted-flaw distribution (R1, R2).

## Repairs (as proposed; see *Status* for what went into the book)

**(a) What "best" can honestly mean.** Let a score be any number per outcome that is constant on
ties and increases as probability falls. Its distribution has an atom of mass `|ω|` for each class,
in order. Among all such scores, luck minimises the distance from that distribution to Uniform(0,1) in the
Kolmogorov sense, where the distance is `max|ω|/2`, and it is the unique minimiser in the
Wasserstein-2 sense, where the distance is `√(Σ|ω|³/12)` (B2; the proof is one line each: on each
class's interval, the midpoint minimises both `max|u − g|` and `∫(u − g)² du`). "No score that respects
ties is closer to uniform" is true and provable; "no smaller error bounds" is not.

**(b) One proof for every space.** Given `x`, draw `V` uniform on `[0,1]` independently and put
`U = |Ω(x)| + V·|ω(x)|`. Then `U` is exactly Uniform(0,1) — it is the randomised probability
integral transform of the real variable `−p(X)` — and `L(x) = E(U | x)`, with `U − L` uniform on
`±|ω(x)|/2` given `x`. So, with no finiteness assumption:

- `E(L) = E(U) = ½`.
- `f(U) = f(L) + f'(L)(U−L) + ½f''(ξ)(U−L)²`, and `E((U−L)² | x) = |ω(x)|²/12`, so
  `|∫f − E f(L)| ≤ max|f''| · E(|ω|²)/24`. This is the Smooth theorem with `E(|ω|²)` in place of
  `max|ω|²`, which is never larger; for `f = L²` it is the equality Lean proves.
- For convex `f`, `E f(L) ≤ E f(U)` by Jensen: the sign in Moments, for any `p ≥ 1`.
- `|U − L| ≤ max|ω|/2` gives Interval uniformity.

This replaces the midpoint-rule bookkeeping and the last section together. It needs only that
"more probable" be a measurable total preorder, which is where the caveats in finding 3 belong.
*(By hand; the finite cases agree with F3–F7.)*

**(c) Tail statement.** Replace the Summary bullet with the exact statement: under a normal model
`P(z_L > Z) = 1 − L` at `R = Z + √(d_f − ½)`, and note that `z_L ≥ −√(d_f − ½)`, so the lower tail
is bounded.

## Prior work a reviewer will ask about

`introduction.tex:2` says the idea "may exist as another name". Three places it nearly does
(found by search on 2026-12-17; I read abstracts and secondary descriptions, not the papers):

- **Mid-p value.** Lancaster (1961), "Significance tests in discrete distributions", *JASA* 56:
  223–234: the probability of a more extreme value plus half the probability of the observed one.
  Luck is one minus the mid-p of the statistic "probability of the outcome".
- **Highest density regions.** Hyndman (1996), "Computing and graphing highest density regions",
  *The American Statistician* 50: 120–126. `L(x)` is the coverage of the smallest highest-density
  region that reaches `x`.
- **Combining.** Lancaster (1961), "The combination of probabilities: an application of orthonormal
  functions", *Austral. J. Statist.* 3: 20–33: turn each p-value into a `χ²` with chosen degrees of
  freedom and add. (`eq:luck-combine-exact`) is this rule applied to `L`; with `d_k = 2` it is
  Fisher's method. The book should say how `d_k` is chosen for a non-normal experiment, because the
  combined value depends on it.

None of this takes away the book's reading of the *unlucky* tail, or coin-luck; it is where a
referee will look first.

## Not checked

- `wild/`, the R backend, and the figures.
- `randomness.tex`'s results table (it is generated from `ml/rng`'s ledger; only the formulas were
  checked) and its "about nine coin-flips" remark.
- The moments in `reference.tex`'s table, beyond the entries named above.
- The general (measure-space) statements are argued by hand in *Repairs* (b), not formalised; Lean
  covers finite spaces only.

## At risk if these are acted on

- *Listings are copied from `python/luck.py`* (`CLAUDE.md`): no finding asks for a code change;
  `chi2luck`, `mnluck` and `mulapproxluck` computed every number above as documented.
- *The combiner is the book's rule, unmodified*: finding 5 asks for the newer text to be brought
  into line with that rule, not for the rule to change.
- Finding 6 is a choice between two readings and is the author's to make.
