# 3. Luck

**The question.**  How surprising is what happened?

An aide at a nursing home runs the Friday dice game in the day room.  Two
dice, the residents take turns, and everyone calls out the sum.  One resident
rolls a 2 and the whole table groans.  The next rolls a 7 and nobody looks up.

Each of them rolled the dice once and got one sum.  Why is one a surprise and
the other not?

It is not enough to say that a 2 is unlikely.  On a long list everything is
unlikely, even the most likely thing on it.  What makes the 2 a surprise is
that nearly everything else that could have happened was *more* likely.  That
is the idea of this chapter, and it has a number.

(The game, and the ward later in the chapter, are invented.)

*What did you expect?*  The list from chapter 2: two fair dice.

| sum | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ways out of 36 | 1 | 2 | 3 | 4 | 5 | 6 | 5 | 4 | 3 | 2 | 1 |

## More likely, plus half of equally likely

Line up everything that could have happened, most likely first.  The **luck**
of what did happen is the share of the list that was *more* likely, plus half
of what was *equally* likely.

Roll a sum of 3.  More likely were 4 through 10: that is 30 of the 36 ways.
Equally likely were 3 and 11: 4 ways, and half of them is 2.  So the luck is 32
out of 36, or $0.89$.

Luck is a number from 0 to 1.  Near 1, nearly everything was more likely than
what you got: strange.  Near 0, hardly anything was: you landed on the most
likely thing there is.  One half is the middle.

**Why half of the ties?**  What happened is always tied with itself, so the
ties have to go somewhere.  Flip one coin.  Heads and tails are equally
likely.  Count the ties as "more likely" and every flip has luck 1, the
strangest there is.  Leave them out and every flip has luck 0.  Neither is
sensible for a coin flip.  Half of them puts it at one half, the exact middle,
which is what a plain coin flip deserves.  The same goes for one die: every
face comes out at one half.

## Read it in coins

Take what is left over to the nearer end.

- A sum of 3 has luck $0.89$.  The nearer end is 1, and $0.11$ is left over.
  That is one in 9.  Count doublings: two, four, eight.  **Three heads.**
  Nothing.
- A sum of 2 has luck $0.97$, with $0.03$ left over: one in 36.  **Five
  heads.**  The table was right to groan, and it will groan again before the
  afternoon is out.
- A sum of 7 has luck $0.08$.  The nearer end is 0, so the luck itself is what
  is left: one in 12.  **Three or four tails.**  Seven is the most likely sum,
  and that is all the tails are saying.

| sum | luck | left over | reads as |
|---|---|---|---|
| 7 | 0.08 | one in 12 | three or four tails |
| 5 | 0.56 | one in 2 | one head |
| 3 | 0.89 | one in 9 | three heads |
| 2 | 0.97 | one in 36 | five heads |

So: left over to 1, heads.  Left over to 0, tails.  The ruler does the rest.

## What the coins do not say

Heads say *how* strange, not which way.  A 12 reads as five heads, the same as
a 2.  A count far above what you expected and a count far below it are both
heads.  Look at the number to see which.

One reading in tails means little: the most likely thing is, after all, likely.
Many readings that are all tails mean someone is tidying.

And luck is not a fact about the roll alone.  It is the roll read against a
list.  Change what you expect and the same roll has a different luck.  Part
Two of the book is built on that.

![Where an ordinary week lands.](strip.png)

When your expectation is right and the list is long, the luck is equally
likely to fall anywhere from 0 to 1.  So the width of each piece of the strip
is how often you will be there.  Three weeks in four are within three coins of
the middle.  Three weeks in a hundred are past five heads, with nothing wrong
at all.  Past ten heads the piece is too thin to draw.

A short list can only land on a few spots of the strip, so its shares are
rougher.  With two dice, two rolls in three are within three coins, not three
in four.

## A ward nurse's week

A list does not have to come from dice.  A ward nurse writes down what she
expects of falls in a week, as weeks out of a hundred.  This week there were
three.

| falls in the week | weeks in 100 | luck | left over | reads as |
|---|---|---|---|---|
| 0 | 55 | 0.28 | one in 4 | two tails |
| 1 | 30 | 0.70 | one in 3 | two heads |
| 2 | 10 | 0.90 | one in 10 | three heads |
| 3 | 4 | 0.97 | one in 33 | five heads |
| 4 | 1 | 0.995 | one in 200 | seven or eight heads |

For three falls: more likely were 0, 1 and 2, which is 95 weeks.  Nothing else
is tied with it, so half of its own 4 weeks is 2.  The luck is 97 in 100, or
$0.97$, with one in 33 left over.  Five heads.

Five heads is not much.  By her own list, five weeks in a hundred have three
falls or more, so she should meet two or three such weeks a year with nothing
changed on the ward.  It is a week to note on the calendar and not yet a week
to call a meeting about.  Four falls would be closer to one.

If there had been five falls, the list has no line for it.  A list has to hold
everything that could happen.  When what happened is not on it, the
expectation was wrong before the week began, and the thing to do is to write a
better list.

**Spreadsheet.**  Outcomes in column A, how likely each is in column B (rows 2
to 12 for the dice), what happened in row 3:

- luck: `=SUMPRODUCT((B$2:B$12>B3)*B$2:B$12)+0.5*SUMPRODUCT((B$2:B$12=B3)*B$2:B$12)`
- left over, as one in: `=1/MIN(L,1-L)` with the luck cell for `L`
- then the ruler.

Put the luck formula in C3 and fill it up and down, and each row gets the luck
of its own outcome.  For a list of another length, change the `12` to its last
row.

One caution.  The formula has to see that two lines are *equally* likely, and
a spreadsheet can make two numbers that should be equal differ in the last
decimal place.  If column B comes from a formula, wrap it:
`=ROUND(1/36,12)` instead of `=1/36`.  Twelve places is plenty.

The spreadsheet can also count the doublings for you.  That cell is in the
appendix *The exact number*.  Until the ruler is a habit, count them yourself.

**Ask the agent.**  "Here is my list and what happened.  What is the luck, and
what did you count as more likely?"  **Check** by sorting column B, largest
first.  Everything above what happened is "more likely": add it up by hand.
Add half of what is level with it.  That is the luck, and it should match both
the agent and the cell.  If the agent gives you only a number and not what it
counted, ask again.

**Try it.**

1. Work out the luck of a sum of 4 by hand from the table of ways.  What is
   left over, as one in so many?  Read it on the ruler.
2. Do the same for a sum of 6.  Is it heads or tails, and how did you know
   before you counted any doublings?
3. Without any arithmetic: what is the luck of a 12?  Of an 11?
4. The nurse's ward has a week with no falls.  Read the row for 0.  Is a quiet
   week a surprise?  Is the most likely week always tails?
5. Write your own list of five or six lines for something you count every
   week, as weeks out of a hundred.  Find the luck of last week.  Then find
   the line that would make you take a second look, and say whether you have
   ever seen it.
