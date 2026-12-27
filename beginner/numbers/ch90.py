"""Numbers for chapter 90: the appendix on reading a paper.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch90.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402


def cells(formulas):
    """Try the book's formulas in the spreadsheet, all in one call; None when soffice is absent."""
    if not shutil.which("soffice"):
        print("sheet: soffice is not on the PATH, spreadsheet formulas not tried")
        return None
    return calc(formulas)


print("-- appendix: reading a paper")
print("two-sided p: the luck is 1 - p")
for p in (0.05, 0.01, 0.001):
    show(f"two-sided p = {p}", 1 - p)
print("one-sided p, result on the side the paper named: double it first")
for p in (0.05, 0.01, 0.001):
    show(f"one-sided p = {p}", 1 - 2 * p)
    # one-sided is exactly one coin fewer
    assert abs(ladder(1 - p)[1] - ladder(1 - 2 * p)[1] - 1) < 1e-9
assert ladder(0.95)[2] == "four heads" and ladder(0.90)[2] == "three heads"

print("-- a measurement on a bell curve: the two-sided p-value is exactly what is left over from the luck")
for x in (10, 2, 7.3, 6.1, 13):
    z = (x - 6) / 2
    L = 2 * abs(stats.norm.cdf(z) - 0.5)  # chapter 6
    p_two = 2 * stats.norm.sf(abs(z))  # the textbook two-sided p-value of a z-test
    p_up = stats.norm.sf(z)  # one-sided, the paper said "higher"
    assert abs(p_two - (1 - L)) < 1e-12
    assert abs(p_two - 2 * min(p_up, 1 - p_up)) < 1e-12  # doubling the one-sided value on its own side
    print(f"x = {x:4}: luck {L:.4f}, two-sided p {p_two:.4f}, one-sided (higher) p {p_up:.4f}")
print("   the same with a t-test on eight invented settling times against a middle of 6")
times = np.array([7.5, 6.0, 9.0, 8.5, 5.5, 7.0, 10.0, 6.5])
t = stats.ttest_1samp(times, 6)
Lt = 2 * abs(stats.t.cdf(t.statistic, len(times) - 1) - 0.5)
assert abs(t.pvalue - (1 - Lt)) < 1e-12
up = stats.ttest_1samp(times, 6, alternative="greater").pvalue
down = stats.ttest_1samp(times, 6, alternative="less").pvalue
assert abs(2 * up - t.pvalue) < 1e-12 and abs(up + down - 1) < 1e-12
show(f"t = {t.statistic:.2f}, two-sided p = {t.pvalue:.4f}", 1 - t.pvalue)
show(f"   one-sided the right way, p = {up:.4f}, doubled", 1 - 2 * up)
print(f"   one-sided the wrong way, p = {down:.4f}")

print("-- the tidy side: a p-value near 1")
for p in (0.97, 0.99, 0.999):
    show(f"two-sided p = {p}", 1 - p)
assert ladder(1 - 0.97)[2] == "five tails"

print("-- counts: the p-value takes all of what was equally likely, luck takes half")
worst = 0.0
for n, q in ((20, 0.7), (10, 0.25), (40, 0.3), (30, 0.5), (12, 0.5)):
    pmf = stats.binom.pmf(np.arange(n + 1), n, q)
    for k in range(n + 1):
        L = luck(pmf, k)
        p = stats.binomtest(k, n, q).pvalue  # two-sided: everything no more likely than what was seen
        tie = pmf[np.isclose(pmf, pmf[k], rtol=1e-9, atol=0)].sum()
        assert abs(p - (1 - L + tie / 2)) < 1e-9
        assert 1 - L <= p + 1e-12 and p <= 2 * (1 - L) + 1e-12
        worst = max(worst, np.log2(p / (1 - L)))
print(f"over five lists of counts: 1 - luck <= p <= 2 (1 - luck); the most the paper reads short: {worst:.2f} coins")
assert worst <= 1 + 1e-6
pills = stats.binom.pmf(np.arange(21), 20, 0.7)
for k in (18, 20):
    L, p = luck(pills, k), stats.binomtest(k, 20, 0.7).pvalue
    show(f"{k} of 20 pills: luck", L)
    show(f"{k} of 20 pills: the paper's p = {p:.5f} (one in {1 / p:.0f})", 1 - p)

print("-- a whole table: the chi-square p-value is what is left over from the combining cell")
for zs in ((2.0, 1.5), (0.3, 0.2, 0.1), (2.5, -2.2, 1.0, 0.4)):
    Ls = [2 * abs(stats.norm.cdf(z) - 0.5) for z in zs]
    p = stats.chi2.sf(sum(z * z for z in zs), len(zs))
    assert abs(p - (1 - combine(Ls))) < 1e-12
    print(f"distances {zs}: combined luck {combine(Ls):.4f}, chi-square p {p:.4f}")

print("-- a 95% confidence interval: every middle under which the result reads short of 0.95")
x, s = 10.0, 2.0
lo, hi = stats.norm.interval(0.95, x, s)
for m in (lo, hi):
    assert abs(2 * abs(stats.norm.cdf((x - m) / s) - 0.5) - 0.95) < 1e-12
inside = [2 * abs(stats.norm.cdf((x - m) / s) - 0.5) for m in np.linspace(lo + 0.01, hi - 0.01, 50)]
outside = [2 * abs(stats.norm.cdf((x - m) / s) - 0.5) for m in (lo - 0.01, hi + 0.01, lo - 3, hi + 3)]
assert max(inside) < 0.95 < min(outside)
print(f"measured {x}, spread {s}: interval {lo:.2f} to {hi:.2f}; the luck at each end is 0.95")

print("-- twenty things looked at, each at the 0.05 line (chapter 7)")
print(f"at least one past the line with nothing going on: {1 - 0.95**20:.2f}; expected number: {20 * 0.05:.0f}")
print(f"how often a result past the 0.05 line comes when the expectation is right: one in {1 / 0.05:.0f}")

print("-- spreadsheet")
got = cells([[0.05, "=1/A1", "=1-A1", "=LOG(1/A1,2)", "=1/(2*A1)", "=LOG(1/(2*A1),2)"],
             [0.97, "=1-A2", "=1/MIN(B2,1-B2)", "", "", ""],
             [t.pvalue, "=1/A3", "", "", "", ""]])
if got:
    g = [[float(c) if c else None for c in row] for row in got]
    assert abs(g[0][1] - 20) < 1e-9 and abs(g[0][2] - 0.95) < 1e-12 and abs(g[0][3] - ladder(0.95)[1]) < 1e-9
    assert abs(g[0][4] - 10) < 1e-9 and abs(g[0][5] - ladder(0.90)[1]) < 1e-9
    assert abs(g[1][1] - 0.03) < 1e-12 and abs(g[1][2] - ladder(0.03)[0]) < 1e-9
    assert abs(g[2][1] - 1 / t.pvalue) < 1e-6
    print(f"sheet: p 0.05 is one in {g[0][1]:.0f}, luck {g[0][2]}, {g[0][3]:.2f} doublings; one-sided one in {g[0][4]:.0f}, {g[0][5]:.2f} doublings;"
          f" p 0.97 is luck {g[1][1]:.2f}, one in {g[1][2]:.1f}: agree")
