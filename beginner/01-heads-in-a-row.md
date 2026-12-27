# 1. Heads in a row

**The question.**  How strange is strange?

A paramedic station runs two crews on the day shift.  Every morning the shift
lead tosses a coin.  Heads, crew A is first out and takes the first call.
Tails, crew B is.  The crew that is second out starts the day checking the rig
and finishing its coffee.

Crew A has been first out seven mornings running.  Its driver would like to
see the coin.

(The station is invented, and so is every other number in this chapter.)

*What did you expect?*  Write it down before looking at anything: the coin is
fair.  Heads half the mornings, tails the other half, and no toss cares how
the last one fell.

## Counting in coins

Flip a coin until it comes up tails.  How many heads did you get first?

| heads in a row | happens one time in |
|---|---|
| 1 | 2 |
| 2 | 4 |
| 3 | 8 |
| 4 | 16 |
| 5 | 32 |
| 7 | 128 |
| 10 | about a thousand |
| 20 | about a million |
| 30 | about a billion |

Each extra coin doubles it.  That is all there is to the unit, and it works
backwards too.  If something happens one time in 32, count the doublings to
reach 32: two, four, eight, sixteen, thirty-two.  Five.  It is as strange as
five heads in a row.  One time in 30 is near enough: about five heads.

**That is the only arithmetic in this book: say it as "one in so many", then
count doublings.**

So the driver's seven mornings are one in 128, if you had named those seven
mornings before the first toss.  Seven heads.

## A feel for the sizes

Three heads is nothing, and five is not much.  In a class of thirty where
everyone flips five coins, someone gets all five the same about six times in
seven ($0.86$).

Ten heads is one in about a thousand.  If you flipped ten coins every morning,
you would see all ten come up heads about once in three years.  You would
remember the morning.  It is worth a second look, and a second look is all it
is worth: it does happen.

Twenty heads is one in about a million.  Twenty coins every morning, and you
wait about 2,900 years.

Thirty heads is one in about a billion.  If all eight billion people on earth
flipped thirty coins each, seven or eight of them would get thirty heads.  Not
you, and not anyone you know.  When your own week reads as thirty heads, the
coins are not what happened.  What you expected is wrong.

## Tails

Tails are for the other direction.  Something can be strange because it is too
close to what you expected: the chart where every reading is the same, the
count that comes out exactly on target every single month.  Those are counted
the same way and called tails.  Five tails is as *tidy* as five heads is
strange.  Chapter 3 says how to tell which you have, and chapter 8 is about
tails that matter.

![The ruler: coins on the left, "one in so many" on the right.](ruler.png)

The ruler is the table as a picture.  Find "one in so many" on the right and
read the coins on the left.  Within three coins of the middle, either way, is
nothing.  Around ten is worth a second look.  At thirty, stop believing what
you expected.  The ruler is printed again on a card at the back of the book.
Keep it where you keep your pen.

## What seven heads does not say

It does not say the coin is bad.  Seven is past nothing and short of a second
look.

It also was not named in advance.  Nobody said on the first morning, "watch
the next seven."  The driver looked back and found the run.  The shift lead
has tossed that coin every morning for a year, and a year of 365 tosses has
seven heads in a row somewhere in it about three years in four.  It has seven
in a row for one crew or the other nearly every year.  A stretch you found by
looking back over a long record is not the same thing as a stretch you called
before it happened.  Chapter 7 says what the looking costs.

What to do next costs nothing.  Look at both sides of the coin.  Then start
counting from today.  If the next ten mornings are heads too, that run *was*
named in advance, it is one in a thousand, and the station needs a different
coin.

## Anything that is "one in so many"

The unit is not about coins.  Anything you can say as "one in so many" reads
on the ruler.

A rancher knows that about one calf in twenty needs help.  Double: two, four,
eight, sixteen, and the next doubling, thirty-two, is past twenty.  Four
heads.  One calf that needs help is not news.

| one in | doublings | reads as |
|---|---|---|
| 9 | 8 is three, 16 is four | three heads |
| 20 | 16 is four, 32 is five | four heads |
| 30 | 32 is five | five heads |
| 100 | 64 is six, 128 is seven | six or seven heads |
| 250 | 256 is eight | eight heads |
| 1000 | 1024 is ten | ten heads |

When the number lands between two doublings, say the one it is close to, or
say both.  Nothing in this book turns on half a coin.

**Spreadsheet.**  Put `=IF(RAND()<0.5,"H","T")` in cell A1 and fill it down to
row 200.  That is two hundred flips.  To find the longest run without
squinting, type `1` in B1, put `=IF(A2=A1,B1+1,1)` in B2 and fill it down to
row 200, and put `=MAX(B1:B200)` in C1.  Press recalculate (F9) and read C1
again.  For the doublings, `=2^5` is 32.

What to notice: long runs are ordinary.  Two hundred flips nearly always hold
a run of six somewhere.  They hold a run of seven on about four sheets in
five, a run of eight on more than half, and a run of ten on about one sheet in
six.  Ten in a row *somewhere in two hundred* is not ten heads on the ruler.
Ten in a row *starting from the top of the sheet* is.

**Ask the agent.**  "Something happens one time in 250.  How many heads in a
row is that as strange as?"  **Check** by doubling from two until you reach or
pass 250: 2, 4, 8, 16, 32, 64, 128, 256.  Eight doublings, eight heads.  If it
answers $7.97$, that is the same answer with decimals this book does not use.

You can also ask it to do the flipping: "Flip 200 coins, a thousand times
over, and tell me how often the longest run was seven or more."  **Check**
against your own sheet: recalculate twenty times and tally.  Both should come
out near four in five.

**Try it.**

1. Flip a real coin until it comes up tails and write down how many heads came
   first.  Do it twenty times.  How many of the twenty gave three heads or
   more?  Find three heads in the table and say whether your count fits.
2. Read each of these on the ruler, by doubling: one in 50, one in 500, one in
   5000.
3. Write down three things from your own work that you would call rare.  Say
   each as "one in so many": one night in so many, one student in so many, one
   shift in so many.  Read each in heads.  Is any of them past ten?
4. Thirty-two people each flip five coins.  How many of them do you expect to
   get five heads?  What would you say to that person about their coin?
5. Make the spreadsheet above and recalculate it twenty times, writing down C1
   each time.  What was the shortest longest run you saw?  Then say in your own
   words why the driver's seven mornings are not yet a reason to replace the
   coin.
