"""Helpers for Beginner's Luck: the luck of a list, the ruler, and the combining cell.

Each chapter's numbers are printed by numbers/chNN.py, which imports this file."""
import numpy as np
from scipy import stats

WORDS = "no one two three four five six seven eight nine ten eleven twelve".split()


def luck(p, k):
    """More likely, plus half of equally likely.  p: probabilities of outcomes 0..n-1."""
    p = np.asarray(p, float)
    tie = np.isclose(p, p[k], rtol=1e-9, atol=0)
    return p[(p > p[k]) & ~tie].sum() + 0.5 * p[tie].sum()


def coins(L):
    """The exact coin-luck of Luck and Wild Luck: heads less tails."""
    return np.log2(L / (1 - L))


def ladder(L):
    """What the reader does: the leftover as one in N, and the doublings to reach N."""
    left, side = (1 - L, "heads") if L >= 0.5 else (L, "tails")
    if left <= 0:  # a luck of exactly 0 or 1: past what the list can say
        return np.inf, np.inf, f"more {side} than can be counted"
    n = -np.log2(left)
    lo = int(np.floor(n))
    if n - lo < 0.35:
        word = WORDS[lo] if lo < len(WORDS) else str(lo)
    elif n - lo > 0.65:
        word = WORDS[lo + 1] if lo + 1 < len(WORDS) else str(lo + 1)
    else:
        word = f"{WORDS[lo]} or {WORDS[lo + 1]}" if lo + 1 < len(WORDS) else f"{lo} or {lo + 1}"
    return 1 / left, n, f"{word} {side[:-1] if word == 'one' else side}"


def pois(lam, n=400):
    return stats.poisson.pmf(np.arange(n), lam)


def combine(Ls, d=1):
    """Each luck to a squared distance; add; read on the total."""
    Ls = np.asarray(Ls, float)
    return stats.chi2.cdf(stats.chi2.ppf(Ls, d).sum(), d * len(Ls))


def show(name, L):
    one_in, n, words = ladder(L)
    print(f"{name:40s} L = {L:.3f}  one in {one_in:8.1f}  {words:22s} (ladder {n:4.1f}, exact C {coins(L):+.1f})")
    return L
