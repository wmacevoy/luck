"""Numbers for chapter 11: many ordinary weeks.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch11.py"""
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402

LN2 = np.log(2)


def table(p):
    """The luck of every count on a list, and its squared distance (what CHISQ.INV gives)."""
    L = np.array([luck(p, k) for k in range(len(p))])
    return L, stats.chi2.ppf(L, 1)


def signed(dsum, n):
    """Exact coin-luck of a running sum of distances after n readings.  Only for the
    simulations below: it uses the upper tail directly, so it holds far past thirty heads."""
    return (stats.chi2.logcdf(dsum, n) - stats.chi2.logsf(dsum, n)) / LN2


def heads(L):
    """The reader's coins: doublings of the left over, as heads (negative for tails)."""
    one_in, n, words = ladder(L)
    return n if L >= 0.5 else -n


def running(L):
    """The running cell: combine the first n lucks, for every n."""
    return np.array([combine(L[: n + 1]) for n in range(len(L))])


def stays(run, mark):
    """The first night (counting from 1) from which the running cell never reads under the mark."""
    h = np.array([heads(L) for L in run])
    under = np.nonzero(h < mark)[0]
    return 1 if len(under) == 0 else int(under[-1]) + 2


print("-- 11. the desserts again: twenty residents, pudding every evening")
seven = stats.binom.pmf(np.arange(21), 20, 0.7)
eight = stats.binom.pmf(np.arange(21), 20, 0.8)
L7, d7 = table(seven)
L8, d8 = table(eight)

# Six months of pudding nights.  The kitchen's true rate is eight in ten; the aide does not know it.
# Seed 19 was picked, from the first eighty seeds, as a typical run: the simulation below prints
# how long the marks take in general.
NIGHTS = 180
took = np.random.default_rng(19).binomial(20, 0.8, NIGHTS)
print("first week:", took[:7], " first month's total:", took[:30].sum(), "of 600")

print("   against 'seven in ten': the first week, night by night")
run7 = running(L7[took])
for n in range(7):
    show(f"night {n + 1}: {took[n]} of 20, that night", L7[took[n]])
    show(f"night {n + 1}: running", run7[n])

night_heads = np.array([heads(L) for L in L7[took]])
for a, b in ((0, 30), (0, 60), (0, 180)):
    h = night_heads[a:b]
    print(f"nights {a + 1} to {b}: within three coins {np.sum(np.abs(h) <= 3)}, past five heads {np.sum(h > 5)}, "
          f"past ten heads {np.sum(h > 10)}; strangest night {took[a:b][np.argmax(h)]} of 20 at {h.max():.1f} heads; "
          f"above fourteen {np.sum(took[a:b] > 14)}, at fourteen {np.sum(took[a:b] == 14)}, below {np.sum(took[a:b] < 14)}")
assert np.sum(night_heads[:60] > 10) == 0          # "no night in the two months reached ten heads"
show("a night of 19 of 20", L7[19])
show("a night of 20 of 20", L7[20])

print("   against 'seven in ten': the running cell at each month's end")
month7 = []
for m in range(1, 7):
    month7.append(heads(show(f"after {30 * m} nights", run7[30 * m - 1])))
assert all(b > a for a, b in zip(month7, month7[1:]))  # "every month higher than the last"
assert month7[0] < 3                                    # "the first month reads as nothing"
marks = {mark: stays(run7, mark) for mark in (10, 20, 30)}
print("from which night the running cell stays past ten, twenty, thirty heads:", marks)
h7 = np.array([heads(L) for L in run7])
print("the first night it reads past ten, twenty, thirty heads:", {m: int(np.argmax(h7 >= m)) + 1 for m in (10, 20, 30)})
assert marks[10] <= 60 < marks[20] < marks[30] <= 180

print("   the second look, at night 60")
total60 = took[:60].sum()
print(f"total over 60 nights: {total60} of 1200, {total60 / 1200:.3f}; a night on average {total60 / 60:.1f}")
assert abs(total60 / 1200 - 0.8) < 0.02

print("   'eight in ten on pudding nights', read on the nights it had not seen (61 on)")
new = took[60:]
run8 = running(L8[new])
month8 = []
for m in range(1, 5):
    month8.append(heads(show(f"after {30 * m} new nights", run8[30 * m - 1])))
assert max(abs(h) for h in month8) < 3.5               # "no monthly look reads past three heads"
every8 = np.array([heads(L) for L in run8])
print(f"over all 120 new nights the running cell ranges from {every8.min():.1f} to {every8.max():.1f} coins")
assert every8.max() < 4 and every8.min() > -3           # "never as far as four heads on any night"
old_same = running(L7[new])
show("'seven in ten' on the same 120 nights", old_same[-1])
show("'eight in ten' on the 60 nights it was written from", combine(L8[took[:60]]))

print("   a reading that knows which way: weekly totals of 140 against 'seven in ten' (98 a week)")
week = stats.binom.pmf(np.arange(141), 140, 0.7)
Lw, dw = table(week)
weeks = took[:56].reshape(8, 7).sum(axis=1)
print("weekly totals, first eight weeks:", weeks)
for k in weeks[:4]:
    show(f"one week: {k} of 140", Lw[k])
w4 = heads(show("four weeks combined", combine(Lw[weeks[:4]])))
w8 = heads(show("eight weeks combined", combine(Lw[weeks])))
assert w4 > 10 and w8 > 20 and month7[0] < 3   # "four weekly totals are past ten while thirty nights read as nothing"

print("   a tally that says fourteen every night for a month (too tidy)")
show("thirty nights at exactly 14", combine(np.repeat(L7[14], 30)))
assert combine(np.repeat(L7[14], 30)) < 1e-6

print("-- is the running cell fair?  The true expectation, combined night by night (counts tie)")
rng = np.random.default_rng(11)
sim = rng.binomial(20, 0.7, size=(20000, 360))
C = signed(np.cumsum(d7[sim], axis=1), np.arange(1, 361))
for n in (30, 90, 180, 360):
    pct = np.percentile(C[:, n - 1], [5, 25, 50, 75, 95])
    print(f"{n:3d} nights: exact C at 5, 25, 50, 75, 95%: {np.round(pct, 1)} (no ties: -4.2 -1.6 0 1.6 4.2); "
          f"within three coins {np.mean(np.abs(C[:, n - 1]) <= 3):.2f}")
    assert abs(pct[2]) < 1 and abs(pct[0] + 4.2) < 1 and abs(pct[4] - 4.2) < 1   # the bias is under a coin
simw = rng.binomial(140, 0.7, size=(20000, 8))
print("8 weekly totals: exact C at 5, 25, 50, 75, 95%:", np.round(np.percentile(signed(dw[simw].sum(axis=1), 8), [5, 25, 50, 75, 95]), 1))

print("   how often a correct expectation shows a mark, looking every night or once a month")
for n in (30, 360):
    nightly, monthly = C[:, :n].max(axis=1), C[:, 29:n:30].max(axis=1)
    print(f"{n:3d} nights: ever past five heads, nightly {np.mean(nightly > 5):.3f} (one in {1 / np.mean(nightly > 5):.0f}), "
          f"monthly {np.mean(monthly > 5):.3f} (one in {1 / np.mean(monthly > 5):.0f}); "
          f"ever past ten, nightly {np.mean(nightly > 10):.4f} (one in {1 / np.mean(nightly > 10):.0f}), "
          f"monthly {np.mean(monthly > 10):.4f} (one in {1 / np.mean(monthly > 10):.0f})")

print("   how long the marks take in general when the truth is eight in ten")
drift = rng.binomial(20, 0.8, size=(4000, 400))
Cd = signed(np.cumsum(d7[drift], axis=1), np.arange(1, 401))
for mark in (10, 20, 30):
    hit = (Cd >= mark).any(axis=1)
    first = np.where(hit, np.argmax(Cd >= mark, axis=1) + 1, 401)
    print(f"first night past {mark} heads: 10%, 50%, 90% of runs by night {np.percentile(first, [10, 50, 90])}")
driftw = drift[:, :84].reshape(4000, 12, 7).sum(axis=2)
Cw = signed(np.cumsum(dw[driftw], axis=1), np.arange(1, 13))
for mark in (10, 20, 30):
    first = np.where((Cw >= mark).any(axis=1), np.argmax(Cw >= mark, axis=1) + 1, 13)
    print(f"weekly totals, first week past {mark} heads: 10%, 50%, 90% of runs by week {np.percentile(first, [10, 50, 90])}")

print("-- the shop lead: about three rejects a shift, sixty shifts (a quarter)")
three = pois(3, 60)
L3 = np.array([luck(three, k) for k in range(60)])
rejects = np.random.default_rng(12).poisson(3, 60)
print("rejects:", rejects, "total", rejects.sum(), "against 180")
run3 = running(L3[rejects])
shop = [heads(show(f"after {20 * m} shifts", run3[20 * m - 1])) for m in (1, 2, 3)]
worst = int(np.argmax(L3[rejects]))
show(f"the worst shift (shift {worst + 1}): {rejects[worst]} rejects", L3[rejects[worst]])
print("shifts with seven rejects:", int(np.sum(rejects == 7)), " shifts with more:", int(np.sum(rejects > 7)))
every3 = np.array([heads(L) for L in run3])
print(f"over all 60 shifts the running cell ranges from {every3.min():.1f} to {every3.max():.1f} coins")
assert np.sum(rejects == 7) == 3 and rejects.max() == 7
assert max(abs(h) for h in shop) <= 3

print("-- the spreadsheet")
if not shutil.which("soffice"):
    print("soffice is absent: the spreadsheet formulas were not tried")
else:
    N = 60
    rows = [["night", "took", "luck", "distance", "running", "one in", "", "count", "how likely", "luck"]]
    for r in range(2, 23):
        rows.append(["", "", "", "", "", "", "", r - 2,
                     f"=ROUND(BINOM.DIST(H{r},20,0.7,FALSE),12)",
                     f"=SUMPRODUCT((I$2:I$22>I{r})*I$2:I$22)+0.5*SUMPRODUCT((I$2:I$22=I{r})*I$2:I$22)"])
    while len(rows) < N + 1:
        rows.append([""] * 10)
    for n in range(N):
        r = n + 2
        rows[n + 1][:6] = [n + 1, int(took[n]), f"=VLOOKUP(B{r},H$2:J$22,3,FALSE)", f"=CHISQ.INV(C{r},1)",
                           f"=CHISQ.DIST(SUM(D$2:D{r}),COUNT(D$2:D{r}),TRUE)", f"=1/MIN(E{r},1-E{r})"]
    rows[1] += ["", "=BINOM.INV(20,0.7,RAND())"]     # an invented ordinary night, for the exercises
    got = calc(rows)
    invented = float(got[1][11])
    print("BINOM.INV gave an invented night of", invented)
    assert invented == int(invented) and 0 <= invented <= 20
    for n in (0, 6, 29, 59):
        luck_cell, one_in = float(got[n + 1][2]), float(got[n + 1][5])
        mine = ladder(run7[n])[0]
        print(f"night {n + 1}: sheet luck {luck_cell:.4f} (script {L7[took[n]]:.4f}); running, one in {one_in:.4g} (script {mine:.4g})")
        assert abs(luck_cell - L7[took[n]]) < 1e-6 and abs(one_in / mine - 1) < 1e-4
    print("the sheet and the script agree")
