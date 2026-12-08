"""The maximum test, read as luck (randomness.tex). Pure functions; numpy and scipy.

A test takes S consecutive values of a *reading*, integers in [0, N) with
N = 2**w, and reads the luck of their maximum M against "independent and
uniform on [0, N)". Exactly,

    F(m) = P(M <= m) = ((m + 1) / N) ** S.

P(M = m) grows with m, so a more probable maximum is a larger one, and with
the book's half-the-ties rule

    U = P(M < m) + P(M = m) / 2 = (F(m) + F(m - 1)) / 2,    L = 1 - U.

L near 1 (C >> 0) is a maximum too small to be typical; L near 0 (C << 0)
a maximum too close to the top, too often. Each test's luck becomes the
equivalent 1-d normal radius, and the radii are combined by the book's exact
rule (normal.tex, "Combining Luck Exactly"; ml/lucklib.combine), which needs
only R2 = sum r**2 and the count d.

A reading is the generator *and* how its words are read: the 2016 runs read
31 bits of every word whatever the generator promised (dev/docs/FINDINGS.md).
"""

import pathlib
import sys

import numpy as np
from scipy import integrate
from scipy.special import ndtri_exp
from scipy.stats import chi2

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from lucklib import C, chi2_logsf  # noqa: E402

LN2 = np.log(2.0)
S = 19  # values per test, as in 2016's Max64


# --- one test --------------------------------------------------------------

def max_log_luck(m, w, s=S):
    """log L, log U of maxima m (uint64 array, values in [0, 2**w)), exactly."""
    n = 2.0**w
    g = (np.uint64(2**w - 1) - m.astype(np.uint64)).astype(float)   # N - 1 - m, exact in integers
    with np.errstate(divide="ignore"):       # log 0 = -inf at m = 0, as it should be
        a = s * np.log1p(-g / n)             # log F(m)
        b = s * np.log1p(-(g + 1) / n)       # log F(m - 1)
        log_U = np.logaddexp(a, b) - LN2
        log_L = np.log(-np.expm1(a) - np.expm1(b)) - LN2
    return log_L, log_U


def radii2(log_L, log_U):
    """Squared 1-d normal radius with P(|Z| < r) = L: lucklib.radius, vectorised.
    Inverted from the smaller tail, so it survives deep in either one."""
    small_L = log_L <= log_U
    out = np.empty_like(log_L)
    L = np.exp(log_L[small_L])
    out[small_L] = chi2.ppf(L, 1)
    out[~small_L] = ndtri_exp(log_U[~small_L] - LN2)**2
    return out


def combine_r2(R2, d):
    """lucklib.combine from its sufficient statistics: returns C, in bits."""
    log_U = chi2_logsf(R2, d)
    if log_U > np.log(0.5):
        log_L = float(chi2.logcdf(R2, d))
    elif log_U > -700:
        log_L = float(np.log1p(-np.exp(log_U)))
    else:
        log_L = -np.exp(log_U)
    return float(C(log_L, log_U))


# --- readings --------------------------------------------------------------

_REV8 = np.array([int(f"{i:08b}"[::-1], 2) for i in range(256)], dtype=np.uint8)


def bit_reverse(words):
    """Reverse the bits of each word (uint32 or uint64), whatever the byte order."""
    b = words.view(np.uint8).reshape(len(words), words.itemsize)
    return np.ascontiguousarray(_REV8[b[:, ::-1]]).view(words.dtype).ravel()


def maxima(values, s=S):
    """Maxima of consecutive groups of s values (a trailing partial group is dropped)."""
    k = len(values) // s
    return values[: k * s].reshape(k, s).max(axis=1)


# --- what a planted flaw should do -----------------------------------------

def flawed_top_bit_E_r2(q, s=S):
    """E[r**2] for one test when the reading's top bit is 1 with probability q
    and every other bit is uniform (N large). With u the null U of the test,
    P(U < u) = (1 - 2q(1 - u**(1/s)))**s for u >= 2**-s; the null is q = 1/2."""
    def cdf(u):
        t = 1 - u ** (1 / s)
        return (1 - 2 * q * t) ** s if t <= 0.5 else ((1 - q) * 2 * (1 - t)) ** s
    def h(u):                                   # r**2 for L = 1 - u
        return chi2.isf(u, 1)
    # E[h(U)] = h(1) * 1 + integral_0^1 cdf(u) * (-h'(u)) du, with h(1) = 0,
    # and -h'(u) = 1 / pdf_chi2_1(h(u)).
    f = lambda u: cdf(u) / chi2.pdf(h(u), 1) if 0 < u < 1 else 0.0
    edges = [0, 2.0**-s, 1e-6, 1e-3, 0.1, 0.5, 0.9, 0.999, 1]
    return sum(integrate.quad(f, a, b, limit=200, epsabs=1e-14, epsrel=1e-12)[0]
               for a, b in zip(edges, edges[1:]))


def predicted_crossing(eps, target_base=30.0, first=6, last=40):
    """First checkpoint 2**k (k >= first) at which the *expected* C, with
    R2 = n (1 + eps), reaches the stopping bar 30 + log2(looks so far)."""
    for k in range(first, last + 1):
        n = 2.0**k
        c = combine_r2(n * (1 + eps), n)
        if abs(c) >= target_base + np.log2(k - first + 1):
            return k, c
    return None, None
