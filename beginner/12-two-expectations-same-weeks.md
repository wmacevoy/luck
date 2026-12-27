# 12. Two expectations, same weeks

**The question.**  One more medic, or more time off?

The station has kept track since the month of nine (chapter 5).  Sixty calls
waited for a crew this year.  The chief says the station is short a medic.
The crews, who work 24-hour shifts, say they are tired.  The log in this
chapter is invented.

Start with what the total says.  Four a month was the expectation, so 48 in a
year, and 60 reads as three or four heads.  That is nothing much, and it would
not say what to do if it were more.  A total has no opinion about medics or
sleep.

*What did you expect?*  There are two answers in the room, so write down both.
They agree that sixty calls waited.  They disagree about *when* calls wait.

- **More hands:** calls wait when the station is busy, at any hour of the
  shift.  First half of the shift and second half should be even: 30 and 30.
- **More rest:** calls wait when crews are slow to turn around, late in the
  shift.  Twice as many in the second half: 20 and 40.

The log says 16 in the first half and 44 in the second.

| | first half | second half | both together |
|---|---|---|---|
| seen | 16 | 44 | |
| more hands expects | 30 | 30 | |
| reads as | seven heads | six heads | nine or ten heads |
| more rest expects | 20 | 40 | |
| reads as | one head | one tail | one tail |

Read by half of the shift, "more hands" is about one in seven hundred, and
"more rest" is ordinary.

Now read the same sixty calls by busy and quiet months.  Both expectations say
the same thing here (the busy months have more calls, so 33 and 27), the log
says 37 and 23, and both read as nothing.  This reading cannot tell them
apart.  **Only a reading on which the two expectations disagree can choose
between them.**  Before you count anything, ask each expectation what it says
the count will be.  If they give the same answer, count something else.

## A lead, not a verdict

The lead is rest.  Here is what the table does not say.

It does not say the station has enough hands.  It says calls do not wait
evenly across the shift, which is the one thing "more hands" was written to
claim.  A station can be tired and short at once.

It does not say rest is the cause.  Late in the shift is also after dark, and
after the day's transfers.  And if "twice as many" was settled after someone
had looked at the log, it has seen the answers (chapter 10).

So the lead gets tried: a longer break in the middle of the shift.  Write down
first what each side says will happen to the late calls.  If the break does
nothing, they keep coming at 40 a year.  If rest was the trouble, they fall to
20, the same as the early ones.

- **One month** is about three late calls against about two.  A month with two
  or three reads as nothing under both.  One month cannot choose.
- **Six months** is 20 against 10.  If ten late calls come, "the break did
  nothing" reads as five or six heads.  If twenty come, "the break worked"
  reads as eight or nine.  That is a lean.
- **A year** is 40 against 20, and the wrong one reads as ten heads or more.

So the answer for the budget meeting is: the lead is rest, the trial costs
less than a medic, and it will take most of a year to know.  Keep two running
cells, one for each expectation (chapter 11), and look monthly.

## When someone hands you a number

An administrator, a vendor or a newspaper gives you a number and a
conclusion.  You were not there when it was counted.  Four questions put it
where you can read it.

**What did you expect?**  A number is surprising only against an expectation.
"Falls are down by a third" needs a "from what", written down before the
counting.

**What did you count?**  The reading decides what can be seen (chapter 7).
Per month or per resident, all the wards or one, the whole year or since the
new floor went in.

**How many things did you look at?**  The best of eight costs three coins,
and the best of thirty costs five.

**Did you decide that before or after you looked?**  An expectation, a
reading or a stopping day chosen afterwards has seen the answers.

Then put their claim beside your own expectation, on the same count, in coins.

A rancher expects one calf in twenty to need help.  A feed vendor says that on
its mineral it is one in fifty, and shows a herd: 150 calvings, 2 that needed
help.  The herd is invented.

| | expects, of 150 | seen | reads as |
|---|---|---|---|
| the rancher: one in twenty | 7 or 8 | 2 | five heads |
| the vendor: one in fifty | 3 | 2 | one or two tails |

The vendor's expectation fits the herd and the rancher's is five heads out.
Then the third question.  The mineral was tried on eight herds, and this was
the best one.  Three coins come off, and five heads become two.  The brochure
is a herd the rancher's own expectation would have produced, somewhere among
eight.

The reading that can choose is all eight herds: 1200 calvings, where the
rancher expects 60 and the vendor 24.  Those disagree by plenty.  If the count
is near 24, the rancher's expectation reads as 23 heads.  If it is near 60, the
vendor's reads as 32.  If it is 42, the rancher's reads as six heads and the
vendor's as eleven: the mineral may do something, and less than the brochure
says.  Until the vendor shows all eight, there is nothing here to read.

No one in this exchange was called a liar.  The rancher asked what was
expected, what was counted and how many were looked at, and said the answer in
coins.

**Spreadsheet.**  One sheet holds an expectation and its reading.  Expected
counts go in row 1 (`B1` and `C1`), seen counts in row 2, and the counts 0 to
100 in `A6:A106`.

- the list, in `B6`: `=ROUND(POISSON.DIST($A6,B$1,FALSE),12)`, filled down to
  row 106 and across to column C
- the luck, in `B3`: `=SUMPRODUCT((B6:B106>INDEX(B6:B106,B2+1))*B6:B106)+0.5*SUMPRODUCT((B6:B106=INDEX(B6:B106,B2+1))*B6:B106)`,
  filled across to `C3`
- both together, in `B4`: `=CHISQ.DIST(CHISQ.INV(B3,1)+CHISQ.INV(C3,1),2,TRUE)`

Type 16 and 44 in row 2.  With 30 and 30 in row 1 the sheet is "more hands".
Type 20 and 40 over them and it is "more rest".  The log did not change.  Only
the expectation did.

**Ask the agent.**  "Here are my counts and two expectations.  Read the counts
under each, by this split, and give me the coins.  Then tell me a split on
which the two expectations would expect different counts."  **Check** the
coins in the sheet above.  Check its split by hand: write what each
expectation expects in each part.  If the two rows match, the split cannot
choose, whatever the agent says.

**Try it.**

1. In the station sheet, try a third expectation: three times as many in the
   second half, 15 and 45.  Does the log choose between it and "more rest"?
2. Take a question from your own work that has two explanations.  Find a count
   on which they disagree, and write down what each expects before you count.
3. Find a count on which your two explanations agree.  What would be wasted by
   collecting it?
4. Take a number from a newsletter, a vendor or a memo.  Answer the four
   questions for it.  Which ones can you not answer, and whom would you ask?
5. The rancher gets the eight herds: 30 of 1200 needed help.  Read it under
   both expectations with the chapter 4 sheet.

You look after something, and you knew what an ordinary week looked like
before you opened this book.  The question was always yours: is this
different, or am I seeing things?  It is still yours, and you can now answer
it on paper, in coins, with an expectation anyone can read and argue with.
When the week surprises you, change what you expect and try it on weeks it has
not seen.  When someone else is surprised for you, ask what they expected.
You should never have to take anyone's word, and that includes ours.
