"""Numbers for chapter 05: rare events.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch05.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 5. rare events: expect 4 calls a month with no crew free")
for k in (4, 7, 9, 12):
    show(f"{k} calls waited", luck(pois(4), k))
print(f"9 or more: one month in {1 / stats.poisson.sf(8, 4):.0f}")
print("   the nurse's version: expect 2.5 falls a month")
for k in (2, 5, 7):
    show(f"{k} falls", luck(pois(2.5), k))
print(f"5 or more falls: months a year {12 * stats.poisson.sf(4, 2.5):.1f}")
