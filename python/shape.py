#!/usr/bin/env python3
"""Experiments for the chapter The Shape of Luck (shape.tex): each number the chapter
quotes is printed here, and each claim it makes about these toy models is asserted.

    python shape.py          # print every experiment (fixed seeds; a few seconds)

The models are small on purpose: two dimensions, so that luck can be computed on a
grid (sort the cells by density, add up the mass) and drawn.  They are toys: what
holds here is a check on the chapter's reasoning, not a proof of it.
"""

import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.special import erf, erfcinv, erfinv
from scipy.stats import chi2, kstest, norm, rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
import luck  # noqa: E402

LN2PI = np.log(2 * np.pi)


# --- luck on a grid, and on a list of discrete outcomes -----------------------

def gridluck(lnf, cell):
    """Luck of every cell of a grid of log-densities: the mass of the denser cells
    plus half its own.  Returns (L, total mass); the total says what the grid cut off."""
    p = np.exp(lnf).ravel() * cell
    order = np.argsort(-lnf, axis=None, kind="stable")
    c = np.cumsum(p[order])
    L = np.empty(p.size)
    L[order] = c - p[order] / 2
    return L.reshape(lnf.shape), c[-1]


def discreteluck(lnp, eps=1e-9):
    """Luck of each discrete outcome, and |omega| of its class of equally probable ones."""
    order = np.argsort(-lnp, kind="stable")
    s = lnp[order]
    p = np.exp(s)
    first = np.r_[True, s[:-1] - s[1:] > eps]          # start of each tie class
    cls = np.cumsum(first) - 1
    w = np.bincount(cls, weights=p)                    # |omega| per class
    before = np.cumsum(w) - w
    L = np.empty(len(lnp))
    om = np.empty(len(lnp))
    L[order] = (before + w / 2)[cls]
    om[order] = w[cls]
    return L, om


def basins(lnf):
    """Label each grid cell by the peak that steepest ascent (to the highest of its
    eight neighbours) leads to.  Returns (label, flat index of each peak)."""
    n0, n1 = lnf.shape
    pad = np.pad(lnf, 1, constant_values=-np.inf)
    idx = np.arange(n0 * n1).reshape(n0, n1)
    best, ptr = lnf.copy(), idx.copy()
    for d0 in (-1, 0, 1):
        for d1 in (-1, 0, 1):
            nb = pad[1 + d0:1 + d0 + n0, 1 + d1:1 + d1 + n1]
            up = nb > best
            best = np.where(up, nb, best)
            ptr = np.where(up, idx + d0 * n1 + d1, ptr)
    ptr = ptr.ravel()
    while True:                                        # pointer jumping
        nxt = ptr[ptr]
        if np.array_equal(nxt, ptr):
            break
        ptr = nxt
    peaks, label = np.unique(ptr, return_inverse=True)
    return label.reshape(n0, n1), peaks


def dropcurve(lnf, cell, npts=400):
    """The drop D = 2 ln(f_max/f) against luck, for a density on a grid."""
    L, _ = gridluck(lnf, cell)
    order = np.argsort(L, axis=None)
    D = 2 * (lnf.max() - lnf.ravel()[order])
    keep = np.unique(np.linspace(0, order.size - 1, 40 * npts).astype(int))
    return D[keep], L.ravel()[order][keep]


def grid(x0, x1, y0, y1, h):
    x = np.arange(x0, x1 + h / 2, h)
    y = np.arange(y0, y1 + h / 2, h)
    X, Y = np.meshgrid(x, y, indexing="ij")
    return X, Y, h * h


def lookup(X, Y, values, pts):
    """values at the grid cell nearest each point."""
    h = X[1, 0] - X[0, 0]
    i = np.clip(np.rint((pts[:, 0] - X[0, 0]) / h).astype(int), 0, X.shape[0] - 1)
    j = np.clip(np.rint((pts[:, 1] - Y[0, 0]) / h).astype(int), 0, X.shape[1] - 1)
    return values[i, j]


def ks(u):
    """Kolmogorov distance of a sample from uniform on [0, 1]."""
    return kstest(u, "uniform").statistic


# --- the toy models ------------------------------------------------------------

def nl_lnf(x, y):
    """Normal times Laplace: x standard normal, y Laplace with unit scale."""
    return -x**2 / 2 - LN2PI / 2 - np.abs(y) - np.log(2)


def nl_samp(n, rng):
    return np.column_stack([rng.standard_normal(n), rng.laplace(size=n)])


def mix_lnf(x, y, w, mu, sd):
    """A mixture of round normals in the plane: weights w, centres mu, spreads sd
    (sd[j] may be a pair, one spread per axis)."""
    terms = []
    for wj, m, s in zip(w, mu, sd):
        sx, sy = np.broadcast_to(s, 2)
        terms.append(np.log(wj) - LN2PI - np.log(sx * sy)
                     - ((x - m[0]) / sx)**2 / 2 - ((y - m[1]) / sy)**2 / 2)
    return np.logaddexp.reduce(terms)


def mix_samp(n, w, mu, sd, rng):
    j = rng.choice(len(w), size=n, p=w)
    s = np.array([np.broadcast_to(s, 2) for s in sd])
    return np.array(mu)[j] + rng.standard_normal((n, 2)) * s[j]


# One peak, two spreads: the same centre, half the mass three times as wide in x.
WIDE = dict(w=[0.5, 0.5], mu=[(0, 0), (0, 0)], sd=[(1, 1), (3, 1)])
# Two peaks: a large population and a smaller one, five spreads apart.
TWO = dict(w=[0.75, 0.25], mu=[(0, 0), (5, 0)], sd=[1, 1])


# --- experiments ---------------------------------------------------------------

def drop(n=100000):
    """The drop D = 2 ln(f_max/f): luck is its distribution function."""
    print("drop: luck is the distribution function of the drop D")
    rng = np.random.default_rng(1)
    x = nl_samp(n, rng)
    D = x[:, 0]**2 + 2 * np.abs(x[:, 1])              # = 2 ln(f_max/f) for normal x Laplace
    for d in (2, 3, 4):
        print(f"  normal x Laplace: KS of CDF[chi2_{d}](D) from uniform = {ks(chi2.cdf(D, d)):.4f}")
    assert ks(chi2.cdf(D, 3)) < 0.006 and ks(chi2.cdf(D, 2)) > 0.1
    y = rng.laplace(size=(n, 2))
    D = 2 * np.abs(y).sum(axis=1)
    print(f"  Laplace x Laplace: KS of CDF[chi2_4](D) = {ks(chi2.cdf(D, 4)):.4f}")
    assert ks(chi2.cdf(D, 4)) < 0.006
    X, Y, cell = grid(-9, 9, -22, 22, 0.02)
    L, mass = gridluck(nl_lnf(X, Y), cell)
    err = np.max(np.abs(L - chi2.cdf(X**2 + 2 * np.abs(Y), 3)))
    print(f"  grid luck against CDF[chi2_3]: max error {err:.1e} (grid holds {mass:.6f})")
    assert err < 2e-3


def lean(n=200000):
    """Normal times Laplace: the direction of z_N leans with the luck."""
    print("lean: share of outcomes whose direction z_N/R_N is nearer the Laplace axis")
    x = nl_samp(n, np.random.default_rng(2))
    L = chi2.cdf(x[:, 0]**2 + 2 * np.abs(x[:, 1]), 3)
    near = np.abs(x[:, 1]) / np.sqrt(2) > np.abs(x[:, 0])   # z_N = (x, y/sqrt 2)
    edges = [0, 0.01, 0.1, 0.5, 0.9, 0.99, 1]
    shares = []
    for a, b in zip(edges[:-1], edges[1:]):
        sel = (L >= a) & (L < b)
        shares.append(near[sel].mean())
        print(f"  {a:4.2f} <= L < {b:4.2f}: {shares[-1]:.3f}")
    assert shares[0] < 0.2 and shares[-1] > 0.6 and np.all(np.diff(shares) > 0)


def ellipses():
    """One peak, two spreads: the core ellipse, the covariance ellipse, the contours."""
    print("ellipses: width/height of the luck contours of the one-peak mixture")
    w, sd = WIDE["w"], WIDE["sd"]
    height = [wj / (s[0] * s[1]) for wj, s in zip(w, sd)]     # peak height of each part
    prec_x = sum(h / s[0]**2 for h, s in zip(height, sd)) / sum(height)
    var_x = sum(wj * s[0]**2 for wj, s in zip(w, sd))
    print(f"  core ellipse (curvature at the peak): {1 / np.sqrt(prec_x):.3f}")
    print(f"  covariance ellipse:                   {np.sqrt(var_x):.3f}")
    X, Y, cell = grid(-24, 24, -9, 9, 0.02)
    lnf = mix_lnf(X, Y, **WIDE)
    L, mass = gridluck(lnf, cell)
    order = np.argsort(L, axis=None)
    ratios = []
    for target in (0.001, 0.1, 0.5, 0.9, 0.999, 0.999999):
        level = np.interp(target, L.ravel()[order], lnf.ravel()[order])
        # where the contour at that density cuts each axis
        ax = brentq(lambda t: mix_lnf(t, 0.0, **WIDE) - level, 0, 24)
        ay = brentq(lambda t: mix_lnf(0.0, t, **WIDE) - level, 0, 9)
        ratios.append(ax / ay)
        print(f"  L = {target:<8}: {ax / ay:.3f}   (cuts the axes at {ax:.2f}, {ay:.2f})")
    assert abs(ratios[0] - 1 / np.sqrt(prec_x)) < 0.01
    assert np.all(np.diff(ratios) > 0) and ratios[-1] > np.sqrt(var_x)


def repair(n=100000, block=250):
    """Creating normal luck for normal times Laplace: the radius is exact, the
    direction is not, and re-spreading the direction on each level repairs it."""
    print("repair: Kolmogorov distance from a standard normal plane")
    x = nl_samp(n, np.random.default_rng(3))
    L = chi2.cdf(x[:, 0]**2 + 2 * np.abs(x[:, 1]), 3)
    zN = x / np.array([1, np.sqrt(2)])
    RN = np.hypot(zN[:, 0], zN[:, 1])
    RL = np.sqrt(chi2.ppf(L, 2))
    naive = zN * (RL / RN)[:, None]
    theta = np.arctan2(zN[:, 1], zN[:, 0]) % (2 * np.pi)
    order = np.argsort(L)
    u = np.empty(n)
    for a in range(0, n, block):                      # within a thin band of luck,
        idx = order[a:a + block]                      # spread the directions evenly
        rank = np.argsort(np.argsort(theta[idx]))
        u[idx] = 2 * np.pi * (rank + 0.5) / len(idx)
    fixed = RL[:, None] * np.column_stack([np.cos(u), np.sin(u)])
    out = {}
    for name, z in (("z_N", zN), ("z_L, direction of z_N", naive), ("z_L, direction re-spread", fixed)):
        r2 = ks(chi2.cdf(np.sum(z**2, axis=1), 2))
        a = max(kstest(z @ [np.cos(t), np.sin(t)], "norm").statistic for t in (0, np.pi / 4, np.pi / 2))
        out[name] = (r2, a)
        print(f"  {name:26s} radius {r2:.4f}   worst of three axes {a:.4f}")
    assert out["z_N"][0] > 0.02 and out["z_L, direction of z_N"][0] < 0.006
    assert out["z_L, direction of z_N"][1] > 0.02 and out["z_L, direction re-spread"][1] < 0.008


def pairs(k=4):
    """One dimension: the level sets are pairs, and a pair cannot be re-spread."""
    print(f"pairs: share of the luck of chi2_{k} that lies below the peak")
    shares = []
    for x in (2.5, 3.5, 5.0, 8.0, 12.0):
        xs = float(luck.chi2conj(x, k))
        L = chi2.cdf(x, k) - chi2.cdf(xs, k)
        shares.append((chi2.cdf(k - 2, k) - chi2.cdf(xs, k)) / L)
        print(f"  x = {x:4.1f}, x* = {xs:.4f}, L = {L:.4f}: {shares[-1]:.3f}")
    assert max(shares) < 0.5 and np.all(np.diff(shares) < 0)


def countplane(N, p):
    """Every outcome of N counts in three bins: its luck, |omega|, the normal
    approximation to its luck, its place (u, v) in the plane of the z's, and p(x)."""
    x = luck.outcomes(N, 3)
    lnp = luck.mulprobln(x, p)
    L, om = discreteluck(lnp)
    z = (x - N * np.array(p)) / np.sqrt(N * np.array(p))
    # an orthonormal basis of the plane the z's live in (orthogonal to sqrt p)
    q, _ = np.linalg.qr(np.column_stack([np.sqrt(p), [1, 0, 0], [0, 1, 0]]))
    return L, om, luck.mulapproxluck(x, p), z @ q[:, 1], z @ q[:, 2], np.exp(lnp)


def counts(p=(0.2, 0.3, 0.5)):
    """Counts in three bins: ties, the normal approximation, and bands that are rings."""
    print("counts: three bins, p =", p)
    print("      N   max|omega|  max|L-approx|   direction error in bands of luck 0.02 / 0.1 / 0.25")
    rows = []
    for N in (10, 30, 100, 300, 1000):
        L, om, approx, u, v, pr = countplane(N, p)
        theta = np.arctan2(v, u) % (2 * np.pi)
        errs = []
        for width in (0.02, 0.1, 0.25):
            worst = 0
            for a in np.arange(0, 1 - 1e-9, width):
                sel = (L >= a) & (L < a + width)
                if pr[sel].sum() < width / 2:
                    continue                              # a band the ties left nearly empty
                o = np.argsort(theta[sel])
                cdf = np.cumsum(pr[sel][o]) / pr[sel].sum()
                worst = max(worst, np.max(np.abs(cdf - theta[sel][o] / (2 * np.pi))))
            errs.append(worst)
        rows.append((N, om.max(), np.max(np.abs(L - approx)), *errs))
        print("  %5d   %.5f     %.5f         %.3f / %.3f / %.3f" % rows[-1])
    r = np.array(rows)
    assert np.all(np.diff(r[:, 1]) < 0) and np.all(np.diff(r[:, 2]) < 0)
    assert np.all(r[:, 2] > r[:, 1] / 2)                  # the approximation, not the ties, is the larger error
    return r


def peaks(n=100000):
    """Two peaks: basins by following the density uphill, the luck in a basin, and
    the luck of the whole from the weights and heights of the peaks."""
    print("peaks: a 3:1 mixture of two round normals, five spreads apart")
    X, Y, cell = grid(-8, 13, -8, 8, 0.02)
    lnf = mix_lnf(X, Y, **TWO)
    L, mass = gridluck(lnf, cell)
    label, pk = basins(lnf)
    order = np.argsort(-lnf.ravel()[pk])
    assert len(pk) == 2, len(pk)
    f = np.exp(lnf)
    local = np.empty_like(L)
    w, h = [], []
    for new, k in enumerate(order):
        sel = label == k
        Lk, mk = gridluck(np.where(sel, lnf, -np.inf), cell)
        local[sel] = Lk[sel] / mk
        w.append(mk)
        h.append(f.ravel()[pk[k]])
        print(f"  basin {new + 1}: peak at ({X.ravel()[pk[k]]:.2f}, {Y.ravel()[pk[k]]:.2f}), "
              f"mass {mk:.4f}, height {h[-1]:.4f}")
    which = np.where(label == order[0], 0, 1)
    saddle = lnf[which[:, Y.shape[1] // 2].argmax(), Y.shape[1] // 2]
    print(f"  the basins meet where L = {L[which[:, Y.shape[1] // 2].argmax(), Y.shape[1] // 2]:.4f}")
    offset = 2 * np.log(h[0] / h[1])
    print(f"  offset between squared radii, 2 ln(h1/h2) = {offset:.3f}")
    # the luck of the whole from the two peaks alone: each basin a round normal
    model = sum(wj * np.clip(1 - f / hj, 0, None) for wj, hj in zip(w, h))
    for top in (0.9, 0.99, 0.999):
        print(f"  max |L - sum_j w_j l_j| where L < {top}: {np.max(np.abs(L - model)[L < top]):.4f}")
    assert np.max(np.abs(L - model)[L < 0.99]) < 0.01
    # L_0, what the larger basin adds to the luck of an outcome in the smaller one
    for ll in (0.0, 0.5, 0.9):
        print(f"  local luck {ll:.1f} in basin 2: L_0 = {w[0] * (1 - h[1] * (1 - ll) / h[0]):.3f}, "
              f"L = {w[0] * (1 - h[1] * (1 - ll) / h[0]) + w[1] * ll:.3f}")
    pts = mix_samp(n, **TWO, rng=np.random.default_rng(4))
    inside = (pts[:, 0] > -8) & (pts[:, 0] < 13) & (np.abs(pts[:, 1]) < 8)
    g, l, b = (lookup(X, Y, v, pts[inside]) for v in (L, local, which))
    print(f"  sample of {inside.sum()}: KS of luck {ks(g):.4f}, of local luck {ks(l):.4f}, "
          f"in basin 1 {ks(l[b == 0]):.4f}, in basin 2 {ks(l[b == 1]):.4f}")
    assert max(ks(g), ks(l), ks(l[b == 0]), ks(l[b == 1])) < 0.012
    return dict(X=X, Y=Y, L=L, which=which, w=w, h=h)


def combine(n=200000, trials=20000, each=400):
    """Combining: a radius recovered through erf^-1 does not heal with more
    experiments; and combined luck (distort each, then combine) against the luck
    of the outcomes taken together (combine, then distort)."""
    print("combine: %d one-dimensional normal experiments" % each)
    rng = np.random.default_rng(5)
    x = rng.standard_normal((trials, each))
    rho = np.sqrt(each - 0.5)
    exact = np.sqrt((x**2).sum(axis=1)) - rho
    back = erfinv(2 * chi2.cdf(x**2, 1) - 1) + np.sqrt(0.5)   # radius read back from L_N
    wrong = np.sqrt((back**2).sum(axis=1)) - rho
    print(f"  variance of the combined z_L: radii carried {exact.var():.3f}, "
          f"radii through erf^-1 {wrong.var():.3f} (a normal's: 0.5)")
    assert abs(exact.var() - 0.5) < 0.02 and abs(wrong.var() - 0.375) < 0.02
    print("combine: two experiments; combined luck against the luck of the pair, in coins")
    rng = np.random.default_rng(6)

    def wide(m):
        p = mix_samp(m, **WIDE, rng=rng)
        return 2 * (mix_lnf(0.0, 0.0, **WIDE) - mix_lnf(p[:, 0], p[:, 1], **WIDE))

    def round_normal(m):
        return (rng.standard_normal((m, 2))**2).sum(axis=1)

    def coins(L):
        L = np.clip(L, 1e-6, 1 - 1e-6)
        return np.log2(L / (1 - L))

    gaps = {}
    for name, drops, d in (("round normal", round_normal, 2), ("one peak, two spreads", wide, 2),
                           ("one peak, two spreads", wide, 1)):
        D1, D2 = drops(n), drops(n)
        L1, L2 = ((rankdata(D) - 0.5) / n for D in (D1, D2))      # luck: the drop's rank
        combined = chi2.cdf(chi2.ppf(L1, d) + chi2.ppf(L2, d), 2 * d)
        pair = (rankdata(D1 + D2) - 0.5) / n                      # drops add
        gap = np.abs(coins(combined) - coins(pair))
        gaps[name, d] = (ks(combined), np.median(gap), np.quantile(gap, 0.99))
        print("  %-22s d_f = %d each: KS %.4f, gap median %.2f, 99th percentile %.2f" % (name, d, *gaps[name, d]))
    assert max(g[0] for g in gaps.values()) < 0.006               # all exactly uniform
    assert gaps["round normal", 2][2] < 0.1 < gaps["one peak, two spreads", 2][2] < 0.6
    assert gaps["one peak, two spreads", 1][2] > gaps["one peak, two spreads", 2][2]


def reading():
    """Reading z_L as a normal deviate: the z_L of an outcome with coin-luck C in d_f
    dimensions, the value a normal reading gives it, and the error of that reading."""
    Cs = [-10, -4, -1, 0, 1, 4, 10, 30]
    dims = [1, 2, 4, 5, 10, 100, 10**4, 10**6]

    def zl(C, d):                                      # each tail from its own side
        R2 = chi2.isf(1 / (1 + 2.0**C), d) if C >= 0 else chi2.ppf(1 / (1 + 2.0**-C), d)
        return np.sqrt(R2) - np.sqrt(d - 0.5)

    def coins(z):                                      # C read from z_L by L_N
        return (norm.logcdf(np.sqrt(2) * z) - norm.logsf(np.sqrt(2) * z)) / np.log(2)

    limit = [np.sign(C) * erfcinv(2 / (1 + 2.0**abs(C))) if C else 0.0 for C in Cs]
    print("reading: z_L of an outcome with coin-luck C")
    print("     d_f " + "".join("%7d" % C for C in Cs))
    table = np.array([[zl(C, d) for C in Cs] for d in dims])
    for d, row in zip(dims, table):
        print("%8d " % d + "".join("%7.2f" % z for z in row))
    print("  normal " + "".join("%7.2f" % z for z in limit))
    print("reading: coin-luck read from z_L by L_N, less the true C; and max |L_N - L|")
    z = np.linspace(-3, 6, 9001)
    worst = {}
    for d, row in zip(dims, table):
        R2 = np.clip(z + np.sqrt(d - 0.5), 0, None)**2
        gap = np.max(np.abs(0.5 * (1 + erf(z)) - chi2.cdf(R2, d)))
        worst[d] = np.max(np.abs(coins(row) - Cs)[np.abs(Cs) <= 4])
        print("%8d " % d + "".join("%7.1f" % e for e in coins(row) - Cs) + "   %.3f" % gap)
    assert np.max(np.abs(table[-1] - limit)) < 0.02    # the reading is right in the limit
    assert worst[5] < 0.5 and worst[100] < 0.1 and worst[1] > 1


EXPERIMENTS = dict(combine=combine, reading=reading, drop=drop, lean=lean, ellipses=ellipses, repair=repair, pairs=pairs,
                   counts=counts, peaks=peaks)

if __name__ == "__main__":
    for name in sys.argv[1:] or EXPERIMENTS:
        EXPERIMENTS[name]()
