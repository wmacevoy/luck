# 4. Counts

**The question.**  Does the dessert matter?

An aide works the evening round on a wing of twenty residents.  The pills go
out with dessert.  Most residents take theirs when the cup is set down.  Some
have to be asked twice, and on a bad night twice becomes a long talk at the
bedside while the rest of the round waits.

The kitchen has a rotation of desserts, and the aide has a suspicion: the
round goes better on some of them.  So for four evenings the aide keeps a
tally on the back of the med sheet, of how many of the twenty took their pills
without being asked twice.  (The residents and the tallies are invented, like
all the data in this book.)

| the night | took them, of 20 |
|---|---|
| plain cake | 14 |
| fruit cup | 11 |
| pudding | 18 |
| ice cream | 20 |

*What did you expect?*  The aide writes it down before looking at the tally
again: about seven in ten take them without being asked twice.  Of twenty,
that is fourteen on a usual night.

Fourteen on a usual night is not fourteen every night.  To read a night you
need the list: every count from 0 to 20, with how likely each one is.  For
that the expectation needs one more line.  *Each resident has the same seven
in ten chance, and one resident taking the pills does not affect the next.*
We will come back to that line, because it is not true.

With it, the list is chapter 2's arithmetic done twenty times over, and the
spreadsheet has it under the name of the binomial list:
`=BINOM.DIST(k,20,0.7,FALSE)`, for each count `k`.  A few of its rows:

| took them | how likely | which is one night in |
|---|---|---|
| 8 | 0.004 | 260 |
| 11 | 0.065 | 15 |
| 14 | 0.19 | 5 |
| 18 | 0.028 | 36 |
| 20 | 0.0008 | 1250 |

Fourteen is the most likely count, and it still comes only one night in five.
About three nights in four land somewhere from 12 to 16.

**Now the luck,** as in chapter 3.  Take fruit cup night, with 11.  More likely
than 11 are the counts from 12 through 17, and together they are $0.85$ of the
list.  Equally likely is only 11 itself, at $0.065$, and half of that is
$0.03$.  The luck is $0.88$.  What is left over is $0.12$, about one in 9.
Two, four, eight: three heads.

| the night | took them | luck | left over | reads as |
|---|---|---|---|---|
| plain cake | 14 | 0.10 | one in 10 | three or four tails |
| fruit cup | 11 | 0.88 | one in 9 | three heads |
| pudding | 18 | 0.96 | one in 26 | five heads |
| ice cream | 20 | 0.999 | one in 1500 | ten or eleven heads |

Plain cake night reads in tails because fourteen is the most likely count
there is, and that is all the tails are saying.  Fruit cup night was low and
pudding night was high, and neither is past five heads: nights like those come
without any help from the kitchen.  Ice cream night is the one for a second
look.

**The same chance for each.**  It is a poor description of a wing, and the aide
knows it.  Some residents always take their pills.  Some take them about half
the time.  One or two almost never do without a second asking.  And some
evenings the whole wing is unsettled together: dinner ran late, there was a
storm, a favorite nurse was off.

These two failures push the reading in opposite directions, so it helps to
know which one you have.

*Residents who differ* make the nights scatter less than the list says, not
more.  Suppose ten residents nearly always take them, eight do about half the
time and two nearly never do.  That still comes to fourteen of twenty on
average.  But now nine nights in ten land from 12 to 16, because half the wing
hardly varies at all.  On that list pudding night reads as seven heads, not
five, and ice cream night as 17 heads.  So when your people differ and do not affect
one another, the same-chance list is the cautious one.  A night that reads as
strange on it is at least that strange on the truer list.

*Residents who move together* make the nights scatter more.  Suppose half the
evenings are good ones, when eight in ten take their pills, and half are poor
ones, when six in ten do.  Still fourteen on average.  Now pudding night reads
as two or three heads and ice cream night as seven or eight.  The same-chance
list was too easily surprised.

So the reading still helps, in three ways.  It is on paper, where you can
argue with it.  It tells you which nights need no explaining: most of them.
And when a night does read as strange, it tells you what to ask before you
credit the dessert.  What else was different for everybody that evening?

**What the reading does not say.**  It does not say ice cream did it.  It says
that a night of twenty out of twenty is not what "seven in ten, each on their
own" produces, about ten heads' worth.  Ice cream is one thing that was
different.  If that was also the night the choir came, the choir is another.

One night is still one night.  Write down what you expect of the next ice
cream night before it comes, and tally it.  Whether pudding is *reliably*
better takes a month of nights, and chapter 11 reads them.

**The teacher's version** is the same sheet.  A ten-question quiz has four
choices for each question.  A student who guesses gets one in four, so two or
three right on a usual try.  Five right reads as three heads: a guesser does
that.  Eight right is one in 4500, which reads as twelve heads, and that
student is not guessing.

Here the extra line is close to true.  A guesser's chance is the same on every
question, and one guess does not affect the next.  The list fits a guessing
student better than it fits a wing of residents, and when it says "not
guessing" you can lean on it harder.  It does not say the student knew the
material.  A neighbor's paper also beats guessing.

**Spreadsheet.**  The counts 0 to 20 go in A2 to A22.  Type these three cells
in row 2 and fill them down to row 22:

- how likely, in B2: `=ROUND(BINOM.DIST(A2,20,0.7,FALSE),12)`
- luck, in C2:
  `=SUMPRODUCT((B$2:B$22>B2)*B$2:B$22)+0.5*SUMPRODUCT((B$2:B$22=B2)*B$2:B$22)`
- left over, as one in, in D2: `=1/MIN(C2,1-C2)`

Now every count has its reading, and you find tonight's row.  Row 13 is fruit
cup night: luck $0.88$, one in 9.  The `ROUND` is the precaution from chapter
3, so that counts that are equally likely look equal to the luck cell.

For your own count, change `20` to how many you look after, `0.7` to what you
expect, and the `22` to your last row.  The quiz is `10`, `0.25` and rows 2
to 12.

**Ask the agent.**  "I expect about seven in ten of my twenty residents to
take their pills without being asked twice, each on their own.  Last night 18
did.  What is the luck of 18, and which counts did you treat as more likely?"

**Check.**  It should name the counts from 10 through 17 as more likely than
18.  Add those rows of column B yourself, add half of the row for 18, and
compare with its luck.  Then ask it what it assumed about the residents.  If
it does not say "the same chance for each, and none affects another", it has
not told you its expectation.

**Try it.**

1. Pick something you count out of a fixed number: children who finish the
   reading, cows that come in to feed, parts that pass.  Write down "about so
   many in ten" before you look at any record.  Build the sheet and read your
   last five days.
2. On the dessert sheet, find every count that reads past five heads.  How low
   does a night have to go?  How high?
3. Change `0.7` to `0.8`.  How does a night of 18 read now?  What would you
   have to believe about pudding to make pudding night ordinary?
4. Make the quiz twenty questions long.  How many right before a guesser
   reads as ten heads?
5. For your own count, name one thing that makes your people differ from one
   another, and one thing that moves them all together on the same day.
   Which is the bigger worry for your reading?
