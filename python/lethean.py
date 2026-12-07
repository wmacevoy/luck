#!/usr/bin/env python3
"""Numbers for Wild Luck's trials chapter (wild/trials.tex), the Lethean toy.

Hidden model: 5-year Alzheimer's incidence is 20% for everyone untreated.
Lethean halves it (20% -> 10%) in the 20% of patients who never had
chickenpox ("naive") and does nothing for the other 80%.  So the treated
incidence is 0.8*0.20 + 0.2*0.10 = 18% overall.

Every luck here is the book's definition applied to the observation, under
the null model "Lethean does nothing":
  * a single arm against the known 20% baseline: binomial luck;
  * a two-arm study: conditional on the total cases m, the treated cases are
    hypergeometric (Fisher's exact model -- the tea test with 600 cups);
  * several studies: the book's combination rule (Luck, "Combining Luck
    Exactly"), each luck translated to an exact normal radius.

    python3 python/lethean.py          # prints every number the chapter uses

Needs numpy and scipy (the pixi "test" environment).
"""

import numpy as np
from scipy.special import logsumexp
from scipy.stats import binom, chi2, hypergeom

BASE, NAIVE_FRAC, NAIVE_TREATED = 0.20, 0.20, 0.10
N_ARM, N_STUDIES, SEED = 300, 21, 1


def luck_from_logpmf(logp, i):
    """L and 1-L, in logs, for outcome i of a pmf given as log-probabilities.
    Ties are outcomes whose probability agrees to 1e-9 (relative)."""
    lo = logp[i]
    tie = np.abs(logp - lo) <= 1e-9 * max(1.0, abs(lo))
    more, less = (logp > lo) & ~tie, (logp < lo) & ~tie
    half_tie = logsumexp(logp[tie]) + np.log(0.5)
    log_L = np.logaddexp(logsumexp(logp[more]) if more.any() else -np.inf, half_tie)
    log_U = np.logaddexp(logsumexp(logp[less]) if less.any() else -np.inf, half_tie)
    return log_L, log_U


def binom_luck(k, n, p=BASE):
    ks = np.arange(n + 1)
    return luck_from_logpmf(binom.logpmf(ks, n, p), k)


def fisher_luck(control, treated, n_c, n_t):
    """Two-arm luck: treated cases given the total, hypergeometric."""
    m = control + treated
    ks = np.arange(max(0, m - n_c), min(m, n_t) + 1)
    return luck_from_logpmf(hypergeom.logpmf(ks, n_c + n_t, m, n_t), treated - ks[0])


def C(log_L, log_U):
    return (log_L - log_U) / np.log(2)


def radius(log_L, log_U):
    """Exact equivalent 1-d normal radius of a luck (inverted from the
    smaller tail so it survives deep in either tail)."""
    if log_L <= log_U:
        return np.sqrt(chi2.ppf(np.exp(log_L), 1))
    return np.sqrt(chi2.isf(np.exp(log_U), 1))


def combine(radii):
    R2, d = float(np.sum(np.square(radii))), len(radii)
    log_L, log_U = chi2.logcdf(R2, d), chi2.logsf(R2, d)
    return R2, d, np.sqrt(R2) - np.sqrt(d - 0.5), C(log_L, log_U)


def simulate_study(rng, n=N_ARM):
    """Returns (control cases, treated cases, and the same split by naive)."""
    naive_c = rng.random(n) < NAIVE_FRAC
    naive_t = rng.random(n) < NAIVE_FRAC
    case_c = rng.random(n) < BASE
    case_t = rng.random(n) < np.where(naive_t, NAIVE_TREATED, BASE)
    return dict(c=int(case_c.sum()), t=int(case_t.sum()),
                nc_naive=int(naive_c.sum()), nt_naive=int(naive_t.sum()),
                c_naive=int((case_c & naive_c).sum()), t_naive=int((case_t & naive_t).sum()))


def main():
    print("== ten small single-arm trials, n=100, vs the known 20% baseline ==")
    table = [16, 17, 19, 23, 15, 23, 24, 20, 19, 12]
    radii = []
    for i, k in enumerate(table, 1):
        lL, lU = binom_luck(k, 100)
        r = radius(lL, lU)
        radii.append(r)
        print(f"  trial {i:2d}: x={k:2d}  L={np.exp(lL):.4f}  C={C(lL, lU):+5.2f}  "
              f"r={r:.3f}  z_L={r - np.sqrt(0.5):+.3f}")
    R2, d, zl, Ct = combine(radii)
    print(f"  combined: R^2={R2:.2f} on {d} df  z_L={zl:+.3f}  C={Ct:+.2f}")
    pooled = sum(table)
    lL, lU = binom_luck(pooled, 1000)
    print(f"  pooled: {pooled}/1000 cases  L={np.exp(lL):.4f}  C={C(lL, lU):+.2f}")

    print("\n== Study 1 (as written in the outline): control 59/300, treated 53/300 ==")
    lL, lU = fisher_luck(59, 53, N_ARM, N_ARM)
    print(f"  L={np.exp(lL):.4f}  C={C(lL, lU):+.2f}")

    print(f"\n== {N_STUDIES}-study programmes, {N_ARM} per arm: 2000 of them ==")
    n = N_ARM * N_STUDIES
    rng = np.random.default_rng(SEED)
    programmes, comb, pool, first = [], [], [], []
    for _ in range(2000):
        ss = [simulate_study(rng) for _ in range(N_STUDIES)]
        lucks = [fisher_luck(s["c"], s["t"], N_ARM, N_ARM) for s in ss]
        programmes.append(ss)
        first.append(C(*lucks[0]))
        comb.append(combine([radius(*l) for l in lucks])[3])
        a, b = sum(s["c"] for s in ss), sum(s["t"] for s in ss)
        pool.append(C(*fisher_luck(a, b, n, n)))
    for name, v in [("single study", first), ("combined (book rule)", comb), ("pooled", pool)]:
        v = np.array(v)
        print(f"  {name:22s}: median C={np.median(v):+6.2f}   "
              f"P(C>3)={np.mean(v > 3):.2f}  P(C>7)={np.mean(v > 7):.2f}  "
              f"P(C>10)={np.mean(v > 10):.2f}")

    # The chapter shows one programme: the typical one, whose pooled reading
    # is closest to the median -- chosen for being typical, not for its story.
    pick = int(np.argmin(np.abs(np.array(pool) - np.median(pool))))
    studies = programmes[pick]
    print(f"\n== the typical programme (#{pick}: pooled C closest to the median) ==")
    radii = []
    for i, s in enumerate(studies, 1):
        lL, lU = fisher_luck(s["c"], s["t"], N_ARM, N_ARM)
        radii.append(radius(lL, lU))
        print(f"  study {i:2d}: control {s['c']:3d}  treated {s['t']:3d}  "
              f"L={np.exp(lL):.3f}  C={C(lL, lU):+5.2f}")
    for K in (1, 5, 10, 15, 21):
        sub = studies[:K]
        a, b = sum(s["c"] for s in sub), sum(s["t"] for s in sub)
        print(f"  first {K:2d} studies: combined C={combine(radii[:K])[3]:+6.2f}   "
              f"pooled C={C(*fisher_luck(a, b, N_ARM * K, N_ARM * K)):+6.2f}")
    R2, d, zl, Ct = combine(radii)
    print(f"  combined (book rule): R^2={R2:.1f} on {d} df  z_L={zl:+.2f}  C={Ct:+.2f}")
    tc, tt = sum(s["c"] for s in studies), sum(s["t"] for s in studies)
    print(f"  pooled: control {tc}/{n} ({tc/n:.1%})  treated {tt}/{n} ({tt/n:.1%})  "
          f"C={C(*fisher_luck(tc, tt, n, n)):+.2f}")
    ac, at = sum(s["c_naive"] for s in studies), sum(s["t_naive"] for s in studies)
    mc, mt = sum(s["nc_naive"] for s in studies), sum(s["nt_naive"] for s in studies)
    for name, xc, xt, nc, nt in [("naive", ac, at, mc, mt),
                                 ("had chickenpox", tc - ac, tt - at, n - mc, n - mt)]:
        lL, lU = fisher_luck(xc, xt, nc, nt)
        print(f"  {name:15s}: control {xc}/{nc} ({xc/nc:.1%})  treated {xt}/{nt} "
              f"({xt/nt:.1%})  C={C(lL, lU):+.2f}")

    print("\n== calibration under the null (no effect), 2000 programmes ==")
    rng = np.random.default_rng(SEED + 2)
    comb = []
    for _ in range(2000):
        lucks = [fisher_luck(int((rng.random(N_ARM) < BASE).sum()),
                             int((rng.random(N_ARM) < BASE).sum()), N_ARM, N_ARM)
                 for _ in range(N_STUDIES)]
        comb.append(combine([radius(*l) for l in lucks])[3])
    comb = np.array(comb)
    print(f"  combined: P(C>0)={np.mean(comb > 0):.3f}  P(C>3)={np.mean(comb > 3):.3f}  "
          f"P(C<-3)={np.mean(comb < -3):.3f}   (ideal 0.5, {1/9:.3f}, {1/9:.3f})")


if __name__ == "__main__":
    main()
