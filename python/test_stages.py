"""Tests of stages.py, and of the user guide docs/stages.md: every python block in
the guide is run, and what it prints must be the text block that follows it.

    python test_stages.py            (from python/; make test-python runs it)
    python test_stages.py --write    rewrite the guide's text blocks from a run
"""

import contextlib
import io
import itertools
import re
import sys
from math import comb
from pathlib import Path

import numpy as np

import luck
import stages

P4 = np.array([0.1, 0.2, 0.3, 0.4])


def exact(surprisals, s0):
    """Luck and 1 - luck of surprisal s0 in a fully listed model."""
    pr = 2.0**-surprisals
    tie = 0.5 * pr[np.abs(surprisals - s0) <= stages.EPS].sum()
    return pr[surprisals < s0 - stages.EPS].sum() + tie, pr[surprisals > s0 + stages.EPS].sum() + tie


def agrees(r, i, L, upper):
    assert r.less[i] - 1e-12 <= L <= r.less[i] + r.band[i] + 1e-12, (r.less[i], L, r.band[i])
    assert abs(r.less[i] + r.band[i] + r.more[i] - 1) < 1e-9
    assert abs(r.L[i] - L) <= 5 * r.se[i] + 1e-12, (r.L[i], L, r.se[i])
    assert abs(r.upper[i] - upper) <= 5 * r.se[i] + 1e-9 * upper, (r.upper[i], upper, r.se[i])


def test_multinomial():
    model = stages.multinomial(20, P4)
    every = luck.outcomes(20, 4)
    s = stages.surprisal(model, every[:, :-1])
    assert np.allclose(s * np.log(2), -luck.mulprobln(every, P4), atol=1e-10)
    assert np.allclose(stages.span(model), (s.min(), s.max()))
    tables = stages.forward(model)
    x = np.array([[2, 4, 6, 8], [5, 5, 5, 5], [8, 6, 4, 2], [12, 4, 2, 2], [16, 2, 1, 1], [20, 0, 0, 0]])
    r = stages.luck(model, tables, x[:, :-1], rng=np.random.default_rng(1))
    assert np.allclose(luck.mulluck(x, P4), [exact(s, s0)[0] for s0 in stages.surprisal(model, x[:, :-1])])
    for i, s0 in enumerate(stages.surprisal(model, x[:, :-1])):
        agrees(r, i, *exact(s, s0))
    assert r.upper[4] < 2e-13 and r.C[4] > 42      # 1 - L is read, not lost in 1 - (1 - tiny)
    middle = stages.luck(model, tables, x[:, :-1], nsamps=0)
    assert np.allclose(middle.L, r.less + r.band / 2) and np.all(np.isnan(middle.se))


def test_build_is_the_same_model():
    def step(t, left):
        q = P4[t] / P4[t:].sum()
        return [(comb(left, c) * q**c * (1 - q)**(left - c), left - c) for c in range(left + 1)]
    built, direct = stages.build(12, 3, step), stages.multinomial(12, P4)
    every = luck.outcomes(12, 4)[:, :-1]
    assert np.allclose(stages.surprisal(built, every), stages.surprisal(direct, every))


def test_chain():
    first, after = [0.7, 0.3], [[0.8, 0.2], [0.4, 0.6]]
    model = stages.build(None, 12, lambda t, y: [(pr, k) for k, pr in enumerate(first if y is None else after[y])])
    every = np.array(list(itertools.product((0, 1), repeat=12)))
    s = stages.surprisal(model, every)
    assert abs((2.0**-s).sum() - 1) < 1e-12
    tables = stages.forward(model, width=1 / 512)
    pick = every[[0, 5, 100, 2730, 4095]]
    r = stages.luck(model, tables, pick, rng=np.random.default_rng(2))
    for i, s0 in enumerate(stages.surprisal(model, pick)):
        agrees(r, i, *exact(s, s0))


def test_most_and_impossible():
    model = stages.multinomial(20, P4)
    tables = stages.forward(model, most=12)
    every = luck.outcomes(20, 4)
    s = stages.surprisal(model, every[:, :-1])
    assert 0 < tables.over < (2.0**-s)[s > 12 - tables.slack].sum() + 1e-12
    r = stages.luck(model, tables, [[5, 5, 5]], rng=np.random.default_rng(1))
    agrees(r, 0, *exact(s, stages.surprisal(model, [[5, 5, 5]])[0]))
    try:
        stages.luck(model, tables, [[16, 2, 1]], rng=np.random.default_rng(1))
    except ValueError:
        pass
    else:
        raise AssertionError("an outcome past `most` was read")
    r = stages.luck(model, tables, [[15, 6, 0]], rng=np.random.default_rng(1))   # 21 of 20 trials
    assert r.L[0] == 1 and r.upper[0] == 0 and r.band[0] == 0


def test_sample():
    model = stages.multinomial(50, P4)
    paths = stages.sample(model, 20000, np.random.default_rng(3))
    assert np.all(paths.sum(axis=1) <= 50)
    assert np.allclose(paths.mean(axis=0), 50 * P4[:-1], atol=0.15)
    assert np.all(np.isfinite(stages.surprisal(model, paths)))


GUIDE = Path(__file__).parent.parent / "docs" / "stages.md"
BLOCKS = re.compile(r"```python\n(.*?)```\n\n```text\n(.*?)```", re.S)


def run_guide():
    """Each (code, printed-in-the-guide, printed-now) of the guide, in order."""
    text = GUIDE.read_text()
    names = {}
    for code, shown in BLOCKS.findall(text):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(code, names)
        yield code, shown, out.getvalue()


def test_guide():
    ran = 0
    for code, shown, now in run_guide():
        assert shown == now, f"docs/stages.md shows\n{shown}but this prints\n{now}for\n{code}"
        ran += 1
    assert ran >= 7, ran


if __name__ == "__main__":
    if "--write" in sys.argv:
        text = GUIDE.read_text()
        for code, shown, now in run_guide():
            text = text.replace(f"```python\n{code}```\n\n```text\n{shown}```", f"```python\n{code}```\n\n```text\n{now}```")
        GUIDE.write_text(text)
    else:
        for name, fn in list(globals().items()):
            if name.startswith("test_"):
                fn()
        print("ok")
