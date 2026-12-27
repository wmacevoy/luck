"""Numbers for chapter 10: it has seen the answers.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch10.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401
from sheet import calc  # noqa: E402

MIDDLE, SPREAD = 6.0, 0.9      # a week's average settling time, from the teacher's fall weeks
LENGTHS = (20, 30, 45)


def reads(L):
    """The words the ruler gives, as the chapter prints them."""
    return ladder(L)[2]


def week(x, middle, spread=SPREAD):
    """Chapter 6's cell: the share of the bell curve between x and its mirror image."""
    return 2 * np.abs(stats.norm.cdf((np.asarray(x) - middle) / spread) - 0.5)


print("-- 10. six weeks of rest time, and two more")
print("the story: twenty-two children; rests of 20, 30 and 45 minutes, two weeks each; a day is 6 give or take 2 (chapter 6)")
# The truth behind the invented weeks: the length of rest makes no difference at all.
# The seed was picked, out of a few thousand, for a trial where one length looks good and
# no week sits exactly on the middle; the simulation below says how often that happens.
drawn = np.round(np.random.default_rng(2346).normal(MIDDLE, SPREAD, 8), 1)
six, new = drawn[:6].reshape(3, 2), drawn[6:]
print("six weeks, by length:", dict(zip(LENGTHS, six.tolist())), " new weeks:", new.tolist())
assert six.tolist() == [[6.1, 6.4], [4.1, 5.4], [7.5, 6.4]] and new.tolist() == [6.8, 6.1]

print("   the expectation before the trial: 6, give or take 0.9, whatever the length")
old = week(six, MIDDLE)
for length, xs, Ls in zip(LENGTHS, six, old):
    for x, L in zip(xs, Ls):
        show(f"{length} minutes: a week at {x}", L)
pairs = [show(f"{length} minutes: both weeks", combine(Ls)) for length, Ls in zip(LENGTHS, old)]
allsix = show("all six weeks", combine(old.ravel()))
means = six.mean(axis=1)
best = int(means.argmin())
print("average of each pair:", dict(zip(LENGTHS, np.round(means, 2).tolist())), " best:", LENGTHS[best])
assert LENGTHS[best] == 30 and float(np.round(means[best], 2)) == 4.75
print(f"30 minutes is faster than the usual 6 by {MIDDLE - means[best]:.2f} minutes")
assert reads(old[1][0]) == "five heads" and reads(pairs[1]) == "three or four heads"
assert reads(pairs[0]) == "three tails" and reads(pairs[2]) == "two heads" and reads(allsix) == "two heads"
print(f"looking at three costs {np.log2(3):.1f} coins: between one and two")
print(f"three or four heads less that: {ladder(pairs[1])[1] - 2:.1f} to {ladder(pairs[1])[1] - 1:.1f} heads")
assert ladder(pairs[1])[1] - 1 < 3

print("   the tuned expectation: each length's middle is the average of its own two weeks")
tuned = week(six, means[:, None])
for length, m, xs, Ls in zip(LENGTHS, means, six, tuned):
    for x, L in zip(xs, Ls):
        show(f"{length} minutes: {x} against {m:.2f}", L)
fit = show("all six weeks, tuned", combine(tuned.ravel()))
assert reads(fit) == "four tails"

print("   two new weeks at 30 minutes, read against what was written down first")
n_tuned = show("new weeks against 4.75", combine(week(new, means[best])))
for x in new:
    show(f"   a new week at {x} against 4.75", week(x, means[best]))
n_old = show("new weeks against 6", combine(week(new, MIDDLE)))
assert reads(n_tuned) == "five or six heads" and reads(n_old) == "one or two tails"
print(f"new weeks average {new.mean():.1f}")

print("-- how often?  100000 invented trials where the length makes no difference")
rng = np.random.default_rng(10)
T = 100000
w = rng.normal(MIDDLE, SPREAD, (T, 3, 2))
nw = rng.normal(MIDDLE, SPREAD, (T, 2))
z2 = ((w - MIDDLE) / SPREAD) ** 2


def together(sq, n):
    """kit.combine for many trials at once: sq holds the squared distances."""
    return stats.chi2.cdf(sq, n)


untuned = together(z2.sum(axis=(1, 2)), 6)
print(f"untuned, six weeks: past three heads {np.mean(untuned > 7 / 8):.3f}, past three tails {np.mean(untuned < 1 / 8):.3f} (ordinary: 0.125 each)")
assert abs(np.mean(untuned > 7 / 8) - 0.125) < 0.005 and abs(np.mean(untuned < 1 / 8) - 0.125) < 0.005
m = w.mean(axis=2, keepdims=True)
tunedsim = together((((w - m) / SPREAD) ** 2).sum(axis=(1, 2)), 6)
in_tails, past3 = np.mean(tunedsim < 0.5), np.mean(tunedsim < 1 / 8)
print(f"tuned, the same six weeks: in tails {in_tails:.2f}; past three tails {past3:.2f}; past three heads {np.mean(tunedsim > 7 / 8):.3f}")
print(f"tuned, the typical trial: {reads(np.median(tunedsim))}")
assert 0.82 < in_tails < 0.88 and 0.48 < past3 < 0.56 and reads(np.median(tunedsim)) == "three tails"
pair = together(z2.sum(axis=2), 2)                       # each length's two weeks, untuned
strangest = pair.max(axis=1)
lowest = pair[np.arange(T), w.mean(axis=2).argmin(axis=1)]
p1 = np.mean(pair[:, 0] >= pairs[1])
p3, pl = np.mean(strangest >= pairs[1]), np.mean(lowest >= pairs[1])
print(f"one length chosen beforehand reads this strange or stranger: one in {1 / p1:.0f}")
print(f"the strangest of three does: one in {1 / p3:.1f}, a cost of {np.log2(p3 / p1):.1f} coins")
print(f"the fastest of three does: one in {1 / pl:.1f}, a cost of {np.log2(pl / p1):.1f} coins")
assert 1 < np.log2(p3 / p1) < 2
# new weeks at the chosen (fastest) length, against the tuned middle and against 6
mbest = w.mean(axis=2).min(axis=1)
nt = together((((nw - mbest[:, None]) / SPREAD) ** 2).sum(axis=1), 2)
no = together((((nw - MIDDLE) / SPREAD) ** 2).sum(axis=1), 2)
print(f"new weeks against the tuned middle: in heads {np.mean(nt > 0.5):.2f}; past three heads {np.mean(nt > 7 / 8):.2f}")
print(f"new weeks against 6: past three heads {np.mean(no > 7 / 8):.3f}, past three tails {np.mean(no < 1 / 8):.3f}")
assert np.mean(nt > 0.5) > 0.6 and np.mean(nt > 7 / 8) > 0.2
assert abs(np.mean(no > 7 / 8) - 0.125) < 0.005 and abs(np.mean(no < 1 / 8) - 0.125) < 0.005

print("-- the shop lead: 4 rejects a shift, so 20 in a five-shift week; three feed rates, a week each")
rejects = [23, 12, 18]
shop = [show(f"{k} rejects against 20", luck(pois(20), k)) for k in rejects]
assert reads(shop[1]) == "four heads" and max(ladder(shop[0])[1], ladder(shop[2])[1]) < 3
after = show("the week after: 21 against 12", luck(pois(12), 21))
after_old = show("the week after: 21 against 20", luck(pois(20), 21))
assert reads(after) == "six heads" and reads(after_old) == "two tails"

print("-- the spreadsheet, as the chapter lays it out")
WEEK = "=2*ABS(NORM.DIST(B{r},C{r},0.9,TRUE)-0.5)"
rows = [["rest", "settled in", "middle", "luck", "distance", "", "tuned middle", "luck", "distance"]]
for i, (length, xs) in enumerate(zip(LENGTHS, six)):
    for j, x in enumerate(xs):
        r = 2 + 2 * i + j
        top = 2 + 2 * i
        rows.append([length, x, 6, WEEK.format(r=r), f"=CHISQ.INV(D{r},1)", "",
                     f"=AVERAGE(B{top}:B{top + 1})", WEEK.format(r=r).replace("C", "G"), f"=CHISQ.INV(H{r},1)"])
for r, x in zip((8, 9), new):                              # the new weeks: column C the tuned 4.75, column G the old 6
    rows.append([30, x, 4.75, WEEK.format(r=r), f"=CHISQ.INV(D{r},1)", "", 6, WEEK.format(r=r).replace("C", "G"), f"=CHISQ.INV(H{r},1)"])
rows.append(["=CHISQ.DIST(E4+E5,2,TRUE)", "=CHISQ.DIST(SUM(E2:E7),6,TRUE)", "=CHISQ.DIST(SUM(I2:I7),6,TRUE)",
             "=CHISQ.DIST(E8+E9,2,TRUE)", "=CHISQ.DIST(I8+I9,2,TRUE)", "=1/MIN(C10,1-C10)"])
try:
    got = calc(rows)
except RuntimeError as err:
    print("skipped:", err)
else:
    cells = {"D4": old[1][0], "G4": means[1], "H4": tuned[1][0], "A10": pairs[1], "B10": allsix, "C10": fit,
             "D10": n_tuned, "E10": n_old, "F10": 1 / fit}
    for cell, want in cells.items():
        value = float(got[int(cell[1:]) - 1]["ABCDEFGHI".index(cell[0])])
        print(f"{cell}: sheet {value:.6f}  script {want:.6f}")
        assert abs(value - want) < 1e-6 * max(1, want), cell
