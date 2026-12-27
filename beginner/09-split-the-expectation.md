# 9. Split the expectation

**The question.**  Was it the new night crew?

A year of falls, by month.  Four of the months had a new night crew.

| | months | falls | total |
|---|---|---|---|
| regular crew | 8 | 1, 2, 0, 1, 3, 1, 2, 1 | 11 |
| new crew | 4 | 4, 5, 3, 5 | 17 |

**Expectation A:** $2.5$ a month, every month.

Read as a year's total, A is fine: 28 falls against 30 expected is two tails.
Read month by month and combined, A is still fine: one or two heads.  Neither
reading asks the question.

Read as two groups, A is not fine:

| | expected under A | seen | reads as |
|---|---|---|---|
| new crew | 10 | 17 | five heads |
| regular crew | 20 | 11 | five heads |
| both together | | | six or seven heads |

**Expectation B:** $1.5$ a month with the regular crew, $4$ with a new one.

| | expected under B | seen | reads as |
|---|---|---|---|
| new crew | 16 | 17 | two tails |
| regular crew | 12 | 11 | three tails |
| both together | | | four tails |

Under B the year is ordinary.  The surprise is gone, and what had to change to
make it go was the night crew.

Two things to hold on to.  Six or seven heads is a second look, not a proof.
And B reads a little *too* ordinary, at four tails, because its numbers were
chosen after seeing the year.  That is the next chapter: an expectation can be
too tidy for the same reason a report can.

**Spreadsheet.**  Two lucks into one, when the two readings do not affect each
other:

`=CHISQ.DIST(CHISQ.INV(L1,1)+CHISQ.INV(L2,1),2,TRUE)`

For three lucks add a third `CHISQ.INV` and change the `2` to `3`.

> **FILL:** why this works is in *Luck*; here, one sentence (each luck becomes a
> distance, distances add like the sides of a right triangle).  Other splits to
> try: weekday and weekend, before and after.

**Ask the agent.**  "Here are my months and two expectations.  Read each one by
group and tell me the coins."  **Check** one group in the sheet from chapter 5.
