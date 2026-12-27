"""Numbers for chapter 06: measurements.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch06.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 6. measurements: minutes for the class to settle after recess, middle 6, spread 2")
for x in (5, 10, 2):
    show(f"settled in {x} minutes", 2 * abs(stats.norm.cdf((x - 6) / 2) - 0.5))
show("edge of a 95% reference range", 0.95)
