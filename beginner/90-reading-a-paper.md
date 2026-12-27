# Appendix: reading a paper

Someone hands you a study.  It does not speak in coins.  It says "$p = 0.03$"
and "statistically significant".  This appendix translates.  It is the one
place in the book that uses the paper's words, and the numbers in it are
invented.

## Their words and ours

The **null hypothesis** is the paper's word for the expectation.  It is
usually the dull one: the new dessert makes no difference, the two groups are
the same.  The authors mostly do not believe it.  They write it down to see
how surprised it would be by what they found.

The **$p$-value** answers this question: if the null hypothesis is right, how
often would a result at least this far from it turn up?  A two-sided
$p$-value counts results that far out on either side, as luck does.

So $p$ is what this book calls *left over*.  Say it as one in so many and
count doublings.

| the paper says | two-sided: one in | reads as | one-sided: one in | reads as |
|---|---|---|---|---|
| $p = 0.05$ | 20 | four heads | 10 | three heads |
| $p = 0.01$ | 100 | six or seven heads | 50 | five or six heads |
| $p = 0.001$ | 1000 | ten heads | 500 | nine heads |

**"Statistically significant"** nearly always means $p$ below $0.05$: four
heads or more.  It is a line someone drew, not a kind of result.  By this
book's ruler four heads is just past "nothing" and a long way short of a
second look.  One study in twenty crosses that line when the null hypothesis
is exactly right.  "Not significant" means short of four heads.  It does not
mean the null hypothesis was shown to be right.

A $p$-value is **not** the chance that the null hypothesis is true.  "One in
twenty" is how often a result like this comes *if* it is true.  How likely it
is to be true depends on things the paper's arithmetic never sees, such as
how plausible the idea was to begin with.

## How exact is the translation?

For a measurement read on a bell curve (the paper will say a $z$-test or a
$t$-test), it is exact.  The two-sided $p$-value and the luck of chapter 6 add
up to one:

$$L = 1 - p .$$

Eight invented settling times with a $t$-test against a middle of 6 minutes
give $p = 0.03$: one in 34, five heads.

For counts it is close and not exact.  Luck takes half of what was equally
likely (chapter 3).  The usual exact test for a count takes all of it.  So the
paper's $p$ is never smaller than what luck leaves over and never more than
twice it: the paper reads the same coins as you or up to one coin fewer.
Pudding night in chapter 4, 18 of 20, is one in 26 by luck and five heads.  A
paper would report $p = 0.053$, one in 19, four heads, and call it not
significant.  Programs also differ in what they call two-sided when the list
is lopsided, so for counts do not expect to match a paper to the last digit.

For a test of a whole table (a chi-square test), $p$ is what is left over
from the combining cell of chapter 9.  Read it in the two-sided column.

## One-sided

A one-sided $p$-value counts only one direction, the one the authors named:
"higher", say.  Results far out on the other side are not counted as
surprising at all.

On a bell curve, when the result did come out on the side they named, the
one-sided $p$ is exactly half the two-sided one.  **So double a one-sided $p$
before you read it.**  Doubling takes off exactly one coin.  A paper that is
"significant, one-sided, at $0.05$" has three heads.

If a one-sided $p$ is more than one half, the result came out on the side
they did not name.  Take it from 1, then double.  For the settling times, the
one-sided $p$ for "slower" is $0.015$ and for "faster" is $0.985$.  Both
double to the same $0.03$.

A paper should say which kind it used ("one-sided" or "one-tailed").  If it
says nothing, it is nearly always two-sided.

## What a $p$-value does not look at

It does not look at the tidy side.  A two-sided $p$ near 1 means the result
sat closer to the null hypothesis than chance usually leaves it:

| the paper says | luck | left over | reads as |
|---|---|---|---|
| $p = 0.97$ | 0.03 | one in 33 | five tails |
| $p = 0.99$ | 0.01 | one in 100 | six or seven tails |
| $p = 0.999$ | 0.001 | one in 1000 | ten tails |

The number is there in the paper.  But the paper's rule asks only whether $p$
is small, so a $p$ of $0.999$ is filed under "not significant" beside a $p$
of $0.4$.  Chapter 8 is about what gets missed that way.  When a paper reports
many large $p$-values, read them from this table.

It does not count how many things were looked at, unless the paper says it
corrected for that.  Twenty comparisons, each held to the $0.05$ line, turn up
at least one "significant" result about two times in three with nothing going
on.  Chapter 7: divide by how many they looked at.

## A confidence interval

A 95% confidence interval turns the question round.  It lists every value of
the middle under which the result is *not* surprising: every expectation that
reads the result short of four heads (luck under $0.95$).  A
measurement of 10 with a spread of 2 has the interval 6.1 to 13.9.  Expect a
middle of 6.1 and the 10 reads as exactly $p = 0.05$.  Expect anything inside
and it reads as less.  That is Part Two of this book, done in one step: the
interval is the set of expectations you would not have to change.

**Spreadsheet.**  With the paper's $p$ in A1:

- one in so many: `=1/A1`, or `=1/(2*A1)` for a one-sided $p$
- the luck: `=1-A1`
- with the luck in B2, the tidy side as well: `=1/MIN(B2,1-B2)`
- the doublings, counted for you: `=LOG(1/A1,2)`

**Ask the agent.**  "This paper reports $p = 0.03$.  Is it one-sided or
two-sided, what was the null hypothesis in plain words, and how many
comparisons did they make?"  **Check** the coins yourself from the table
above.  The agent's job here is to find those three things in the paper, not
to do the arithmetic.
