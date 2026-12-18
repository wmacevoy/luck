#!/usr/bin/env python3
"""Monitoring independence in a pool of mortgages (Wild Luck, mortgage chapter).

All data here are simulated.  Each loan's stated default probability, P a month,
is taken as given; only the claim of independence is tested.  Every reading
turns an exact luck into a radius and combines by the book's exact rule
(add R^2 and d_f, read chi^2); results are coin-luck C and d_f.  A run crosses
the pragmatic line at the first month with |C| > 30 + log2(months looked at);
regions and counts judge two readings (common, contrast), which costs one more
coin: 31 + log2(months).

Scenarios (each prints the numbers the chapter quotes):

  regions   K regional default factors a month.  Priced model: independent
            standard normals.  Truth: M_k = sqrt(a) N + sqrt(1-a) e_k, the
            national share a planted.  Readings: whole (K d.f.), common
            (K mean^2, 1 d.f.), contrast (sum (M - mean)^2, K-1 d.f.).
            National factor N: "moves" (standard normal), "quiet" (0), "boom"
            (-1 every month).  Crossing months are predicted from the expected
            sums before they are simulated.
  counts    The same, but the factor is not observed.  Each region holds n
            loans; a loan defaults with probability
            Phi((Phi^-1(P) - sqrt(w) M_k) / sqrt(1 - w)); the count is binomial.
            Each count becomes a score: the normal deviate of its mid-rank
            under the priced count distribution, centred and scaled to unit
            variance under that model.  Common and contrast are read on scores.
  drive     Estimate the national share: for candidate a', common is divided by
            1 + a'(K-1) and contrast by 1 - a'.  The band is every a' that
            leaves both readings ordinary (|C| < 4.3); the estimate is then
            read on the 60 months after it was fitted.
  readings  (heavy, about 3 minutes) Which outcome to read.  A pool of 100,000
            loans in 1,000 groups of 100 and 20 regions of 5,000; model: every
            loan defaults at rate P a month, independently (a Poisson stream; a
            defaulted loan is replaced).  Truths: the model; a national factor
            (one-factor Gaussian copula with latent correlation rho: the
            correlation of two loans' hidden normal variables, not of their
            defaults, which "approx" computes);
            contagion (each default causes, on average, b more in its own
            group within 7 days; the overall rate is unchanged).  Readings:
            single loans, groups, regions, the pooled count, coincidences
            (group-weeks or group-days with 2+ defaults), gaps between default
            times, the histogram of gap lucks, and common/contrast of regional
            scores.
  approx    (exact, no simulation) How far the scores are from normal: their
            fourth moment and the monthly variance of the common and contrast
            readings against chi-square's; the correlation of two regions'
            scores against s*a; the default correlation implied by the
            copula's latent correlation; and how many coins the bar
            30 + log2(month) falls short over n monthly looks.

    python3 python/mortgage.py            # approx, regions, counts, drive
    python3 python/mortgage.py readings   # the comparison of readings
    python3 python/mortgage.py all
(needs numpy and scipy: the pixi "test" environment)
"""

import sys

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy.special import ndtri
from scipy.stats import binom, chi2, norm, poisson

P = 0.002                    # stated default probability per loan per month
THR = norm.ppf(P)
K = 20                       # regions
BAR = 30.0                   # pragmatic line
ORDINARY = 4.3               # |C| < 4.3 is L within 5%..95%
REPS = 1000                  # regions, counts, drive
REPS_READINGS = 200


# ---------------------------------------------------------------- luck helpers

def coin(r2, df):
    """Coin-luck of a combined radius: log2(L / (1 - L)), each tail in logs."""
    return (chi2.logcdf(r2, df) - chi2.logsf(r2, df)) / np.log(2)


def radius2(L, U):
    """R^2 of the 1-d normal outcome with luck L (U = 1 - L), from the small tail."""
    L, U = np.asarray(L, float), np.clip(U, 1e-300, 1.0)
    return np.where(L < 0.5, ndtri(0.5 + L / 2) ** 2, ndtri(U / 2) ** 2)


def luck_table(logpm):
    """Exact luck of every outcome of a discrete distribution.

    Returns more, less, same: the probability of outcomes more probable, less
    probable, and exactly as probable (each summed from its own end), so
    L = more + same / 2 and U = 1 - L = less + same / 2.
    """
    pm = np.exp(logpm)
    vals, inv = np.unique(np.round(logpm, 9), return_inverse=True)  # ascending probability
    mass = np.bincount(inv, weights=pm)
    less = np.concatenate([[0.0], np.cumsum(mass)[:-1]])
    more = np.concatenate([np.cumsum(mass[::-1])[::-1][1:], [0.0]])
    return more[inv], less[inv], mass[inv]


def r2_table(logpm):
    more, less, same = luck_table(logpm)
    return radius2(more + same / 2, less + same / 2)


def r2_random(tab, d, rng):
    """R^2 with ties broken at random (Luck, proofs, randomized luck)."""
    more, less, same = tab
    v = rng.uniform(size=d.shape)
    return radius2(more[d] + v * same[d], less[d] + (1 - v) * same[d])


def score_table(pm):
    """Signed normal score of each count: the deviate of its mid-rank under pm,
    then centred and scaled so its mean is 0 and variance 1 under pm."""
    lo = np.concatenate([[0.0], np.cumsum(pm)[:-1]]) + pm / 2
    hi = np.concatenate([np.cumsum(pm[::-1])[::-1][1:], [0.0]]) + pm / 2
    z = np.where(lo < 0.5, ndtri(np.clip(lo, 1e-300, 1)), -ndtri(np.clip(hi, 1e-300, 1)))
    w = pm / pm.sum()
    mean = np.sum(w * z)
    sd = np.sqrt(np.sum(w * (z - mean) ** 2))
    return (z - mean) / sd, mean, sd


def crossing(c, bar=BAR):
    """First month (1-based) with |C| > bar + log2(month), per row; 0 = never."""
    t = np.arange(1, c.shape[-1] + 1)
    hit = np.abs(c) > bar + np.log2(t)
    return np.where(hit.any(axis=-1), hit.argmax(axis=-1) + 1, 0)


def predicted(mean_per_month, df_per_month, bar=BAR, tmax=5000):
    """Month at which the EXPECTED sum crosses the bar; None if not by tmax."""
    t = np.arange(1, tmax + 1)
    m = crossing(coin(mean_per_month * t, df_per_month * t)[None, :], bar)[0]
    return int(m) if m else None


def fmt_cross(c, bar=BAR):
    """Median crossing month, how many runs cross, and how many of those cross
    on the too-typical side (C < 0)."""
    months = crossing(c, bar)
    hit = months > 0
    if not hit.any():
        return "never"
    low = int(np.sum(c[hit, months[hit] - 1] < 0))
    return f"{int(np.median(months[hit]))} mo, {hit.sum()}/{len(c)} ({low} too typical)"


def fmt_c(x):
    """chi2.logcdf underflows below C of about -1000; say so instead of -inf."""
    return "  <-1000" if np.isneginf(x) else f"{x:+8.1f}"


# ----------------------------------------------------- regions: factor observed

def common_contrast(z):
    """Per month: whole, common and contrast sums of squares of K scores."""
    mean = z.mean(axis=-1)
    return (np.sum(z ** 2, axis=-1), K * mean ** 2,
            np.sum((z - mean[..., None]) ** 2, axis=-1))


def factors(a, national, T, reps, rng):
    """Regional factors, shape (reps, T, K), with national share a."""
    if national == "moves":
        N = rng.normal(size=(reps, T))
    else:
        N = np.full((reps, T), {"quiet": 0.0, "boom": -1.0}[national])
    return np.sqrt(a) * N[:, :, None] + np.sqrt(1 - a) * rng.normal(size=(reps, T, K))


def report_readings(sums, T, expected=None, extra=1.0):
    """sums: name -> (per-month sums (reps, T), d.f. per month).  extra: coins
    paid for judging more than one reading (two readings, one coin)."""
    t = np.arange(1, T + 1)
    for name, (s, df) in sums.items():
        c = coin(np.cumsum(s, axis=1), df * t)
        line = (f"    {name:9s} d_f/mo {df:3d}  median C at 12, 60, {T} mo: "
                f"{fmt_c(np.median(c[:, 11]))} {fmt_c(np.median(c[:, 59]))} {fmt_c(np.median(c[:, -1]))}"
                f"  |C|<{ORDINARY} at {T}: {100 * np.mean(np.abs(c[:, -1]) < ORDINARY):3.0f}%"
                f"  crosses {BAR + extra:g}: {fmt_cross(c, BAR + extra)}; {100 + extra:g}: {fmt_cross(c, 100.0 + extra)}")
        if expected is not None:
            line += (f"  [predicted: {predicted(expected[name], df, BAR + extra)},"
                     f" {predicted(expected[name], df, 100.0 + extra)}]")
        print(line)


def regions(T=120):
    print(f"\n== regions: K={K} factors observed, {T} months, {REPS} runs each ==")
    print("   claim fails if: a=0 does not read ordinary; whole sees a>0 with the national")
    print("   factor moving; common/contrast do not cross near their predicted months.")
    for i, a in enumerate((0.0, 0.1, 0.3, 0.5)):
        for j, national in enumerate(("moves", "quiet", "boom")):
            if a == 0 and national != "moves":
                continue
            rng = np.random.default_rng([1, i, j])
            whole, com, con = common_contrast(factors(a, national, T, REPS, rng))
            n2 = 0.0 if national == "quiet" else 1.0          # E[N^2]
            expected = {"whole": K * (1 - a + a * n2), "common": 1 - a + K * a * n2,
                        "contrast": (K - 1) * (1 - a)}
            print(f"  a = {a}, national factor {national}")
            report_readings({"whole": (whole, K), "common": (com, 1), "contrast": (con, K - 1)},
                            T, expected)


# ------------------------------------------------- counts: the binomial layer

def priced_counts(n, w):
    """The priced distribution of one region's monthly count: binomial given the
    regional factor, mixed over a standard normal factor.  Returns the score of
    every count and s, the squared correlation of score and factor."""
    grid = np.linspace(-8.5, 8.5, 3401)
    wt = norm.pdf(grid)
    wt /= wt.sum()
    pk = norm.cdf((THR - np.sqrt(w) * grid) / np.sqrt(1 - w))
    dmax = int(binom.isf(1e-13, n, pk[0])) + 1
    cond = binom.pmf(np.arange(dmax + 1)[None, :], n, pk[:, None])    # (grid, count)
    pm = wt @ cond
    z, mean, sd = score_table(pm)
    ezm = cond @ z                                                    # E[score | factor]
    s = float(np.sum(wt * grid * ezm)) ** 2
    return z, s, dict(mean=float(pm @ np.arange(dmax + 1)), raw_mean=mean, raw_sd=sd,
                      max_same=float(pm.max()), pm=pm)


def count_scores(M, n, w, z, rng):
    pk = norm.cdf((THR - np.sqrt(w) * M) / np.sqrt(1 - w))
    return z[np.minimum(rng.binomial(n, pk), len(z) - 1)]


COUNT_CASES = ((5_000, 0.02), (50_000, 0.02))     # loans per region, priced within-region correlation


def counts(T=120):
    print(f"\n== counts: K={K} regions, factor seen only through binomial counts, "
          f"{T} months, {REPS} runs each ==")
    print("   claim fails if: a=0 does not read ordinary; the dilution s does not predict")
    print("   the crossing months (a acts as s*a).")
    for c, (n, w) in enumerate(COUNT_CASES):
        z, s, info = priced_counts(n, w)
        print(f"  {n} loans a region, within-region correlation w={w}: mean count {info['mean']:.1f};"
              f" largest tie {info['max_same']:.4f};")
        print(f"    mid-rank scores before scaling: mean {info['raw_mean']:+.5f}, sd {info['raw_sd']:.5f};"
              f" s = corr(score, factor)^2 = {s:.3f}")
        for i, a in enumerate((0.0, 0.1, 0.3, 0.5)):
            for j, national in enumerate(("moves", "quiet")):
                if a == 0 and national != "moves":
                    continue
                rng = np.random.default_rng([2, c, i, j])
                sc = count_scores(factors(a, national, T, REPS, rng), n, w, z, rng)
                _, com, con = common_contrast(sc)
                ae, n2 = s * a, (0.0 if national == "quiet" else 1.0)
                expected = {"common": 1 - ae + K * ae * n2, "contrast": (K - 1) * (1 - ae)}
                print(f"  a = {a} (acts as {ae:.3f}), national factor {national};"
                      f" mean contrast per d.f. {con.mean() / (K - 1):.4f} (predicted {1 - ae:.4f})")
                report_readings({"common": (com, 1), "contrast": (con, K - 1)}, T, expected)


# ------------------------------------- approx: what is exact and what is not

def score_correlation(a, n, w, z, nodes=200):
    """Correlation of two regions' scores when their factors share a: the scores
    have variance 1, so it is E[h(N)^2] with h(N) = E[score | national N]."""
    x, wt = hermegauss(nodes)
    wt = wt / wt.sum()
    m = np.sqrt(a) * x[:, None] + np.sqrt(1 - a) * x[None, :]        # (N, e)
    pk = norm.cdf((THR - np.sqrt(w) * m.ravel()) / np.sqrt(1 - w))
    g = binom.pmf(np.arange(len(z))[None, :], n, pk[:, None]) @ z     # E[score | factor]
    h = g.reshape(nodes, nodes) @ wt
    return float(wt @ h ** 2)


def default_correlation(rho, nodes=200):
    """Correlation of two loans' default indicators in a month, when their
    latent normals have correlation rho and each defaults with probability P."""
    x, wt = hermegauss(nodes)
    wt = wt / wt.sum()
    pt = norm.cdf((THR - np.sqrt(rho) * x) / np.sqrt(1 - rho))
    return float((wt @ pt ** 2 - (wt @ pt) ** 2) / (P * (1 - P)))


def approx():
    print("\n== approx: exact calculations, no simulation ==")
    print("   scores have mean 0 and variance 1 but are not normal, so common and contrast")
    print("   are only approximately chi-square; a share a acts only approximately as s*a.")
    for n, w in COUNT_CASES:
        z, s, info = priced_counts(n, w)
        pm = info["pm"]
        m4 = float(pm @ z ** 4)
        # iid scores, variance 1, fourth moment m4:
        # Var(K mean^2) = 2 + (m4 - 3)/K;  Var(sum (z - mean)^2) = (K-1)^2 m4/K - (K-1)(K-3)/K
        vcom = 2 + (m4 - 3) / K
        vcon = (K - 1) ** 2 * m4 / K - (K - 1) * (K - 3) / K
        print(f"  {n} loans a region: E[z^2] = {float(pm @ z ** 2):.6f}, E[z^4] = {m4:.5f} (normal: 3);")
        print(f"    monthly variance: common {vcom:.4f} (chi2_1: 2), contrast {vcon:.3f}"
              f" (chi2_{K - 1}: {2 * (K - 1)}; {100 * (vcon / (2 * (K - 1)) - 1):+.1f}%)")
        for a in (0.3, 0.5):
            r = score_correlation(a, n, w, z)
            print(f"    a = {a}: score correlation {r:.5f}, s*a = {s * a:.5f}"
                  f" (s = {s:.5f}; {100 * (r / (s * a) - 1):+.2f}%)")
    for rho in (0.002, 0.01):
        print(f"  copula latent correlation rho = {rho}, P = {P}:"
              f" default-indicator correlation {default_correlation(rho):.3e}")
    for looks in (36, 120):
        h = np.sum(1 / np.arange(1, looks + 1))
        print(f"  bar 30 + log2(month) over {looks} monthly looks: harmonic sum {h:.3f},"
              f" short by at most log2 = {np.log2(h):.2f} coins")


# ---------------------------------------------------------------------- drive

GRID = np.round(np.arange(0.0, 0.951, 0.01), 2)


def drive_fit(com, con, T):
    """com, con: (reps,) sums over T months.  Returns best a', band lo, hi (nan if none)."""
    cc = coin(com[:, None] / (1 + GRID * (K - 1)), T)
    ck = coin(con[:, None] / (1 - GRID), (K - 1) * T)
    worst = np.maximum(np.abs(cc), np.abs(ck))
    ok = worst < ORDINARY
    lo = np.where(ok.any(axis=1), GRID[ok.argmax(axis=1)], np.nan)
    hi = np.where(ok.any(axis=1), GRID[ok.shape[1] - 1 - ok[:, ::-1].argmax(axis=1)], np.nan)
    return GRID[worst.argmin(axis=1)], lo, hi


def drive(a_true=0.3, T_next=60):
    print(f"\n== drive: truth a={a_true}, K={K}, {REPS} runs each; band = every a' with both "
          f"|C| < {ORDINARY}; then read on the next {T_next} months ==")
    print("   claim fails if: with the national factor moving the band misses the truth far more")
    print("   often than a 90%-and-90% band should, or the fitted a' reads extraordinary on new")
    print("   months; or if, in a quiet market, some a' does leave both readings ordinary.")
    cases = [("factor observed", None)] + [(f"{n} loans a region", (n, w)) for n, w in COUNT_CASES]
    for c, (label, case) in enumerate(cases):
        if case is None:
            z, s = None, 1.0
        else:
            z, s, _ = priced_counts(*case)
        print(f"  {label}: estimates and bands are a'/s with s = {s:.3f}")
        for j, national in enumerate(("moves", "quiet")):
            for T in (6, 12, 36, 60):
                rng = np.random.default_rng([3, c, j, T])
                M = factors(a_true, national, T + T_next, REPS, rng)
                x = M if case is None else count_scores(M, *case, z, rng)
                _, com, con = common_contrast(x)
                best, lo, hi = drive_fit(com[:, :T].sum(axis=1), con[:, :T].sum(axis=1), T)
                has = ~np.isnan(lo)
                inside = (lo[has] <= s * a_true) & (s * a_true <= hi[has])
                # what each reading alone asks for: the a' that puts its C at 0
                a_com = np.clip((com[:, :T].sum(axis=1) / chi2.median(T) - 1) / (K - 1), 0, None)
                a_con = 1 - con[:, :T].sum(axis=1) / chi2.median((K - 1) * T)
                c1 = coin(com[:, T:].sum(axis=1) / (1 + best * (K - 1)), T_next)
                c2 = coin(con[:, T:].sum(axis=1) / (1 - best), (K - 1) * T_next)
                line = (f"    national {national:5s} T={T:2d}: best a' median {np.median(best) / s:.2f}"
                        f" (common alone {np.median(a_com) / s:.2f}, contrast alone {np.median(a_con) / s:.2f});"
                        f" band in {100 * has.mean():3.0f}% of runs")
                if has.any():
                    line += (f", median [{np.median(lo[has]) / s:.2f}, {np.median(hi[has]) / s:.2f}],"
                             f" holds truth in {100 * inside.mean():.0f}% of those")
                line += (f"; next {T_next} mo at best a': median C common {np.median(c1):+.1f},"
                         f" contrast {np.median(c2):+.1f}, both ordinary {100 * np.mean((np.abs(c1) < ORDINARY) & (np.abs(c2) < ORDINARY)):.0f}%,"
                         f" either past 30: {100 * np.mean((np.abs(c1) > 30) | (np.abs(c2) > 30)):.0f}%")
                print(line)


# ------------------------------------------------------------------- readings

NL, GROUP, REGION, TR = 100_000, 100, 5_000, 36
NG, WEEKS, DAYS = NL // GROUP, 4, 28          # a month is 4 weeks of 7 days here
RATE = NL * P                                 # pool defaults per month under the model
JMAX = 8


def events(kind, par, rng):
    """Default times (months, sorted) and the group of each, over TR months."""
    if kind == "contagion":
        # immigrants at rate (1-b) RATE; each default has Poisson(b) children in its
        # own group within 7 days.  Started a month early so month 0 is in steady state.
        n = rng.poisson(RATE * (1 - par) * (TR + 1))
        t, g = rng.uniform(-1, TR, n), rng.integers(0, NG, n)
        ts, gs = [t], [g]
        while len(t):
            kids = rng.poisson(par, len(t))
            t = np.repeat(t, kids) + rng.uniform(0, 7 / DAYS, kids.sum())
            g = np.repeat(g, kids)
            ts.append(t)
            gs.append(g)
        t, g = np.concatenate(ts), np.concatenate(gs)
        keep = (t >= 0) & (t < TR)
        t, g = t[keep], g[keep]
    else:
        # "factor": the month's rate is RATE * p_t / P, p_t from the Gaussian copula
        # with latent correlation par (not the correlation between defaults)
        mult = norm.cdf((THR - np.sqrt(par) * rng.normal(size=TR)) / np.sqrt(1 - par)) / P
        n = rng.poisson(RATE * mult)
        t = np.repeat(np.arange(TR), n) + rng.uniform(size=n.sum())
        g = rng.integers(0, NG, n.sum())
    order = np.argsort(t)
    return t[order], g[order]


def reading_tables():
    k = np.arange(4000)
    tabs = {}
    tabs["loan"] = luck_table(poisson.logpmf(np.arange(JMAX + 1), P))
    tabs["group"] = luck_table(poisson.logpmf(np.arange(60), GROUP * P))
    tabs["region"] = luck_table(poisson.logpmf(np.arange(400), REGION * P))
    tabs["pool"] = luck_table(poisson.logpmf(k, RATE))
    two_week = poisson.sf(1, GROUP * P / WEEKS)          # P(2+ in a group-week)
    two_day = poisson.sf(1, GROUP * P / DAYS)
    two_big = poisson.sf(1, 10 * GROUP * P / WEEKS)      # groups of 1,000
    tabs["pairs/week"] = luck_table(binom.logpmf(np.arange(NG * WEEKS + 1), NG * WEEKS, two_week))
    tabs["pairs/day"] = luck_table(binom.logpmf(np.arange(NG * DAYS + 1), NG * DAYS, two_day))
    tabs["pairs/week, 1000s"] = luck_table(binom.logpmf(np.arange(NG // 10 * WEEKS + 1), NG // 10 * WEEKS, two_big))
    tabs["pairs by group"] = luck_table(binom.logpmf(np.arange(WEEKS + 1), WEEKS, two_week))
    tabs["score"] = score_table(poisson.pmf(np.arange(400), REGION * P))
    tabs["rates"] = dict(two_week=two_week, two_day=two_day, two_big=two_big)
    return tabs


def tab_r2(tab):
    more, less, same = tab
    return radius2(more + same / 2, less + same / 2)


def read_all(t, g, tabs, rng):
    """Every reading of one run: name -> (R^2 per month, d.f. per month)."""
    out = {}
    month = t.astype(int)
    T = TR

    def grid_counts(cell, ncell, slot, nslot):
        return np.bincount(cell * nslot + slot, minlength=ncell * nslot).reshape(ncell, nslot)

    # single loans: the luck of each loan's own count for the month
    loan = g * GROUP + rng.integers(0, GROUP, len(g))
    r_def, r_rnd = np.zeros(T), np.zeros(T)
    lr2 = tab_r2(tabs["loan"])
    for m in range(T):
        d = np.minimum(np.bincount(loan[month == m], minlength=NL), JMAX)
        r_def[m] = lr2[d].sum()
        r_rnd[m] = r2_random(tabs["loan"], d, rng).sum()
    out["loans, as defined"] = (r_def, np.full(T, NL))
    out["loans, random ties"] = (r_rnd, np.full(T, NL))

    # groups of 100, regions of 5,000, the pool: monthly counts
    cg = grid_counts(g, NG, month, T)
    out["groups, as defined"] = (tab_r2(tabs["group"])[np.minimum(cg, 59)].sum(axis=0), np.full(T, NG))
    out["groups, random ties"] = (r2_random(tabs["group"], np.minimum(cg, 59), rng).sum(axis=0), np.full(T, NG))
    cr = cg.reshape(K, NG // K, T).sum(axis=1)
    out["regions"] = (tab_r2(tabs["region"])[np.minimum(cr, 399)].sum(axis=0), np.full(T, K))
    out["pool count"] = (tab_r2(tabs["pool"])[np.minimum(cg.sum(axis=0), 3999)], np.ones(T))

    # regional scores: common and contrast
    z = tabs["score"][0][np.minimum(cr, 399)].T              # (T, K)
    _, com, con = common_contrast(z)
    out["common"] = (com, np.ones(T))
    out["contrast"] = (con, np.full(T, K - 1))

    # coincidences: group-weeks (or group-days) with two or more defaults
    wk = grid_counts(g, NG, (t * WEEKS).astype(int), T * WEEKS).reshape(NG, T, WEEKS) >= 2
    out["pairs/week"] = (tab_r2(tabs["pairs/week"])[wk.sum(axis=(0, 2))], np.ones(T))
    out["pairs by group"] = (tab_r2(tabs["pairs by group"])[wk.sum(axis=2)].sum(axis=0), np.full(T, NG))
    dy = grid_counts(g, NG, (t * DAYS).astype(int), T * DAYS).reshape(NG, T, DAYS) >= 2
    out["pairs/day"] = (tab_r2(tabs["pairs/day"])[dy.sum(axis=(0, 2))], np.ones(T))
    bg = grid_counts(g // 10, NG // 10, (t * WEEKS).astype(int), T * WEEKS).reshape(NG // 10, T, WEEKS) >= 2
    out["pairs/week, 1000s"] = (tab_r2(tabs["pairs/week, 1000s"])[bg.sum(axis=(0, 2))], np.ones(T))

    # gaps between successive defaults in the pool: exponential under the model
    gap = np.diff(np.concatenate([[0.0], t]))
    Lg = -np.expm1(-RATE * gap)
    out["gaps"] = (np.bincount(month, weights=radius2(Lg, np.exp(-RATE * gap)), minlength=T),
                   np.bincount(month, minlength=T))
    # the month's gap lucks should be uniform: ten equal bins, multinomial reading
    h = grid_counts(month, T, np.minimum((Lg * 10).astype(int), 9), 10)
    e = h.sum(axis=1, keepdims=True) / 10
    out["gap histogram"] = (np.sum((h - e) ** 2 / e, axis=1), np.full(T, 9))
    return out


READING_CASES = (("factor", 0.0), ("factor", 0.0005), ("factor", 0.002), ("factor", 0.01),
                 ("contagion", 0.02), ("contagion", 0.05), ("contagion", 0.2))


def readings():
    tabs = reading_tables()
    r = tabs["rates"]
    print(f"\n== readings: {NL} loans, {NG} groups of {GROUP}, {K} regions of {REGION}; P={P} a month; "
          f"{TR} months, {REPS_READINGS} runs each ==")
    print("   claim fails if: a recommended reading does not read ordinary under the model (rho = 0);")
    print("   single loans or coincidences see the national factor as fast as the pooled count.")
    print(f"   under the model: P(2+ in a group-week) = {r['two_week']:.3e}, expected {NG * WEEKS * r['two_week']:.2f} a month;"
          f" group-day {r['two_day']:.3e}, expected {NG * DAYS * r['two_day']:.2f};"
          f" group of 1,000, week {r['two_big']:.3e}, expected {NG // 10 * WEEKS * r['two_big']:.2f}")
    for name in ("loan", "group", "region", "pool", "pairs/week", "pairs/day", "pairs/week, 1000s", "pairs by group"):
        print(f"   max|omega| {name:18s} {tabs[name][2].max():.4f}")
    print(f"   regional scores before scaling: mean {tabs['score'][1]:+.5f}, sd {tabs['score'][2]:.5f}")
    for c, (kind, par) in enumerate(READING_CASES):
        runs = []
        for seed in range(REPS_READINGS):
            rng = np.random.default_rng([4, c, seed])
            t, g = events(kind, par, rng)
            runs.append((len(t), read_all(t, g, tabs, rng)))
        label = {"factor": "national factor, latent correlation rho", "contagion": "contagion, b"}[kind]
        print(f"  {label} = {par}" + ("  (the model)" if par == 0 else "")
              + f"; mean defaults a month {np.mean([n for n, _ in runs]) / TR:.1f}")
        for name in runs[0][1]:
            s = np.array([np.cumsum(rd[name][0]) for _, rd in runs])
            df = np.array([np.cumsum(rd[name][1]) for _, rd in runs])
            cc = coin(s, df)
            print(f"    {name:20s} d_f/mo {np.median(df[:, -1]) / TR:9.1f}  median C at 1, 12, 36 mo: "
                  f"{fmt_c(np.median(cc[:, 0]))} {fmt_c(np.median(cc[:, 11]))} {fmt_c(np.median(cc[:, 35]))}"
                  f"  |C|<{ORDINARY} at 36: {100 * np.mean(np.abs(cc[:, -1]) < ORDINARY):3.0f}%"
                  f"  crosses 30: {fmt_cross(cc)}")


SCENARIOS = {"approx": approx, "regions": regions, "counts": counts, "drive": drive,
             "readings": readings}

if __name__ == "__main__":
    names = sys.argv[1:] or ["approx", "regions", "counts", "drive"]
    if names == ["all"]:
        names = list(SCENARIOS)
    for name in names:
        SCENARIOS[name]()
