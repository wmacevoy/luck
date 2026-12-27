"""Numbers for chapter 02: a model is a list.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch02.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402

print("-- 2. a model is a list: two dice")
ways = np.zeros(13, int)
for a in range(1, 7):
    for b in range(1, 7):
        ways[a + b] += 1
print("sum:  ", " ".join(f"{s:2d}" for s in range(2, 13)))
print("ways: ", " ".join(f"{w:2d}" for w in ways[2:]))
assert list(ways[2:]) == [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1] and ways.sum() == 36
dice = ways / 36
assert np.isclose(dice.sum(), 1)

print("   add for 'or'")
high = ways[10:].sum()
print(f"a sum of 10 or more: {ways[10]} + {ways[11]} + {ways[12]} = {high} ways of 36, one in {36 / high:.0f}")
assert high == 6
print(f"a 7 or an 11: {ways[7]} + {ways[11]} = {ways[7] + ways[11]} ways of 36, one in {36 / (ways[7] + ways[11]):.1f}")
assert ways[7] + ways[11] == 8
print("   multiply for 'and'")
print(f"a six and a six: one in 6 times one in 6 is one in {6 * 6}; the grid has {ways[12]} way of 36")
assert ways[12] == 1
sixes = sum(1 for a in range(1, 7) for b in range(1, 7) if a == 6)
print(f"rows of the grid where the first die is a six: {sixes} squares, and one of them has the second a six")
assert sixes == 6

print("   the teacher: a child is out one school day in twenty")
days, out, together = 180, 9, 6
print(f"{out} days out of {days}: one in {days / out:.0f}")
assert days / out == 20
both = (1 / 20) * (1 / 20)
print(f"two children who do not affect each other, both out: one in {1 / both:.0f}, reads as {ladder(1 - both)[2]}")
print(f"... which is {days * both:.2f} days a year, once in {1 / (days * both):.1f} years")
assert round(1 / both) == 400 and 2 < 1 / (days * both) < 2.5
assert ladder(1 - both)[2] == "eight or nine heads"
print(f"the twins, both out {together} days of {days}: one in {days / together:.0f}, reads as {ladder(1 - together / days)[2]}")
assert days / together == 30 and ladder(1 - together / days)[2] == "five heads"
print(f"... {1 / both / (days / together):.1f} times as often as multiplying says")
assert 13 < 1 / both / (days / together) < 14
print(f"on the {out} days he was out she was out on {together}: {together / out:.2f} (two days in three), not one in 20")
assert together * 3 == out * 2

print("   the aide: two residents, each takes the pills seven nights in ten")
p = 0.7
two = {"both": p * p, "one of them": p * (1 - p) + (1 - p) * p, "neither": (1 - p) * (1 - p)}
for name, v in two.items():
    print(f"{name:12s} {v:.2f}  ({100 * v:.0f} nights in 100)")
assert np.isclose(sum(two.values()), 1)
assert np.allclose(list(two.values()), stats.binom.pmf([2, 1, 0], 2, p))
assert [round(100 * v) for v in two.values()] == [49, 42, 9]

print("   for Try it")
low = ways[:6].sum()
print(f"a sum of 5 or less: {low} ways of 36, one roll in {36 / low:.1f}")
doubles8 = sum(1 for a in range(1, 7) if a + a == 8)
print(f"doubles: 6 of 36; a sum of 8: {ways[8]} of 36; both: {doubles8} square, not {6 * ways[8] / 36:.2f}")
assert low == 10 and ways[8] == 5 and doubles8 == 1
week = (19 / 20) ** 5
print(f"here all five days, by multiplying: {week:.3f}")
assert 0.74 < week < 0.80  # "about three chances in four"

print("   the spreadsheet")
if shutil.which("soffice"):
    cols = "BCDEFG"
    rows = [[""] + list(range(1, 7)) + ["", "sum", "ways", "how likely"]]
    for r in range(2, 8):
        rows.append([r - 1] + [f"=$A{r}+{c}$1" for c in cols] + [""])
    while len(rows) < 13:
        rows.append([""] * 8)
    for r in range(2, 13):
        rows[r - 1] += [r, f"=COUNTIF($B$2:$G$7,I{r})", f"=J{r}/36"]
    rows[12] += ["", "", "=SUM(K2:K12)", "=0.7*0.7", "=0.7*0.3+0.3*0.7", "=0.3*0.3", "=(1/20)*(1/20)", "=1/((1/20)*(1/20))"]
    got = calc(rows)
    sheet_ways = [int(float(got[r - 1][9])) for r in range(2, 13)]
    sheet_like = [float(got[r - 1][10]) for r in range(2, 13)]
    tail = [float(x) for x in got[12][10:16]]
    print("sheet: ways", sheet_ways, " total", tail[0], " the aide", tail[1:4], " both out", tail[4], "one in", tail[5])
    assert sheet_ways == list(ways[2:]) and np.allclose(sheet_like, dice[2:]) and np.isclose(tail[0], 1)
    assert np.allclose(tail[1:4], list(two.values())) and np.isclose(tail[4], both) and np.isclose(tail[5], 400)
    assert [int(float(x)) for x in got[6][1:7]] == [7, 8, 9, 10, 11, 12]  # the bottom row of the grid
else:
    print("sheet: soffice is not on the PATH; the formulas were not tried")
