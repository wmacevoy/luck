"""Numbers for chapter 12: two expectations, same weeks.  All the data are invented.

Run: pixi run -e test python beginner/numbers/ch12.py"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import coins, combine, ladder, luck, pois, show  # noqa: E402,F401

print("-- 12. the station: 60 calls waited in a year")
# read by half of the 24-hour shift, and by busy and quiet months (busy months hold 55% of calls)
first, second, busy, quiet = 16, 44, 37, 23
w1 = show("more hands: first half, 16 against 30", luck(pois(30), first))
w2 = show("more hands: second half, 44 against 30", luck(pois(30), second))
show("more hands: by half of shift", combine([w1, w2]))
r1 = show("more rest: first half, 16 against 20", luck(pois(20), first))
r2 = show("more rest: second half, 44 against 40", luck(pois(40), second))
show("more rest: by half of shift", combine([r1, r2]))
m1 = show("either: busy months, 37 against 33", luck(pois(33), busy))
m2 = show("either: quiet months, 23 against 27", luck(pois(27), quiet))
show("either: by busy and quiet", combine([m1, m2]))
