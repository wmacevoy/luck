#!/usr/bin/env python3
"""Experiments the book cites by name: each number quoted from them is printed here,
and each claim asserted.

    python shape.py          # print every experiment (fixed seeds; a few seconds)

  combine, reading   the combining rule in normal.tex
  repair             the distortion in the plane, in proofs.tex

The file was written for a chapter, The Shape of Luck, that was taken out of the book
on 2026-12-24; the chapter, its figures and the other experiments are in git history
(commit "shape: The Shape of Luck, kept for the record").  The models are toys: what
holds here is a check on the reasoning, not a proof of it.
"""

import sys

import numpy as np
from scipy.special import erf, erfcinv, erfinv
from scipy.stats import chi2, kstest, norm, rankdata

LN2PI = np.log(2 * np.pi)


def ks(u):
    """Kolmogorov distance of a sample from uniform on [0, 1]."""
    return kstest(u, "uniform").statistic


# --- the toy models ------------------------------------------------------------

def nl_samp(n, rng):
    return np.column_stack([rng.standard_normal(n), rng.laplace(size=n)])


def mix_lnf(x, y, w, mu, sd):
    """A mixture of round normals in the plane: weights w, centres mu, spreads sd
    (sd[j] may be a pair, one spread per axis)."""
    terms = []
    for wj, m, s in zip(w, mu, sd):
        sx, sy = np.broadcast_to(s, 2)
        terms.append(np.log(wj) - LN2PI - np.log(sx * sy)
                     - ((x - m[0]) / sx)**2 / 2 - ((y - m[1]) / sy)**2 / 2)
    return np.logaddexp.reduce(terms)


def mix_samp(n, w, mu, sd, rng):
    j = rng.choice(len(w), size=n, p=w)
    s = np.array([np.broadcast_to(s, 2) for s in sd])
    return np.array(mu)[j] + rng.standard_normal((n, 2)) * s[j]


# One peak, two spreads: the same centre, half the mass three times as wide in x.
WIDE = dict(w=[0.5, 0.5], mu=[(0, 0), (0, 0)], sd=[(1, 1), (3, 1)])


# --- experiments ---------------------------------------------------------------

def repair(n=100000, block=250):
    """Creating normal luck for normal times Laplace: the radius is exact, the
    direction is not, and re-spreading the direction on each level repairs it."""
    print("repair: Kolmogorov distance from a standard normal plane")
    x = nl_samp(n, np.random.default_rng(3))
    L = chi2.cdf(x[:, 0]**2 + 2 * np.abs(x[:, 1]), 3)
    zN = x / np.array([1, np.sqrt(2)])
    RN = np.hypot(zN[:, 0], zN[:, 1])
    RL = np.sqrt(chi2.ppf(L, 2))
    naive = zN * (RL / RN)[:, None]
    theta = np.arctan2(zN[:, 1], zN[:, 0]) % (2 * np.pi)
    order = np.argsort(L)
    u = np.empty(n)
    for a in range(0, n, block):                      # within a thin band of luck,
        idx = order[a:a + block]                      # spread the directions evenly
        rank = np.argsort(np.argsort(theta[idx]))
        u[idx] = 2 * np.pi * (rank + 0.5) / len(idx)
    fixed = RL[:, None] * np.column_stack([np.cos(u), np.sin(u)])
    out = {}
    for name, z in (("z_N", zN), ("z_L, direction of z_N", naive), ("z_L, direction re-spread", fixed)):
        r2 = ks(chi2.cdf(np.sum(z**2, axis=1), 2))
        a = max(kstest(z @ [np.cos(t), np.sin(t)], "norm").statistic for t in (0, np.pi / 4, np.pi / 2))
        out[name] = (r2, a)
        print(f"  {name:26s} radius {r2:.4f}   worst of three axes {a:.4f}")
    assert out["z_N"][0] > 0.02 and out["z_L, direction of z_N"][0] < 0.006
    assert out["z_L, direction of z_N"][1] > 0.02 and out["z_L, direction re-spread"][1] < 0.008


def combine(n=200000, trials=20000, each=400):
    """Combining: a radius recovered through erf^-1 does not heal with more
    experiments; and combined luck (distort each, then combine) against the luck
    of the outcomes taken together (combine, then distort)."""
    print("combine: %d one-dimensional normal experiments" % each)
    rng = np.random.default_rng(5)
    x = rng.standard_normal((trials, each))
    rho = np.sqrt(each - 0.5)
    exact = np.sqrt((x**2).sum(axis=1)) - rho
    back = erfinv(2 * chi2.cdf(x**2, 1) - 1) + np.sqrt(0.5)   # radius read back from L_N
    wrong = np.sqrt((back**2).sum(axis=1)) - rho
    print(f"  variance of the combined z_L: radii carried {exact.var():.3f}, "
          f"radii through erf^-1 {wrong.var():.3f} (a normal's: 0.5)")
    assert abs(exact.var() - 0.5) < 0.02 and abs(wrong.var() - 0.375) < 0.02
    print("combine: two experiments; combined luck against the luck of the pair, in coins")
    rng = np.random.default_rng(6)

    def wide(m):
        p = mix_samp(m, **WIDE, rng=rng)
        return 2 * (mix_lnf(0.0, 0.0, **WIDE) - mix_lnf(p[:, 0], p[:, 1], **WIDE))

    def round_normal(m):
        return (rng.standard_normal((m, 2))**2).sum(axis=1)

    def coins(L):
        L = np.clip(L, 1e-6, 1 - 1e-6)
        return np.log2(L / (1 - L))

    gaps = {}
    for name, drops, d in (("round normal", round_normal, 2), ("one peak, two spreads", wide, 2),
                           ("one peak, two spreads", wide, 1)):
        D1, D2 = drops(n), drops(n)
        L1, L2 = ((rankdata(D) - 0.5) / n for D in (D1, D2))      # luck: the drop's rank
        combined = chi2.cdf(chi2.ppf(L1, d) + chi2.ppf(L2, d), 2 * d)
        pair = (rankdata(D1 + D2) - 0.5) / n                      # drops add
        gap = np.abs(coins(combined) - coins(pair))
        gaps[name, d] = (ks(combined), np.median(gap), np.quantile(gap, 0.99))
        print("  %-22s d_f = %d each: KS %.4f, gap median %.2f, 99th percentile %.2f" % (name, d, *gaps[name, d]))
    assert max(g[0] for g in gaps.values()) < 0.006               # all exactly uniform
    assert gaps["round normal", 2][2] < 0.1 < gaps["one peak, two spreads", 2][2] < 0.6
    assert gaps["one peak, two spreads", 1][2] > gaps["one peak, two spreads", 2][2]


def reading():
    """Reading z_L as a normal deviate: the z_L of an outcome with coin-luck C in d_f
    dimensions, the value a normal reading gives it, and the error of that reading."""
    Cs = [-10, -4, -1, 0, 1, 4, 10, 30]
    dims = [1, 2, 4, 5, 10, 100, 10**4, 10**6]

    def zl(C, d):                                      # each tail from its own side
        R2 = chi2.isf(1 / (1 + 2.0**C), d) if C >= 0 else chi2.ppf(1 / (1 + 2.0**-C), d)
        return np.sqrt(R2) - np.sqrt(d - 0.5)

    def coins(z):                                      # C read from z_L by L_N
        return (norm.logcdf(np.sqrt(2) * z) - norm.logsf(np.sqrt(2) * z)) / np.log(2)

    limit = [np.sign(C) * erfcinv(2 / (1 + 2.0**abs(C))) if C else 0.0 for C in Cs]
    print("reading: z_L of an outcome with coin-luck C")
    print("     d_f " + "".join("%7d" % C for C in Cs))
    table = np.array([[zl(C, d) for C in Cs] for d in dims])
    for d, row in zip(dims, table):
        print("%8d " % d + "".join("%7.2f" % z for z in row))
    print("  normal " + "".join("%7.2f" % z for z in limit))
    print("reading: coin-luck read from z_L by L_N, less the true C; and max |L_N - L|")
    z = np.linspace(-3, 6, 9001)
    worst = {}
    for d, row in zip(dims, table):
        R2 = np.clip(z + np.sqrt(d - 0.5), 0, None)**2
        gap = np.max(np.abs(0.5 * (1 + erf(z)) - chi2.cdf(R2, d)))
        worst[d] = np.max(np.abs(coins(row) - Cs)[np.abs(Cs) <= 4])
        print("%8d " % d + "".join("%7.1f" % e for e in coins(row) - Cs) + "   %.3f" % gap)
    assert np.max(np.abs(table[-1] - limit)) < 0.02    # the reading is right in the limit
    assert worst[5] < 0.5 and worst[100] < 0.1 and worst[1] > 1


EXPERIMENTS = dict(combine=combine, reading=reading, repair=repair)

if __name__ == "__main__":
    for name in sys.argv[1:] or EXPERIMENTS:
        EXPERIMENTS[name]()
