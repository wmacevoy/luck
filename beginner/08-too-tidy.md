# 8. Too tidy

**The question.**  This officer's numbers are right every month.  Is that
good?

A town keeps a record of who its officers pull over, to watch for profiling.
About three in ten of the town's drivers are minority drivers, so that is the
share the town hopes to see.  A sergeant reads the sheets each month.  One
officer makes forty stops a month and reports twelve minority drivers.  Every
month.  Twelve of forty, three in ten, on the nose, for a year.

The usual check passes him.  He is never over.

The officer, the town and every number in this chapter are invented.

*What did you expect* of an officer who stops drivers without regard to race
and writes down what he sees?  Three in ten on average, and not twelve every
time.  Forty stops is a small number and it scatters: an honest month lands on
exactly twelve about one time in seven, and somewhere from nine to fifteen
about three times in four.  The list is the same one as the desserts:
`=BINOM.DIST(k,40,0.3,FALSE)`.

| the year | reads as |
|---|---|
| one month at exactly 12 | four tails |
| twelve months that scatter from 8 to 16 | two or three tails |
| twelve months, never off by more than one | 21 tails |
| twelve months at exactly 12 | 36 or 37 tails |
| twelve months around 17 | twelve heads |

One month on the nose is nothing.  Twelve in a row is past thirty: stop
believing the expectation.  And the expectation here was "he writes down what
he sees".

Honest numbers scatter.  That is the idea of this chapter.  We made up twenty
thousand honest years of forty stops a month.  About one in a thousand read
past ten tails, which is what ten tails means.  The tidiest of them read as
fifteen tails.  Not one had every month within one of twelve.

Look at the last row of the table too.  An officer who stops too many minority
drivers and reports it honestly reads in heads, and the usual check catches
him.  An officer who does the same and then writes down whatever makes the
total come out right reads in tails, and the usual check praises him.  Only a
reading that looks both ways sees the second one.

What the tails do **not** say is what he did.  They say the reports did not
come from the process they claim to come from.  The next step is a different
record that he did not write: the licence file, the camera, the court docket.

> **FILL (Warren):** a real, published case to stand beside the invented officer

## Other places numbers get tidied

Wherever a number is reported by the person it is used to judge, look for too
little scatter.  It has two looks.  A number that sits on a target in the
middle of its list, time after time, reads in tails, like the officer.  A
number that stops at a line, with nearly nothing on the wrong side, reads in
heads.  Heads say how strange and not which way (chapter 3), so look at the
number and ask who is pleased by it.

| the record | honest numbers would | the record shows | reads as |
|---|---|---|---|
| exam papers within three marks of the pass mark | fall on both sides about evenly | 34 of 38 at or above | 21 or 22 heads |
| waits within five minutes of the target | fall on both sides about evenly | 41 of 46 under | 25 heads |
| breaths a minute, twelve rounds | land on 18 one round in eight | 18 every round | 37 tails |
| hand-washing audit, twelve weeks | miss about 2 checks in 20 each week | 240 of 240 | 36 heads |

**Test scores bunched just above the passing mark.**  The pass mark is 60.  A
student's score does not know that.  Papers at 57, 58 and 59 should be about
as common as papers at 60, 61 and 62, so of the papers that close to the mark,
expect about half on each side.  This year there are 4 just below and 34 at or
just above.  It does not say the students did anything.  Scores are written by
markers, and a marker at 59 looks for one more mark.  Some schools tell them
to; then it is a rule and should be written down as one.  Next record: the
same papers marked again by someone who cannot see the first mark.

**Waiting times bunched just under the target.**  A walk-in clinic is meant to
see each patient within 30 minutes.  The clock does not know that either.  Of
the waits logged from 25 to 34 minutes, 41 are under 30 and 5 are over.  An
honest log would be near 23 and 23; a little lopsided, 25 and 21, reads as one
tail.  There is an innocent reading here and it deserves saying: staff hurry
when a patient nears the half hour, and that is what a target is for.  Hurrying
moves real waits.  Writing 29 moves only the log.  Next record: a time nobody
types.  The check-in kiosk, the timestamp on the first set of vitals.

**Vital signs charted the same every round.**  A resting adult breathes about
18 times a minute, give or take 3, and it changes from round to round.  Counted
honestly, a round lands on exactly 18 about one time in eight, and somewhere
from 15 to 21 about three times in four.  One round charted 18 is four tails:
nothing.  Twelve rounds charted 18 is 37 tails.  A nurse who counts for half a
minute and doubles will chart only even numbers, and twelve such rounds still
scatter and read as three tails.  That is a shortcut, and the reading can tell
it from a number that was never counted.  And if the patient is on a machine
that sets the rate, 18 every round is the truth, and it is your expectation
that was wrong.  Next record: count it yourself on the next round, with a
watch, for the whole minute.

**An audit that scores 100% every week.**  Twenty hand-washing checks a week.
Suppose a good ward does nine in ten.  Then a perfect week is one in eight,
and worth nothing.  Twelve perfect weeks are 240 of 240 where you expected 24
misses, and that is 36 heads.  Now do what Part Two does and ask what you
would have to expect instead.  If the ward really does 99 in 100, then 240 of
240 comes one time in 11: three heads, ordinary.  So the audit says one of two
things.  The ward washes its hands 99 times in 100, or the audit is not seeing
the ward.  Decide which you believe before you file it.  Next record: an
auditor from another unit, on a day nobody was told.

In all four the tails or heads say the same thing they said about the officer,
and no more.  The record did not come from the process on its label.  They do
not say who, or why, or that anyone meant harm.  A tidy number is very often
someone doing what they were rewarded for.

**Spreadsheet.**  One luck per month from the chapter 4 sheet, with the counts
0 to 40 in column A and `=ROUND(BINOM.DIST(A2,40,0.3,FALSE),12)` beside them.
Then all twelve into one with the cell from chapter 9.  With the twelve lucks
in G2 to G13 it is:

`=CHISQ.DIST(SUMPRODUCT(CHISQ.INV(G2:G13,1)),12,TRUE)`

For the bottom rows of the officer's table, chapter 2 is enough.  An exact
twelve is `=1/BINOM.DIST(12,40,0.3,FALSE)`, one in seven.  Put that in D3, and
twelve times in a row is `=D3^12`: about 34 doublings, which says the same
thing as the table.

For a line (the pass mark, the wait target), with $k$ on one side out of the
$n$ close to it, the left over as one in so many is:

`=1/(2*BINOM.DIST(MIN(k,n-k),n,0.5,TRUE)-BINOM.DIST(k,n,0.5,FALSE))`

The breaths: an honest count of exactly 18 is
`=NORM.DIST(18.5,18,3,TRUE)-NORM.DIST(17.5,18,3,TRUE)`.  The audit:
`=1/0.9^240`, and `=1/0.99^240` for the ward that does 99 in 100.

**Ask the agent.**  "Here are twelve monthly counts and the share I expected.
Are they too close to it?"  For a line: "Here is every score.  How many are
within three marks of 60, and how many of those are on each side?"

**Check** that it read both directions, not only "too far".  An agent asked
whether numbers are unusual will often look only for numbers that are far off,
and report a year of exact twelves as fine.  Count the months that hit the
target exactly yourself, and compare with one in seven.

**Try it.**

1. Take twelve months of any number you report against a target.  How many
   landed exactly on it?  How many would you expect, from the list?
2. An honest month of forty stops lands on 11, 12 or 13 about two times in
   five.  Use chapter 2 to say how many doublings twelve such months in a row
   come to.  (We get about 16.)
3. An honest count of breaths is exactly 18 about one time in eight.  How many
   doublings is twelve rounds in a row?  (About 35.)  Why is that close to the
   37 tails in the table?
4. Your unit's audit is perfect for twelve weeks, twenty checks a week.  What
   would you have to expect of the unit for that to read as three heads or
   fewer?  Do you believe it?
5. Find one thing you chart that you write the same nearly every time.  For a
   week, measure it properly and write what you get.  Does it scatter?
