"""Numbers for chapter 08: too tidy.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch08.py"""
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


print("-- 8. too tidy: 40 stops a month, 3 in 10 of the town's drivers are minority")
stops = stats.binom.pmf(np.arange(41), 40, 0.3)
one = show("one month, exactly 12 of 40", luck(stops, 12))
print(f"an honest month lands on exactly 12: {stops[12]:.3f} (one in {1 / stops[12]:.1f}); within 9 to 15: {stops[9:16].sum():.2f}")
exact = show("twelve months, exactly 12 every time", combine([luck(stops, 12)] * 12))
near = [12, 12, 11, 12, 13, 12, 12, 12, 11, 12, 12, 13]
show("twelve months, never off by more than one", combine([luck(stops, k) for k in near]))
honest = [12, 9, 15, 11, 14, 8, 13, 12, 16, 10, 11, 13]
show(f"twelve months that scatter ({min(honest)} to {max(honest)})", combine([luck(stops, k) for k in honest]))
biased = [17, 15, 19, 16, 18, 14, 17, 16, 20, 15, 16, 18]
show("twelve months, stopping more (about 17)", combine([luck(stops, k) for k in biased]))
print(f"   those twelve months: {min(biased)} to {max(biased)}, on average {np.mean(biased):.1f}")
print(f"by chapter 2: one in {1 / stops[12]:.1f}, twelve times in a row, is {12 * np.log2(1 / stops[12]):.1f} doublings")
assert -np.log2(exact) > 30 and abs(12 * np.log2(1 / stops[12]) - 34) < 1

tabs = np.array([luck(stops, k) for k in range(41)])
years = np.random.default_rng(2).binomial(40, 0.3, size=(20000, 12))
Ct = coins(np.array([combine(tabs[row]) for row in years]))
print("20000 honest years: exact C at 5, 25, 50, 75, 95%:", np.round(np.percentile(Ct, [5, 25, 50, 75, 95]), 1))
print(f"   the tidiest honest year: {-Ct.min():.1f} tails; honest years past ten tails: {np.sum(Ct < -10)}; within five coins: {np.mean(np.abs(Ct) < 5):.3f}")
print(f"   honest years with every month from 11 to 13: {np.sum(np.all(np.abs(years - 12) <= 1, axis=1))}")
# honest years go past ten tails about one time in a thousand, as they should; none is anywhere near his 36
assert -Ct.min() < 20 and 10 <= np.sum(Ct < -10) <= 30


def side_of_line(near_side, far_side):
    """Counts close to a line, on its two sides, when an honest count is as likely on either."""
    n = near_side + far_side
    return luck(stats.binom.pmf(np.arange(n + 1), n, 0.5), near_side)


print("-- test scores: pass mark 60; papers within three marks of it")
fail3, pass3 = 4, 34  # 57 to 59, and 60 to 62
marks = show(f"{pass3} of {fail3 + pass3} at or above the mark, expecting half", side_of_line(pass3, fail3))
assert -np.log2(1 - marks) > 20

print("-- waiting times: target 30 minutes; waits logged within five minutes of it")
under, over = 41, 5  # 25 to 29 minutes, and 30 to 34
waits = show(f"{under} of {under + over} under the target, expecting half", side_of_line(under, over))
assert -np.log2(1 - waits) > 20
show("(honest: 25 of 46 under)", side_of_line(25, 21))

print("-- vital signs: breaths a minute, middle 18, spread 3, charted as a whole number")
edges = np.arange(61) - 0.5
breaths = np.diff(stats.norm.cdf(edges, 18, 3))  # the list for 0 to 59 breaths a minute
print(f"an honest count lands on exactly 18: {breaths[18]:.3f} (one in {1 / breaths[18]:.1f}); from 15 to 21: {breaths[15:22].sum():.2f}")
show("one round charted 18", luck(breaths, 18))
same = show("twelve rounds, 18 every time", combine([luck(breaths, 18)] * 12))
rounds = [18, 16, 21, 17, 19, 14, 18, 20, 22, 17, 15, 19]
show("twelve rounds that scatter (14 to 22)", combine([luck(breaths, k) for k in rounds]))
even = [18, 16, 20, 18, 20, 14, 18, 20, 22, 16, 16, 20]
show("twelve rounds, counted for half a minute and doubled", combine([luck(breaths, k) for k in even]))
assert -np.log2(same) > 30

print("-- the audit: 20 hand-washing checks a week, expecting 9 in 10 done")
audit = stats.binom.pmf(np.arange(21), 20, 0.9)
print(f"a perfect week: {audit[20]:.3f} (one in {1 / audit[20]:.1f}); checks missed in an honest week, on average: {20 * 0.1:.0f}")
show("one perfect week", luck(audit, 20))
quarter = stats.binom.pmf(np.arange(241), 240, 0.9)
perfect = show("twelve perfect weeks, read as 240 of 240", luck(quarter, 240))
print(f"   by chapter 2: 0.9 multiplied 240 times is one in {1 / 0.9**240:.3g}, {np.log2(1 / 0.9**240):.1f} doublings")
assert -np.log2(1 - perfect) > 30
print(f"   if the ward really does 99 in 100: 240 of 240 comes {0.99**240:.3f} of the time, one in {1 / 0.99**240:.0f}")
show("   ... 240 of 240 against 99 in 100", luck(stats.binom.pmf(np.arange(241), 240, 0.99), 240))
print(f"   expected misses in 240 at 9 in 10: {240 * 0.1:.0f}")

print("-- try it")
w1 = stops[11:14].sum()
print(f"an honest month lands from 11 to 13: {w1:.3f} (one in {1 / w1:.1f}); twelve in a row: one in {w1**-12:.3g}, {-12 * np.log2(w1):.1f} doublings")
print(f"exactly 18 breaths, twelve rounds in a row: one in {breaths[18]**-12:.3g}, {-12 * np.log2(breaths[18]):.1f} doublings")

print("-- spreadsheet")
k12, n1, n2 = 12, pass3 + fail3, under + over
rows = [["count", "list", "luck"]] + [[k, f"=ROUND(BINOM.DIST(A{k + 2},40,0.3,FALSE),12)", ""] for k in range(41)]
rows[1 + k12][2] = f"=SUMPRODUCT((B$2:B$42>B{k12 + 2})*B$2:B$42)+0.5*SUMPRODUCT((B$2:B$42=B{k12 + 2})*B$2:B$42)"
rows[1][3:] = [f"=CHISQ.DIST(12*CHISQ.INV(C{k12 + 2},1),12,TRUE)"]
rows[2][3:] = ["=1/BINOM.DIST(12,40,0.3,FALSE)", "=D3^12"]
rows[3][3:] = [f"=1/(2*BINOM.DIST(MIN({pass3},{n1}-{pass3}),{n1},0.5,TRUE)-BINOM.DIST({pass3},{n1},0.5,FALSE))"]
rows[4][3:] = [f"=1/(2*BINOM.DIST(MIN({under},{n2}-{under}),{n2},0.5,TRUE)-BINOM.DIST({under},{n2},0.5,FALSE))"]
rows[5][3:] = ["=1/0.9^240", "=1/0.99^240", "=NORM.DIST(18.5,18,3,TRUE)-NORM.DIST(17.5,18,3,TRUE)"]
# the twelve months "never off by more than one", one luck each in G2:G13, and the chapter 9 cell on them
for j, k in enumerate(near):
    rows[1 + j] += [""] * (6 - len(rows[1 + j])) + [float(luck(stops, k))]
rows[13] += [""] * (6 - len(rows[13])) + ["=CHISQ.DIST(SUMPRODUCT(CHISQ.INV(G2:G13,1)),12,TRUE)"]
got = cells(rows)
if got:
    f = lambda r, c: float(got[r - 1][c])
    assert abs(f(k12 + 2, 2) - one) < 1e-9
    assert abs(f(2, 3) / exact - 1) < 1e-6
    assert abs(f(3, 3) - 1 / stops[12]) < 1e-9 and abs(f(3, 4) * stops[12] ** 12 - 1) < 1e-9
    assert abs(f(4, 3) * (1 - marks) - 1) < 1e-6 and abs(f(5, 3) * (1 - waits) - 1) < 1e-6
    assert abs(f(6, 3) * 0.9**240 - 1) < 1e-9 and abs(f(6, 4) * 0.99**240 - 1) < 1e-9 and abs(f(6, 5) - breaths[18]) < 1e-9
    assert abs(f(14, 6) / combine([luck(stops, k) for k in near]) - 1) < 1e-6
    print(f"sheet: one month {f(k12 + 2, 2):.4f}; twelve the same {f(2, 3):.3g}; one in {f(3, 3):.1f}, twelve times one in {f(3, 4):.3g};"
          f" marks one in {f(4, 3):.3g}; waits one in {f(5, 3):.3g}; audit one in {f(6, 3):.3g} and one in {f(6, 4):.1f};"
          f" exactly 18 {f(6, 5):.3f}; twelve cells combined {f(14, 6):.3g}: agree")
