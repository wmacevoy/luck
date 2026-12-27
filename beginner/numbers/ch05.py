"""Numbers for chapter 05: rare events.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch05.py"""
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


print("-- 5. rare events: expect 4 calls a month to wait for a crew")
four = pois(4)
print("the list, a few rows:")
for k in (0, 3, 4, 9, 12):
    print(f"  {k:2d} calls: {four[k]:.4f}, one month in {1 / four[k]:.0f}")
assert np.isclose(four[3], four[4])  # three and four are equally likely: the reason for ROUND in the sheet
print(f"2 to 6 calls: {four[2:7].sum():.2f} of months")
assert 0.75 < four[2:7].sum() < 0.85  # "four months in five"
L = {k: show(f"{k} calls waited", luck(four, k)) for k in (4, 7, 9, 12)}
assert 5.65 < doublings(L[9]) < 6.35 and L[9] > 0.5  # "nine is six heads"
more = np.arange(400)[four > four[9] * (1 + 1e-9)]
print(f"more likely than 9: {more.min()} through {more.max()}; left over is 10 or more ({four[10:].sum():.4f}) "
      f"plus half of 9 ({four[9] / 2:.4f}) = {four[10:].sum() + four[9] / 2:.4f}")
assert more.min() == 0 and more.max() == 8
assert np.isclose(1 - L[9], four[10:].sum() + four[9] / 2)
nine_or_more = stats.poisson.sf(8, 4)
print(f"9 or more: one month in {1 / nine_or_more:.0f}, once in {1 / nine_or_more / 12:.1f} years")
assert 3.5 < 1 / nine_or_more / 12 < 4.5  # "about once in four years"

print("-- when the list fits: many chances, each one unlikely")
for n, p in ((400, 0.01), (4000, 0.001), (40, 0.1)):
    many = stats.binom.pmf(np.arange(400), n, p)
    Lm = show(f"{n} calls, each waits one time in {1 / p:.0f}: 9 waited", luck(many, 9))
    print(f"    largest difference from the list anywhere: {abs(many - four).max():.4f}")
    if n >= 400:
        assert abs(many - four).max() < 0.0011 and ladder(Lm)[2] == ladder(L[9])[2]

print("-- a month with none")
zero = show("no calls waited, expecting 4", luck(four, 0))
print(f"  none: {four[0]:.4f}; 8 calls: {four[8]:.4f}; 9 calls: {four[9]:.4f}")
assert four[9] < four[0] < four[8]  # none is as likely as something between 8 and 9
assert zero > 0.5 and 4.65 < doublings(zero) < 5.35  # five heads

print("-- where the column can stop")
print(f"16 or more calls: {four[16:].sum():.6f}, one month in {1 / four[16:].sum():,.0f}")
assert four[16:].max() < four[:16].min()  # every row left out is less likely than every row kept
short = four[:16]
assert all(np.isclose(luck(short, k), luck(four, k), atol=1e-12) for k in range(16))
print("luck from rows 0 to 15 only is the same as from the whole list, for every count from 0 to 15")

print("-- the nurse's version: two or three falls a month, expect 2.5")
falls = pois(2.5)
F = {k: show(f"{k} falls", luck(falls, k)) for k in (0, 2, 5, 7)}
print(f"5 or more falls: months a year {12 * stats.poisson.sf(4, 2.5):.1f}")
assert 0.8 < 12 * stats.poisson.sf(4, 2.5) < 1.5  # "about once a year"
assert F[0] > 0.5 and one_in(F[0]) < 8  # a month with no falls: a small surprise, in heads

print("-- for the exercises (the text gives no answers)")
print("falls, expecting 2.5: first count at ten heads or more:",
      min(k for k in range(3, 20) if doublings(luck(falls, k)) >= 10))
one = pois(1)
for k in range(5):
    show(f"expecting 1 a month: {k}", luck(one, k))

print("-- the spreadsheet")
if shutil.which("soffice"):
    rng = "B$2:B$17"
    rows = [["calls", "how likely", "luck", "one in", "", "extras"]]
    extras = ["=1/(1-POISSON.DIST(8,4,TRUE))", "=POISSON.DIST(9,4,FALSE)", "=BINOM.DIST(9,400,0.01,FALSE)",
              "=POISSON.DIST(3,4,FALSE)-POISSON.DIST(4,4,FALSE)", "=ROUND(POISSON.DIST(3,4,FALSE),12)-ROUND(POISSON.DIST(4,4,FALSE),12)",
              "=1-SUM(B2:B17)"]
    for r in range(2, 18):
        rows.append([r - 2, f"=ROUND(POISSON.DIST(A{r},4,FALSE),12)",
                     f"=SUMPRODUCT(({rng}>B{r})*{rng})+0.5*SUMPRODUCT(({rng}=B{r})*{rng})", f"=1/MIN(C{r},1-C{r})", "",
                     extras[r - 2] if r - 2 < len(extras) else ""])
    got = calc(rows)
    for r in range(2, 18):
        k = r - 2
        assert np.isclose(float(got[r - 1][2]), luck(four, k), atol=1e-9), (k, got[r - 1])
        if one_in(luck(four, k)) < 1e6:
            assert np.isclose(float(got[r - 1][3]), one_in(luck(four, k)), rtol=1e-4), (k, got[r - 1])
    print("the sheet's luck and one-in (rows 2 to 17) agree with the script for every count from 0 to 15")
    for k in (0, 4, 7, 9, 12):
        print(f"  row {k + 2}: {k} calls: luck {float(got[k + 1][2]):.3f}, one in {float(got[k + 1][3]):.1f}")
    x = [float(got[i + 1][5]) for i in range(len(extras))]
    print(f"  9 or more, one month in: {x[0]:.1f}")
    assert np.isclose(x[0], 1 / nine_or_more)
    print(f"  POISSON.DIST(9,4) {x[1]:.4f} and BINOM.DIST(9,400,0.01) {x[2]:.4f}")
    assert np.isclose(x[1], four[9]) and abs(x[1] - x[2]) < 0.001
    print(f"  three and four calls, unrounded, differ in the sheet by {x[3]:.1e}; rounded to twelve places, by {x[4]:.1e}")
    assert x[4] == 0
    print(f"  what rows 2 to 17 leave out: {x[5]:.6f}")
    assert np.isclose(x[5], four[16:].sum(), atol=1e-9)
else:
    print("soffice is not on the PATH: the spreadsheet formulas were NOT tried")
