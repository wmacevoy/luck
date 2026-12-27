# 11. Many ordinary weeks

**The question.**  How do I know when to stop changing it?

A good expectation stays ordinary as the nights pile up.  A wrong one drifts:
each night looks fine, and the combined coins keep climbing.

Back to the desserts.  One pudding night at five heads proved nothing
(chapter 4).  So the aide asks the kitchen to keep pudding on the evening tray,
and keeps a tally by the medication cart: how many of the twenty residents
took their pills without being asked twice.  The tallies in this chapter are
invented.

*What did you expect?*  The same as before, written down before the first
pudding night: seven in ten, fourteen on a usual night.

## One running cell

Each night gets its luck from the chapter 4 sheet.  Then one more column
combines every night so far into a single luck, with the cell from chapter 9.
That column is the running cell.  Here is the first week.

| night | took them | that night reads as | running cell reads as |
|---|---|---|---|
| 1 | 16 | one head | one head |
| 2 | 13 | one tail | one tail |
| 3 | 17 | two or three heads | one head |
| 4 | 19 | seven heads | four or five heads |
| 5 | 17 | two or three heads | four or five heads |
| 6 | 15 | two tails | four heads |
| 7 | 15 | two tails | three heads |

Night 4 was a good night.  The running cell took it in and came back down.
After a week it reads three heads: nothing.

Now the same cell at the end of each month.

| pudding nights so far | left over | running cell reads as |
|---|---|---|
| 30 | one in 5 | two or three heads |
| 60 | one in 1500 | ten or eleven heads |
| 90 | one in 16,000 | 14 heads |
| 120 | one in 1.3 million | 20 heads |
| 150 | one in 70 million | 26 heads |
| 180 | one in 4.7 billion | 32 heads |

This is what drift looks like.  In the first two months no night reached ten
heads; the strangest was that 19 of 20, at seven.  Two nights in three were
within three coins.  Any one of them, brought to the charge nurse, would have
been nothing.  But fifty of the sixty nights were above fourteen, five were on
it and five below, and the running cell kept every one.

After one month it still reads as nothing.  From night 60 on it never reads
under ten heads.  It first passes twenty on night 115 and thirty on night 179.

## Act at the marks on the ruler

**Within three coins: leave the expectation alone.**  That was the first
month.

**Around ten: a second look.**  At night 60 the aide looks at the tallies to
see which way.  They add to 964 of 1200: eight in ten, sixteen a night.  So a
new expectation goes on paper: *eight in ten on pudding nights.*

It was written from those sixty nights, so it has seen their answers (chapter
10), and read on them it comes out two tails.  That is not its test.  Its test
is a fresh running cell, started on night 61.

| new nights | left over | "eight in ten" reads as |
|---|---|---|
| 30 | one in 10 | three heads |
| 60 | one in 7 | three heads |
| 90 | one in 3 | one or two heads |
| 120 | one in 2 | one tail |

Four months of nights it had not seen, and no night in them put the running
cell as far as four heads.  On those same 120 nights "seven in ten" reads as
25 heads.

**Thirty: stop believing what you expected.**  The old cell got there in the
sixth month.

That is the answer to the question.  You stop changing the expectation when
its running cell, on readings it has not seen, stays near the middle month
after month.  You start again when it reaches a mark.

## How long it takes, and a faster reading

We ran the six months many times over, with pudding truly worth eight in ten.
Half the runs passed ten heads by night 45, twenty by night 117 and thirty by
night 193.  One run in ten had passed ten heads in two weeks, and one in ten
had not after fourteen weeks.  A difference of two residents a night is small,
and small differences are slow.

It is also slow because the running cell looks both ways at every night, one
at a time.  It does not know that the nights all leaned the same way.  A
reading that does know is the week's total: 140 chances, 98 expected.

| weeks | totals | reads as |
|---|---|---|
| the first four, one by one | 112, 108, 110, 109 | seven, four, five or six, and five heads |
| the first four, combined | | eleven heads |
| the first eight, combined | | 30 heads |

Four weekly totals were past ten heads while thirty nights, the same tallies,
still read as nothing.  In the many runs, weekly totals passed ten heads in two
weeks, twenty in five and thirty in eight, half the time.  This is chapter 9
again: the reading decides what you can see.  Keep the nightly cell as the
watchman, because it will catch things you did not think to ask about,
including a tally that is too tidy.  When you have one particular question
(is pudding *reliably* better?), add the reading that asks it, and choose it
before you look.

## Is the running cell fair?

We checked.  With the expectation exactly right, three months in four end
within three coins, as the strip in chapter 3 says they should.  Counts tie,
and the ties pull the cell toward tails by a fraction of a coin, even after a
year.  That is too small to matter.

How often you look does matter (chapter 7).  Watch a correct expectation
every night for a year, and about one time in five the cell will have shown
you five heads on some night; one time in 80 it will have shown ten.  Look
once a month and those become one in 10 and one in 240.  So look monthly.

## What the running cell does not say

It does not say why.  It could be the pudding.  It could be the aide standing
by the cart with a tally sheet.  "Eight in ten on pudding nights" is the lead,
and the way to try it is a fortnight of plain cake: does fourteen come back?

It says nothing about any one resident.  Some always take their pills and some
never do (chapter 4).

And a long column is hard on everyone.  Every expectation is a little wrong,
and enough nights will find it.  When the cell reaches a mark after years,
look at the tallies before you rewrite anything.  The difference may be too
small to care about.

## The shop lead's version

A line makes about three rejects a shift.  The shop lead keeps the same
running cell for a quarter, sixty shifts, and looks every twenty.  It reads
two heads, then one head, then one or two heads.  Three shifts along the way
had seven rejects, five or six heads each, and each felt like the start of
something.  The cell absorbed them: 182 rejects against 180 expected.  Nothing
needs changing, and that is a finding too.  The time went into the three bad
shifts and what was on the line those days, not into rewriting the
expectation.

**Spreadsheet.**  Put the list from chapter 4 to one side, with a luck for
every count: counts 0 to 20 in `H2:H22`, then

- how likely, in `I2`: `=ROUND(BINOM.DIST(H2,20,0.7,FALSE),12)`
- its luck, in `J2`: `=SUMPRODUCT((I$2:I$22>I2)*I$2:I$22)+0.5*SUMPRODUCT((I$2:I$22=I2)*I$2:I$22)`

both filled down to row 22.  The tally goes in column B, one night a row from
row 2.  Then four cells, filled down as far as the nights go:

- that night's luck, in `C2`: `=VLOOKUP(B2,H$2:J$22,3,FALSE)`
- its distance, in `D2`: `=CHISQ.INV(C2,1)`
- the running cell, in `E2`: `=CHISQ.DIST(SUM(D$2:D2),COUNT(D$2:D2),TRUE)`
- left over, as one in, in `F2`: `=1/MIN(E2,1-E2)`

Column E is the chapter 9 cell with as many terms as there are nights so far.
Read column F on the ruler.  For a new expectation, copy the sheet, change the
`0.7`, and start the tally at the first night the new expectation has not
seen.  Keep the old sheet going beside it.

**Ask the agent.**  "Here is my tally, one count a night, and my expectation.
Give me the running combined luck after every night, and the coins."
**Check** three rows.  On night 1 the running luck must equal that night's own
luck.  On night 2 it must match the two-luck cell from chapter 9.  The last
night must match column E of your sheet.

**Try it.**

1. Build the sheet and type the first week from the table.  Your column E
   should read three heads on night 7.
2. Type 14 for thirty nights in a row.  The running cell reads in tails, far
   past thirty.  Say why, in the words of chapter 8.
3. Invent ordinary nights with `=BINOM.INV(20,0.7,RAND())` in column B, thirty
   rows.  Press recalculate twenty times and note the month's-end reading each
   time.  How many were within three coins?
4. Pick one count you already keep.  Write the expectation, start the running
   cell, and put a monthly look in your calendar.
5. Your running cell reads eleven heads.  List what you do next, in order,
   before you tell anyone.
