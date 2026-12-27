"""Numbers for chapter 07: what you chose to look at.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch07.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 7. looking at many")
print(f"looking at 30 costs {np.log2(30):.1f} coins")
