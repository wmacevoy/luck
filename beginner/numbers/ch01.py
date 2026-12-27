"""Numbers for chapter 01: heads in a row.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch01.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 1. heads in a row")
for n in (3, 5, 10, 20, 30):
    print(f"{n:2d} in a row: 1 in {2**n:,}")
print(f"class of 30, five flips each, someone gets five the same: {1 - (15/16)**30:.3f}")
