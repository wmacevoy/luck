"""Numbers for chapter 90: the appendix on reading a paper.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch90.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- appendix: reading a paper")
for p in (0.05, 0.01, 0.001):
    show(f"two-sided p = {p}", 1 - p)
