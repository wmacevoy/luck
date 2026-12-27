# 9. Split the expectation

**The question.**  Was it the new night crew?

A nurse on a thirty-bed ward keeps the falls log.  In September the regular
night crew was moved to another floor and a new crew came on.  By December she
has a feeling about the nights, and a feeling is not something she can take to
the unit manager.  She has the log.  (The ward and its numbers are invented,
like everything in this book.)

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| falls | 1 | 2 | 0 | 1 | 3 | 1 | 2 | 1 | 4 | 5 | 3 | 5 |
| night crew | regular | regular | regular | regular | regular | regular | regular | regular | new | new | new | new |

*What did you expect?*  The same thing she wrote down in chapter 5, long before
this year: two or three falls a month.

**Expectation A:** $2.5$ a month, every month.

## Three readings of one year

Chapter 7 said the same data can be read more than one way, and that the
reading decides what you can see.  Here are three.

**The year's total.**  A expects 30 falls in twelve months.  The log has 28.
That reads as two tails.  Nothing.

**Month by month.**  Read each month against $2.5$ with the sheet from chapter
5, then put the twelve lucks together (the cell is below).  One or two heads.
Nothing again.  The worst single months had five falls, which is four heads,
and chapter 5 already said a month like that comes about once a year.

Neither reading asks her question.  The total adds the bad months to the good
ones, and they cancel.  The month-by-month reading sees twelve small surprises
and has no idea which months belong together.  Her question does: it names
four of them.

**By crew.**  Four months with the new crew, eight with the regular one.  A
expects 10 falls in the four and 20 in the eight.

| | expected under A | seen | luck | left over | reads as |
|---|---|---|---|---|---|
| new crew, 4 months | 10 | 17 | 0.97 | one in 32 | five heads |
| regular crew, 8 months | 20 | 11 | 0.96 | one in 26 | five heads |
| both together | | | 0.99 | one in 88 | six or seven heads |

Seventeen where she expected ten, and eleven where she expected twenty.  The
year was not a quiet year with $2.5$ falls a month.  It was two different
years, one too high and one too low, that add up to an ordinary total.

## Two lucks into one

The last row of that table is new.  It takes two lucks and gives back one, and
it is one spreadsheet cell:

`=CHISQ.DIST(CHISQ.INV(L1,1)+CHISQ.INV(L2,1),2,TRUE)`

Why it works, in one sentence: `CHISQ.INV` turns each luck into a distance
from what you expected (squared), squared distances add the way the sides of a
right triangle do, and `CHISQ.DIST` turns the total back into a luck.  The
long version is in *Luck*.  You do not need it to use the cell.

You do need one thing.  **The readings you combine must not affect each
other.**  This is the "and" of chapter 2.  Falls in March do not change falls
in October, so the two crews' totals can go in the cell together.  The year's
total and the new crew's total cannot: one contains the other.  Neither can two
readings of the same months.  If knowing one reading tells you something about
the next, do not combine them.

## What would she have to expect instead?

This is the second question of the book, and it is the first time we have
asked it.  The year is not ordinary under A.  Under what would it be?

**Expectation B:** $1.5$ a month with the regular crew, $4$ a month with the
new one.

| | expected under B | seen | luck | left over | reads as |
|---|---|---|---|---|---|
| new crew, 4 months | 16 | 17 | 0.25 | one in 4 | two tails |
| regular crew, 8 months | 12 | 11 | 0.11 | one in 9 | three tails |
| both together | | | 0.06 | one in 17 | four tails |

Under B the year is ordinary.  The surprise is gone, and what had to change to
make it go was the night crew.  That is her lead.

## What this does not say

**Six or seven heads is a second look, not a proof.**  It is about one in 90,
and it is short of ten.  A year that splits this badly comes to some ward, in
some year, with nothing behind it.

**It does not say the crew is the reason.**  It says that an expectation split
where the crew changed fits the year.  Other splits can do the same.  The
charge nurse points out that the ward was full in May and again from September
on, because the floor above was closed for the autumn.

**Expectation C:** $4$ a month when the ward is full, $1$ a month when it is
not.

| | expected under C | seen | luck | left over | reads as |
|---|---|---|---|---|---|
| full ward, 5 months | 20 | 20 | 0.09 | one in 11 | three or four tails |
| other months, 7 | 7 | 8 | 0.36 | one in 3 | one or two tails |
| both together | | | 0.11 | one in 9 | three tails |

C makes the year ordinary too.  B and C disagree about one month only.  In May
the ward was full and the crew was the regular one, and three falls is three
heads under B and two or three tails under C.  One month cannot choose between
them.  This year's log will never tell her whether it was the crew or the
crowding, because the two arrived in the same months.

So what had to change is her best lead on why, and no more than that.  A lead
tells her where to look.  She can walk the ward at two in the morning and see
what the new crew does on rounds.  She can count the staff per bed in the full
months.  And she can wait for the months where B and C disagree, a full ward
with the regular crew or a quiet one with the new crew, and read those.
Choosing between two expectations is chapter 12.

**B reads a little too ordinary.**  Four tails is not much.  But B's numbers
were chosen after seeing the year, and an expectation that has seen the
answers will always agree with them.  That is the next chapter.

One caution about how she got here.  She read one split, the one her question
named before she opened the log.  If she had tried the year by crew, by
season, by day of the week and by who was charge nurse, and kept the split
with the most heads, chapter 7 would charge her for looking at four things.

## The same idea on a ranch

A rancher calves 120 head and expects one calf in twenty to need help: six.
This spring eight did.  Eight against six reads as one or two heads, and he
would not think about it again, except that it felt like a hard spring.

Twenty-four of the 120 were heifers having their first calf.  Seven of them
needed help.  One of the 96 older cows did.

Under one in twenty, he expected one or two of the heifers and about five of
the cows.  Seven heifers reads as 14 heads, one cow reads as four heads, and
both together read as 14 heads.  The total hid it the same way the nurse's
total did: too many in one group, too few in the other.

Split the expectation: one in four for a heifer, one in thirty for a cow.
That expects six heifers and about three cows.  Seven reads as one tail, one
reads as one or two heads, and both together as one tail.  Ordinary.  He knew
heifers were harder.  His written expectation did not, and now it does: next
spring he reads the heifers against one in four, and a spring with seven is
not a hard spring.

Other splits to try on your own numbers: weekday and weekend, day shift and
night shift, before and after a change, the new hires and the old hands.  Pick
the split your question names.

**Spreadsheet.**  One column per group.  The list is the one from chapter 5,
with the group's expected total in place of the month's.

- `A1`: `expected`.  `B1`: `10`.  `C1`: `20`.
- `A2`: `seen`.  `B2`: `17`.  `C2`: `11`.
- `A3`: `how likely`.  `B3`: `=ROUND(POISSON.DIST(B2,B$1,FALSE),12)`
- `A4`: `luck`.  `B4`:
  `=SUMPRODUCT((B6:B66>B3)*B6:B66)+0.5*SUMPRODUCT((B6:B66=B3)*B6:B66)`
- `A6` down to `A66`: the counts 0 to 60.
- `B6`: `=ROUND(POISSON.DIST($A6,B$1,FALSE),12)`, filled down to `B66`.
- Copy `B3`, `B4` and `B6:B66` one column to the right for the second group.
- Both together, in any empty cell:
  `=CHISQ.DIST(CHISQ.INV(B4,1)+CHISQ.INV(C4,1),2,TRUE)`
- Left over, as one in: `=1/MIN(L,1-L)` with that cell for `L`.  Then the ruler.

You should see $0.969$ and $0.962$ in row 4, $0.989$ for both together, and
one in 88.  Now type `16` and `12` into `B1` and `C1`.  That is expectation B,
and the sheet reads $0.245$, $0.114$ and $0.057$: one in 17, on the tails side.
Changing what you expect is two cells.

For three lucks, add a third `CHISQ.INV` and change the `2` to `3`.  For many,
put `=CHISQ.INV(luck,1)` beside each luck, say in `H6` to `H17`, and use
`=CHISQ.DIST(SUM(H6:H17),COUNT(H6:H17),TRUE)`.  It is the same cell.

**Ask the agent.**  "Here are my twelve months, which crew worked each one,
and two expectations.  Read each expectation by crew and tell me the coins for
each group and for both together.  Tell me which readings you combined."

**Check** one group in the sheet above: the new crew, 17 against 10, should be
five heads.  Then check what it combined.  If it put the year's total in with
the groups, or read the same months twice, the readings affect each other and
the combined number is wrong, however carefully it was computed.

**Try it.**

1. Split the nurse's year a different way, January to June and July to
   December, and read expectation A on the two halves.  Is it as strange as
   the split by crew?  Why would you expect less?
2. Build the rancher's sheet with `BINOM.DIST` from chapter 4 for the two
   lists (the counts 0 to 24 for the heifers, 0 to 96 for the cows).  Then
   change the cows from one in thirty to one in fifty.  What happens to the
   reading for both groups together?
3. Take a log of your own with a total that looks ordinary.  Before you open
   it, write down the split your own question names.  Then read each group.
4. Name two readings in your work that affect each other, and so cannot go in
   the combining cell together.
5. For a split that made your numbers ordinary, find a second split that would
   do it as well.  What record would have to exist to tell the two apart?
