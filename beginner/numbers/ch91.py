"""Numbers for chapter 91: the appendix on the exact number.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch91.py"""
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


print("-- appendix: the exact number.  C = log2(L / (1 - L)) is the heads less the tails")
dice = np.zeros(13)
for a in range(1, 7):
    for b in range(1, 7):
        dice[a + b] += 1 / 36
pills = stats.binom.pmf(np.arange(21), 20, 0.7)
table = [("a sum of 7 (chapter 3)", luck(dice, 7)),
         ("the middle", 0.5),
         ("a sum of 5 (chapter 3)", luck(dice, 5)),
         ("three heads exactly", 7 / 8),
         ("a sum of 3 (chapter 3)", luck(dice, 3)),
         ("pudding night (chapter 4)", luck(pills, 18)),
         ("one in a thousand", 1 - 1 / 1000),
         ("ice cream night (chapter 4)", luck(pills, 20)),
         ("three tails exactly", 1 / 8),
         ("one in a thousand, tidy", 1 / 1000)]
print(f"{'':30s} {'luck':>8s} {'heads':>7s} {'tails':>7s} {'C':>7s}  the ruler")
for name, L in table:
    heads, tails, C = np.log2(1 / (1 - L)), np.log2(1 / L), coins(L)
    one_in, n, words = ladder(L)
    assert abs(C - (heads - tails)) < 1e-12  # heads less tails, exactly
    assert abs(n - max(heads, tails)) < 1e-12  # the ruler counts the larger of the two
    assert abs(abs(C) - (n - min(heads, tails))) < 1e-12  # so the ruler and C differ by the smaller
    assert abs(2.0 ** -heads + 2.0 ** -tails - 1) < 1e-12
    if n >= 3:
        assert min(heads, tails) < 0.2
    print(f"{name:30s} {L:8.4f} {heads:7.2f} {tails:7.2f} {C:+7.2f}  {words} (one in {one_in:.0f})")
for h in (3, 5, 10):
    print(f"at {h} coins the other side is {-np.log2(1 - 2.0 ** -h):.4f} of a coin")
assert -np.log2(1 - 2.0 ** -3) < 0.2 and -np.log2(1 - 2.0 ** -5) < 0.05
# a spreadsheet keeps about fifteen digits: past about fifty heads the luck is stored as exactly 1
assert 1 - 2.0 ** -54 == 1.0 and 1 - 2.0 ** -50 != 1.0
print("a spreadsheet's numbers: 1 - 2^-50 is still short of 1; 1 - 2^-54 is stored as exactly 1")

print("-- spreadsheet")
Ls = [L for _, L in table]
rows = [[float(L), f"=LOG(A{r}/(1-A{r}),2)", f"=LOG(1/(1-A{r}),2)", f"=LOG(1/A{r},2)", f"=LOG(1/MIN(A{r},1-A{r}),2)",
         f'=ROUND(LOG(1/MIN(A{r},1-A{r}),2),0)&IF(A{r}>=0.5," heads"," tails")', f"=1/MIN(A{r},1-A{r})", f"=LOG(G{r},2)"]
        for r, L in enumerate(Ls, 1)]
rows.append([1, "=LOG(1/MIN(A11,1-A11),2)", "=LOG(32,2)", "=LOG(1000,2)", "", "", "", ""])
got = cells(rows)
if got:
    for L, row in zip(Ls, got):
        one_in, n, words = ladder(L)
        side = " heads" if L >= 0.5 else " tails"
        assert abs(float(row[1]) - coins(L)) < 1e-9 and abs(float(row[2]) - np.log2(1 / (1 - L))) < 1e-9
        assert abs(float(row[3]) - np.log2(1 / L)) < 1e-9 and abs(float(row[4]) - n) < 1e-9
        assert row[5] == f"{round(n)}{side}", row[5]
        assert abs(float(row[6]) / one_in - 1) < 1e-9 and abs(float(row[7]) - n) < 1e-9
    print("sheet: C, heads, tails, doublings and the words cell agree on all", len(Ls), "rows; for example", got[5][1], got[5][4], got[5][5])
    print("sheet: a luck of exactly 1 gives", got[10][1], "; LOG(32,2) =", got[10][2], "; LOG(1000,2) =", got[10][3])
    assert float(got[10][2]) == 5 and abs(float(got[10][3]) - np.log2(1000)) < 1e-9
    try:
        float(got[10][1])
        raise AssertionError("expected an error cell for a luck of exactly 1")
    except ValueError:
        pass
