"""Numbers for chapter 04: counts.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch04.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 4. counts: twenty residents, seven in ten take the evening pills unprompted")
pills = stats.binom.pmf(np.arange(21), 20, 0.7)
for night, k in (("plain night", 14), ("fruit cup", 11), ("pudding", 18), ("ice cream", 20)):
    show(f"{night}: {k} of 20", luck(pills, k))
print(f"19 or more of 20 by chance: one night in {1 / stats.binom.sf(18, 20, 0.7):.0f}")
print("   the teacher's version: guessing on a 10-question quiz, 4 choices")
quiz = stats.binom.pmf(np.arange(11), 10, 0.25)
for k in (2, 5, 8):
    show(f"{k} right", luck(quiz, k))
print(f"8 or more right by guessing: one in {1 / stats.binom.sf(7, 10, 0.25):.0f}")
