"""Numbers for chapter 03: luck.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch03.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402

print("-- 3. two dice")
dice = np.zeros(13)
for a in range(1, 7):
    for b in range(1, 7):
        dice[a + b] += 1 / 36
print("a sum of 3: more likely", round(36 * dice[4:11].sum()), "ways; equally likely", round(36 * (dice[3] + dice[11])), "ways")
assert round(36 * dice[4:11].sum()) == 30 and round(36 * (dice[3] + dice[11])) == 4
assert np.isclose(luck(dice, 3), 32 / 36)
L = {s: show(f"sum of {s}", luck(dice, s)) for s in (7, 5, 3, 2)}
for s in (7, 5, 3, 2):
    print(f"   sum of {s}: luck {36 * L[s]:.0f} of 36, left over {min(L[s], 1 - L[s]):.2f}")
assert [ladder(L[s])[2] for s in (7, 5, 3, 2)] == ["three or four tails", "one head", "three heads", "five heads"]
assert [round(ladder(L[s])[0]) for s in (7, 5, 3, 2)] == [12, 2, 9, 36]
assert np.isclose(luck(dice, 12), luck(dice, 2)) and np.isclose(luck(dice, 11), luck(dice, 3))  # heads either way
print("   for Try it")
show("sum of 4", luck(dice, 4))
show("sum of 6", luck(dice, 6))

print("   why half of the ties")
coin = [0.5, 0.5]
die = [1 / 6] * 6
print("a coin, heads:", luck(coin, 0), " tails:", luck(coin, 1), "  one die, any face:", luck(die, 2))
assert luck(coin, 0) == 0.5 == luck(coin, 1) and np.isclose(luck(die, 2), 0.5)
print(f"on average over the dice: {sum(dice[s] * luck(dice, s) for s in range(2, 13)):.3f}")
assert np.isclose(sum(dice[s] * luck(dice, s) for s in range(2, 13)), 0.5)

print("   the strip")
print("within three coins", 1 - 2 / 8, " three to five (each side)", 1 / 8 - 1 / 32, " past five (each side)", 1 / 32,
      " past ten (each side) one in", 2**10)
assert 1 - 2 / 8 == 0.75 and round(100 * (1 / 8 - 1 / 32)) == 9 and round(100 / 32) == 3
inside = sum(dice[s] for s in range(2, 13) if 1 / 8 <= luck(dice, s) <= 7 / 8)
print(f"two dice, a short list: within three coins {inside:.3f} of the rolls")
assert np.isclose(inside, 2 / 3)

print("   the nurse: falls in a week, from a hundred weeks as she remembers them")
weeks = np.array([55, 30, 10, 4, 1])
falls = weeks / weeks.sum()
assert weeks.sum() == 100
print(f"falls a week on average: {np.arange(5) @ falls:.2f}, a month (52/12 weeks): {np.arange(5) @ falls * 52 / 12:.1f}")
assert 2 < np.arange(5) @ falls * 52 / 12 < 3
for k in range(5):
    show(f"{k} falls ({weeks[k]} weeks in 100)", luck(falls, k))
busy = falls[3:].sum()
print(f"three falls or more: {100 * busy:.0f} weeks in 100, {52 * busy:.1f} weeks a year; more likely than three: {weeks[:3].sum()} weeks")
assert round(100 * busy) == 5 and 2 < 52 * busy < 3 and weeks[:3].sum() == 95
assert np.isclose(luck(falls, 3), 0.97) and ladder(luck(falls, 3))[2] == "five heads"
assert ladder(luck(falls, 0))[2] == "two tails" and ladder(luck(falls, 4))[2] == "seven or eight heads"
assert ladder(luck(falls, 1))[2] == "two heads" and ladder(luck(falls, 2))[2] == "three heads"

print("   the spreadsheet")
if shutil.which("soffice"):
    def cell(r, last, col="B"):
        rng_ = f"{col}$2:{col}${last}"
        return f"=SUMPRODUCT(({rng_}>{col}{r})*{rng_})+0.5*SUMPRODUCT(({rng_}={col}{r})*{rng_})"

    assert cell(3, 12) == "=SUMPRODUCT((B$2:B$12>B3)*B$2:B$12)+0.5*SUMPRODUCT((B$2:B$12=B3)*B$2:B$12)"  # as printed
    rows = [["sum", "how likely", "luck", "one in", "rounded", "luck"]]
    for r in range(2, 13):
        ways = 6 - abs(r - 7)
        rows.append([r, f"={ways}/36", cell(r, 12), f"=1/MIN(C{r},1-C{r})", f"=ROUND({ways}/36,12)", cell(r, 12, "E")])
    assert rows[1][4] == "=ROUND(1/36,12)"  # as printed
    got = calc(rows)
    sheet_luck = [float(g[2]) for g in got[1:]]
    sheet_one = [float(g[3]) for g in got[1:]]
    sheet_round = [float(g[5]) for g in got[1:]]
    mine = [luck(dice, s) for s in range(2, 13)]
    print("sheet: luck of 3", sheet_luck[1], " one in", sheet_one[1], " with ROUND", sheet_round[1])
    assert np.allclose(sheet_luck, mine) and np.allclose(sheet_round, mine, atol=1e-9)
    assert np.allclose(sheet_one, [ladder(m)[0] for m in mine])
else:
    print("sheet: soffice is not on the PATH; the formulas were not tried")
