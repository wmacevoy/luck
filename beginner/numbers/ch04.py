"""Numbers for chapter 04: counts.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch04.py"""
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


def luck_column(col, first, last):
    """The chapter's luck cell for each row first..last, with the list in column col."""
    rng = f"{col}${first}:{col}${last}"
    return [f"=SUMPRODUCT(({rng}>{col}{r})*{rng})+0.5*SUMPRODUCT(({rng}={col}{r})*{rng})" for r in range(first, last + 1)]


print("-- 4. counts: twenty residents, seven in ten take the evening pills without being asked twice")
counts = np.arange(21)
pills = stats.binom.pmf(counts, 20, 0.7)
assert np.isclose(pills.sum(), 1)
print("the list, a few rows:")
for k in (20, 18, 14, 11, 8):
    print(f"  {k:2d} of 20: {pills[k]:.4f}, one night in {1 / pills[k]:.0f}")
assert pills.argmax() == 14
print(f"12 to 16 of 20: {pills[12:17].sum():.2f} of nights")
assert 0.70 < pills[12:17].sum() < 0.80  # "about three nights in four"

nights = (("plain cake", 14), ("fruit cup", 11), ("pudding", 18), ("ice cream", 20))
L = {night: show(f"{night}: {k} of 20", luck(pills, k)) for night, k in nights}

# the fruit cup night, worked the way chapter 3 works a sum of 3
more = counts[pills > pills[11]]
print(f"more likely than 11: {more.min()} through {more.max()}, share {pills[more].sum():.3f}; "
      f"11 itself {pills[11]:.3f}, half of it {pills[11] / 2:.3f}; luck {pills[more].sum() + pills[11] / 2:.3f}")
assert list(more) == list(range(12, 18))
assert np.isclose(pills[more].sum() + pills[11] / 2, L["fruit cup"])
# "neither is past five heads"; "ice cream night is the one for a second look" (around ten)
assert L["fruit cup"] > 0.5 and L["pudding"] > 0.5
assert one_in(L["fruit cup"]) < 32 and one_in(L["pudding"]) < 32
assert 9.5 < doublings(L["ice cream"]) < 11.5
# plain cake night is the most likely night, read in tails
assert L["plain cake"] < 0.5 and np.isclose(L["plain cake"], pills[14] / 2)
more18 = counts[pills > pills[18]]
print(f"more likely than 18: {more18.min()} through {more18.max()}")
assert list(more18) == list(range(10, 18))  # the Check box asks the agent for these
print(f"19 or more of 20 by chance: one night in {1 / stats.binom.sf(18, 20, 0.7):.0f}")

print("-- residents are not alike: 10 nearly always (0.95), 8 about half the time (0.55), 2 nearly never (0.05)")
chances = [0.95] * 10 + [0.55] * 8 + [0.05] * 2
unlike = np.array([1.0])
for c in chances:  # one resident at a time: took them, or did not
    unlike = np.convolve(unlike, [1 - c, c])
print(f"on average {sum(chances):.1f} of 20, the same as seven in ten")
assert np.isclose(sum(chances), 14) and np.isclose(unlike @ counts, 14)
print(f"12 to 16 of 20: {unlike[12:17].sum():.2f} of nights (same chance for all: {pills[12:17].sum():.2f})")
assert unlike[12:17].sum() > pills[12:17].sum()  # the truer list is narrower
U = {night: show(f"unlike residents, {night}: {k} of 20", luck(unlike, k)) for night, k in nights}
for night in ("fruit cup", "pudding", "ice cream"):
    assert one_in(U[night]) > one_in(L[night])  # at least as strange on the truer list

print("-- residents move together: half the evenings are good (8 in 10), half are poor (6 in 10)")
together = 0.5 * stats.binom.pmf(counts, 20, 0.8) + 0.5 * stats.binom.pmf(counts, 20, 0.6)
assert np.isclose(together @ counts, 14)
print(f"12 to 16 of 20: {together[12:17].sum():.2f} of nights")
assert together[12:17].sum() < pills[12:17].sum()  # this list is wider
T = {night: show(f"good and poor evenings, {night}: {k} of 20", luck(together, k)) for night, k in nights}
for night in ("pudding", "ice cream"):
    assert one_in(T[night]) < one_in(L[night])  # less strange when the wing moves together

print("-- the teacher's version: guessing on a 10-question quiz, 4 choices")
quiz = stats.binom.pmf(np.arange(11), 10, 0.25)
print(f"a guesser gets on average {quiz @ np.arange(11):.1f} right")
Q = {k: show(f"{k} right", luck(quiz, k)) for k in (2, 5, 8)}
assert one_in(Q[5]) < 16  # "a guesser does that"
assert doublings(Q[8]) > 11.5
print(f"8 or more right by guessing: one in {1 / stats.binom.sf(7, 10, 0.25):.0f}")

print("-- for the exercises (the text gives no answers)")
both = [k for k in counts if one_in(luck(pills, k)) > 32 and luck(pills, k) > 0.5]
print("counts of 20 that read past five heads at seven in ten:", both)
show("pudding night, 18 of 20, if you expected eight in ten", luck(stats.binom.pmf(counts, 20, 0.8), 18))
quiz20 = stats.binom.pmf(np.arange(21), 20, 0.25)
print("20-question quiz, guessing: first score at ten heads or more:",
      min(k for k in range(6, 21) if doublings(luck(quiz20, k)) >= 10))

print("-- the spreadsheet")
if shutil.which("soffice"):
    rows = [["took them", "how likely", "luck", "one in", "", "right", "how likely", "luck", "one in"]]
    pill_luck, quiz_luck = luck_column("B", 2, 22), luck_column("G", 2, 12)
    for r in range(2, 23):
        row = [r - 2, f"=ROUND(BINOM.DIST(A{r},20,0.7,FALSE),12)", pill_luck[r - 2], f"=1/MIN(C{r},1-C{r})", ""]
        if r <= 12:
            row += [r - 2, f"=ROUND(BINOM.DIST(F{r},10,0.25,FALSE),12)", quiz_luck[r - 2], f"=1/MIN(H{r},1-H{r})"]
        rows.append(row)
    print("C2 is typed as:", rows[1][2])
    got = calc(rows)
    for r in range(2, 23):
        k = r - 2
        assert np.isclose(float(got[r - 1][1]), pills[k], atol=1e-11), (k, got[r - 1])
        assert np.isclose(float(got[r - 1][2]), luck(pills, k), atol=1e-9), (k, got[r - 1])
        if one_in(luck(pills, k)) < 1e6:  # past that, rounding column B to twelve places shows
            assert np.isclose(float(got[r - 1][3]), one_in(luck(pills, k)), rtol=1e-4), (k, got[r - 1])
        if r <= 12:
            assert np.isclose(float(got[r - 1][7]), luck(quiz, k), atol=1e-9), (k, got[r - 1])
            if one_in(luck(quiz, k)) < 1e6:
                assert np.isclose(float(got[r - 1][8]), one_in(luck(quiz, k)), rtol=1e-4), (k, got[r - 1])
    print("the sheet's luck and one-in agree with the script for every count, pills (rows 2 to 22) and quiz (rows 2 to 12)")
    for night, k in nights:
        print(f"  row {k + 2}: {night}, {k} of 20: luck {float(got[k + 1][2]):.3f}, one in {float(got[k + 1][3]):.1f}")
    print(f"  quiz row 10: 8 right: luck {float(got[9][7]):.5f}, one in {float(got[9][8]):.0f}")
else:
    print("soffice is not on the PATH: the spreadsheet formulas were NOT tried")
