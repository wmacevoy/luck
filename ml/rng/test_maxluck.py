"""Tests for maxluck.py (Q1/BAR-1's instrument).

    pixi run -e test python ml/rng/test_maxluck.py
"""

import itertools
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from maxluck import (bit_reverse, combine_r2, flawed_top_bit_E_r2, max_log_luck,  # noqa: E402
                     maxima, radii2)
import lucklib  # noqa: E402  (importing maxluck puts ml/ on the path)


def test_luck_by_enumeration():
    """L of each maximum equals P(more probable maxima) + half P(equally probable),
    counted over every outcome of s values on [0, 2**w)."""
    w, s = 3, 3
    n = 2**w
    p = np.zeros(n)
    for xs in itertools.product(range(n), repeat=s):
        p[max(xs)] += 1
    p /= p.sum()
    for m in range(n):
        want = p[p > p[m]].sum() + 0.5 * p[p == p[m]].sum()
        log_L, log_U = max_log_luck(np.array([m], np.uint64), w, s)
        assert abs(np.exp(log_L[0]) - want) < 1e-12, (m, np.exp(log_L[0]), want)
        assert abs(np.exp(log_L[0]) + np.exp(log_U[0]) - 1) < 1e-12


def test_deep_tails():
    """The smallest maximum and the largest keep their luck in logs, not 0 or 1."""
    log_L, log_U = max_log_luck(np.array([0, 2**64 - 1], np.uint64), 64)
    assert log_U[0] < -800 and log_L[1] < -40, (log_L, log_U)


def test_radius_and_combiner_match_the_book():
    rng = np.random.default_rng(3)
    log_L = np.log(rng.random(500))
    log_U = np.log1p(-np.exp(log_L))
    r2 = radii2(log_L, log_U)
    ref = np.array([lucklib.radius(a, b) for a, b in zip(log_L, log_U)])**2
    assert np.allclose(r2, ref, rtol=1e-12)
    assert abs(combine_r2(r2.sum(), len(r2)) - lucklib.combine(np.sqrt(r2))[3]) < 1e-9


def test_null_and_flaw_expectations():
    assert abs(flawed_top_bit_E_r2(0.5) - 1) < 1e-9
    assert flawed_top_bit_E_r2(0.51) < flawed_top_bit_E_r2(0.501) < 1   # top bit set more often: too typical
    # simulated stuck top bit agrees with the integral
    rng = np.random.default_rng(4)
    v = rng.integers(0, 2**63, size=19 * 200000, dtype=np.uint64) | np.uint64(2**63)
    r2 = radii2(*max_log_luck(maxima(v), 64))
    assert abs(r2.mean() - flawed_top_bit_E_r2(1.0)) < 0.01, r2.mean()


def test_bit_reverse():
    assert bit_reverse(np.array([1], np.uint64))[0] == 2**63
    assert bit_reverse(np.array([1, 6], np.uint32)).tolist() == [2**31, 3 * 2**29]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
