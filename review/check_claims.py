"""Numerical and exact checks of the claims in the main text of "Luck".

Run from the repository root:

    pixi run -e test python review/check_claims.py

Each check prints one line: the claim's place in the text, whether the claim as
printed HOLDS or FAILS, and what was observed.  `expect` records what
review/README.md says about that claim; the script exits nonzero if an
observation disagrees with the review, so the review cannot drift from the
checks.  Checks F1 to Q3 are of the text at commit 6c98f53, before the repairs;
checks E1 to E10 are of the numbers and statements the repairs added.  Exact arithmetic (fractions) is used where the claim is exact; fixed
seeds everywhere else.  Nothing here edits the book.
"""

import itertools
import math
import os
import sys
from fractions import Fraction as Fr

import numpy as np
from scipy import integrate
from scipy.special import erf, erfc, erfinv
from scipy.stats import binom, chi2, norm

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
import luck as lk  # noqa: E402

RESULTS = []


def check(ident, where, claim, holds, detail="", expect=True):
    holds = bool(holds)
    RESULTS.append((ident, holds, expect))
    word = "HOLDS" if holds else "FAILS"
    flag = "" if holds == expect else "   <-- DISAGREES WITH review/README.md"
    print(f"[{word}] {ident:4s} {where}: {claim}")
    if detail:
        print(f"             {detail}")
    if flag:
        print(flag)


# --- luck on a finite space, exactly -----------------------------------------

def luck(p):
    """L, |Omega|, |omega| for each outcome of a finite space, by the definition."""
    Om = [sum((q for q in p if q > px), Fr(0)) for px in p]
    om = [sum((q for q in p if q == px), Fr(0)) for px in p]
    L = [a + b / 2 for a, b in zip(Om, om)]
    return L, Om, om


def classes(p):
    """(|omega|, L) once per equal-probability class."""
    L, _, om = luck(p)
    return sorted({(o, l) for o, l in zip(om, L)}, key=lambda t: t[1])


def random_spaces(rng, count):
    """Finite spaces with small integer weights, so ties are common."""
    spaces = [[Fr(1)], [Fr(1, 2)] * 2, [Fr(1, 6)] * 6, [Fr(1, 2), Fr(1, 4), Fr(1, 4)]]
    for _ in range(count):
        w = rng.integers(1, 6, size=rng.integers(1, 9))
        spaces.append([Fr(int(v), int(w.sum())) for v in w])
    return spaces


def finite_theorems():
    rng = np.random.default_rng(20261217)
    spaces = random_spaces(rng, 400)
    where = "proofs.tex"

    ok = all(0 <= l <= 1 for p in spaces for l in luck(p)[0])
    check("F1", where, "thm Range: 0 <= L <= 1", ok, f"{len(spaces)} spaces, exact")

    ok = True
    for p in spaces:
        L, Om, om = luck(p)
        for l, O, o in zip(L, Om, om):
            ok &= o <= 2 * (1 - l) and O >= 1 - 2 * (1 - l)       # lucky, eps = 1-L
            ok &= o <= 2 * l and O + o <= 2 * l                    # unlucky, eps = L
    check("F2", where, "thms Lucky/Unlucky: |omega| <= 2 eps, |Omega| >= 1-2 eps, "
          "|Omega|+|omega| <= 2 eps", ok, "exact")

    ok = all(sum(q * l for q, l in zip(p, luck(p)[0])) == Fr(1, 2) for p in spaces)
    check("F3", where, "thm Fifty: E(L) = 1/2", ok, "exact equality in every space")

    # E(L^2) = 1/3 - sum_classes |omega|^3 / 12 exactly (the midpoint error for f = L^2)
    ok = True
    for p in spaces:
        L = luck(p)[0]
        e2 = sum(q * l * l for q, l in zip(p, L))
        ok &= e2 == Fr(1, 3) - sum(o**3 for o, _ in classes(p)) / 12
    check("F4", where, "eq midpointerror with f = L^2: E(L^2) = 1/3 - sum|omega|^3/12", ok,
          "exact; so the derivation's '= sum p f(L) - eps' lines should read '+ eps'")

    # Moments theorem, integer powers 2..8
    ok = True
    worst = Fr(0)
    for p in spaces:
        L, _, om = luck(p)
        m2 = max(om)**2
        for k in range(2, 9):
            eps = Fr(1, k + 1) - sum(q * l**k for q, l in zip(p, L))
            bound = k * (k - 1) * m2 / 24
            ok &= 0 <= eps <= bound
            if bound:
                worst = max(worst, eps / bound)
    check("F5", where, "thm Moments: 0 <= 1/(p+1) - E(L^p) <= p(p-1) max|omega|^2/24, p=2..8",
          ok, f"largest eps/bound seen = {float(worst):.3f}")

    # Smooth uniformity for some non-polynomial f (floats)
    fs = [("exp", np.exp, 0, math.e, math.e - 1),
          ("cos 5L", lambda t: np.cos(5 * t), 0, 25.0, math.sin(5) / 5),
          ("1/(1+L)", lambda t: 1 / (1 + t), 0, 2.0, math.log(2))]
    ok = True
    for p in spaces:
        L, _, om = luck(p)
        pf = np.array([float(q) for q in p])
        Lf = np.array([float(l) for l in L])
        m2 = float(max(om))**2
        for _, f, _, f2max, integral in fs:
            ok &= abs(integral - np.dot(pf, f(Lf))) <= f2max * m2 / 24 + 1e-12
    check("F6", where, "thm Smooth uniformity: |int f - E f(L)| <= max|f''| max|omega|^2/24",
          ok, "f = exp, cos(5L), 1/(1+L)")

    # Interval uniformity, every pair of candidate endpoints
    ok = True
    tight = Fr(0)
    for p in spaces[:120]:
        L, _, om = luck(p)
        cl = classes(p)
        pts = {Fr(0), Fr(1)}
        for o, l in cl:
            pts |= {l, l - o / 2, l + o / 2, l - o / 4, l + o / 4}
        pts = sorted(t for t in pts if 0 <= t <= 1)
        mo = max(om)
        for i, a in enumerate(pts):
            for b in pts[i:]:
                prob = sum(q for q, l in zip(p, L) if a <= l <= b)
                eps = abs((b - a) - prob)
                ok &= eps <= mo
                tight = max(tight, eps / mo)
    check("F7", where, "thm Interval uniformity: |P(L in [a,b]) - (b-a)| <= max|omega|", ok,
          f"largest |eps|/max|omega| seen = {float(tight):.3f} (the bound is attained)")


def best_of_luck():
    # Three outcomes, p = 1/2, 1/4, 1/4.  Luck is 1/4, 3/4, 3/4.
    p = [Fr(1, 2), Fr(1, 4), Fr(1, 4)]
    L = luck(p)[0]
    g = 1 / (2 * math.sqrt(3))
    G = [0.5 - g, 0.5 + g, 0.5 + g]          # two-point Gauss nodes; constant on ties, monotone
    pf = [float(q) for q in p]
    errL = [1 / (k + 1) - sum(q * float(l)**k for q, l in zip(pf, L)) for k in (1, 2, 3)]
    errG = [1 / (k + 1) - sum(q * x**k for q, x in zip(pf, G)) for k in (1, 2, 3)]
    better = all(abs(e) < 1e-15 for e in errG) and abs(errL[1]) > 0.02
    check("B1", "introduction.tex / proofs.tex thm Best of luck",
          "'the only choice that leads to a second-order error' / 'no other functional "
          "... with smaller error bounds'", not better,
          f"p=(1/2,1/4,1/4): errors for L, L^2, L^3 with luck {np.round(errL, 5)}, "
          f"with Gauss nodes {np.round(errG, 16)}", expect=False)

    # The same holds for the worst case over f with |f''| <= 1 (the Peano constant), for
    # two classes of weight 1/2: nodes 1/2 +- s, luck is s = 1/4.
    t = np.linspace(0, 1, 200001)

    def peano(s):
        K = (1 - t)**2 / 2 - 0.5 * np.maximum(0.5 - s - t, 0) - 0.5 * np.maximum(0.5 + s - t, 0)
        return np.trapezoid(np.abs(K), t)
    check("B3", "introduction.tex", "'no other functional ... with smaller error bounds', read "
          "as the worst case over |f''| <= 1", peano(0.25) <= peano(0.27),
          f"two classes of weight 1/2: sup error is {peano(0.25) * 96:.3f}/96 for luck's nodes "
          f"1/2 +- 0.25 and {peano(0.27) * 96:.3f}/96 for 1/2 +- 0.27", expect=False)

    # What is true: among tie-constant values g_i for the classes, luck minimises
    # the Kolmogorov and the Wasserstein-2 distance from Uniform(0,1).
    rng = np.random.default_rng(7)
    ok = True
    for p in random_spaces(rng, 60):
        cl = classes(p)
        w = np.array([float(o) for o, _ in cl])
        mid = np.array([float(l) for _, l in cl])
        lo = np.concatenate([[0], np.cumsum(w)[:-1]])
        hi = np.cumsum(w)

        def w2(gv):      # squared W2 under the monotone coupling
            return np.sum(((hi - gv)**3 - (lo - gv)**3) / 3)

        def ks(gv):      # sup |F_g(t) - t| for increasing nodes gv
            return np.max(np.maximum(np.abs(gv - lo), np.abs(hi - gv)))

        ok &= abs(w2(mid) - np.sum(w**3) / 12) < 1e-12 and abs(ks(mid) - w.max() / 2) < 1e-12
        for _ in range(50):
            gv = np.sort(np.clip(mid + rng.normal(0, 0.05, len(mid)), 0, 1))
            ok &= w2(gv) >= w2(mid) - 1e-12 and ks(gv) >= ks(mid) - 1e-12
    check("B2", "(repair for thm Best of luck)",
          "luck minimises the W2 and Kolmogorov distances to uniform among tie-constant, "
          "monotone scores; W2^2 = sum|omega|^3/12, KS = max|omega|/2", ok,
          "60 spaces x 50 perturbed scores")


# --- introduction -------------------------------------------------------------

def introduction():
    where = "introduction.tex"
    p = [Fr(math.comb(8, k), 256) for k in range(9)]
    L, Om, om = luck(p)
    table = {4: (.2734, .0000, .2734, .1367), 3: (.2188, .2734, .4375, .4922),
             2: (.1094, .7109, .2188, .8203), 1: (.0313, .9297, .0625, .9609),
             0: (.0039, .9922, .0078, .9961)}
    ok = all(abs(float(v) - t) <= 0.00006
             for k, row in table.items()
             for v, t in zip((p[k], Om[k], om[k], L[k]), row))
    check("I1", where, "Eight Fair Coins table", ok)

    e2 = sum(q * l * l for q, l in zip(p, L))
    mid = sum(q for q, l in zip(p, L) if Fr(1, 4) <= l <= Fr(3, 4))
    ok = (abs(float(Fr(1, 3) - e2) - 0.0096) < 5e-5 and abs(float(max(om))**2 / 12 - 0.016) < 5e-4
          and mid == Fr(1, 2) - Fr(1, 16))
    check("I2", where, "E(L^2) = 1/3 - 0.0096 (bound 0.016); P(L in [1/4,3/4]) = 1/2 - 0.0625",
          ok, f"1/3 - E(L^2) = {float(Fr(1, 3) - e2):.5f}, P = {float(mid)}")

    C = [math.log2(l / (1 - l)) for l in L]
    want = {4: -2.7, 3: 0.0, 2: 2.2, 1: 4.6, 0: 8.0}
    ok = all(abs(C[k] - v) < 0.05 for k, v in want.items())
    ok &= abs(math.log2(19) - 4.2) < 0.05 and abs(math.log2(39) - 5.3) < 0.05
    check("I3", where, "coin-luck of the eight coins; C(0.95) = 4.2; two-sided 5.3", ok,
          "C = " + ", ".join(f"{C[k]:+.2f}" for k in (4, 3, 2, 1, 0)))

    # max of two coins, one and three trials
    p1 = {1: Fr(3, 4), 0: Fr(1, 4)}
    L1 = dict(zip(p1, luck(list(p1.values()))[0]))
    outs = list(itertools.product((0, 1), repeat=3))
    p3 = [p1[a] * p1[b] * p1[c] for a, b, c in outs]
    L3 = dict(zip(outs, luck(p3)[0]))
    ok = (L1 == {1: Fr(3, 8), 0: Fr(7, 8)} and L3[1, 1, 1] == Fr(27, 128)
          and L3[0, 1, 1] == Fr(81, 128) and L3[1, 0, 0] == Fr(117, 128)
          and L3[0, 0, 0] == Fr(127, 128))
    check("I4", where, "solutions: max of two coins, 1 and 3 trials", ok, "exact")

    # 85 heads as a count
    p85 = [Fr(math.comb(85, k), 2**85) for k in (0, 85)]
    L85 = 1 - sum(p85) + sum(p85) / 2
    ok = L85 == 1 - Fr(1, 2**85) and abs(2.0**-85 / 2.585e-26 - 1) < 1e-3
    check("I5", where, "solution: Guildenstern L = 1 - 2^-85", ok, "exact")

    # first even n whose centre count reads C <= -10, i.e. p(n/2) <= 2/1025
    n = 160000
    while binom.pmf(n // 2, n, 0.5) > 2 / 1025:
        n += 2
    below = binom.pmf(80000, 160000, 0.5) > 2 / 1025      # pmf at the centre falls with n
    check("I6", where, "solution: first even n with C = -10 is 167,212", below and n == 167212,
          f"found n = {n}; (2/pi)(1025/2)^2 = {2 / math.pi * (1025 / 2)**2:.0f}")

    check("I7", where, "margin: |omega(x)| = 0 for the normal, exponential, beta and gamma",
          False, "Beta(1,1) is the uniform distribution, |omega| = 1; needs 'except "
          "alpha = beta = 1'", expect=False)


# --- normal --------------------------------------------------------------------

def normal_chapter():
    where = "normal.tex"
    ok = True
    for d in (1, 2, 3, 7, 50):
        for R in (0.3, 1.0, 2.5, math.sqrt(d) + 1):
            c = d * math.pi**(d / 2) / math.gamma(d / 2 + 1) / math.sqrt((2 * math.pi)**d)
            val, _ = integrate.quad(lambda r: c * r**(d - 1) * math.exp(-r * r / 2), 0, R)
            ok &= abs(val - chi2.cdf(R * R, d)) < 1e-9
    check("N1", where, "eq normal-luck-as-integral = gamma(d/2,R^2/2)/Gamma(d/2)", ok,
          "quadrature vs chi2.cdf, d = 1,2,3,7,50")

    # sqrt(n-1/2) against sqrt(n) (the book's L2) and sqrt(n-1) (what the Taylor expansion gives)
    def maxerr(n, shift):
        c = math.sqrt(n)
        R = np.linspace(max(c - 9, 0), c + 9, 20001)
        return np.max(np.abs(chi2.cdf(R * R, n) - 0.5 * (1 + erf(R - math.sqrt(shift)))))
    ns = [1, 2, 3, 4, 10, 100, 1000, 10**4, 10**5]
    ratio = {n: maxerr(n, n - 0.5) / maxerr(n, n) for n in ns}
    ratio1 = {n: maxerr(n, n - 0.5) / maxerr(n, n - 1) for n in ns if n > 1}
    ok = all(r < 1 for r in ratio.values()) and all(ratio[n] <= 0.2501 for n in ns if n >= 4)
    check("N2", "proofs.tex 'From Normal'",
          "max|L-L1| is always smaller than max|L-L2|, and 4x smaller for 4 <= n <= 100,000",
          ok, "ratio by n: " + ", ".join(f"{n}:{r:.3f}" for n, r in ratio.items())
          + "; against sqrt(n-1): " + ", ".join(f"{n}:{r:.3f}" for n, r in ratio1.items()))

    import sympy as sp
    r, d = sp.symbols("r d", positive=True)
    g = (d - 1) * sp.log(r) - r**2 / 2                    # log of the integrand
    mode = sp.sqrt(d - 1)
    ok = sp.simplify(sp.diff(g, r).subs(r, mode)) == 0 and sp.simplify(sp.diff(g, r, 2).subs(r, mode)) == -2
    check("N12", "proofs.tex 'From Normal'", "'a Taylor expansion of the log of the integrand "
          "... in fact results in' the shift sqrt(n)", not ok,
          "the log-integrand (d-1) ln r - r^2/2 peaks at r = sqrt(d-1) with second derivative "
          "-2: the expansion gives erf(R - sqrt(n-1)), not sqrt(n)", expect=False)

    # mean of the radius is sqrt(n - 1/2) to O(n^-3/2): the analytic reason for the 1/2
    scaled = {n: (math.sqrt(2) * math.exp(math.lgamma((n + 1) / 2) - math.lgamma(n / 2))
                  - math.sqrt(n - 0.5)) * n**1.5 for n in (4, 10, 100, 1000)}
    check("N3", "(repair for the 1/2)", "E(R) = sqrt(n-1/2) + n^(-3/2)/16 + ... for the chi "
          "distribution, so the shift need not rest on experiment",
          all(0.06 < v < 0.08 for v in scaled.values()),
          "(E(R) - sqrt(n-1/2)) n^(3/2) = " + ", ".join(f"{n}:{v:.4f}" for n, v in scaled.items()))

    def gap(d):
        c = math.sqrt(d - 0.5)
        R = np.linspace(max(c - 8, 0), c + 8, 16001)
        return np.max(np.abs(chi2.cdf(R * R, d) - 0.5 * (1 + erf(R - c))))
    gaps = {d: gap(d) for d in range(1, 400)}
    first = min(d for d in gaps if all(gaps[e] < 0.01 for e in gaps if e >= d))
    check("N4", where, "|L_N - L| < 0.01 for d_f >= 22", first <= 22,
          f"smallest such d_f = {first}; gap(21) = {gaps[21]:.5f}, gap(22) = {gaps[22]:.5f}")

    shell = {}
    for d in (1, 2, 5, 10, 100, 10**4, 10**6):
        c = math.sqrt(d - 0.5)
        shell[d] = chi2.cdf((c + 3)**2, d) - chi2.cdf(max(c - 3, 0)**2, d)
    check("N5", where, "in large dimensions 99.99% of outcomes are within +-3 of the shell",
          all(v > 0.9999 for d, v in shell.items() if d >= 100),
          ", ".join(f"d={d}: {v:.6f}" for d, v in shell.items()))

    # Landing at the top
    v = [chi2.cdf(0.01, 1), chi2.cdf(0.01, 2), chi2.cdf(0.01, 10)]
    r2 = chi2.ppf(1e-9, 1) + chi2.ppf(0.5, 1)
    L_low = chi2.cdf(r2, 2)
    U_high = chi2.sf(chi2.isf(1e-9, 1) + chi2.ppf(0.5, 1), 2)
    ok = (abs(v[0] - 0.08) < 0.005 and abs(v[1] - 0.005) < 0.0005 and 1e-15 < v[2] < 1e-13
          and abs(chi2.ppf(0.5, 1) - 0.455) < 5e-4 and abs(L_low - 0.20) < 0.005
          and abs(math.log2(L_low / (1 - L_low)) + 2) < 0.1
          and abs(math.log2((1 - U_high) / U_high) - 27) < 0.5)
    check("N6", where, "'Landing at the top': 8%, 0.5%, ~1e-14; L ~ 0.20, C ~ -2; C ~ +27", ok,
          f"{v[0]:.4f}, {v[1]:.5f}, {v[2]:.2e}; L = {L_low:.4f}; "
          f"C = {math.log2((1 - U_high) / U_high):+.1f}")

    # Working in the tails
    R = math.sqrt(chi2.ppf(0.01, 1))
    zl = R - math.sqrt(0.5)
    bad = erfinv(2 * 0.01 - 1)
    comb = abs(bad + math.sqrt(0.5)) - math.sqrt(0.5)
    r2 = 60 * chi2.ppf(0.01, 1)
    z60 = math.sqrt(r2) - math.sqrt(59.5)
    logL = chi2.logcdf(r2, 60) / math.log(10)
    logLN = math.log10(0.5 * erfc(-z60))
    ok = (abs(R - 0.0125) < 1e-4 and abs(zl + 0.695) < 1e-3 and abs(bad + 1.645) < 1e-3
          and abs(comb - 0.23) < 0.005 and abs(z60 + 7.62) < 0.005
          and abs(logL + 102) < 0.6 and abs(logLN + 27) < 0.7)
    check("N7", where, "'Working in the tails' numbers (L_k = 0.01; sixty experiments)", ok,
          f"R={R:.4f}, z_L={zl:.3f}, erfinv={bad:.3f}, misread z_L={comb:+.2f}; "
          f"60: z_L={z60:.2f}, log10 L={logL:.1f}, log10 L_N={logLN:.1f}")

    # Exact combining is calibrated when each L_k is uniform (seeded simulation)
    rng = np.random.default_rng(3)
    d = np.array([1, 2, 5, 1, 3])
    Lk = rng.uniform(size=(200000, len(d)))
    Lc = chi2.cdf(chi2.ppf(Lk, d).sum(axis=1), d.sum())
    q = np.quantile(Lc, [0.01, 0.1, 0.5, 0.9, 0.99])
    check("N8", where, "eq luck-combine-exact: uniform L_k combine to a uniform L",
          np.max(np.abs(q - [0.01, 0.1, 0.5, 0.9, 0.99])) < 0.004,
          "quantiles 1,10,50,90,99%: " + ", ".join(f"{v:.4f}" for v in q))

    # The tail bullet in the Summary
    Z = 10.0
    bound = math.exp(-Z * Z) / (Z * math.sqrt(math.pi))
    ok = all(erfc(z) <= math.exp(-z * z) / (z * math.sqrt(math.pi))
             for z in np.linspace(0.05, 12, 400))
    check("N9", where, "Summary: P(|z|>Z) < exp(-Z^2)/(Z sqrt(pi)) when z is N(0,1/2)", ok,
          f"bound at Z=10 is {bound:.2e}")
    tails = {d: chi2.sf((Z + math.sqrt(d - 0.5))**2, d) for d in (1, 10, 100, 10**4, 10**6)}
    check("N10", where, "Summary: 'a statistical proof (likelihood O(1e-45)) at Z=10 with as "
          "little as one observation' -- for an exactly normal model",
          all(t < bound for t in tails.values()),
          "P(z_L > 10) = " + ", ".join(f"d={d}: {t:.1e}" for d, t in tails.items())
          + f"; bound {bound:.1e}", expect=False)
    zs = np.array([0.1, 0.3, 0.5])
    check("N11", "proofs.tex 'From Normal'",
          "quotes the Summary bound as (2Z/sqrt(pi)) exp(-Z^2)",
          False, "normal.tex has 1/(Z sqrt(pi)); and (2Z/sqrt(pi))exp(-Z^2) is not a bound "
          f"for small Z: at Z=0.1,0.3,0.5 it is {np.round(2 * zs / math.sqrt(math.pi) * np.exp(-zs**2), 3)} "
          f"against erfc = {np.round(erfc(zs), 3)}", expect=False)


def clt_theorem():
    where = "proofs.tex thm zluck-clt"
    sup = {}
    for N in (1, 10, 100, 10**4, 10**6):
        t = np.linspace(-4, 4, 4001)
        r = np.maximum(t + math.sqrt(N - 0.5), 0)
        sup[N] = np.max(np.abs(chi2.cdf(r * r, N) - norm.cdf(math.sqrt(2) * t)))
    ok = sup[10**6] < 1e-3 and sup[10**6] < sup[10**4] < sup[100] < sup[10] < sup[1]
    check("T1", where, "z_L of N independent normal coordinates -> N(0,1/2); L_N -> uniform", ok,
          "sup|cdf difference| " + ", ".join(f"N={n}: {v:.1e}" for n, v in sup.items()))

    # Non-normal experiments: standardized uniform coordinates, d_f = 1 each
    rng = np.random.default_rng(11)
    n, reps = 1000, 20000
    S = np.zeros(reps)
    for _ in range(10):
        u = rng.uniform(-math.sqrt(3), math.sqrt(3), size=(reps, n // 10))
        S += np.sum(u * u, axis=1)
    var_u = np.var(np.sqrt(S) - math.sqrt(n - 0.5))
    check("T2", "proofs.tex 'Two tools'", "for non-normal experiments the limit variance is not "
          "1/2 (uniform coordinates: Var(z^2)/4 = 0.2)", abs(var_u - 0.2) < 0.01,
          f"simulated variance {var_u:.4f}")

    check("T3", "proofs.tex 'Two tools'",
          "'for any observation x from a continuous distribution, the exact luck L(x) is "
          "uniformly distributed'", False,
          "Uniform[a,b] is continuous and has L = 1/2 for every x (reference.tex says so); "
          "the hypothesis needed is max|omega| = 0", expect=False)

    # d_f = 1: the closed-form z_L is |Z| - sqrt(1/2), never below -0.7071, so it is not the
    # N(0,1/2) deviate erfinv(2L-1), and the two must not be mixed in eq zl-combine-n.
    check("T4", "proofs.tex 'Two tools' / reference.tex",
          "'(eq zluck-pit) and (eq luck-adjusted-z-score) ... are a pair'; reference.tex calls "
          "erfinv(2L-1) the z-luck", False,
          f"P(N(0,1/2) < -sqrt(1/2)) = {norm.cdf(-1):.3f} but P(z_L < -sqrt(1/2)) = 0 for d_f=1; "
          "normal.tex 'Working in the tails' shows feeding erfinv(2L-1) to eq zl-combine-n "
          "reads an unlucky experiment as lucky", expect=False)


# --- computation ---------------------------------------------------------------

def computation():
    where = "proofs.tex 'From Computation'"
    p = [Fr(1, 2), Fr(1, 3), Fr(1, 6)]
    n = 4
    M = [[Fr(0)] * 3 for _ in range(3)]
    for s in itertools.product(range(3), repeat=n):
        pr = math.prod(p[i] for i in s)
        c = [s.count(i) for i in range(3)]
        for i in range(3):
            for j in range(3):
                M[i][j] += pr * c[i] * c[j]
    minus = all(M[i][j] == (n * p[i] if i == j else 0) + (n * n - n) * p[i] * p[j]
                for i in range(3) for j in range(3))
    plus = all(M[i][j] == (n * p[i] if i == j else 0) + (n * n + n) * p[i] * p[j]
               for i in range(3) for j in range(3))
    check("C1", where, "E(c c^T) = n diag(p) + (n^2 - n) p p^T", minus, "exact enumeration")
    check("C2", where, "the two derivation lines that use (n^2 + n) p p^T", plus,
          "typo: the lines that follow use the correct (n-1)/n", expect=False)

    # E(l) = L and E((l-L)^2) = (L(1-L) - |omega|/4)/n, exactly, with ties in the space
    p = [Fr(1, 2), Fr(1, 4), Fr(1, 8), Fr(1, 8)]
    L, _, om = luck(p)
    ok = True
    for n in (1, 2, 3, 5):
        for x in range(len(p)):
            m1 = m2 = Fr(0)
            for s in itertools.product(range(len(p)), repeat=n):
                pr = math.prod(p[i] for i in s)
                ell = Fr(sum(2 * (p[i] > p[x]) + (p[i] == p[x]) for i in s), 2 * n)
                m1 += pr * ell
                m2 += pr * (ell - L[x])**2
            ok &= m1 == L[x] and m2 == (L[x] * (1 - L[x]) - om[x] / 4) / n
    check("C3", where, "E(l) = L and E((l-L)^2) = [L(1-L) - |omega|/4]/n", ok,
          "exact enumeration, p=(1/2,1/4,1/8,1/8), n=1,2,3,5")

    import sympy as sp
    O, o = sp.symbols("Omega omega")
    Ls = O + o / 2
    ident = sp.expand(O * (1 - O) - O * o + o * (1 - o) / 4 - (Ls * (1 - Ls) - o / 4)) == 0
    check("C4", where, "'a little algebra': eq compvar1 = L(1-L) - |omega|/4", ident, "sympy")

    p = np.array([0.1, 0.2, 0.3, 0.4])
    x0 = np.array([13, 15, 27, 45])
    Lx = lk.mulluck(x0, p)[0]
    rng = np.random.default_rng(1)
    problns = lk.mulprobln(lk.mulsamp(10000, 100, p, rng), p)
    nl = float(lk.numluck(lk.mulprobln(x0, p), lk.numlucksetup(problns))[0])
    sd = math.sqrt(Lx * (1 - Lx) / 10000)
    ok = abs(Lx - 0.62875) < 5e-6 and abs(nl - 0.62790) < 5e-6 and abs(sd - 0.004831) < 5e-7
    check("C5", "computation.tex", "example: L = 0.62875, nluck = 0.62790, sd = 0.004831", ok,
          f"L = {Lx:.5f}, nluck = {nl:.5f}, sd = {sd:.6f}, z = {(nl - Lx) / sd:.2f}")


# --- chi-square and multinomial ------------------------------------------------

def chi2_chapter():
    where = "chi2.tex"
    xs = float(lk.chi2conj(5.0, 4))
    check("X1", where, "x* of chi2_4 at x = 5 is 0.5368", abs(xs - 0.5368) < 5e-5, f"{xs:.5f}")

    bad = 0
    worst = 0.0
    for k in (2.5, 3, 4, 5, 10, 100, 1000):
        x = np.concatenate([np.geomspace(1e-6, k - 2, 200)[:-1], (k - 2) + np.geomspace(1e-3, 60 * math.sqrt(k) + 60, 200)])
        with np.errstate(all="ignore"):
            y = lk.chi2conj(x, k)
        same = np.abs(lk.chi2probln(y, k) - lk.chi2probln(x, k))
        wrong_side = (y - (k - 2)) * (x - (k - 2)) > 0
        bad += int(np.sum(~np.isfinite(y) | (same > 1e-6) | wrong_side))
        worst = max(worst, float(np.nanmax(same)))
    check("X2", where, "the Newton iteration with the stated starting point finds the "
          "conjugate (other side of the mode, equal density)", bad == 0,
          f"{bad} failures on 2,793 points, k = 2.5 ... 1000; worst log-density mismatch {worst:.1e}")

    err = {}
    for k in (10, 100, 1000):
        x = np.linspace(1e-3, k + 12 * math.sqrt(2 * k), 4000)
        L = lk.chi2luck(x, k)[0]
        err[k] = np.max(np.abs(L - erf(np.abs(np.sqrt(x) - math.sqrt(k - 2)))))
    check("X3", where, "L[chi2_k](x) ~ erf|sqrt(x) - sqrt(k-2)| for large k",
          err[1000] < err[100] < err[10] and err[1000] < 0.01,
          "max abs error " + ", ".join(f"k={k}: {v:.4f}" for k, v in err.items()))

    def die(counts):
        c = np.array(counts, dtype=float)
        e = c.sum() / 6
        t = float(np.sum((c - e)**2 / e))
        return t, chi2.sf(t, 5), float(lk.chi2luck(t, 5)[0]), chi2.cdf(t, 5)
    a = die([7, 5, 7, 8, 6, 12])
    b = die([8, 8, 8, 7, 7, 7])
    ok = (abs(a[1] - 0.5591) < 5e-5 and abs(b[1] - 0.9991) < 5e-5 and abs(b[2] - 0.9721) < 5e-5)
    check("X4", where, "exercises: p = 0.5591; p = 0.9991 and L = 0.9721", ok,
          f"t={a[0]:.3f}: p={a[1]:.4f}; t={b[0]:.3f}: p={b[1]:.4f}, L[chi2_5]={b[2]:.4f}")
    check("X6", where, "exercise: the luck of counts (7,5,7,8,6,12) is 0.7422",
          abs(a[2] - 0.7422) < 5e-5,
          f"L[chi2_5]({a[0]:.3f}) = {a[2]:.4f}; 0.7422 is U = 1 - L (x* = "
          f"{float(lk.chi2conj(a[0], 5)):.3f})", expect=False)
    check("X5", "chi2.tex exercises vs multinomial.tex eq multinomial-approx-luck",
          "the two chapters give the same luck for the same die counts",
          abs(b[2] - b[3]) < 0.01,
          f"broken generator (8,8,8,7,7,7): chi2.tex reads L = {b[2]:.4f} ('surprisingly "
          f"lucky'); multinomial.tex's formula reads L = {b[3]:.4f} (too typical)", expect=False)


def multinomial_chapter():
    where = "multinomial.tex"
    N, p1, p2 = 100, 0.3, 0.7

    def dens(x1):   # the book's density on the line x1 + x2 = N, n = 2
        q = (x1 - N * p1)**2 / (N * p1) + (N - x1 - N * p2)**2 / (N * p2)
        return math.exp(-q / 2) / math.sqrt((2 * math.pi) * 2 * p1 * p2)
    total, _ = integrate.quad(lambda t: dens(t) * math.sqrt(2), -200, 300, points=[30])
    check("M1", where, "the continuous approximation P(x) is normalised", abs(total - 1) < 1e-6,
          f"n=2, N=100: integral over the line = {total:.4f} = sqrt(N); the denominator "
          "needs N^(n-1) under the root", expect=False)

    # Poisson limit: rates must be N p_i
    N, p = 50, np.array([0.01, 0.02, 0.97])
    x = np.array([1, 2, 47])
    exact = math.exp(lk.mulprobln(x, p)[0])
    lam_book = math.prod(math.exp(-q) * q**k / math.factorial(k) for q, k in zip(p[:2], x[:2]))
    lam_Np = math.prod(math.exp(-N * q) * (N * q)**k / math.factorial(k) for q, k in zip(p[:2], x[:2]))
    check("M2", where, "Poisson approximation with rates p_i", abs(lam_book / exact - 1) < 0.2,
          f"rare cells (1,2) of N=50: multinomial {exact:.4f}, rates N p_i {lam_Np:.4f}, "
          f"rates p_i {lam_book:.2e}", expect=False)

    # The approximate luck is the chi-square cdf of Pearson's statistic with n-1 d.f.
    rng = np.random.default_rng(5)
    p = np.array([0.2, 0.3, 0.5])
    x = lk.mulsamp(300, 60, p, rng)
    d = np.max(np.abs(lk.mulluck(x, p) - lk.mulapproxluck(x, p)))
    check("M3", where, "eq multinomial-approx-luck approximates the exact multinomial luck",
          d < 0.05, f"N=60, p=(0.2,0.3,0.5): max |exact - approx| over 300 samples = {d:.3f}")


# --- randomness ------------------------------------------------------------------

def randomness():
    where = "randomness.tex"
    N, S = 7, 3
    pm = [Fr((m + 1)**S - m**S, N**S) for m in range(N)]
    L = luck(pm)[0]
    F = [Fr((m + 1)**S, N**S) for m in range(N)]
    ok = all(L[m] == 1 - (F[m] + (F[m - 1] if m else 0)) / 2 for m in range(N))
    check("R1", where, "maximum test: L(m) = 1 - (F(m) + F(m-1))/2", ok, "exact, N=7, S=3")

    N, S = 2**20, 19
    ok = True
    for q in (0.5, 0.51, 0.7, 1.0):
        for u in (2.0**-S, 1e-4, 0.01, 0.3, 0.9):
            m = int(u**(1 / S) * N) - 1                      # U(m) ~ F(m) for large N
            cell = (1 - q) + q * (m + 1 - N / 2) / (N / 2)    # P(value <= m), m >= N/2
            ok &= abs(cell**S - (1 - 2 * q * (1 - u**(1 / S)))**S) < 1e-4
    check("R2", where, "planted flaw: P(U<u) = (1 - 2q(1 - u^(1/S)))^S for u >= 2^-S", ok,
          "against the exact cell probability, N = 2^20")


# --- reference --------------------------------------------------------------------

def reference():
    where = "reference.tex"
    x = np.array([0.0, 0.5, 2.0])
    true = erf(np.abs(x) / math.sqrt(2))                  # introduction eq normal-1d-luck
    book = 1 - 2 * np.abs(norm.cdf(x) - 0.5)
    check("Q1", where, "L(x) = 1 - 2|F(x) - 1/2| for symmetric unimodal densities (also the "
          "Cauchy entry)", np.allclose(true, book),
          f"standard normal at x=0,0.5,2: luck {np.round(true, 4)}, formula {np.round(book, 4)}; "
          "the formula is 1 - L (the two-sided p-value); L = 2|F(x) - 1/2|", expect=False)

    sample = [Fr(1, 5)] * 5
    check("Q2", where, "Empirical: luck against the empirical distribution is (rank - 1/2)/n",
          len(set(luck(sample)[0])) > 1,
          "every sample point has mass 1/n, so by the definition they all have L = 1/2; the "
          "rank is of the model's probabilities, which is computation.tex's l(x), not model-free",
          expect=False)

    pgeo = 0.7
    check("Q3", where, "Geometric: 'variance > mean is the geometric tell'",
          (1 - pgeo) / pgeo**2 > 1 / pgeo,
          "with the stated pmf (k >= 1), variance > mean only when p < 1/2", expect=False)

# --- numbers and statements added by the repairs (2026-12-17) -----------------

def repairs():
    where = "repair"
    rng = np.random.default_rng(99)
    spaces = random_spaces(rng, 200)

    # proofs.tex eq randomized-luck: U = |Omega| + V |omega| is exactly uniform
    ok = True
    for p in spaces:
        _, Om, om = luck(p)
        for u in (Fr(1, 7), Fr(1, 3), Fr(1, 2), Fr(5, 8), Fr(19, 20)):
            cdf = sum(q * min(Fr(1), max(Fr(0), (u - O) / o)) for q, O, o in zip(p, Om, om))
            ok &= cdf == u
    check("E1", where + ", proofs.tex 'Infinite and continuous spaces'",
          "U = |Omega(x)| + V |omega(x)| is exactly uniform", ok, "exact, 204 spaces x 5 values of u")

    ok = True
    for p in spaces:
        L, _, om = luck(p)
        e_om2 = sum(q * o * o for q, o in zip(p, om))
        for k in range(2, 7):
            eps = Fr(1, k + 1) - sum(q * l**k for q, l in zip(p, L))
            ok &= 0 <= eps <= k * (k - 1) * e_om2 / 24
    check("E2", where + ", proofs.tex T_moment", "0 <= 1/(p+1) - E(L^p) <= p(p-1) E(|omega|^2)/24",
          ok, "exact, p = 2..6")

    # thm Best of luck: the rival score is farther from uniform in both distances
    def dists(g):                    # two atoms of mass 1/2 at g[0] < g[1]
        ks = max(abs(0 - g[0]), abs(0.5 - g[0]), abs(0.5 - g[1]), abs(1 - g[1]))
        w2 = sum(((hi - x)**3 - (lo - x)**3) / 3 for x, lo, hi in ((g[0], 0, .5), (g[1], .5, 1)))
        return ks, w2
    (ksL, w2L), (ksG, w2G) = dists((0.25, 0.75)), dists((0.2, 0.8))
    check("E3", where + ", proofs.tex thm Best of luck", "luck attains KS = max|omega|/2 and "
          "W2^2 = sum|omega|^3/12; the score 1/5,4/5,4/5 is farther in both",
          abs(ksL - 0.25) < 1e-12 and abs(w2L - 2 * 0.125 / 12) < 1e-12 and ksG > ksL and w2G > w2L,
          f"KS {ksL:.3f} vs {ksG:.3f}; W2^2 {w2L:.5f} vs {w2G:.5f}")

    # normal.tex Summary: |C| > 100 from one observation
    u = 1 / (1 + 2.0**100)
    need = {d: math.sqrt(chi2.isf(u, d)) - math.sqrt(d - 0.5) for d in (1, 100, 10**4)}
    printed = {1: 10.9, 100: 9.0, 10**4: 8.3}
    check("E4", where + ", normal.tex Summary", "C > 100 needs z_L > 10.9, 9.0, 8.3 in 1, 100, "
          "10,000 dimensions", all(0 <= printed[d] - need[d] < 0.1 for d in need),
          "exact thresholds " + ", ".join(f"d={d}: {v:.2f}" for d, v in need.items())
          + f"; 2^100 = {2.0**100:.2e}")

    # chi2.tex exercises, read as counts
    fair = np.ones(6) / 6
    a = float(lk.mulluck(np.array([7, 5, 7, 8, 6, 12]), fair)[0])
    b = float(lk.mulluck(np.array([8, 8, 8, 7, 7, 7]), fair)[0])
    ta, tb = 29.5 / 7.5, 0.2
    ok = (abs(a - 0.3907) < 5e-5 and abs(b - 0.0014) < 5e-5 and abs(chi2.cdf(ta, 5) - 0.44) < 0.005
          and abs(chi2.cdf(tb, 5) - 0.0009) < 5e-5 and abs(float(lk.chi2luck(ta, 5)[0]) - 0.2578) < 5e-5
          and abs(float(lk.chi2conj(ta, 5)) - 2.227) < 5e-4
          and abs(math.log2(chi2.cdf(tb, 5) / chi2.sf(tb, 5)) + 10) < 0.2)
    check("E5", where + ", chi2.tex exercises", "luck of the counts: 0.44 (0.3907 exact) and "
          "0.0009 (0.0014 exact), C ~ -10; L[chi2_5](3.933) = 0.2578, x* = 2.227", ok,
          f"exact {a:.4f}, {b:.4f}; C = {math.log2(chi2.cdf(tb, 5) / chi2.sf(tb, 5)):.1f} "
          f"(approx), {math.log2(b / (1 - b)):.1f} (exact)")

    x = np.array([-3.0, 0.0, 0.4, 7.0])
    F = np.arctan(x) / math.pi + 0.5
    check("E6", where + ", reference.tex Cauchy", "L = 2|F - 1/2| = (2/pi) arctan(|x - x0|/gamma)",
          np.allclose(2 * np.abs(F - 0.5), 2 / math.pi * np.arctan(np.abs(x))))

    N, p1, p2 = 100, 0.3, 0.7
    total, _ = integrate.quad(lambda t: math.sqrt(2) * math.exp(
        -((t - N * p1)**2 / (N * p1) + (N * p1 - t)**2 / (N * p2)) / 2)
        / math.sqrt((2 * math.pi * N) * 2 * p1 * p2), -200, 300, points=[30])
    check("E7", where + ", multinomial.tex", "density with (2 pi N)^(n-1) is normalised",
          abs(total - 1) < 1e-6, f"n=2, N=100: {total:.6f}")

    # multinomial.tex table peas (and wild/chi2.tex, which quotes it)
    p = np.array([9, 3, 3, 1]) / 16
    rows = {(9, 3, 3, 1): (-6.3, 0.00, -math.inf), (10, 3, 3, 0): (-4.0, 1.11, -1.8),
            (12, 2, 2, 0): (-1.2, 2.67, 0.3), (13, 1, 1, 1): (1.6, 4.44, 1.8),
            (7, 3, 3, 3): (2.0, 4.44, 1.8), (5, 5, 5, 1): (2.5, 4.44, 1.8),
            (16, 0, 0, 0): (7.6, 12.44, 7.4)}
    ok = len(lk.outcomes(16, 4)) == 969
    for c, (cx, tt, ca) in rows.items():
        c = np.array(c)
        Lx = float(lk.mulluck(c, p)[0])
        t = float(np.sum((c - 16 * p)**2 / (16 * p)))
        ok &= abs(math.log2(Lx / (1 - Lx)) - cx) <= 0.05 and abs(t - tt) <= 0.005
        ok &= (t == 0) if ca == -math.inf else abs(math.log2(chi2.cdf(t, 3) / chi2.sf(t, 3)) - ca) <= 0.05
    check("E8", where + ", multinomial.tex table peas", "969 outcomes; exact C, t and "
          "approximate C of the seven rows", ok)

    cs = [math.log2(chi2.cdf(90, d) / chi2.sf(90, d)) for d in (150, 90, 40)]
    check("E9", where + ", wild/chi2.tex", "t = 90 is too good on 150 degrees of freedom, "
          "ordinary on 90, far too bad on 40", cs[0] < -10 and abs(cs[1]) < 1 and cs[2] > 10,
          "C = " + ", ".join(f"{c:+.1f}" for c in cs))

    # normal.tex 'How to combine': an exponential is a radius in two dimensions
    lam, xs = np.array([0.5, 2.0, 1.0]), np.array([1.3, 0.2, 4.0])
    ok = np.allclose(chi2.cdf(2 * lam * xs, 2), 1 - np.exp(-lam * xs))
    from scipy.stats import gamma
    ok &= abs(chi2.cdf(np.sum(2 * lam * xs), 6) - gamma.cdf(np.sum(lam * xs), 3)) < 1e-12
    d1 = [chi2.cdf(2 * chi2.ppf(1 - math.exp(-v), 1), 2) for v in (0.01, 1.0, 5.0)]
    joint = [gamma.cdf(2 * v, 2) for v in (0.01, 1.0, 5.0)]
    cc = lambda L: math.log2(L / (1 - L))
    check("E10", where + ", normal.tex How to combine", "exponential: L = CDF[chi2_2](2 lambda x), "
          "so d = 2 combines to the luck of the outcomes together", ok,
          "two unit exponentials at (x,x), x = 0.01, 1, 5: joint C = "
          + ", ".join(f"{cc(v):+.2f}" for v in joint) + "; with d = 1 each C = "
          + ", ".join(f"{cc(v):+.2f}" for v in d1))


def main():
    finite_theorems()
    best_of_luck()
    introduction()
    normal_chapter()
    clt_theorem()
    computation()
    chi2_chapter()
    multinomial_chapter()
    randomness()
    reference()
    repairs()
    holds = sum(1 for _, h, _ in RESULTS if h)
    wrong = [i for i, h, e in RESULTS if h != e]
    print(f"\n{len(RESULTS)} claims checked: {holds} hold, {len(RESULTS) - holds} fail as printed.")
    if wrong:
        print("Observations that disagree with review/README.md:", ", ".join(wrong))
        sys.exit(1)
    print("Every observation agrees with review/README.md.")


if __name__ == "__main__":
    main()
