"""Numbers for chapter 03: luck.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch03.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 3. two dice")
dice = np.zeros(13)
for a in range(1, 7):
    for b in range(1, 7):
        dice[a + b] += 1 / 36
for s in (7, 5, 3, 2):
    show(f"sum of {s}", luck(dice, s))
print("strip: within three coins", 1 - 2 / 8, " three to five", 1 / 8 - 1 / 32, " past five", 1 / 32, " past ten", 1 / 1024)
