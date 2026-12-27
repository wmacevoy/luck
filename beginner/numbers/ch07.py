"""Numbers for chapter 07: what you chose to look at.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch07.py"""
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


def strangest(L, n):
    """The luck of the strangest of n lucks that do not affect each other: all n had to be tamer."""
    return L ** n


print("-- 7. the strangest of thirty, when nothing is wrong (20000 invented classes)")
rng = np.random.default_rng(7)
z = rng.normal(size=(20000, 30))  # thirty ordinary students: each this far from their own usual, in spreads
top = (2 * np.abs(stats.norm.cdf(z) - 0.5)).max(axis=1)  # the strangest luck in each class
for h in (3, 5, 7, 10, 15):
    sim, exact = np.mean(top > 1 - 2.0 ** -h), 1 - (1 - 2.0 ** -h) ** 30
    print(f"strangest of 30 is past {h:2d} heads: simulated {sim:.4f}, exact {exact:.4f}, one class in {1 / exact:.1f}")
    assert abs(sim - exact) < 4 * np.sqrt(exact * (1 - exact) / 20000) + 1e-4
mid = np.median(top)
show("the middle class's strangest student", mid)
assert abs(-np.log2(1 - mid) - 5.5) < 0.1  # "five or six heads"
assert np.mean(top > 1 - 1 / 32) > 0.6  # "six classes in ten"
print(f"thirty is {np.log2(30):.2f} doublings")

print(f"thirty children on four subjects: {30 * 4} looks, {np.log2(120):.1f} doublings; every Friday of a 12-week term: {30 * 12}")
print("-- the rule: divide the so-many by how many you looked at")
for h in (5, 7, 10, 15, 20):
    L = 1 - 2.0 ** -h
    exact, rule = 1 / (1 - strangest(L, 30)), 2.0 ** h / 30
    print(f"one in {2**h:>9,} picked out of 30: exactly one in {exact:10.1f}, by dividing one in {rule:10.1f}")
    if h >= 10:
        assert abs(exact / rule - 1) < 0.02  # dividing is right once it leaves more than a few coins
show("a student at five heads, picked out of thirty", strangest(1 - 1 / 32, 30))
show("a student at ten heads, picked out of thirty", strangest(1 - 1 / 1024, 30))
assert ladder(strangest(1 - 1 / 1024, 30))[2] == "five heads"

print("-- the story: thirty students, words read in a minute, each against their own usual and spread")
rng = np.random.default_rng(21)
usual = rng.integers(45, 96, 30)
spread = rng.integers(6, 11, 30)
# invented so that the whole class is a little under its usual (three quarters of a spread)
week = np.round(usual + spread * rng.normal(-0.75, 1, 30)).astype(int)
lucks = 2 * np.abs(stats.norm.cdf((week - usual) / spread) - 0.5)
for i in np.argsort(-lucks)[:4]:
    show(f"student {i + 1:2d}: usual {usual[i]}, spread {spread[i]}, read {week[i]}", lucks[i])
i = int(lucks.argmax())
one = lucks[i]
picked = show("the strangest, as the strangest of thirty", strangest(one, 30))
print(f"   by dividing: one in {1 / (1 - one):.1f} over 30 is one in {1 / (1 - one) / 30:.1f}")
assert ladder(one)[2] == "six heads" and -np.log2(1 - picked) < 3  # nothing
assert (usual[i], spread[i], week[i]) == (95, 9, 73)
below, same, above = int((week < usual).sum()), int((week == usual).sum()), int((week > usual).sum())
print(f"below their usual {below}, at it {same}, above {above}")
assert (below, same, above) == (24, 0, 6)
half = stats.binom.pmf(np.arange(31), 30, 0.5)
count = show("24 of 30 below their usual, expecting 15", luck(half, below))
print(f"   24 or more, or 6 or fewer: one in {1 / (stats.binom.sf(23, 30, 0.5) + stats.binom.cdf(6, 30, 0.5)):.0f}")
both = show("the stranger of two readings", strangest(count, 2))
assert ladder(count)[2] == "ten heads" and ladder(both)[2] == "nine heads"
show("19 of 30 below their usual", luck(half, 19))

print("-- one roll, double six, read four ways")
pair = np.full(36, 1 / 36)
print("the pair in order: every one of the 36 has luck", sorted({round(float(luck(pair, k)), 12) for k in range(36)}))
assert all(abs(luck(pair, k) - 0.5) < 1e-12 for k in range(36))
show("the pair, in order: (6, 6)", luck(pair, 35))
total = np.zeros(13)
sixes = np.zeros(3)
double = np.zeros(2)
for a in range(1, 7):
    for b in range(1, 7):
        total[a + b] += 1 / 36
        sixes[(a == 6) + (b == 6)] += 1 / 36
        double[int(a == b)] += 1 / 36
show("the sum: 12", luck(total, 12))
show("how many sixes: 2", luck(sixes, 2))
show("a double or not: a double", luck(double, 1))
show("(the pair (2, 5), in order)", luck(pair, 10))
show("(its sum: 7)", luck(total, 7))
show("(the pair (3, 3), in order)", luck(pair, 14))
show("(its sum: 6)", luck(total, 6))
assert ladder(luck(double, 1))[2] == "three or four heads"

print("-- the nurse's version: twenty lab values, each flagged outside its middle 95%")
print(f"a healthy person with at least one flag in twenty: {1 - 0.95**20:.3f}")
assert abs((1 - 0.95**20) - 0.64) < 0.005  # "about two times in three"
print(f"flags to expect in twenty: {20 * 0.05:.0f}")
show("the one flagged value, as the strangest of twenty", strangest(0.95, 20))
lab = show("a value at one in 400", 1 - 1 / 400)
show("... as the strangest of twenty", strangest(lab, 20))
assert ladder(strangest(lab, 20))[2] == "four or five heads"

print("-- try it: sixty calves, the strangest gain at one in 500")
calf = show("the strangest of sixty", strangest(1 - 1 / 500, 60))
print(f"   by dividing: one in {500 / 60:.1f}")
assert ladder(calf)[2] == "three heads"

print("-- spreadsheet")
r = 3 + i  # the strangest student's row when the students are in rows 3 to 32
rows = [["usual", "spread", "read", "luck", "below"],
        [30, "", "", "", ""]]
rows += [[int(u), int(s), int(w), f"=2*ABS(NORM.DIST(C{k},A{k},B{k},TRUE)-0.5)", ""] for k, (u, s, w) in enumerate(zip(usual, spread, week), 3)]
rows += [["=MAX(D3:D32)", "=A33^30", "=1/(1-A33)", "=C33/30", "=1/(1-B33)"],
         ['=COUNTIF(E3:E32,"<0")', "", "", "", ""]]
for k in range(3, 33):
    rows[k - 1][4] = f"=C{k}-A{k}"
got = cells(rows)
if got:
    val = lambda cell: float(got[int(cell[1:]) - 1]["ABCDE".index(cell[0])])
    assert abs(val(f"D{r}") - one) < 1e-9 and abs(val("A33") - one) < 1e-9
    assert abs(val("B33") - picked) < 1e-9 and abs(val("E33") - 1 / (1 - picked)) < 1e-6
    assert abs(val("D33") - 1 / (1 - one) / 30) < 1e-6 and val("A34") == below
    print(f"sheet: MAX {val('A33'):.4f}, ^30 {val('B33'):.4f}, one in {val('C33'):.1f}, over 30 one in {val('D33'):.1f}, exactly one in {val('E33'):.1f}, below {val('A34'):.0f}: agree")
    # the count reading on the chapter 3 sheet: counts in A2:A32, the list in B2:B32
    rows = [["count", "list", "luck"]] + [[k, f"=ROUND(BINOM.DIST(A{k + 2},30,0.5,FALSE),12)", ""] for k in range(31)]
    rows[1 + below][2] = (f"=SUMPRODUCT((B$2:B$32>B{below + 2})*B$2:B$32)"
                          f"+0.5*SUMPRODUCT((B$2:B$32=B{below + 2})*B$2:B$32)")
    got = cells(rows)
    assert abs(float(got[1 + below][2]) - count) < 1e-9
    print(f"sheet: luck of {below} below on the chapter 3 sheet {float(got[1 + below][2]):.6f}: agrees")
