"""Numbers for chapter 09: split the expectation.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch09.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402


def reads(L):
    """The words the ruler gives, as the chapter prints them."""
    return ladder(L)[2]


def binom(n, p):
    return stats.binom.pmf(np.arange(n + 1), n, p)


print("-- 9. a year of falls, January to December; the new night crew came in September")
print("the story: a thirty-bed ward; expectation A is chapter 5's, two or three falls a month")
year = [1, 2, 0, 1, 3, 1, 2, 1, 4, 5, 3, 5]
regular, newcrew = year[:8], year[8:]
assert regular == [1, 2, 0, 1, 3, 1, 2, 1] and newcrew == [4, 5, 3, 5]
print("total", sum(year), "regular", sum(regular), "new crew", sum(newcrew))
assert (sum(year), sum(regular), sum(newcrew)) == (28, 11, 17)

print("   expectation A: 2.5 a month, every month")
print("A expects: year", 2.5 * 12, "new crew", 2.5 * 4, "regular", 2.5 * 8)
total = show("A: year total, 28 against 30", luck(pois(30), sum(year)))
monthly = show("A: twelve months, one by one", combine([luck(pois(2.5), k) for k in year]))
assert reads(total) == "two tails" and reads(monthly) == "one or two heads"
worst = max(luck(pois(2.5), k) for k in year)
show("A: the worst single month (5 falls)", worst)
assert reads(worst) == "four heads"                      # chapter 5 says the same of five falls
a1 = show("A: new crew, 17 against 10", luck(pois(10), sum(newcrew)))
a2 = show("A: regular crew, 11 against 20", luck(pois(20), sum(regular)))
a = show("A: both groups", combine([a1, a2]))
assert reads(a1) == "five heads" and reads(a2) == "five heads" and reads(a) == "six or seven heads"
assert 85 < 1 / (1 - a) < 95                             # "about one in 90"
assert ladder(a)[1] < 10                                 # short of a second look's ten

print("   expectation B: 1.5 a month with the regular crew, 4 with the new one")
print("B expects: new crew", 4 * 4, "regular", 1.5 * 8)
b1 = show("B: new crew, 17 against 16", luck(pois(16), sum(newcrew)))
b2 = show("B: regular crew, 11 against 12", luck(pois(12), sum(regular)))
b = show("B: both groups", combine([b1, b2]))
assert reads(b1) == "two tails" and reads(b2) == "three tails" and reads(b) == "four tails"

print("   expectation C, a different split: the ward was full in May and from September on")
full, notfull = [year[4]] + year[8:], year[:4] + year[5:8]
assert len(full) == 5 and len(notfull) == 7
print("full months", full, sum(full), "other months", notfull, sum(notfull))
print("C expects: full", 4 * 5, "other", 1 * 7)
c1 = show("C: full ward, 20 against 20", luck(pois(20), sum(full)))
c2 = show("C: other months, 8 against 7", luck(pois(7), sum(notfull)))
c = show("C: both groups", combine([c1, c2]))
assert reads(c1) == "three or four tails" and reads(c2) == "one or two tails" and reads(c) == "three tails"
print("   May is the one month B and C disagree about: 3 falls")
mayb = show("B: May, 3 against 1.5", luck(pois(1.5), 3))
mayc = show("C: May, 3 against 4", luck(pois(4), 3))
assert ladder(mayb)[1] < 3.5 and ladder(mayc)[1] < 3.5   # one month cannot choose

print("-- the rancher: 120 calvings, expecting one in twenty to need help")
nh, kh, nc, kc = 24, 7, 96, 1
print("A expects: herd", 120 / 20, "heifers", nh / 20, "cows", nc / 20)
herd = show("A: the herd, 8 of 120", luck(binom(120, 1 / 20), kh + kc))
h1 = show("A: heifers, 7 of 24", luck(binom(nh, 1 / 20), kh))
k1 = show("A: cows, 1 of 96", luck(binom(nc, 1 / 20), kc))
hk = show("A: both groups", combine([h1, k1]))
assert reads(herd) == "one or two heads" and reads(h1) == "14 heads" and reads(k1) == "four heads" and reads(hk) == "14 heads"
print("split expects: heifers", nh / 4, "cows", round(nc / 30, 1))
h2 = show("split: heifers, 7 of 24 at one in 4", luck(binom(nh, 1 / 4), kh))
k2 = show("split: cows, 1 of 96 at one in 30", luck(binom(nc, 1 / 30), kc))
hk2 = show("split: both groups", combine([h2, k2]))
assert reads(h2) == "one tail" and reads(k2) == "one or two heads" and reads(hk2) == "one tail"

print("-- counts have ties, and the combining cell is exact only without them.")
print("   Does a correct expectation read as ordinary?  20000 invented years each.")
print("   No ties: past three heads 0.125, past three tails 0.125, past five heads 0.031")
rng = np.random.default_rng(1)
N = 20000


def ordinary(name, lists, draws):
    """lists: one probability list per group; draws: N rows of counts drawn from them."""
    tabs = [np.array([luck(p, k) for k in range(len(p))]) for p in lists]
    L = np.array([combine([t[k] for t, k in zip(tabs, row)]) for row in draws])
    h3, t3, h5 = np.mean(L > 7 / 8), np.mean(L < 1 / 8), np.mean(L > 31 / 32)
    print(f"{name:40s} past three heads {h3:.3f}  past three tails {t3:.3f}  past five heads {h5:.3f}")
    assert 0.09 < h3 < 0.15 and 0.09 < t3 < 0.15 and 0.02 < h5 < 0.045, name


for name, lams in (("A by crew (10, 20)", (10, 20)), ("B by crew (16, 12)", (16, 12)), ("C by full ward (20, 7)", (20, 7)),
                   ("A month by month (2.5, twelve times)", (2.5,) * 12)):
    ordinary(name, [pois(lam, 120) for lam in lams], rng.poisson(lams, (N, len(lams))))
ordinary("rancher, split (24 at 1/4, 96 at 1/30)", [binom(nh, 1 / 4), binom(nc, 1 / 30)],
         np.column_stack([rng.binomial(nh, 1 / 4, N), rng.binomial(nc, 1 / 30, N)]))

print("-- the spreadsheet, as the chapter lays it out (columns B, C under A; D, E under B)")
POIS = "=ROUND(POISSON.DIST({k},{col}$1,FALSE),12)"
LUCK = "=SUMPRODUCT(({c}6:{c}66>{c}3)*{c}6:{c}66)+0.5*SUMPRODUCT(({c}6:{c}66={c}3)*{c}6:{c}66)"
cols = "BCDE"
rows = [["expected", 10, 20, 16, 12, "", "=CHISQ.DIST(CHISQ.INV(B4,1)+CHISQ.INV(C4,1),2,TRUE)"],
        ["seen", 17, 11, 17, 11, "", "=1/MIN(G1,1-G1)"],
        ["how likely"] + [POIS.format(k=f"{c}2", col=c) for c in cols] + ["", "=CHISQ.DIST(CHISQ.INV(D4,1)+CHISQ.INV(E4,1),2,TRUE)"],
        ["luck"] + [LUCK.format(c=c) for c in cols] + ["", "=1/MIN(G3,1-G3)"],
        ["count", "", "", "", "", "", "=CHISQ.DIST(SUM(H6:H7),COUNT(H6:H7),TRUE)"]]
for k in range(61):
    rows.append([k] + [POIS.format(k=f"$A{k + 6}", col=c) for c in cols])
rows[5] += ["", "", "=CHISQ.INV(B4,1)"]                    # H6, H7: the distances in a column
rows[6] += ["", "", "=CHISQ.INV(C4,1)"]
try:
    got = calc(rows)
except RuntimeError as err:
    print("skipped:", err)
else:
    cells = {"B4": a1, "C4": a2, "D4": b1, "E4": b2, "G1": a, "G2": 1 / (1 - a), "G3": b, "G4": 1 / b, "G5": a}
    for cell, want in cells.items():
        value = float(got[int(cell[1:]) - 1]["ABCDEFGH".index(cell[0])])
        print(f"{cell}: sheet {value:.6f}  script {want:.6f}")
        assert abs(value - want) < 1e-6 * max(1, want), cell
