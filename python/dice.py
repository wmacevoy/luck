"""Every number in wild/dice.tex.  Run from python/:  python dice.py

Fixed seeds; exact lucks by enumeration (luck.mulluck), numerical ones by
simulation (luck.numlucksetup, luck.numluck), and the chi-square reading
(luck.mulapproxluck) beside them.
"""
import math

import numpy as np
from scipy.stats import chi2

import luck


def coin(L):
    """Coin-luck C = log2(L / (1 - L))."""
    return np.log2(L) - np.log2(1 - L)


def pearson(x, p):
    """Pearson's statistic t of counts x under shares p."""
    mu = np.sum(x) * p
    return np.sum((x - mu)**2 / mu)


def approxcoin(t, df):
    """Coin-luck of the chi-square reading, each tail computed on its own side."""
    return (chi2.logcdf(t, df) - chi2.logsf(t, df)) / np.log(2)


def tiemass(lp, lpx=None, eps=np.sqrt(np.finfo(float).eps)):
    """Probability of the outcomes as probable as lpx (the largest such class if lpx is None)."""
    if lpx is not None:
        return np.exp(lp[np.abs(lp - lpx) <= eps]).sum()
    order = np.sort(lp)[::-1]
    starts = np.flatnonzero(np.concatenate(([True], order[:-1] - order[1:] > eps)))
    return np.add.reduceat(np.exp(order), starts).max()


def simulate(nsamps, ntrials, p, rng, chunk=10000):
    """Log-probability and Pearson statistic of nsamps simulated count vectors."""
    lp, t = [], []
    for _ in range(nsamps // chunk):
        x = luck.mulsamp(chunk, ntrials, p, rng)
        lp.append(luck.mulprobln(x, p))
        t.append(np.sum((x - ntrials * p)**2 / (ntrials * p), axis=1))
    return np.concatenate(lp), np.concatenate(t)


def small():
    """45 rolls: exact, simulated and chi-square readings, under a fair and a loaded model."""
    fair = np.full(6, 1 / 6)
    loaded = np.array([3, 3, 3, 3, 3, 5]) / 20
    counts = {"lumpy": np.array([7, 5, 7, 8, 6, 12]), "even": np.array([8, 8, 8, 7, 7, 7])}
    nrolls, df, nsamps = 45, 5, 100000
    every = luck.outcomes(nrolls, 6)
    print(f"== {nrolls} rolls, 6 faces: {len(every)} possible count vectors, d_f = {df} ==")
    for model, p, seed in (("fair", fair, 1), ("loaded (face 6 at 1/4)", loaded, 2)):
        lp = luck.mulprobln(every, p)
        print(f"-- model: {model};  largest tie class max|omega| = {tiemass(lp):.4f}")
        simlp, _ = simulate(nsamps, nrolls, p, np.random.default_rng(seed))
        setup = luck.numlucksetup(simlp)
        for name, x in counts.items():
            L = luck.mulluck(x, p)[0]
            t = pearson(x, p)
            lpx = luck.mulprobln(x, p)
            ell = luck.numluck(lpx, setup)[0]
            print(f"  {name} {tuple(int(v) for v in x)}: exact L={L:.4f} C={coin(L):+.2f}  "
                  f"|omega(x)|={tiemass(lp, lpx[0]):.5f}  "
                  f"simulated ({nsamps}) l={ell:.4f} +- {np.sqrt(ell * (1 - ell) / nsamps):.4f} "
                  f"C={coin(ell):+.2f}  "
                  f"t={t:.3f} p={chi2.sf(t, df):.4f} "
                  f"chi2 L={luck.mulapproxluck(x, p)[0]:.4f} C={approxcoin(t, df):+.2f}")
            if model == "fair" and name == "even":
                w = tiemass(lp, lpx[0])
                print(f"    its tie class: {int(np.sum(np.abs(lp - lpx[0]) <= 1e-8))} outcomes, "
                      f"one time in {1 / w:.0f}; with all of the class C={coin(w):+.2f}")


def large():
    """A hundred sessions of 45 rolls of the loaded die, read against the fair model:
    pooled (too many outcomes to list) and session by session (exact, then combined)."""
    fair = np.full(6, 1 / 6)
    loaded = np.array([3, 3, 3, 3, 3, 5]) / 20
    nrolls, df, nsamps = 45, 5, 100000
    sessions = luck.mulsamp(100, nrolls, loaded, np.random.default_rng(3))
    Lk = luck.mulluck(sessions, fair)
    Ck = coin(Lk)
    print("== sessions of 45 rolls of the loaded die (seed 3), read against the fair model ==")
    print(f"  single sessions: median C={np.median(Ck):+.2f}, largest C={Ck.max():+.2f}, "
          f"{np.sum(Ck > 4.2)} of {len(Ck)} above C=4.2")
    print(f"  resolution of {nsamps} simulations: the estimate stops at |C| = {np.log2(2 * nsamps - 1):.1f};")
    # none of n simulations more extreme: tail <= 3/n at 95% confidence ((1 - 3/n)^n is about 0.05)
    print(f"    with none of them less probable, the tail is below 3/n = {3 / nsamps:.1e} "
          f"at 95% confidence, C > {coin(1 - 3 / nsamps):.1f}")
    # Luck, "Combining Luck Exactly": each luck to its squared radius, from its own tail.
    R2k = np.where(Lk < 0.5, chi2.ppf(Lk, df), chi2.isf(1 - Lk, df))
    for k in (1, 10, 30, 100):
        x = sessions[:k].sum(axis=0)
        total = k * nrolls
        simlp, _ = simulate(nsamps, total, fair, np.random.default_rng(4))
        lpx = luck.mulprobln(x, fair)
        ell = luck.numluck(lpx, luck.numlucksetup(simlp))[0]
        t = pearson(x, fair)
        R2 = R2k[:k].sum()
        print(f"  first {k:3d} sessions, {total} rolls, counts {tuple(int(v) for v in x)}: "
              f"pooled: {np.sum(simlp < lpx[0])} of {nsamps} simulations less probable, "
              f"simulated C={coin(ell):+.2f}, t={t:.2f}, chi2 C={approxcoin(t, df):+.1f} on d_f={df};  "
              f"combined: R^2={R2:.1f} on d_f={k * df}, C={approxcoin(R2, k * df):+.1f}")
    print(f"  count vectors for 4500 rolls: {math.comb(4505, 5):.2e}")
    x = sessions.sum(axis=0)
    # No simulation needed for a bound: every outcome no more probable than x has
    # probability at most p(x), and there are at most comb(4505, 5) outcomes, so
    # 1 - L <= (number of count vectors) * p(x).
    lnbound = math.log(math.comb(4505, 5)) + luck.mulprobln(x, fair)[0]
    print(f"  all 4500 rolls against the fair model, exact bound: p(x) = {np.exp(luck.mulprobln(x, fair)[0]):.2e}, "
          f"1 - L <= {np.exp(lnbound):.2e}, C > {-(lnbound + np.log1p(-np.exp(lnbound))) / np.log(2):.1f}")
    t = pearson(x, loaded)
    print(f"  all 4500 rolls against the loaded model: t={t:.2f}, chi2 C={approxcoin(t, df):+.2f}")


def sparse():
    """Many faces, few rolls: how often the chi-square reading calls a true model surprising."""
    nrolls, nfaces, nsamps = 200, 1000, 100000
    shapes = {"equal shares": np.full(nfaces, 1 / nfaces),
              "shares proportional to 1/rank": 1 / np.arange(1, nfaces + 1)}
    print(f"== {nfaces} faces, {nrolls} rolls, {nsamps} simulations of the true model ==")
    for seed, (name, p) in enumerate(shapes.items(), start=6):
        p = p / p.sum()
        lp, t = simulate(nsamps, nrolls, p, np.random.default_rng(seed))
        ell = luck.numluck(lp, luck.numlucksetup(lp))
        approx = chi2.cdf(t, nfaces - 1)
        _, ties = np.unique(lp.round(6), return_counts=True)
        print(f"-- {name}: smallest expected count {nrolls * p.min():.3f}, "
              f"largest tie class about {ties.max() / nsamps:.3f}")
        for label, L in (("simulated luck", ell), ("chi-square reading", approx)):
            print(f"  {label}: L>0.95 in {np.mean(L > 0.95):.3f}, L>0.999 in {np.mean(L > 0.999):.4f}, "
                  f"L<0.05 in {np.mean(L < 0.05):.3f}, L<0.001 in {np.mean(L < 0.001):.4f}  "
                  f"(a true model: 0.050, 0.0010, 0.050, 0.0010)")


if __name__ == "__main__":
    small()
    large()
    sparse()
