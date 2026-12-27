"""Numbers for chapter 12: two expectations, same weeks.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch12.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402


def n_coins(L):
    """The reader's coins: doublings of the left over (heads if L is past one half)."""
    return ladder(L)[1]


print("-- 12. the station: 60 calls waited in a year")
show("the year against chapter 5's four a month: 60 against 48", luck(pois(48), 60))
# read by half of the 24-hour shift, and by busy and quiet months (busy months hold 55% of calls)
first, second, busy, quiet = 16, 44, 37, 23
w1 = show("more hands: first half, 16 against 30", luck(pois(30), first))
w2 = show("more hands: second half, 44 against 30", luck(pois(30), second))
hands = show("more hands: by half of shift", combine([w1, w2]))
r1 = show("more rest: first half, 16 against 20", luck(pois(20), first))
r2 = show("more rest: second half, 44 against 40", luck(pois(40), second))
rest = show("more rest: by half of shift", combine([r1, r2]))
m1 = show("either: busy months, 37 against 33", luck(pois(33), busy))
m2 = show("either: quiet months, 23 against 27", luck(pois(27), quiet))
months = show("either: by busy and quiet", combine([m1, m2]))
assert n_coins(hands) > 9 and hands > 0.5       # "more hands" is around ten heads: a second look
assert n_coins(rest) < 3 and n_coins(months) < 3  # "more rest" by half, and either by months: nothing
print(f"the two readings of 'more hands' apart: {n_coins(hands) - n_coins(rest):.1f} coins")

print("   the trial of a longer break: late calls (second half of the shift) in six months, and in one")
# If the break does nothing the late calls keep coming at 40 a year; if rest was it they fall to the
# early rate, 20 a year.  So six months: 20 against 10.  One month: about 3.3 against 1.7.
show("break did nothing, but 10 late calls seen (against 20)", luck(pois(20), 10))
show("break worked, and 10 late calls seen (against 10)", luck(pois(10), 10))
x1 = show("break worked, but 20 late calls seen (against 10)", luck(pois(10), 20))
show("break did nothing, and 20 late calls seen (against 20)", luck(pois(20), 20))
x2 = luck(pois(20), 10)
assert 5 < n_coins(x2) < n_coins(x1) < 9.5       # six months leans, and is short of ten heads
y1 = show("a year: break did nothing, but 20 late calls seen (against 40)", luck(pois(40), 20))
y2 = show("a year: break worked, but 40 late calls seen (against 20)", luck(pois(20), 40))
assert n_coins(y1) > 10 and n_coins(y2) > 10     # a year can choose
for k in (2, 3):
    a1, a2 = luck(pois(40 / 12), k), luck(pois(20 / 12), k)
    show(f"one month, {k} late: break did nothing", a1)
    show(f"one month, {k} late: break worked", a2)
    assert max(n_coins(a1), n_coins(a2)) < 3.5  # one month cannot

print("-- someone else's number: the vendor and the rancher")
# Your expectation: one calf in twenty needs help.  The vendor's: on the mineral, one in fifty.
# The vendor shows one herd: 150 calvings, 3 needed help.  It was the best of the 8 herds in the trial.
n, helped, herds = 150, 2, 8
yours = stats.binom.pmf(np.arange(n + 1), n, 1 / 20)
theirs = stats.binom.pmf(np.arange(n + 1), n, 1 / 50)
print(f"you expect {n / 20:.1f} of {n}; the vendor expects {n / 50:.1f}")
y = show(f"yours: {helped} of {n} against one in twenty", luck(yours, helped))
v = show(f"the vendor's: {helped} of {n} against one in fifty", luck(theirs, helped))
print(f"best of {herds} herds costs {np.log2(herds):.0f} coins; yours after the cost: {n_coins(y) - np.log2(herds):.1f} heads")
assert n_coins(v) < 3 and 4 < n_coins(y) < 6.5 and n_coins(y) - np.log2(herds) < 3
allh = 8 * n
print("   all eight herds, had the vendor shown them: 1200 calvings")
both = {}
for k in (24, 42, 60):
    a = luck(stats.binom.pmf(np.arange(allh + 1), allh, 1 / 20), k)
    b = luck(stats.binom.pmf(np.arange(allh + 1), allh, 1 / 50), k)
    show(f"yours: {k} of {allh} against 60", a)
    show(f"the vendor's: {k} of {allh} against 24", b)
    both[k] = (n_coins(a), n_coins(b))
assert both[24][0] > 20 and both[60][1] > 30      # either end settles it
assert both[42][0] > 5.5 and both[42][1] > 10     # the middle is bad for both

for k in (30,):
    show(f"exercise: yours, {k} of {allh} against 60", luck(stats.binom.pmf(np.arange(allh + 1), allh, 1 / 20), k))
    show(f"exercise: the vendor's, {k} of {allh} against 24", luck(stats.binom.pmf(np.arange(allh + 1), allh, 1 / 50), k))
print(f"the cost of the best of 8: {np.log2(8):.1f} coins; of the best of 30: {np.log2(30):.1f} coins")
print("   exercise: a third expectation for the station, 15 and 45")
show("three times as many late: by half of shift", combine([luck(pois(15), first), luck(pois(45), second)]))

print("-- the spreadsheet: the station, one block for each expectation and reading")
if not shutil.which("soffice"):
    print("soffice is absent: the spreadsheet formulas were not tried")
else:
    # Row 1 expected, row 2 seen, row 3 luck, row 4 both together; the list from row 6 (counts 0 to 100).
    cols = "BCDEFG"
    expected = [30, 30, 20, 40, 33, 27]
    seen = [first, second, first, second, busy, quiet]
    rows = [["expected"] + expected, ["seen"] + seen,
            ["luck"] + [f"=SUMPRODUCT(({c}6:{c}106>INDEX({c}6:{c}106,{c}2+1))*{c}6:{c}106)"
                        f"+0.5*SUMPRODUCT(({c}6:{c}106=INDEX({c}6:{c}106,{c}2+1))*{c}6:{c}106)" for c in cols],
            ["both together"] + [f"=CHISQ.DIST(CHISQ.INV({a}3,1)+CHISQ.INV({b}3,1),2,TRUE)" if a else ""
                                 for a, b in (("B", "C"), ("", ""), ("D", "E"), ("", ""), ("F", "G"), ("", ""))],
            ["count"] + ["how likely"] * 6]
    for r in range(6, 107):
        rows.append([r - 6] + [f"=ROUND(POISSON.DIST($A{r},{c}$1,FALSE),12)" for c in cols])
    got = calc(rows)
    for name, cell, mine in (("more hands, first half", got[2][1], w1), ("more hands, second half", got[2][2], w2),
                             ("more rest, first half", got[2][3], r1), ("more rest, second half", got[2][4], r2),
                             ("busy months", got[2][5], m1), ("quiet months", got[2][6], m2),
                             ("more hands, both", got[3][1], hands), ("more rest, both", got[3][3], rest),
                             ("months, both", got[3][5], months)):
        print(f"{name:26s} sheet {float(cell):.6f}  script {mine:.6f}")
        assert abs(float(cell) - mine) < 1e-6
    print("the sheet and the script agree")
