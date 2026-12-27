"""Numbers for chapter 01: heads in a row.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch01.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402


def no_run(n, k, either):
    """The chance that n fair flips hold no run of k: of one named face, or (either) of the same face."""
    if either:  # state: length of the run the last flip ends, 1..k-1
        p = np.zeros(k)
        p[1] = 1.0
        for _ in range(n - 1):
            q = np.zeros(k)
            q[1] = 0.5 * p.sum()
            q[2:] = 0.5 * p[1:-1]
            p = q
    else:  # state: how many of the named face the flips end with, 0..k-1
        p = np.zeros(k)
        p[0] = 1.0
        for _ in range(n):
            q = np.zeros(k)
            q[0] = 0.5 * p.sum()
            q[1:] = 0.5 * p[:-1]
            p = q
    return p.sum()


def one_in(n):
    """'One in n' on the ruler, in heads."""
    return ladder(1 - 1 / n)[2]


print("-- 1. heads in a row")
for n in (1, 2, 3, 4, 5, 7, 10, 20, 30):
    print(f"{n:2d} in a row: 1 in {2**n:,}")
assert 2**7 == 128 and 2**10 == 1024

print("   the station's coin: heads (crew A first out) seven mornings running")
print(f"seven in a row, called in advance: one in {2**7}, reads as {one_in(2**7)}")
year = 1 - no_run(365, 7, either=False)
year_either = 1 - no_run(365, 7, either=True)
print(f"a year of 365 tosses holds seven heads in a row: {year:.3f}")
print(f"... seven in a row for one crew or the other: {year_either:.3f}")
assert 0.70 < year < 0.80  # "about three years in four"
assert 0.90 < year_either < 0.97  # "nearly every year"
assert one_in(2**7) == "seven heads"

both = 1 - (15 / 16) ** 30
print(f"class of 30, five flips each, someone gets five the same: {both:.3f}  (6/7 = {6/7:.3f})")
assert abs(both - 6 / 7) < 0.01

print("   a feel for ten, twenty, thirty")
print(f"ten coins every morning: all heads once in {2**10 / 365:.1f} years")
print(f"twenty coins every morning: all heads once in {2**20 / 365:,.0f} years")
print(f"thirty coins each, 8 billion people: {8e9 / 2**30:.1f} of them get all heads")
assert 2.5 < 2**10 / 365 < 3 and 2800 < 2**20 / 365 < 2950 and 7 < 8e9 / 2**30 < 8

print("   one in so many, read on the ruler")
reads = {n: one_in(n) for n in (9, 20, 30, 32, 100, 250, 1000)}
for n, words in reads.items():
    print(f"one in {n:5d}: doublings pass it at {2**int(np.ceil(np.log2(n)))}, reads as {words}")
assert reads[32] == "five heads" and reads[30] == "five heads"
assert reads[20] == "four heads" and reads[100] == "six or seven heads"
assert reads[250] == "eight heads" and reads[1000] == "ten heads" and reads[9] == "three heads"
print(f"one in 250, with decimals: {np.log2(250):.2f} coins")
for n in (50, 500, 5000):
    print(f"Try it: one in {n} reads as {one_in(n)}")
assert 16 < 20 < 32 and 64 < 100 < 128 and 128 < 250 <= 256 and 512 < 1000 <= 1024

print("   two hundred flips: the longest run of the same face")
for k in (5, 6, 7, 8, 10):
    print(f"a run of {k} or more somewhere in 200 flips: {1 - no_run(200, k, either=True):.3f}")
assert 1 - no_run(200, 6, True) > 0.95  # "nearly always"
assert 0.75 < 1 - no_run(200, 7, True) < 0.85  # "four sheets in five"
assert 0.5 < 1 - no_run(200, 8, True) < 0.6  # "more than half"
assert 0.15 < 1 - no_run(200, 10, True) < 0.2  # "about one sheet in six"

print("   the spreadsheet")
rng = np.random.default_rng(1)
flips = ["H" if x else "T" for x in rng.integers(0, 2, 200)]
longest, run = 1, 1
for a, b in zip(flips, flips[1:]):
    run = run + 1 if a == b else 1
    longest = max(longest, run)
print(f"a fixed column of 200 flips (seed 1): longest run {longest}")
if shutil.which("soffice"):
    rows = [[f, 1 if i == 0 else f"=IF(A{i+1}=A{i},B{i}+1,1)"] for i, f in enumerate(flips)]
    rows[0] += ["=MAX(B1:B200)", '=IF(RAND()<0.5,"H","T")', "=2^5"]
    got = calc(rows)[0]
    print("sheet: longest run", got[2], " a flip", got[3], " 2^5", got[4])
    assert int(float(got[2])) == longest and got[3] in ("H", "T") and float(got[4]) == 32
else:
    print("sheet: soffice is not on the PATH; the formulas were not tried")
