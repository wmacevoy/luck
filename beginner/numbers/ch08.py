"""Numbers for chapter 08: too tidy.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch08.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 8. too tidy: 40 stops a month, 3 in 10 of the town's drivers are minority")
stops = stats.binom.pmf(np.arange(41), 40, 0.3)
show("one month, exactly 12 of 40", luck(stops, 12))
print(f"an honest month lands on exactly 12: {stops[12]:.3f}; within 9 to 15: {stops[9:16].sum():.2f}")
show("twelve months, exactly 12 every time", combine([luck(stops, 12)] * 12))
near = [12, 12, 11, 12, 13, 12, 12, 12, 11, 12, 12, 13]
show("twelve months, never off by more than one", combine([luck(stops, k) for k in near]))
honest = [12, 9, 15, 11, 14, 8, 13, 12, 16, 10, 11, 13]
show("twelve months that scatter (9 to 16)", combine([luck(stops, k) for k in honest]))
biased = [17, 15, 19, 16, 18, 14, 17, 16, 20, 15, 16, 18]
show("twelve months, stopping more (about 17)", combine([luck(stops, k) for k in biased]))
tabs = np.array([luck(stops, k) for k in range(41)])
Ct = coins(np.array([combine(tabs[row]) for row in np.random.default_rng(2).binomial(40, 0.3, size=(20000, 12))]))
print("the true model, twelve months: exact C at 5, 25, 50, 75, 95%:", np.round(np.percentile(Ct, [5, 25, 50, 75, 95]), 1))
