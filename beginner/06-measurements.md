# 6. Measurements

**The question.**  The class took ten minutes to settle after recess.  Is that
unusual?

For a measurement the list becomes a curve.  *What did you expect?*  A middle
and a spread: this class usually settles in about 6 minutes, give or take 2.
If the curve is the bell curve, the luck of a value is the share of the curve
between the value and its mirror image on the other side of the middle:

`=2*ABS(NORM.DIST(x,middle,spread,TRUE)-0.5)`

| settled in | luck | left over | reads as |
|---|---|---|---|
| 5 minutes | 0.38 | one in 3 | one or two tails |
| 10 minutes | 0.95 | one in 22 | four or five heads |
| 2 minutes | 0.95 | one in 22 | four or five heads |

Ten minutes and two minutes read the same.  Both are two spreads from the
middle, and the coins do not care which side.

A lab's reference range is usually the middle 95% of healthy people.  Its edge
is one in 20: four heads.  "Outside the reference range" means about four
heads, which one healthy person in twenty will show.

> **FILL:** where the middle and spread come from (your past weeks, not this
> one); curves that are not bells, by the same mirror idea (the value on the
> other side that is equally likely).
