"""Tests for luck.py: the Scilab tests (scilab/test_*.sci, removed 2026-12-08),
ported, plus checks of the chi-square functions and of the book's listings.

    python test_luck.py        (from python/; make test-python runs it)
"""

import re
from math import comb, erf, sqrt
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2

import luck

BOOK = Path(__file__).resolve().parent.parent


def close(a, b, rtol=1e-7, atol=0.0):
    assert np.allclose(a, b, rtol=rtol, atol=atol), (a, b)


def grid(n):
    """(n*n, 2) grid on [-10, 10]^2, first coordinate slowest, and its cell area."""
    y = np.linspace(-10, 10, n)
    return np.array([(a, b) for a in y for b in y]), (y[1] - y[0])**2


def test_mnprobln():
    mu, Sigma = np.array([1.0, -1.0]), np.array([[5.0, 6.0], [6.0, 9.0]])
    y, dy = grid(51)
    p = np.exp(luck.mnprobln(y, mu, Sigma)) * dy
    m0 = p.sum()
    m1 = (p[:, None] * y).sum(axis=0) / m0
    m2 = np.einsum("n,ni,nj->ij", p, y - mu, y - mu) / m0
    close(m0, 1, rtol=0.025)
    close(m1, mu, rtol=0.025)
    close(m2, Sigma, rtol=0.025)


def test_mnluck():
    x = np.arange(-4, 5.0)[:, None]
    L, U = luck.mnluck(x, 0.5, 3.3)
    close(L, [erf(abs(v - 0.5) / sqrt(2 * 3.3)) for v in x[:, 0]])
    close(L + U, 1)
    mu, Sigma = np.array([1.0, -1.0]), np.array([[5.0, 6.0], [6.0, 9.0]])
    y, dy = grid(101)
    p = np.exp(luck.mnprobln(y, mu, Sigma)) * dy
    for k in (2999, 3999, 4999, 5999):  # Scilab's 3000..6000, 1-based
        L, _ = luck.mnluck(y[k], mu, Sigma)
        close(L, p[p > p[k]].sum(), rtol=0.01)


def test_numluck():
    rng = np.random.default_rng(1)
    mu, Sigma = np.array([0.8, -0.5]), np.array([[4.0, 3.0], [3.0, 5.0]])
    x = luck.mnsamp(1000, mu, Sigma, rng)
    L, _ = luck.mnluck(x, mu, Sigma)
    setup = luck.numlucksetup(luck.mnprobln(x, mu, Sigma))
    nL = luck.numluck(luck.mnprobln(x, mu, Sigma), setup)
    assert np.max(np.abs((nL - L) / np.sqrt(L * (1 - L) / 1000))) < 5


def test_mulprobln():
    for p in ([0.3, 0.7], [0.1, 0.5, 0.4]):
        for x in np.ndindex(*(5,) * len(p)):
            c = comb(sum(x), x[0]) * (comb(sum(x) - x[0], x[1]) if len(p) == 3 else 1)
            close(luck.mulprobln(np.array(x), p), np.log(c * np.prod(np.power(p, x))))


def test_mulsamp():
    p, ntrials, nsamp = np.array([0.1, 0.5, 0.4]), 10000, 100000
    x = luck.mulsamp(nsamp, ntrials, p, np.random.default_rng(2))
    tol = max(sqrt(1 / nsamp), sqrt(1 / ntrials))
    close(x.mean(axis=0), ntrials * p, rtol=tol)
    d = x - ntrials * p
    close(d.T @ d / nsamp, ntrials * (np.diag(p) - np.outer(p, p)), rtol=0.05)


def test_mulluck():
    close(luck.mulluck(np.array([1, 5, 7, 5]), [0.1, 0.2, 0.3, 0.4]), 0.396540127837419)
    p44, p53 = comb(8, 4) / 2**8, comb(8, 3) / 2**8
    close(luck.mulluck(np.array([[4, 4], [3, 5]]), [0.5, 0.5]), [p44 / 2, p44 + p53])  # half of the tie {(3,5), (5,3)} is one P(5,3)
    # computation.tex: "This example is small enough to compute the exact luck of 0.6287498"
    close(luck.mulluck(np.array([13, 15, 27, 45]), [0.1, 0.2, 0.3, 0.4]), 0.6287498, rtol=1e-6)


def test_chi2luck():
    k = 4
    close(luck.chi2conj(5.0, k), 0.5367762, rtol=1e-6)  # chi2.tex, figure chi2-conj
    for x in (0.3, 1.0, 2.0, 3.5, 5.0, 12.0):
        L, U = luck.chi2luck(x, k)
        # the conjugate by bracketing, independent of chi2conj's Newton iteration
        g = lambda t: chi2.logpdf(t, k) - chi2.logpdf(x, k)
        y = x if x == k - 2 else brentq(g, 1e-300, k - 2) if x > k - 2 else brentq(g, k - 2, 200)
        close(L, abs(chi2.cdf(x, k) - chi2.cdf(y, k)), rtol=1e-7, atol=1e-12)  # chi2conj stops at sqrt(eps) in log-pdf
        close(L + U, 1)
    L, _ = luck.chi2luck(np.array([0.5, 3.0]), 2)  # k <= 2: x* = 0
    close(L, chi2.cdf([0.5, 3.0], 2))


def test_listings():
    """Every Python listing in the book appears verbatim in luck.py."""
    code = Path(__file__).with_name("luck.py").read_text()
    found = 0
    for tex in ("normal.tex", "chi2.tex", "computation.tex"):
        text = (BOOK / tex).read_text()
        for block in re.findall(r"\\lstset\{language=Python\}\s*\\begin\{lstlisting\}\n(.*?)\\end\{lstlisting\}", text, re.S):
            for line in block.splitlines():  # wider runs into the margin (main.tex \lstset)
                assert len(line) <= 72, f"{tex}: listing line over 72 characters:\n{line}"
            if block.lstrip().startswith("def "):
                for fn in re.split(r"\n\s*\n(?=def )", block.strip()):
                    assert fn in code, f"{tex}: listing differs from luck.py:\n{fn}"
                    found += 1
    assert found >= 10, found


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
