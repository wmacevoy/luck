# 6. Measurements

**The question.**  The class took ten minutes to settle after recess.  Is that
unusual?

A kindergarten teacher brings the class in from recess.  Coats come
off, there is a line at the water fountain, somebody cannot find the carpet
square that is theirs.  The teacher looks at the clock when the door closes
and again when circle time can start, and writes the minutes in the corner of
the plan book.  Today it was ten.  It felt long.  (The class and its minutes
are invented.)

*What did you expect?*  A count has a list: none, one, two, three.  A
measurement does not, because between six minutes and seven there is six and
a half.  For a measurement the list becomes a curve, a hill that is high over
the usual values and low over the rare ones.  You write down two things about
the hill: where its top is, the **middle**, and how wide it is, the
**spread**.

The teacher's expectation: this class settles in about 6 minutes, give or take
2.

**Where the middle and the spread come from.**  From the plan book, and from
the weeks before this one.  The teacher has eight weeks of school days, forty
of them, and tallies the minutes:

| minutes | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|
| days | 3 | 7 | 9 | 8 | 5 | 3 | 2 | 1 | 1 | 1 |

In a spreadsheet, with the forty values in a column, the middle is
`=AVERAGE(A2:A41)` and the spread is `=STDEV.S(A2:A41)`.  They come to $6.0$
and $2.1$.  Say them the way you would say them aloud: 6, give or take 2.

Then check the words against the tally.  "Give or take 2" should cover most
days, and it does: 32 of the 40 were from 4 to 8 minutes.  Twice that, from 2
to 10, should cover nearly all of them: 38 of the 40.  If your spread does not
pass that check, do not use it.

Today's ten does not go in the column.  The expectation is what you thought
before today, and a day cannot be surprising to a column that already holds
it.  With forty past days the harm would be small.  With few it is not.  A
new teacher with one week of days, at 5, 6, 7, 4 and 8 minutes, reads a
ten-minute day as six or seven heads.  Put the ten into the column first, and
the same day reads as three heads.

**The bell curve.**  The most common hill is the bell: the same on both
sides of the middle.  On a bell, the values more likely than yours are the
ones closer to the middle than yours, on either side.  So the luck of a value
is the share of the hill between the value and its mirror image across the
middle:

`=2*ABS(NORM.DIST(x,middle,spread,TRUE)-0.5)`

| settled in | luck | left over | reads as |
|---|---|---|---|
| 5 minutes | 0.38 | one in 3 | one or two tails |
| 10 minutes | 0.95 | one in 22 | four or five heads |
| 2 minutes | 0.95 | one in 22 | four or five heads |

Ten minutes and two minutes read the same.  Both are two spreads from the
middle, and the coins do not care which side.  A day that far out, long or
short, comes about one school day in 22, which is once a month.

**When the hill is not a bell.**  Look at the tally again.  The class has
never settled in under 3 minutes.  It has taken 10 or more on three days of
the forty.  The hill is steep on the short side, because nobody settles in no
time at all, and it trails off on the long side.  The bell does not know that.
It reads a 12-minute day as eight or nine heads, one school day in 370, about
once in two school years.  The plan book has one in eight weeks.

The idea survives; only the mirror moves.  The luck of a value is still the
share of the hill that is more likely than it.  That share still lies between
the value and one other value, on the far side of the top: the value that is
*equally likely*.  On a bell that other value is the same distance out.  On a
lopsided hill it is not.  In the tally, 8 minutes happened on three days and
so did 3 minutes.  Three is the mirror of eight: two minutes short of the
top, against three minutes long.

You do not need a formula for a lopsided hill.  Whole minutes are a list, and
the tally is how likely each one has been.  That is chapter 3.  For a
ten-minute day: 37 of the forty days had a length that was more common, and 3
had a length that was just as common (the 10, the 11 and the 12), half of
which is $1.5$.  The luck is $38.5$ out of 40.

| settled in | days of 40 | luck | left over | reads as |
|---|---|---|---|---|
| 5 minutes | 9 | 0.11 | one in 9 | three tails |
| 3 minutes | 3 | 0.80 | one in 5 | two heads |
| 8 minutes | 3 | 0.80 | one in 5 | two heads |
| 10 minutes | 1 | 0.96 | one in 27 | five heads |
| 12 minutes | 1 | 0.96 | one in 27 | five heads |

The count and the bell agree about ten minutes: five heads, more or less.
They disagree about twelve, and the count is the one that has met this class.

The count has its own limit.  Forty days cannot say more than six heads, which
is one in 80, however odd the day.  A two-minute day, never yet seen, reads as
"rarer than anything in eight weeks" and no further.  The bell reaches further
because it guesses the shape.  The count guesses nothing and is short-sighted.
Where both can see, and they disagree, believe the count.

If your measurements are not in whole units, group them first: to the nearest
minute, the nearest pound, the nearest ten.  How you group is a choice, and
chapter 7 is about choices like that.

**What the reading does not say.**  Ten minutes is about five heads either way:
a long day, of the kind that comes once a month.  The reading does not say
why, and at five heads it does not say there is a why.  Write beside the ten
what was different, if anything was: indoor recess, a substitute next door, a
birthday.  A run of long days is another matter, and changing the length of
recess to see what happens is chapter 10.

**The lab's version.**  A lab's reference range is usually the middle 95% of
healthy people: about two spreads either side of the middle.  Its edge is one
in 20, four heads.  So "outside the reference range" starts at about four
heads, which one healthy person in twenty will show on any one test.  On a
panel of twenty tests, a healthy person has at least one result outside its
range about two times in three.  That is chapter 7 again.

Notice where the lab's middle and spread came from: other people.  If you
have this patient's own past results, they are a column too, and usually a
narrower hill.  A value inside the range can still be a long way from where
this patient always is.

**Spreadsheet.**  Past values in A2 to A41.  Then:

- middle, in G1: `=AVERAGE(A2:A41)`
- spread, in G2: `=STDEV.S(A2:A41)`
- today's value, in G3: `10`
- luck on the bell, in G4: `=2*ABS(NORM.DIST(G3,6,2,TRUE)-0.5)`
- left over, as one in, in G5: `=1/MIN(G4,1-G4)`

The `6` and `2` in G4 are typed by hand, rounded the way you said them.

For the count, put the lengths 1 to 13 in C2 to C14, and fill these down
beside them:

- days, in D2: `=COUNTIF(A$2:A$41,C2)`
- luck, in E2:
  `=(SUMPRODUCT((D$2:D$14>D2)*D$2:D$14)+0.5*SUMPRODUCT((D$2:D$14=D2)*D$2:D$14))/40`

Row 11 is the ten-minute day, with luck $0.96$.  A length that was never seen
shows 0 days and a luck of exactly 1.  Read that as "past what this column
can say".  Change the `40` to how many past values you have.

**Ask the agent.**  "Here are forty past values and today's.  Do not include
today's in the expectation.  What are the middle and the spread, does a bell
curve fit, and what is the luck of today's value?"

**Check.**  Its middle and spread should match G1 and G2.  Ask it how many of
the past values fall within one spread of the middle and within two, and count
them yourself.  If it says the bell fits, ask what it reads for your largest
past value, and whether you have seen days like that more often than it says.

**Try it.**

1. Pick something you measure and have written down at least twenty times:
   minutes, pounds, degrees, dollars.  Leave today out.  Find the middle and
   the spread, say them aloud, and count how many past values are within one
   spread and within two.
2. With a middle of 6 and a spread of 2, read a 9-minute day, a 7-minute day
   and a 1-minute day on the bell.  Then look at the tally.  Which of the
   three readings do you trust least?
3. Tally your own values.  Is the hill the same on both sides?  Pick a value
   on the long side and find its mirror: the value on the other side that has
   happened about as often.
4. Put today's value at the bottom of the column and watch the middle, the
   spread and the reading.  Take it out again.
5. A test has a reference range of 70 to 100.  Take the middle as 85 and the
   spread as $7.5$, which puts the edges two spreads out.  Read a result of
   105.  What else would you want to know before acting on it?
