"""Numbers for chapter 09: split the expectation.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch09.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 9. a year of falls")
regular = [1, 2, 0, 1, 3, 1, 2, 1]
newcrew = [4, 5, 3, 5]
allm = regular + newcrew
print("total", sum(allm), "regular", sum(regular), "new crew", sum(newcrew))
show("A: year total, 28 against 30", luck(pois(30), sum(allm)))
show("A: twelve months, one by one", combine([luck(pois(2.5), k) for k in allm]))
a1 = show("A: new crew, 17 against 10", luck(pois(10), sum(newcrew)))
a2 = show("A: regular crew, 11 against 20", luck(pois(20), sum(regular)))
show("A: both groups", combine([a1, a2]))
b1 = show("B: new crew, 17 against 16", luck(pois(16), sum(newcrew)))
b2 = show("B: regular crew, 11 against 12", luck(pois(12), sum(regular)))
show("B: both groups", combine([b1, b2]))

print("-- ties: do counts bias the combining cell?  The true model, read as two group totals")
rng = np.random.default_rng(1)
tab = {lam: np.array([luck(pois(lam), k) for k in range(200)]) for lam in (10, 20)}
C = coins(np.array([combine([tab[10][a], tab[20][b]]) for a, b in zip(rng.poisson(10, 20000), rng.poisson(20, 20000))]))
print("exact C at 5, 25, 50, 75, 95%:", np.round(np.percentile(C, [5, 25, 50, 75, 95]), 1), "(no ties: -4.2 -1.6 0 1.6 4.2)")
