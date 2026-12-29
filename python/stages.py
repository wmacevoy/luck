"""Luck of an outcome of a model written in stages.  numpy only.

A model is a fixed number of stages.  At each stage there is a state and a
choice; the outcome is the path of choices, and the state is only what the
later probabilities depend on.  Two tables say everything:

    logp[t, s, c]   log probability of choice c from state s at stage t
                    (-inf where the choice is not possible)
    nxt[t, s, c]    the state that choice leads to

The surprisal of an outcome is -log2 of its probability: the number of coin
tosses in a row that are as probable.  It is the sum of the surprisals of
the outcome's steps, and luck is the mass of outcomes with less surprisal
plus half the mass with the same.  Surprisals and bin widths here are in
coins; the tables logp are natural logs, as in luck.py.  docs/stages.md is
the user guide; python/test_stages.py runs the guide's examples.

    model = stages.multinomial(100, [0.1, 0.2, 0.3, 0.4])
    tables = stages.forward(model)
    r = stages.luck(model, tables, [[13, 15, 27]], rng=np.random.default_rng(1))
    r.L, r.upper, r.C, r.se   # luck, 1 - luck, coin-luck, standard error of luck
"""

from collections import namedtuple
from math import lgamma

import numpy as np

# Two surprisals closer than this are a tie (luck.mulluck's eps, here in coins).
EPS = np.sqrt(np.finfo(float).eps)
LN2 = np.log(2)

Model = namedtuple("Model", "logp nxt start")
Tables = namedtuple("Tables", "mass over width slack")
Luck = namedtuple("Luck", "L upper C se less band more")


# --- writing a model ----------------------------------------------------------

def build(start, nstages, step):
    """The tables of a model given as a function.

    step(t, state) returns the choices open at stage t from that state, in
    order, as a list of (probability, next state).  A state is anything
    hashable; states are numbered as they are first reached, start being 0.
    Choice c of a path is the c-th entry of that list.  The probabilities of
    each list must sum to 1.
    """
    number = {start: 0}
    layer = [start]
    rows = []                                   # (t, s, c, probability, next s)
    for t in range(nstages):
        following = []
        for state in layer:
            choices = step(t, state)
            total = sum(pr for pr, _ in choices)
            assert abs(total - 1) < 1e-9, f"stage {t}, state {state!r}: probabilities sum to {total}"
            for c, (pr, after) in enumerate(choices):
                number.setdefault(after, len(number))
                if pr > 0:
                    following.append(after)
                rows.append((t, number[state], c, pr, number[after]))
        layer = list(dict.fromkeys(following))  # each state once, in order
    nstates = len(number)
    nchoices = 1 + max(c for _, _, c, _, _ in rows)
    logp = np.full((nstages, nstates, nchoices), -np.inf)
    nxt = np.zeros((nstages, nstates, nchoices), dtype=int)
    for t, s, c, pr, after in rows:
        if pr > 0:
            logp[t, s, c] = np.log(pr)
            nxt[t, s, c] = after
    return Model(logp, nxt, 0)


def multinomial(ntrials, p):
    """Counts from ntrials over len(p) categories, as len(p)-1 stages.

    The state is the number of trials left and stage t chooses the count of
    category t, so a path is the counts without the last one: x[:-1].
    """
    p = np.asarray(p, dtype=float)
    left = np.arange(ntrials + 1)[:, None]
    count = np.arange(ntrials + 1)[None, :]
    lgam = np.array([lgamma(i + 1) for i in range(ntrials + 1)])
    rest = np.clip(left - count, 0, None)
    lchoose = lgam[left] - lgam[count] - lgam[rest]
    logp = np.full((len(p) - 1, ntrials + 1, ntrials + 1), -np.inf)
    for t in range(len(p) - 1):
        q = p[t] / p[t:].sum()                  # category t's share of what is left
        with np.errstate(divide="ignore", invalid="ignore"):
            lp = lchoose + np.where(count > 0, count * np.log(q), 0) \
                + np.where(rest > 0, rest * np.log1p(-q), 0)
        logp[t] = np.where(count <= left, lp, -np.inf)
    nxt = np.broadcast_to(rest, logp.shape).copy()
    return Model(logp, nxt, ntrials)


# --- one path at a time ---------------------------------------------------------

def surprisal(model, paths):
    """Surprisal of each path, in coins (one path per row, one choice per stage)."""
    paths = np.atleast_2d(paths)
    s = np.full(len(paths), model.start)
    total = np.zeros(len(paths))
    for t in range(model.logp.shape[0]):
        total -= model.logp[t, s, paths[:, t]]
        s = model.nxt[t, s, paths[:, t]]
    return total / LN2


def sample(model, nsamps, rng):
    """nsamps paths drawn from the model, one per row."""
    nstages = model.logp.shape[0]
    paths = np.empty((nsamps, nstages), dtype=int)
    s = np.full(nsamps, model.start)
    for t in range(nstages):
        cum = np.cumsum(np.exp(model.logp[t, s]), axis=1)
        c = (cum < rng.random(nsamps)[:, None] * cum[:, -1:]).sum(axis=1)
        paths[:, t] = c
        s = model.nxt[t, s, c]
    return paths


def span(model):
    """The least and the most surprisal of any outcome of the model, in coins."""
    nstages, nstates, _ = model.logp.shape
    lo = np.zeros(nstates)
    hi = np.zeros(nstates)
    for t in reversed(range(nstages)):
        ok = np.isfinite(model.logp[t])
        step = -np.where(ok, model.logp[t], 0)
        lo = np.min(np.where(ok, step + lo[model.nxt[t]], np.inf), axis=1)
        hi = np.max(np.where(ok, step + hi[model.nxt[t]], -np.inf), axis=1)
    return lo[model.start] / LN2, hi[model.start] / LN2


# --- the whole model at once ----------------------------------------------------

def _shift(model, width):
    """The number of bins each step moves a path: its surprisal, rounded."""
    ok = np.isfinite(model.logp)
    return np.rint(-np.where(ok, model.logp, 0) / (LN2 * width)).astype(int)


def forward(model, width=1 / 64, most=None):
    """The mass of the model by stage, state and surprisal so far.

    Surprisal is kept in bins of the given width in coins, each step rounded to the
    nearest bin, so after all the stages a path's bin is within slack of its
    surprisal.  Surprisal only grows along a path, so a path whose bin passes
    `most` is added to `over` and followed no further; luck() then refuses an
    outcome whose surprisal is that large.  By default `most` is 80 coins past
    the least surprisal of any outcome, or the most surprisal if that is less.
    """
    nstages, nstates, nchoices = model.logp.shape
    if most is None:
        least, greatest = span(model)
        most = min(least + 80, greatest)
    nbins = int(np.ceil(most / width)) + nstages + 1
    ok = np.isfinite(model.logp)
    shift = _shift(model, width)
    prob = np.where(ok, np.exp(model.logp), 0)
    mass = np.zeros((nstages + 1, nstates, nbins))
    mass[0, model.start, 0] = 1
    over = 0.0
    for t in range(nstages):
        for s in np.flatnonzero(mass[t].any(axis=1)):
            for c in np.flatnonzero(ok[t, s]):
                k = shift[t, s, c]
                kept = max(nbins - k, 0)
                mass[t + 1, model.nxt[t, s, c], k:] += mass[t, s, :kept] * prob[t, s, c]
                over += mass[t, s, kept:].sum() * prob[t, s, c]
    return Tables(mass, over, width, nstages * width / 2 + EPS)


def bracket(tables, surprisals):
    """(less, band, more) for each surprisal; the three sum to 1.

    less is the mass decided as having less surprisal, more the mass decided
    as having more, and band the mass of the bins too close to the surprisal
    for the rounding to decide: less <= luck <= less + band.
    """
    final = tables.mass[-1].sum(axis=0)
    grid = np.arange(len(final)) * tables.width
    surprisals = np.atleast_1d(surprisals)
    less = np.array([final[grid < s - tables.slack].sum() for s in surprisals])
    band = np.array([final[np.abs(grid - s) <= tables.slack].sum() for s in surprisals])
    more = np.array([final[grid > s + tables.slack].sum() for s in surprisals]) + tables.over
    return less, band, more


def _before(model):
    """For each stage and state, the (state, choice) pairs that lead to it."""
    nstages, nstates, nchoices = model.logp.shape
    lists = []
    for t in range(nstages):
        s, c = np.nonzero(np.isfinite(model.logp[t]))
        after = model.nxt[t, s, c]
        most = np.bincount(after, minlength=nstates).max()
        from_s = np.zeros((nstates, most), dtype=int)
        from_c = np.zeros((nstates, most), dtype=int)
        real = np.zeros((nstates, most), dtype=bool)
        fill = np.zeros(nstates, dtype=int)
        for si, ci, ai in zip(s, c, after):
            from_s[ai, fill[ai]], from_c[ai, fill[ai]], real[ai, fill[ai]] = si, ci, True
            fill[ai] += 1
        lists.append((from_s, from_c, real))
    return lists


def band_sample(model, tables, s0, nsamps, rng, before=None):
    """The surprisals of nsamps paths drawn from the band around surprisal s0.

    The paths are drawn backward through the tables, last stage first, so
    each is a draw from the model given that its bin is in the band.  The
    surprisal returned for a path is its own, not its bin's.
    """
    before = before or _before(model)
    final = tables.mass[-1]
    nstates, nbins = final.shape
    grid = np.arange(nbins) * tables.width
    w = (final * (np.abs(grid - s0) <= tables.slack)).ravel()
    s, b = np.unravel_index(rng.choice(w.size, nsamps, p=w / w.sum()), final.shape)
    total = np.zeros(nsamps)
    shift = _shift(model, tables.width)
    for t in reversed(range(model.logp.shape[0])):
        from_s, from_c, real = (a[s] for a in before[t])
        lp = np.where(real, model.logp[t, from_s, from_c], 0)
        bin_before = b[:, None] - shift[t, from_s, from_c]
        real = real & (bin_before >= 0)
        w = np.where(real, tables.mass[t, from_s, np.where(real, bin_before, 0)] * np.exp(lp), 0)
        cum = np.cumsum(w, axis=1)
        j = (cum < rng.random(nsamps)[:, None] * cum[:, -1:]).sum(axis=1)
        row = np.arange(nsamps)
        total -= lp[row, j]
        s, b = from_s[row, j], bin_before[row, j]
    assert np.all(s == model.start) and np.all(b == 0)
    return total / LN2


def luck(model, tables, paths, nsamps=2000, rng=None):
    """Luck of each path: Luck(L, upper, C, se, less, band, more), one value per path.

    L is the luck and upper is 1 - L, kept separately so that a luck very
    near 1 is still read exactly; C is the coin-luck, log2(L / upper).
    less <= L <= less + band always holds.
    L = less + band q, where q is the share of the band with less surprisal
    than the path (plus half the ties), estimated from nsamps paths drawn in
    the band; se is the standard error of L and of upper.  With nsamps=0
    nothing is drawn: L is the middle of the bracket and se is nan.  An
    impossible path has luck 1.
    """
    s0s = surprisal(model, paths)
    possible = np.isfinite(s0s)
    top = (tables.mass.shape[2] - 1) * tables.width
    if np.any(s0s[possible] + tables.slack > top):
        raise ValueError("a path's surprisal is past the tables: raise `most` in forward()")
    less, band, more = bracket(tables, np.where(possible, s0s, 0))
    q = np.full(len(s0s), 0.5)
    sd = np.full(len(s0s), np.nan)
    before = _before(model) if nsamps else None
    for i in np.flatnonzero(possible):
        if nsamps:
            s = band_sample(model, tables, s0s[i], nsamps, rng, before)
            share = (s < s0s[i] - EPS) + 0.5 * (np.abs(s - s0s[i]) <= EPS)
            q[i], sd[i] = share.mean(), share.std()
    se = band * sd / np.sqrt(max(nsamps, 1))
    L, upper = less + band * q, more + band * (1 - q)
    never = ~possible
    L[never], upper[never], se[never] = 1, 0, 0
    less[never], band[never], more[never] = 1, 0, 0
    with np.errstate(divide="ignore"):
        C = np.log2(L) - np.log2(upper)
    return Luck(L, upper, C, se, less, band, more)
