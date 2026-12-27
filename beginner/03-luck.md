# 3. Luck

**The question.**  How surprising is what happened?

Line up everything that could have happened, most likely first.  The **luck**
of what did happen is the share of the list that was *more* likely, plus half
of what was *equally* likely.

Roll a sum of 3.  More likely were 4 through 10: that is 30 of the 36 ways.
Equally likely were 3 and 11: 4 ways, and half of them is 2.  So the luck is 32
out of 36, or $0.89$.

Luck is a number from 0 to 1.  Near 1, nearly everything was more likely than
what you got: strange.  Near 0, hardly anything was: you landed on the most
likely thing there is.  One half is the middle.

**Now read it in coins.**  Take what is left over to the nearer end.

- A sum of 3 has luck $0.89$.  The nearer end is 1, and $0.11$ is left over.
  That is one in 9.  Count doublings: two, four, eight.  **Three heads.**
  Nothing.
- A sum of 2 has luck $0.97$, with $0.03$ left over: one in 36.  **Five
  heads.**
- A sum of 7 has luck $0.08$.  The nearer end is 0, so the luck itself is what
  is left: one in 12.  **Three or four tails.**  Seven is the most likely sum,
  and that is all the tails are saying.

| sum | luck | left over | reads as |
|---|---|---|---|
| 7 | 0.08 | one in 12 | three or four tails |
| 5 | 0.56 | one in 2 | one head |
| 3 | 0.89 | one in 9 | three heads |
| 2 | 0.97 | one in 36 | five heads |

Heads say *how* strange, not which way.  A count far above what you expected
and a count far below it are both heads.  Look at the number to see which.

One reading in tails means little: the most likely thing is, after all, likely.
Many readings that are all tails mean someone is tidying.

![Where an ordinary week lands.](strip.png)

When your expectation is right, the luck is equally likely to fall anywhere
from 0 to 1.  So the width of each piece of the strip is how often you will be
there.  Three weeks in four are within three coins of the middle.  Three weeks
in a hundred are past five heads, with nothing wrong at all.  Past ten heads
the piece is too thin to draw.

**Spreadsheet.**  Outcomes in column A, their probabilities in column B (rows 2
to 12), what happened in row 3:

- luck: `=SUMPRODUCT((B$2:B$12>B3)*B$2:B$12)+0.5*SUMPRODUCT((B$2:B$12=B3)*B$2:B$12)`
- left over, as one in: `=1/MIN(L,1-L)` with the luck cell for `L`
- then the ruler.

> **FILL:** why half of the ties (so that the middle is exactly one half); a
> note that equal probabilities can differ in the last decimal in a
> spreadsheet, and to round column B to twelve places.  The spreadsheet can
> also count the doublings; the formula goes in the appendix, not here.

**Ask the agent.**  "Here is my list and what happened.  What is the luck, and
what did you count as more likely?"  **Check** by sorting column B and adding
by hand.
