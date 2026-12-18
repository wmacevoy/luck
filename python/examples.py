#!/usr/bin/env python3
"""The book's worked examples and Warren's quiz scripts, ported from Scilab
(scilab/main_*.sci, q-*.sci) and Maxima (maxima/*), both removed 2026-12-08;
see git history.  Scripts that only drew a figure live in figures.py instead.

    python examples.py              # list the examples
    python examples.py die coin     # run some
    python examples.py all          # run every one
"""

import sys
from fractions import Fraction
from math import comb, sqrt

import numpy as np
from scipy.special import erf, erfc, gammaln
from scipy.stats import binom, chi2

import luck


def luck_table(probs):
    """Exact luck of each outcome of a finite distribution: (|Omega|, |omega|, L)."""
    probs = np.asarray(probs, dtype=float)
    out = np.empty((len(probs), 3))
    for i, q in enumerate(probs):
        more = probs[probs > q * (1 + 1e-9)].sum()
        same = probs[np.abs(probs - q) <= q * 1e-9].sum()
        out[i] = more, same, more + same / 2
    return out


# --- quiz scripts (q-*.sci) ---------------------------------------------------

def q_intro_coin():
    """q-intro-coin.sci: the luck of the larger of two coin flips, 1 or 0."""
    p_max0, p_max1 = 1 / 4, 3 / 4
    print(f"L(max=0) = {p_max1 + p_max0 / 2:.4f}   L(max=1) = {p_max1 / 2:.4f}")


def q_intro_coins():
    """q-intro-coins.sci: three trials, each the max of two flips (P(0)=1/4, P(1)=3/4)."""
    outcomes = np.array([[a, b, c] for a in (0, 1) for b in (0, 1) for c in (0, 1)])
    probs = np.prod(np.where(outcomes == 1, 3 / 4, 1 / 4), axis=1)
    order = np.argsort(-probs, kind="stable")
    table = luck_table(probs)
    print("x,p(x),|Omega(x)|,|omega(x)|,L(x)")
    for i in order:
        print(" ".join(map(str, outcomes[i])) + f",{probs[i]:.4f}," + ",".join(f"{v:.4f}" for v in table[i]))


def q_intro_coin_exp():
    """q-intro-coin-exp.sci (and its duplicate q-intro-coin-test.sci): read one experiment."""
    c = [0, 1, 1, 0, 0, 1]
    L = [127 / 128, 117 / 128, 81 / 128, 27 / 128]
    m = np.maximum(c[0::2], c[1::2])
    print(f"luck({m[0]},{m[1]},{m[2]})={L[m.sum()]:f}")


def _coin_moments():
    p = np.array([1 / 4, 3 / 4])
    mu = p @ [0, 1]
    return mu, np.sqrt(p @ (np.array([0, 1]) - mu)**2)


def _normal_coins(m):
    mu, sigma = _coin_moments()
    zl = np.abs(m - mu) / sigma - sqrt(0.5)       # z-luck is a radius less the shell radius
    for i, z in enumerate(zl, 1):
        print(f"zl({i})={z:f}")
    total = np.sqrt(np.sum((zl + sqrt(0.5))**2)) - sqrt(len(m) - 0.5)
    print(f"zl(total)={total:f}\ntotal normal luck={0.5 * (1 + erf(total)):f}")
    # the coin is not normal, so compare with the exact luck of the number of zeros
    n, zeros = len(m), int(np.sum(np.asarray(m) == 0))
    L = luck_table(binom.pmf(np.arange(n + 1), n, 1 / 4))[zeros][2]
    print(f"zeros={zeros} of {n}: exact luck of the count={float(L):f}")


def q_normal_coin():
    """q-normal-coin.sci: mean and standard deviation of the max of two flips."""
    mu, sigma = _coin_moments()
    print(f"mu={mu:f} sigma={sigma:f}")


def q_normal_coins(rng=None):
    """q-normal-coins.sci: z-luck of ten simulated trials, and combined."""
    rng = rng or np.random.default_rng(10)
    _normal_coins(np.maximum(rng.random(10) > 0.5, rng.random(10) > 0.5).astype(int))


def q_normal_exp():
    """q-normal-exp.sci: z-luck of a recorded class experiment of 39 trials."""
    a = [1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1]
    b = [1, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0]
    _normal_coins(np.maximum(a, b))


def q_normal_large(rng=None):
    """q-normal-large.sci: 10,000 draws each from N(1, 1) and N(1.1, 1.1^2), read in both models
    (normal.tex, the last exercise; the Scilab script used 1000)."""
    rng = rng or np.random.default_rng(1000)
    mu, sigma, n = [1.0, 1.1], [1.0, 1.1], 10_000
    draws = [rng.normal(mu[i], sigma[i], n) for i in range(2)]
    zl = np.array([[np.sqrt(np.sum(((d - mu[j]) / sigma[j])**2)) - sqrt(n - 0.5) for j in range(2)] for d in draws])
    print("z-luck (rows: data from model 1, 2; columns: read in model 1, 2)\n", zl.round(3))
    print("normal luck\n", (0.5 * (1 + erf(zl))).round(4))


# --- worked examples (main_*.sci) ----------------------------------------------

def die(rng=None):
    """main_die.sci: luck of a loaded die's counts, and of an impossibly even one's.
    (The Scilab script used an undefined p for the expected rolls; the fair die is meant.)
    The counts are the outcome, so their luck is the multinomial one (exact, and its
    chi-square cdf approximation); L[chi2](t) is the luck of the statistic alone."""
    rng = rng or np.random.default_rng(45)
    pbad = np.array([0.8, 0.9, 0.9, 0.9, 0.9, 1.0]); pbad /= pbad.sum()
    pgood = np.full(6, 1 / 6)
    nrolls, nsamps, df = 45, 3, 5
    expected = nrolls * pgood
    for name, rolls in (("loaded", luck.mulsamp(nsamps, nrolls, pbad, rng)),
                        ("even", np.tile((nrolls // 6) + (np.arange(6) < nrolls % 6), (nsamps, 1)))):
        x = np.sum((rolls - expected)**2 / expected, axis=1)
        Lt, _ = luck.chi2luck(x, df)
        print(f"{name}: chi2 {x.round(3)}  p-value {chi2.sf(x, df).round(4)}  "
              f"L of counts {luck.mulluck(rolls, pgood).round(4)} "
              f"(approx {luck.mulapproxluck(rolls, pgood).round(4)})  L[chi2](t) {Lt.round(4)}")


def peas():
    """multinomial.tex, table peas: 16 peas from a 9:3:3:1 cross, exact against approximate."""
    p = np.array([9, 3, 3, 1]) / 16
    x = np.array([[9, 3, 3, 1], [10, 3, 3, 0], [12, 2, 2, 0], [13, 1, 1, 1],
                  [7, 3, 3, 3], [5, 5, 5, 1], [16, 0, 0, 0]])
    t = np.sum((x - 16 * p)**2 / (16 * p), axis=1)
    L = luck.mulluck(x, p)
    with np.errstate(divide="ignore"):
        Capprox = np.log2(chi2.cdf(t, 3)) - np.log2(chi2.sf(t, 3))
    print(f"{len(luck.outcomes(16, 4))} outcomes")
    for row, l, ti, c in zip(x, L, t, Capprox):
        print(f"{tuple(int(v) for v in row)}: exact C {np.log2(l / (1 - l)):+.1f}  "
              f"t {ti:.2f}  approximate C {c:+.1f}")


def mn1():
    """main_mn1.sci: exact vs approximate multivariate normal luck along one axis.
    (The Scilab script loaded a missing mnapproxluck.sci; normalluck is that approximation.)"""
    for dim in (1, 2, 5, 10, 20, 50):
        x = np.zeros((10000, dim)); x[:, 0] = np.linspace(0, 10, 10000)
        L1, _ = luck.mnluck(x, np.zeros(dim), np.eye(dim))
        L2, _ = luck.normalluck(x, np.zeros(dim), np.eye(dim))
        print(f"d_f={dim:3d}  max |L - L_approx| = {np.max(np.abs(L1 - L2)):.4f}")


def mn2(rng=None):
    """main_mn2.sci: one sample from each of two random 25-d normals, read in both.
    (The Scilab script loaded a missing mnr.sci; the radius is zluck + sqrt(d_f - 1/2).)"""
    rng = rng or np.random.default_rng(25)
    dim = 25
    mu = rng.random((2, dim))
    A = rng.random((2, dim, dim))
    Sigma = [a.T @ a for a in A]
    x = [luck.mnsamp(1, mu[i], Sigma[i], rng) for i in range(2)]
    z = np.array([[luck.zluck(x[i], mu[j], Sigma[j])[0] for j in range(2)] for i in range(2)])
    print("z-luck (rows: sample from 1, 2; columns: model 1, 2)\n", z.round(3))
    print("L\n", (0.5 * (1 + erf(z))).round(6))


def mul1():
    """main_mul1.sci: the program of computation.tex, figure numluckprog."""
    rng = np.random.default_rng(1)
    nsamps, ntrials, p = 10000, 100, np.array([0.1, 0.2, 0.3, 0.4])
    x = luck.mulsamp(nsamps, ntrials, p, rng)
    setup = luck.numlucksetup(luck.mulprobln(x, p))
    x0 = np.array([13, 15, 27, 45])
    nL = luck.numluck(luck.mulprobln(x0, p), setup)[0]
    L = luck.mulluck(x0, p)[0]
    sd = sqrt(L * (1 - L) / nsamps)
    print(f"nluck={nL:.5f} L={L:.5f} nsd={sqrt(nL * (1 - nL) / nsamps):.6f} sd={sd:.6f} z={(nL - L) / sd:.4f}")


def mul3(rng=None):
    """main_mul3.sci: numerical, approximate, and blended multinomial luck against exact."""
    rng = rng or np.random.default_rng(4)
    nsamps, ntrials, p = 4, 100, np.array([0.4, 0.3, 0.2, 0.1])
    x = luck.mulsamp(nsamps, ntrials, p, rng)
    problns = luck.mulprobln(x, p)
    L = luck.mulluck(x, p)
    sd = np.sqrt(L * (1 - L) / nsamps)
    L1 = luck.numluck(problns, luck.numlucksetup(problns))
    L2 = luck.mulapproxluck(x, p)
    L3 = L1 + np.clip((L2 - L1) / sd, -1, 1) * sd
    for name, Le in (("numerical", L1), ("chi-square approx", L2), ("blended", L3)):
        print(f"{name:18s} z = {((Le - L) / sd).round(3)}")


def genetic(rng=None, df=10, nsamps=1000, population=100, generations=20):
    """main_genetic.sci: evolve (mu, Sigma) candidates toward a goal normal, choosing mates
    by how ordinary each candidate's samples look under the goal (z-luck near 0).
    Simplified from the Scilab: candidates are scored by their combined z-luck from the
    first generation on (Scilab scored the first by a bias-corrected mean)."""
    rng = rng or np.random.default_rng(20)
    c = sqrt(population * df - 1 / 2)

    def random_cov():
        a = rng.random((df, df))
        return a.T @ a

    mu0, Sigma0 = rng.random(df), random_cov()
    mu1 = rng.random((nsamps, df))
    Sigma1 = np.array([random_cov() for _ in range(nsamps)])
    mu1[2], Sigma1[2] = mu0, Sigma0  # one candidate starts at the goal

    def zl_total(mu, Sigma):  # combined z-luck of one candidate's population of samples
        zl = luck.zluck(luck.mnsamp(population, mu, Sigma, rng), mu0, Sigma0)
        return np.linalg.norm(zl + sqrt(df - 1 / 2)) - c

    def zl_bar(zl):  # mean combined z-luck over candidates, per candidate
        total = np.linalg.norm(zl + c) - sqrt(nsamps * population * df - 1 / 2)
        return (total + sqrt(nsamps * population * df - 1 / 2)) / sqrt(nsamps) - c

    zl1 = np.array([zl_total(mu1[i], Sigma1[i]) for i in range(nsamps)])
    zlbar1 = zl_bar(zl1)
    for generation in range(1, generations + 1):
        q = np.exp(-(np.abs(zl1) - np.abs(zl1).min()))
        q /= q.sum()
        mu2, Sigma2 = np.empty_like(mu1), np.empty_like(Sigma1)
        for i in range(nsamps):
            p1, p2 = rng.choice(nsamps, 2, p=q)
            z2 = np.hypot(zl1[p1] + c, zl1[p2] + c) - sqrt(2 * population * df - 1 / 2)
            z2bar = (z2 + sqrt(2 * population * df - 1 / 2)) / sqrt(2) - c
            w = np.array([q[p1], q[p2], 0.5 * erfc(zlbar1 - z2bar)])
            w /= w.sum()
            mu2[i] = w[0] * mu1[p1] + w[1] * mu1[p2] + w[2] * rng.random(df)
            Sigma2[i] = w[0] * Sigma1[p1] + w[1] * Sigma1[p2] + w[2] * random_cov()
        zl1 = np.array([zl_total(mu2[i], Sigma2[i]) for i in range(nsamps)])
        zlbar1, mu1, Sigma1 = zl_bar(zl1), mu2, Sigma2
        print(f"generation {generation:2d}: mean z-luck {zlbar1:+.3f}")


# --- derivations (maxima/*) ------------------------------------------------------

def coin():
    """maxima/coin.maxima: the moments of luck for 8 fair coins, exactly (introduction.tex)."""
    n = 8
    p = [Fraction(comb(n, x), 2**n) for x in range(n + 1)]
    L = [sum(q for q in p if q > px) + sum(q for q in p if q == px) / 2 for px in p]
    w = max(sum(q for q in p if q == px) for px in p)
    EL = sum(pi * Li for pi, Li in zip(p, L))
    EL2 = sum(pi * Li**2 for pi, Li in zip(p, L))
    half = sum(pi for pi, Li in zip(p, L) if Fraction(1, 4) <= Li <= Fraction(3, 4))
    print(f"E(L) = {EL}")
    print(f"E(L^2) = 1/3 - {float(Fraction(1, 3) - EL2):.4f}  (bound {float(w**2 / 12):.4f})")
    print(f"P(L in [1/4, 3/4]) = 1/2 + {float(half - Fraction(1, 2)):.4f}  (bound {float(w):.4f})")


def stirling_coins():
    """maxima/multinomial.maxima: Gosper's log-Stirling, a log-Poisson, and the largest tie
    set for 8 fair coins (snart.tex)."""
    def log_stirling(n):
        return n * np.log(n) - n + np.log(np.sqrt(np.pi * (2 * n + 1 / 3)))
    for n in (1, 2, 5, 10):
        print(f"log n! = {gammaln(n + 1):.6f}   Gosper {log_stirling(n):.6f}")
    p = np.array([comb(8, x) / 2**8 for x in range(9)])
    print(f"max |omega| for 8 coins = {luck_table(p)[:, 1].max():.4f}")


def normal_approx():
    """maxima/normal.maxima: exact normal luck against two approximations,
    g = (1 + erf(r - sqrt(n - 1/2)))/2 (the book's) and h, shifted by sqrt(n - 1)."""
    r = np.linspace(0.01, 20, 4000)
    for n in (1, 10, 100):
        f = chi2.cdf(r**2, n)
        g = (1 + erf(r - np.sqrt(n - 1 / 2))) / 2
        h = (erf(r - np.sqrt(n - 1)) + erf(np.sqrt(n - 1))) / (1 + erf(np.sqrt(n - 1)))
        print(f"n={n:3d}  max|f-g| = {np.max(np.abs(f - g)):.4f}   max|f-h| = {np.max(np.abs(f - h)):.4f}")


def chi2_by_p():
    """maxima/chi2luck.wxm: chi-square luck as a function of the p-value."""
    for k, p in ((10, 0.3), (10, 0.8), (4, 0.5)):
        L, _ = luck.chi2luck(chi2.isf(p, k), k)
        print(f"k={k:2d}  p-value {p}: L = {float(L):.6f}")


EXAMPLES = {f.__name__: f for f in (
    q_intro_coin, q_intro_coins, q_intro_coin_exp, q_normal_coin, q_normal_coins, q_normal_exp,
    q_normal_large, die, peas, mn1, mn2, mul1, mul3, genetic, coin, stirling_coins, normal_approx, chi2_by_p)}


def main(argv):
    names = list(EXAMPLES) if argv == ["all"] else argv
    if not names:
        for name, f in EXAMPLES.items():
            print(f"{name:18s} {f.__doc__.splitlines()[0]}")
        return 0
    for name in names:
        if name not in EXAMPLES:
            print(f"examples.py: no example named {name}", file=sys.stderr)
            return 1
        print(f"--- {name}")
        EXAMPLES[name]()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
