"""Numbers for chapter 06: measurements.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch06.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402


def one_in(L):
    """The left over, as the N of "one in N"."""
    return ladder(L)[0]


def doublings(L):
    """The ladder's count of doublings, for asserting "past five heads" and the like."""
    return ladder(L)[1]


print("-- 6. measurements: minutes for the class to settle after recess")
# eight weeks of school days, to the whole minute: {minutes: days}
tally = {3: 3, 4: 7, 5: 9, 6: 8, 7: 5, 8: 3, 9: 2, 10: 1, 11: 1, 12: 1}
past = np.repeat(list(tally), list(tally.values()))
past = np.random.default_rng(6).permutation(past)  # the order they sit in column A; it does not matter
n = len(past)
middle, spread = past.mean(), past.std(ddof=1)
print(f"{n} past days: on average {middle:.2f} minutes, spread {spread:.2f}; shortest {past.min()}, longest {past.max()}")
assert n == 40 and round(middle) == 6 and round(spread) == 2  # "about 6, give or take 2"
M, S = 6, 2
within1 = ((past >= M - S) & (past <= M + S)).sum()
within2 = ((past >= M - 2 * S) & (past <= M + 2 * S)).sum()
print(f"days from {M - S} to {M + S} minutes: {within1} of {n}; from {M - 2 * S} to {M + 2 * S}: {within2} of {n}")
print(f"the bell curve says: within one spread {2 * stats.norm.cdf(1) - 1:.2f}, within two {2 * stats.norm.cdf(2) - 1:.3f}")
assert within1 == 32 and within2 == 38


def bell(x, middle=M, spread=S):
    """The share of the bell curve between x and its mirror image across the middle."""
    return 2 * abs(stats.norm.cdf((x - middle) / spread) - 0.5)


B = {x: show(f"bell: settled in {x} minutes", bell(x)) for x in (5, 10, 2, 12)}
assert np.isclose(B[10], B[2])  # "ten minutes and two minutes read the same"
print(f"a day as far out as ten minutes, either side: one school day in {one_in(B[10]):.0f}")

print("-- the middle and spread come from past days, not this one: a new teacher with one week")
week = np.array([5, 6, 7, 4, 8])
before = show(f"ten, read on the five days before (middle {week.mean():.1f}, spread {week.std(ddof=1):.2f})",
              bell(10, week.mean(), week.std(ddof=1)))
six = np.append(week, 10)
after = show(f"ten, with ten itself in the column (middle {six.mean():.2f}, spread {six.std(ddof=1):.2f})",
             bell(10, six.mean(), six.std(ddof=1)))
assert doublings(before) > 6 and doublings(after) < 3.35  # six heads become three

print("-- not a bell: count the past days instead (the list of chapter 3)")
days = np.zeros(16)
for minutes, count in tally.items():
    days[minutes] = count
print("minutes:", list(tally), " days:", list(tally.values()))
assert days.argmax() == 5 and (past <= 2).sum() == 0 and (past >= 10).sum() == 3
print(f"days of 10 minutes or more: {(past >= 10).sum()} of {n}; days of 2 minutes or less: {(past <= 2).sum()}")
T = {x: show(f"count: settled in {x} minutes ({int(days[x])} of {n} days)", luck(days / n, x)) for x in (5, 3, 8, 10, 12)}
assert days[3] == days[8] and np.isclose(T[3], T[8])  # 8 minutes mirrors 3: two short of the top, three long
assert doublings(B[12]) > 8 and doublings(T[12]) < 5.35  # the bell: eight or nine heads; the count: five
more_days, same_days = days[days > days[10]].sum(), days[days == days[10]].sum()
print(f"more common than a 10-minute day: {more_days:.0f} days; as common (10, 11, 12): {same_days:.0f} days, half {same_days / 2}; "
      f"luck {more_days + same_days / 2} of {n}")
assert more_days == 37 and same_days == 3 and np.isclose((more_days + same_days / 2) / n, T[10])
show(f"count: the most {n} days can say (a value seen once, alone)", 1 - 0.5 / n)
print(f"the bell's 12-minute day: one school day in {one_in(B[12]):.0f}, about {one_in(B[12]) / 180:.1f} school years of 180 days")

print("-- a lab's reference range: the middle 95% of healthy people")
show("edge of a 95% reference range", 0.95)
print(f"twenty tests on a healthy person, at least one outside its range: {1 - 0.95**20:.2f}")

assert abs(bell(M + 2 * S) - 0.95) < 0.005  # the edges of a 95% range are about two spreads from the middle
print("-- for the exercises (the text gives no answers)")
for x in (9, 1, 7):
    show(f"bell, middle 6 spread 2: {x} minutes", bell(x))
show("a range of 70 to 100 (middle 85, spread 7.5): a result of 105", bell(105, 85, 7.5))

print("-- the spreadsheet")
if shutil.which("soffice"):
    side = {1: ["middle", "=AVERAGE(A2:A41)"], 2: ["spread", "=STDEV.S(A2:A41)"], 3: ["today", 10],
            4: ["luck", "=2*ABS(NORM.DIST(G3,6,2,TRUE)-0.5)"], 5: ["one in", "=1/MIN(G4,1-G4)"]}
    rows = [["minutes", "", "minutes", "days", "luck", "", ""]]
    rows[0][5:] = side[1]
    for r in range(2, 42):
        row = [int(past[r - 2]), "", "", "", ""]
        if r <= 14:  # the tally: 1 to 13 minutes
            row[2:5] = [r - 1, f"=COUNTIF(A$2:A$41,C{r})",
                        f"=(SUMPRODUCT((D$2:D$14>D{r})*D$2:D$14)+0.5*SUMPRODUCT((D$2:D$14=D{r})*D$2:D$14))/40"]
        rows.append(row + side.get(r, ["", ""]))
    got = calc(rows)
    g = [float(got[r - 1][6]) for r in range(1, 6)]
    print(f"  AVERAGE {g[0]:.3f}, STDEV.S {g[1]:.3f}; ten minutes: luck {g[3]:.3f}, one in {g[4]:.1f}")
    assert np.isclose(g[0], middle) and np.isclose(g[1], spread)
    assert np.isclose(g[3], B[10]) and np.isclose(g[4], one_in(B[10]))
    for r in range(2, 15):
        x = r - 1
        assert int(got[r - 1][3]) == days[x], (x, got[r - 1])
        if days[x] > 0:
            assert np.isclose(float(got[r - 1][4]), luck(days / n, x)), (x, got[r - 1])
    print("  the tally (COUNTIF) and its luck column agree with the script for every length seen")
    for x in (5, 3, 8, 10, 12):
        print(f"  row {x + 1}: {x} minutes: {got[x][3]} days, luck {float(got[x][4]):.4f}")
    print(f"  row 3: 2 minutes, never seen: {got[2][3]} days, luck {float(got[2][4]):.4f}")
    assert float(got[2][4]) == 1
else:
    print("soffice is not on the PATH: the spreadsheet formulas were NOT tried")
