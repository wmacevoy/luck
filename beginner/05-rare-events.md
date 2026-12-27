# 5. Rare events

**The question.**  Nine calls waited for a crew this month.  Is the station too
thin?

A paramedic station runs a few crews.  Nearly every call gets one at once.
Now and then a call comes in while all of them are out, and it waits: for a crew
to clear the hospital, or for a unit from the next district.  The dispatcher
marks those calls in the log.  This month there were nine, and the chief wants
to know whether to ask for another medic.  (The station and its log are
invented.)

*What did you expect?*  The crews know the number without looking it up: about
four calls a month have to wait.

This is a count, but it is not a count out of twenty.  You could make it one.
The station takes about four hundred calls a month, and about one in a hundred
waits, so chapter 4's sheet would do it with four hundred rows.  There is a
shorter way, and it works on the falls on a ward too, where nobody can say how
many chances for a fall a month holds.

**When there are many chances and each one is unlikely, the list depends only
on the count you expect.**  It is called the Poisson list, and the spreadsheet
has it: `=POISSON.DIST(k,4,FALSE)` for an expected four.

You can see that the chances drop out.  Four hundred calls that each wait one
time in a hundred, and four thousand that each wait one time in a thousand,
both agree with this list to about $0.001$ in every row, and nine reads the
same on all three.  Forty calls that each wait one time in ten do not
quite: nine reads as six or seven heads there.  One in ten is not unlikely
enough.  When in doubt, and you know the number of chances, use chapter 4.

So the list fits when three things hold.  There are many chances.  Each one is
unlikely.  And, as in chapter 4, one does not affect another.

| calls that waited | luck | left over | reads as |
|---|---|---|---|
| 0 | 0.97 | one in 33 | five heads |
| 4 | 0.20 | one in 5 | two or three tails |
| 7 | 0.90 | one in 10 | three heads |
| 9 | 0.98 | one in 68 | six heads |
| 12 | 0.999 | one in 1700 | eleven heads |

Nine is six heads.  More likely than nine was every count from 0 through 8.
What is left over is the months with ten or more, plus half of the months with
exactly nine.  Count all of the nines and it is plainer: a month with nine or
more comes about one month in 47, once in four years, with nothing changed.

**A month with none is also a surprise.**  Look at the top row.  When you
expect four, no calls waiting at all is five heads.  It is about as likely as
a month with eight or nine.  Heads say how strange, not which way, and a
month that is strangely quiet earns the same question as one that is
strangely busy: what was different?  Sometimes the answer is good news.
Sometimes it is that nobody marked the log.

**Where the column can stop.**  The list has no last row; a month could, in
principle, have forty.  Stop at 15.  Everything past that adds up to one month
in two hundred thousand.  And leaving those rows out does not change any luck
on the sheet, because luck adds up only what was *more* likely than what
happened, and the rows you dropped are less likely than every row you kept.
The rule for your own sheet: go down until the numbers are far smaller than
the one in the row you are reading.

**What the reading does not say.**  It does not say the station is too thin.
Six heads is enough to start keeping track, and not enough to hire.

It also does not say the nine were nine separate pieces of bad luck.  Calls
that wait tend to come in bunches.  One long transfer takes a crew out of the
district for hours, and several calls wait behind it on the same evening.
Then one *does* affect another, the months scatter more than the list says,
and the list is too easily surprised, as it was for the wing that moved
together.  So before believing nine, look at the dates.  Nine evenings is one
story.  Two bad evenings is another, and a smaller one.

What to keep track of is *when* each call waited: the day, and the hour of the
shift.  Chapter 12 reads a year of that.

**The nurse's version.**  A ward has two or three falls a month, so expect
$2.5$.  The count you expect does not have to be a whole number.  Five falls
reads as four heads, and a month with five or more comes about once a year on
an ordinary ward.  Seven falls reads as seven heads.  A month with no falls
reads as three heads, one in 7: pleasant, and not yet evidence that the new
non-slip socks are working.

**Spreadsheet.**  The counts 0 to 15 go in A2 to A17.  Type these in row 2 and
fill them down to row 17:

- how likely, in B2: `=ROUND(POISSON.DIST(A2,4,FALSE),12)`
- luck, in C2:
  `=SUMPRODUCT((B$2:B$17>B2)*B$2:B$17)+0.5*SUMPRODUCT((B$2:B$17=B2)*B$2:B$17)`
- left over, as one in, in D2: `=1/MIN(C2,1-C2)`

Row 11 is the month with nine: luck $0.98$, one in 68.  The `ROUND` matters
here.  When you expect four, three calls and four calls are exactly equally
likely, and the luck cell has to see them as equal.

For "nine or more, one month in": `=1/(1-POISSON.DIST(8,4,TRUE))`, which
gives 47.  The `8` is one less than nine, and `TRUE` adds up the rows from 0
through 8.

For your own count, change the `4` to what you expect in a month.

**Ask the agent.**  "I expect about four calls a month to wait for a crew.
This month nine did.  Treat it as a Poisson count.  What is the luck of nine,
and how often would a month have nine or more?"

**Check.**  Its "nine or more" should match the one cell above.  Then ask
whether the Poisson list fits your case, and see whether it asks you the two
things that matter: are there many chances, each unlikely, and do your events
come in bunches?  An agent that says yes without asking has not thought about
your station.

**Try it.**

1. Pick a rare event you keep track of: falls, calls that wait, calves that
   need pulling, returns, near misses.  Write down how many you expect in a
   month, from the months before this one.  Build the sheet.  Read last
   month, and read a month with none.
2. The ward expects $2.5$ falls a month.  How many falls in one month would
   read as ten heads?
3. Make the sheet for something you expect once a month.  Read 0, 1, 2, 3
   and 4.  Two of those rows have the same luck.  Why?
4. Put chapter 4's column beside this one, with `400` and `0.01` in place of
   `20` and `0.7`.  How far down do you have to go before the two columns
   differ in the second decimal place?
5. Take last month's events and write the date beside each.  How many
   separate days is that?  If the events came in bunches, read the count of
   days too, against how many such days you expect, and compare.
