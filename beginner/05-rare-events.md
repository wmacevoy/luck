# 5. Rare events

**The question.**  Nine calls waited for a crew this month.  Is the station too
thin?

*What did you expect?*  About four calls a month come in while every crew is
out.  When events are rare and there are many chances for one, the list is the
Poisson: `=POISSON.DIST(k,4,FALSE)`.

| calls that waited | luck | left over | reads as |
|---|---|---|---|
| 4 | 0.20 | one in 5 | two or three tails |
| 7 | 0.90 | one in 10 | three heads |
| 9 | 0.98 | one in 68 | six heads |
| 12 | 1.00 | one in 1700 | eleven heads |

Nine is six heads.  A month that bad comes about once in four years with
nothing changed.  That is enough to start keeping track, and not enough to
hire.  What to keep track of is chapter 12.

The nurse's version: two or three falls a month, so expect $2.5$.  Five falls
reads as four heads, and a month with five or more comes about once a year on
an ordinary ward.  Seven falls reads as seven heads.

> **FILL:** why the list can stop after about 15 rows; a month with none is
> also a (small) surprise.
