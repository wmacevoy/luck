# Appendix: the exact number

*Luck* and *Wild Luck* use one signed number in place of heads and tails, the
coin-luck

$$C = \log_2 \frac{L}{1-L} .$$

Here $\log_2$ of a number is the count of doublings it takes to reach it,
fractions of a doubling allowed: $\log_2 32 = 5$ and $\log_2 1000$ is a hair
under 10.

## Heads less tails

Every luck has both a heads count and a tails count.  The heads are the
doublings to reach one over what is left to 1.  The tails are the doublings to
reach one over the luck itself.  $C$ is the first less the second, exactly:

$$C = \log_2 \frac{1}{1-L} \;-\; \log_2 \frac{1}{L} .$$

The ruler reports only the larger of the two.  Past three coins that loses
almost nothing, because the smaller one is by then under a fifth of a coin.

| | luck | heads | tails | $C$ | the ruler says |
|---|---|---|---|---|---|
| a sum of 7 (chapter 3) | 0.083 | 0.13 | 3.58 | $-3.46$ | three or four tails |
| three tails exactly | 0.125 | 0.19 | 3.00 | $-2.81$ | three tails |
| the middle | 0.500 | 1.00 | 1.00 | $0.00$ | one head |
| a sum of 5 (chapter 3) | 0.556 | 1.17 | 0.85 | $+0.32$ | one head |
| three heads exactly | 0.875 | 3.00 | 0.19 | $+2.81$ | three heads |
| a sum of 3 (chapter 3) | 0.889 | 3.17 | 0.17 | $+3.00$ | three heads |
| pudding night (chapter 4) | 0.961 | 4.69 | 0.06 | $+4.63$ | five heads |
| one in a thousand | 0.999 | 9.97 | 0.00 | $+9.96$ | ten heads |
| ice cream night (chapter 4) | 0.9993 | 10.57 | 0.00 | $+10.56$ | ten or eleven heads |

At three coins the other side is $0.19$ of a coin.  At five it is $0.05$.  At
ten it is $0.001$.  So from three coins out, the ruler and $C$ differ by less
than a fifth of a coin, and the sign of $C$ is the word "heads" or "tails".  They differ only near the middle.  There the ruler says "one head"
or "one tail" and $C$ says something near zero, and both mean "nothing".

What $C$ is good for: it is one column you can sort, plot and average, with
zero in the middle, tidy below and strange above.  The other two books need
that.  You do not, to read a week.

**Spreadsheet.**  With the luck in A1:

- the coin-luck: `=LOG(A1/(1-A1),2)`
- the heads: `=LOG(1/(1-A1),2)` and the tails: `=LOG(1/A1,2)`
- what the ruler counts, the doublings to reach "one in so many":
  `=LOG(1/MIN(A1,1-A1),2)`
- the same in words, to the nearest coin:
  `=ROUND(LOG(1/MIN(A1,1-A1),2),0)&IF(A1>=0.5," heads"," tails")`
- if you already have "one in so many" in a cell, say G1: `=LOG(G1,2)`

Where the book says "three or four heads", the words cell picks one of them.
The book says both when the count falls between.

A spreadsheet keeps about fifteen digits.  Somewhere past fifty heads the luck
is stored as exactly 1, and these cells show `#DIV/0!`.  You stopped believing
the expectation at thirty, so nothing is lost.  For the tidy side there is no
such limit.
