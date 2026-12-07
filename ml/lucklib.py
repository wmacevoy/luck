"""Luck readings for a classifier: main-text luck only (HANDOFF.md §5).

Reuses python/lethean.py's luck_from_logpmf, radius and the book's exact
combiner (normal.tex, "Combining Luck Exactly"). Conventions:

    L = P(outcomes more probable than the one observed) + half the ties
    C = log2(L / U), U = 1 - L
    C >> 0: lucky (surprising); C << 0: too typical. Both are evidence.

A binary classifier states log-odds z_i that y_i = 1. Three readings:

  * count luck: the number of y = 1 among a set of items is Poisson
    binomial under the model; luck of the observed count, exact.
  * error luck: the number of items whose label is not the model's argmax,
    also Poisson binomial (error probability sigma(-|z|)), exact.
  * fit luck: the whole label vector. Its probability is
    P(argmax vector) * exp(-D), D = sum over disagreeing items of |z_i|,
    so a more probable vector is one with smaller D. L = P(D' < D_obs),
    from a Lugannani-Rice saddlepoint tail (exact when D_obs = 0).
"""

import pathlib
import sys

import numpy as np
from scipy.optimize import brentq
from scipy.special import erfcx

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "python"))
from lethean import C, luck_from_logpmf  # noqa: E402
from scipy.special import gammaln, ndtri_exp  # noqa: E402
from scipy.stats import chi2  # noqa: E402

LN2 = np.log(2.0)


def radius(log_L, log_U):
    """lethean.radius, safe deep in either tail: the 1-d normal radius r with
    P(|N| < r) = L, inverted from the smaller tail in logs."""
    if log_L <= log_U:
        L = np.exp(log_L)
        return float(np.sqrt(chi2.ppf(L, 1))) if L > 1e-300 else float(L * np.sqrt(np.pi / 2))
    return float(-ndtri_exp(log_U - np.log(2.0)))


def chi2_logsf(x, d):
    """log P(chi2_d > x), with an asymptotic series where scipy underflows."""
    v = chi2.logsf(x, d)
    if np.isfinite(v):
        return float(v)
    a, h = d / 2.0, x / 2.0
    series, term = 1.0, 1.0
    for k in range(1, 8):
        term *= (a - k) / h
        series += term
    return float((a - 1) * np.log(h) - h - gammaln(a) + np.log(series))


def combine(radii):
    """The book's exact combiner (lethean.combine), with log-safe tails."""
    R2, d = float(np.sum(np.square(radii))), len(radii)
    log_U = chi2_logsf(R2, d)
    log_L = float(np.log1p(-np.exp(log_U))) if log_U > -700 else -np.exp(log_U)
    log_L = float(chi2.logcdf(R2, d)) if log_U > np.log(0.5) else log_L
    return R2, d, np.sqrt(R2) - np.sqrt(d - 0.5), C(log_L, log_U)


def log_sigmoid(z):
    return -np.logaddexp(0.0, -z)


def pb_logpmf(log_p, log_q):
    """Poisson binomial log-pmf from per-item log P(1) and log P(0)."""
    f = np.zeros(1)
    for a, b in zip(log_p, log_q):
        g = np.empty(len(f) + 1)
        g[:-1] = f + b
        g[-1] = -np.inf
        g[1:] = np.logaddexp(g[1:], f + a)
        f = g
    return f


def count_luck(z, y):
    """Luck of sum(y) given log-odds z. Returns (log_L, log_U, observed, expected)."""
    z, y = np.asarray(z, float), np.asarray(y)
    lp = pb_logpmf(log_sigmoid(z), log_sigmoid(-z))
    k = int(np.sum(y))
    return (*luck_from_logpmf(lp, k), k, float(np.sum(np.exp(log_sigmoid(z)))))


def error_luck(z, y):
    """Luck of the number of argmax errors. Returns (log_L, log_U, errors, expected)."""
    z = np.asarray(z, float)
    wrong = (z > 0) != (np.asarray(y) == 1)
    a = np.abs(z)
    lp = pb_logpmf(log_sigmoid(-a), log_sigmoid(a))
    k = int(np.sum(wrong))
    return (*luck_from_logpmf(lp, k), k, float(np.sum(np.exp(log_sigmoid(-a)))))


def _lower_mills(w):
    """Phi(-w) / phi(w), stable for large positive w."""
    return np.sqrt(np.pi / 2) * erfcx(w / np.sqrt(2))


def fit_luck(z, y):
    """Luck of the label vector. Returns (log_L, log_U, D_obs, E[D])."""
    z = np.asarray(z, float)
    d = np.abs(z)
    wrong = (z > 0) != (np.asarray(y) == 1)
    x = float(np.sum(d[wrong]))
    lq, lnq = log_sigmoid(-d), log_sigmoid(d)          # log q_i, log(1 - q_i)
    q = np.exp(lq)
    mean = float(np.sum(q * d))
    if x == 0.0:                                        # the argmax vector itself
        log_tie = float(np.sum(lnq))                    # P(D' = 0), exact
        log_L = log_tie + np.log(0.5)
        return log_L, float(np.log1p(-np.exp(log_L))), x, mean

    def K(t):
        return float(np.sum(np.logaddexp(lnq, lq + t * d)))

    def K1(t):
        r = np.exp(lq + t * d - np.logaddexp(lnq, lq + t * d))
        return float(np.sum(r * d))

    def K2(t):
        r = np.exp(lq + t * d - np.logaddexp(lnq, lq + t * d))
        return float(np.sum(r * (1 - r) * d * d))

    if abs(x - mean) < 1e-9 * max(1.0, mean):
        return np.log(0.5), np.log(0.5), x, mean
    lo, hi = (-1.0, 0.0) if x < mean else (0.0, 1.0)
    while (K1(lo) - x) > 0:
        lo *= 2
    while (K1(hi) - x) < 0:
        hi *= 2
    t = brentq(lambda s: K1(s) - x, lo, hi, xtol=1e-14, rtol=1e-14, maxiter=500)
    w = np.sign(t) * np.sqrt(max(2 * (t * x - K(t)), 0.0))
    u = t * np.sqrt(K2(t))
    logphi = -0.5 * w * w - 0.5 * np.log(2 * np.pi)
    if t > 0:   # x above the mean: the small tail is U = P(D' > x)
        log_small = logphi + np.log(_lower_mills(w) + 1 / u - 1 / w)
        log_U = log_small
        log_L = float(np.log1p(-np.exp(log_U)))
    else:       # x below the mean: the small tail is L = P(D' < x)
        log_small = logphi + np.log(_lower_mills(-w) - 1 / u + 1 / w)
        log_L = log_small
        log_U = float(np.log1p(-np.exp(log_L)))
    return float(log_L), float(log_U), x, mean


def calibration_luck(z, y, bins=10):
    """Count luck in each bin of stated P(y=1), combined by the book's rule.

    Returns (C_combined, d, per_bin) with per_bin rows (lo, hi, n, k, expected, C)."""
    p = np.exp(log_sigmoid(np.asarray(z, float)))
    edges = np.linspace(0, 1, bins + 1)
    which = np.clip(np.digitize(p, edges) - 1, 0, bins - 1)
    radii, rows = [], []
    for b in range(bins):
        m = which == b
        if not m.any():
            continue
        lL, lU, k, e = count_luck(np.asarray(z)[m], np.asarray(y)[m])
        radii.append(radius(lL, lU))
        rows.append((edges[b], edges[b + 1], int(m.sum()), k, e, C(lL, lU)))
    _, d, _, Cc = combine(radii)
    return float(Cc), d, rows


def selftest(rng=np.random.default_rng(7)):
    """Fit luck's saddlepoint against Monte Carlo, and the exact boundary."""
    n = 400
    z = rng.normal(0, 3, n)
    sims = []
    for _ in range(20000):
        yy = rng.random(n) < np.exp(log_sigmoid(z))
        sims.append(np.sum(np.abs(z)[(z > 0) != yy]))
    sims = np.sort(sims)
    worst = 0.0
    for qtl in (0.01, 0.1, 0.5, 0.9, 0.99):
        x = sims[int(qtl * len(sims))]
        # build a y with exactly that D: not needed; test the tail at x directly
        d = np.abs(z)
        order = np.argsort(-d)
        wrong = np.zeros(n, bool)
        tot = 0.0
        for i in order[::-1]:
            if tot + d[i] <= x:
                wrong[i] = True
                tot += d[i]
        y = np.where(wrong, z <= 0, z > 0).astype(int)
        lL, lU, xo, _ = fit_luck(z, y)
        mc = np.mean(sims < xo)
        worst = max(worst, abs(np.exp(lL) - mc))
    y0 = (z > 0).astype(int)
    lL, _, _, _ = fit_luck(z, y0)
    exact0 = np.log(0.5) + np.sum(log_sigmoid(np.abs(z)))
    assert abs(lL - exact0) < 1e-9, (lL, exact0)
    return worst


if __name__ == "__main__":
    print(f"fit_luck saddlepoint vs Monte Carlo, worst |L - L_mc| = {selftest():.4f}")
