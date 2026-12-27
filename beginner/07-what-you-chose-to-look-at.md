# 7. What you chose to look at

**The question.**  I checked all thirty students and one stands out.  So?

A third-grade teacher has thirty students.  Every Friday each one reads aloud
for a minute and she writes down the words read correctly.  By November she
knows each child's usual number and how much it moves from week to week.  This
Friday she goes down the sheet and stops at one name.  The girl usually reads
about 95 words.  Today she read 73.

The class and every number in this chapter are invented.

*What did you expect?*  Each child reads about their own usual, give or take
their own spread.  For this girl that is 95, give or take 9.  It is the
expectation of chapter 6, written thirty times, once for each child.

## The strangest of thirty

Read by the chapter 6 sheet, 73 against 95 is six heads: one in 69.  That is
the right reading for a child the teacher had picked *before* she looked.

She did not pick first.  She looked at thirty children and stopped at the
strangest one.  And among thirty ordinary children, the strangest is always
somebody.  We made up twenty thousand classes of thirty in which nothing at
all was wrong, and wrote down the strangest child in each.

| the strangest of thirty is past | how often, with nothing wrong |
|---|---|
| three heads | 49 classes in 50 |
| five heads | six classes in ten |
| seven heads | one class in five |
| ten heads | one class in 35 |
| fifteen heads | one class in 1100 |

In the middle class of the twenty thousand, the strangest child read as five
or six heads.  So six heads, found by going down the sheet, is what an
ordinary Friday looks like.

**The rule.**  Looking at $n$ things and reporting the strangest costs the
doublings to reach $n$.  Thirty is about five doublings: two, four, eight,
sixteen, thirty-two.  So take five coins off.

The same thing without counting: divide the "so many" by how many you looked
at.  A child at one in 1000, found among thirty, is about one in 33.  Ten
heads become five.  A child at one in 32, found among thirty, is about one in
1, which is to say the child you expected to find.

| the girl's 73 words | luck | left over | reads as |
|---|---|---|---|
| read alone | 0.99 | one in 69 | six heads |
| read as the strangest of thirty | 0.65 | one in 3 | one or two heads |

Dividing gives one in 2; the spreadsheet cell below gives one in 3.  Dividing
runs a little low when it leaves only a coin or two, and by then the answer is
"nothing" either way.

## What that does not say

It does not say she is fine.  It says the sheet alone is no reason to think
anything has changed for her, because a sheet of thirty nearly always has
someone on it who looks like this.

What to do next costs nothing.  Write her name down now and read her again
next Friday.  That time you chose her before you looked, so her reading is
taken alone, at full price.  If she reads 73 again, that is six heads you did
not go looking for.

Count the looks you did not report, too.  Thirty children on four subjects is
a hundred and twenty looks, about seven doublings.  Thirty children every
Friday for a term is several hundred.  The cost is set by everything you would
have stopped at, not only by what you stopped at.

## The same roll, read four ways

Choosing which child is one kind of choosing.  The other is choosing *what to
count*, and it matters more.  We call that choice a **reading**.

Roll two dice, one red and one green, and get two sixes.

| the reading | what happened | luck | left over | reads as |
|---|---|---|---|---|
| the pair, in order | red 6, green 6 | 0.50 | one in 2 | one head |
| the sum | 12 | 0.97 | one in 36 | five heads |
| how many sixes | 2 | 0.99 | one in 72 | six heads |
| a double, or not | a double | 0.92 | one in 12 | three or four heads |

Look at the first row.  Read as an ordered pair, there are 36 things that
could happen and all of them are equally likely.  Nothing was more likely than
double six, and all of it was equally likely, so the luck is half of
everything: one half.  That is true of every roll.  Red 2 and green 5 has luck
one half.  This reading gives the same answer whatever happens.  It sees
nothing, and it never will.

The sum sees something because it puts rolls together: six different rolls
make a 7 and only one makes a 12.  A reading can only see a difference between
the groups it makes.  None of the four rows is wrong.  They answer four
different questions about one roll.

## Back to the class

The teacher's sheet, read child by child, is close to the ordered pair: thirty
separate answers, each compared with itself.  It can see one child change.  It
cannot see the class.

So read the same sheet another way.  If nothing has changed, each child is as
likely to be under their usual as over it, so expect about 15 of the thirty
under.  The list is the one from chapter 4, with one in two:
`=BINOM.DIST(k,30,0.5,FALSE)`.  On this Friday, 24 of the thirty read fewer
words than they usually do.

| the reading | luck | left over | reads as |
|---|---|---|---|
| the strangest child of thirty | 0.65 | one in 3 | one or two heads |
| how many are under their usual: 24 of 30 | 1.00 | one in 1100 | ten heads |

No child stands out, and the class does.  That is worth a second look, and the
second look is not at the girl.  It is at the Friday: a harder passage, a fire
drill before reading, a different person holding the stopwatch.  Something that
touched everyone.

Two cautions.  The teacher tried two readings and is reporting the stranger
one, and two is one doubling, so ten heads are nine.  And ten heads say the
class was low.  They do not say why.  Finding out why is Part Two.

This is what chapter 9 is built on.  A year of falls read as one total can be
ordinary, and the same year read as two kinds of month can be far from it.
Decide what to count before you look when you can.  When you cannot, count how
many ways you tried.

## The nurse's version

A blood panel comes back with twenty values, and each has a reference range
that holds the middle 95 in 100 of healthy people (chapter 6).  One value is
flagged.  You looked at twenty things, so expect one flag on a healthy person;
about two healthy people in three have at least one.  A single flag on a panel
of twenty, read as the strangest of twenty, is nothing.

A value at one in 400 is different.  Divided by twenty it is one in 20: four
or five heads, where alone it would have been eight or nine.  Still not much,
and enough to draw it again.  The rule assumes the twenty values do not affect
each other.  Some of them do, and then the cost is a little less than the
doublings to reach twenty.

**Spreadsheet.**  One row per child, rows 3 to 32: usual in column A, spread
in B, this week in C.

- each child's luck, in D3 and filled down: `=2*ABS(NORM.DIST(C3,A3,B3,TRUE)-0.5)`
- the strangest, in A33: `=MAX(D3:D32)`
- its luck as the strangest of thirty, in B33: `=A33^30`
- left over, as one in: `=1/(1-B33)`
- this week less usual, in E3 and filled down: `=C3-A3`
- how many are under their usual: `=COUNTIF(E3:E32,"<0")`

The `^30` is chapter 2: for her to be the strangest, all thirty had to be
tamer than she was, and "and" multiplies.  For the count, use the chapter 3
sheet with the counts 0 to 30 in column A and
`=ROUND(BINOM.DIST(A2,30,0.5,FALSE),12)` beside them.

**Ask the agent.**  "Here are thirty children with their usual, their spread
and this week.  Which is the strangest, and what does it read as once you
allow for having looked at thirty?"  And whenever an agent brings you
something it found: "How many things did you look at before you showed me
this one, and how many ways did you count them?"  An agent looks at far more
than you do, and each look costs the same.

**Check** with three cells: `MAX`, `^30`, and one in so many.  Or divide by
hand.  If the agent will not say how many things it looked at, the coins it
reports are an upper limit and nothing more.

**Try it.**

1. Take last week's sheet for your own caseload.  Find the strangest one and
   read it alone.  Then divide by how many you looked at.  Is it still worth a
   second look?
2. A rancher weighs sixty calves and the strangest gain is one in 500 by its
   own reading.  What does it read as, as the strangest of sixty?  (Divide,
   then count doublings.  We get three heads.)
3. Roll red 3 and green 3.  Read it as a pair in order, as a sum, and as "a
   double or not", using the list from chapter 2.  Which reading is the most
   surprised, and which cannot be surprised at all?
4. On the teacher's sheet, suppose 19 of the thirty had been under their
   usual.  Use the chapter 3 sheet to read it.  (We get three heads.)
5. Before next week, write down the two or three readings you will take of
   your own numbers.  After the week, take only those.  Notice what you were
   tempted to add once you had seen the sheet.
