# 8. Too tidy

**The question.**  This officer's numbers are right every month.  Is that
good?

A town keeps a record of who its officers pull over, to watch for profiling.
About three in ten of the town's drivers are minority drivers, so that is the
share the town hopes to see.  One officer makes forty stops a month and
reports twelve minority drivers.  Every month.  Twelve of forty, three in ten,
on the nose, for a year.

The usual check passes him.  He is never over.

*What did you expect* of an officer who stops drivers without regard to race
and writes down what he sees?  Three in ten on average, and not twelve every
time.  Forty stops is a small number and it scatters: an honest month lands on
exactly twelve about one time in seven, and somewhere from nine to fifteen
about three times in four.  The list is the same one as the desserts:
`=BINOM.DIST(k,40,0.3,FALSE)`.

| the year | reads as |
|---|---|
| one month at exactly 12 | four tails |
| twelve months that scatter from 9 to 16 | two or three tails |
| twelve months, never off by more than one | 21 tails |
| twelve months at exactly 12 | 36 or 37 tails |
| twelve months around 17 | twelve heads |

One month on the nose is nothing.  Twelve in a row is past thirty: stop
believing the expectation.  And the expectation here was "he writes down what
he sees".

Look at the last row too.  An officer who stops too many minority drivers and
reports it honestly reads in heads, and the usual check catches him.  An
officer who does the same and then writes down whatever makes the total come
out right reads in tails, and the usual check praises him.  Only a reading that
looks both ways sees the second one.

What the tails do **not** say is what he did.  They say the reports did not
come from the process they claim to come from.  The next step is a different
record that he did not write: the licence file, the camera, the court docket.

**Spreadsheet.**  One luck per month from the chapter 4 sheet, then all twelve
into one with the cell from chapter 9 (twelve `CHISQ.INV` terms, and `12` in
place of `2`).  Or, for the bottom rows, chapter 2 is enough: one in seven,
twelve times in a row, which is about 34 doublings and says the same thing.

> **FILL:** other places numbers get tidied, one paragraph each: test scores
> bunched just above the passing mark; waiting times bunched just under the
> target; vital signs charted the same every round; an audit that scores 100%
> every week.  A real, published case to stand beside the invented officer.

**Ask the agent.**  "Here are twelve monthly counts and the share I expected.
Are they too close to it?"  **Check** that it read both directions, not only
"too far".
