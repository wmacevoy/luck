"""Luck for the book's distributions: multivariate normal, multinomial, chi-square,
and numerical estimates from a sample.  numpy and scipy only.

Outcomes are rows: x has shape (n_samples, d) for the normal and the multinomial,
and every function returns one value per row.  Each function here is the one listed
in the book (normal.tex, chi2.tex, computation.tex); python/test_luck.py checks the
listings and this file agree.  Ported from the Scilab reference code (scilab/,
removed 2026-12-08; see git history).
"""

import itertools

import numpy as np
from scipy.linalg import cholesky, solve_triangular
from scipy.special import erf, erfc, gammaln
from scipy.stats import chi2


# --- multivariate normal (normal.tex) ---------------------------------------

def mnprobln(x, mu, Sigma):
    x = np.atleast_2d(x)
    d = x.shape[1]
    sigma = cholesky(np.atleast_2d(Sigma), lower=True)
    z = solve_triangular(sigma, (x - mu).T, lower=True)
    r2 = np.sum(z**2, axis=0)
    lndet = np.sum(np.log(np.diag(sigma)))
    return -r2 / 2 - (d / 2 * np.log(2 * np.pi) + lndet)


def zluck(x, mu, Sigma):
    x = np.atleast_2d(x)
    d = x.shape[1]
    sigma = cholesky(np.atleast_2d(Sigma), lower=True)
    z = solve_triangular(sigma, (x - mu).T, lower=True)
    r = np.sqrt(np.sum(z**2, axis=0))
    return r - np.sqrt(d - 1 / 2)


def mnluck(x, mu, Sigma):
    d = np.atleast_2d(x).shape[1]
    r2 = (zluck(x, mu, Sigma) + np.sqrt(d - 1 / 2))**2
    return chi2.cdf(r2, d), chi2.sf(r2, d)


def normalluck(x, mu, Sigma):
    zl = zluck(x, mu, Sigma)
    return 0.5 * erfc(-zl), 0.5 * erfc(zl)


def mnsamp(nsamps, mu, Sigma, rng):
    return rng.multivariate_normal(np.atleast_1d(mu), np.atleast_2d(Sigma), nsamps)


# --- multinomial (computation.tex) -------------------------------------------

def mulprobln(x, p):
    x = np.atleast_2d(x)
    n = x.sum(axis=1)
    terms = x * np.log(p) - gammaln(x + 1)
    return gammaln(n + 1) + np.sum(terms, axis=1)


def mulsamp(nsamps, ntrials, p, rng):
    return rng.multinomial(ntrials, p, nsamps)


def outcomes(ntrials, k):
    """Every way to put ntrials into k categories, one per row."""
    rows = []
    for cuts in itertools.combinations(range(ntrials + k - 1), k - 1):
        edges = (-1,) + cuts + (ntrials + k - 1,)
        rows.append([edges[i + 1] - edges[i] - 1 for i in range(k)])
    return np.array(rows)


def mulluck(x, p, eps=np.sqrt(np.finfo(float).eps)):
    x = np.atleast_2d(x)
    ntrials = x.sum(axis=1)
    assert np.all(ntrials == ntrials[0])
    lpy = mulprobln(outcomes(ntrials[0], len(p)), p)
    py = np.exp(lpy)
    L = np.empty(len(x))
    for i, lpx in enumerate(mulprobln(x, p)):
        more = lpy > lpx + eps
        same = np.abs(lpy - lpx) <= eps
        L[i] = py[more].sum() + 0.5 * py[same].sum()
    return L


def mulapproxluck(x, p):
    x = np.atleast_2d(x)
    mu = np.outer(x.sum(axis=1), p)
    R2 = np.sum((x - mu)**2 / mu, axis=1)
    return chi2.cdf(R2, len(p) - 1)


# --- luck estimated from a sample (computation.tex) --------------------------

def numlucksetup(problns, eps=np.sqrt(np.finfo(float).eps)):
    problns = np.sort(problns)[::-1]
    n = len(problns)
    setup = []
    i = 0
    while i < n:
        j = i
        while j + 1 < n and problns[i] - problns[j + 1] < eps:
            j += 1
        setup.append((-0.5 * (problns[i] + problns[j]),
                      i / n + 0.5 * (j - i + 1) / n))
        i = j + 1
    return np.array(setup).T


def numluck(problns, setup):
    return np.clip(np.interp(-problns, setup[0], setup[1]), 0, 1)


# --- chi-square (chi2.tex) ---------------------------------------------------

def nonzero(x, eps):
    return np.where(np.abs(x) > eps, x, np.where(x < 0, -eps, eps))


def chi2probln(x, k):
    lnx = np.log(nonzero(x, np.finfo(float).tiny))
    lnnorm = (k / 2) * np.log(2) + gammaln(k / 2)
    return lnx * (k / 2 - 1) - x / 2 - lnnorm


def chi2conj(x, k):
    x = np.asarray(x, dtype=float)
    lnp = chi2probln(x, k)
    lnnorm = (k / 2) * np.log(2) + gammaln(k / 2)
    y = np.exp((lnp + lnnorm) / (k / 2 - 1))
    y = np.maximum(y, np.maximum(0, 2 * np.sqrt(k - 2) - np.sqrt(x))**2)
    cutoff = np.sqrt(np.finfo(float).eps)
    for _ in range(1000):
        df = chi2probln(y, k) - lnp
        if np.all(np.abs(df) <= cutoff):
            break
        y = y + 2 * y / nonzero(y - k + 2, cutoff) * df
    return y


def chi2luck(x, k):
    x = np.asarray(x, dtype=float)
    if k <= 2:
        return chi2.cdf(x, k), chi2.sf(x, k)
    y = chi2conj(x, k)
    L = np.abs(chi2.cdf(y, k) - chi2.cdf(x, k))
    U = np.where(x >= y, chi2.cdf(y, k) + chi2.sf(x, k),
                 chi2.cdf(x, k) + chi2.sf(y, k))
    return L, U
