# 2. A model is a list

**The question.**  What did you expect?

A kindergarten teacher has twenty children, and two of them are twins, a
brother and a sister.  On Monday morning both of their chairs are empty.

She knows from her attendance book that a child misses about one school day in
twenty.  Two at once ought to be rare.  How rare?  She cannot say until she
has written down what she expects, and the way to write it down is a list.

(The class is invented, and so is every number about it.)

*What did you expect?*  For one child on one morning, the list has two lines.

| what could happen | how likely |
|---|---|
| here | 19 days in 20 |
| out | 1 day in 20 |

That is a **model**: a list of everything that could happen, with how likely
each one is.  We will mostly call it *the list*, and what it says your
*expectation*.

Two rules for a list.  Everything that could happen is on it, once.  And the
likelihoods add up to one, or to twenty days in twenty, because something on
the list has to happen.  If yours adds up to less, you left something out.  If
it adds up to more, you counted something twice.

## Where the likelihoods come from

Sometimes from your records.  Each twin was out 9 of last year's 180 school
days, and that is the one in twenty.

Sometimes from counting.  Take the two dice from the math shelf and roll them.
Here is every way they can land, with the sum in each square.

| | **1** | **2** | **3** | **4** | **5** | **6** |
|---|---|---|---|---|---|---|
| **1** | 2 | 3 | 4 | 5 | 6 | 7 |
| **2** | 3 | 4 | 5 | 6 | 7 | 8 |
| **3** | 4 | 5 | 6 | 7 | 8 | 9 |
| **4** | 5 | 6 | 7 | 8 | 9 | 10 |
| **5** | 6 | 7 | 8 | 9 | 10 | 11 |
| **6** | 7 | 8 | 9 | 10 | 11 | 12 |

There are 36 squares and no reason to favor one over another.  So how likely a
sum is comes from counting its squares.

| sum | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ways out of 36 | 1 | 2 | 3 | 4 | 5 | 6 | 5 | 4 | 3 | 2 | 1 |

That table is a list.  Everything that could happen is on it, and the ways add
up to 36 out of 36.

This chapter is all the probability the book uses: count the ways, add for
"or", multiply for "and" when one thing does not affect the other.

**Add for "or".**  A sum of 10 or more is a 10 or an 11 or a 12: 3 ways and 2
ways and 1 way, 6 ways out of 36, one roll in six.  Adding works whenever the
things cannot both happen, and lines of a list never can.

**Multiply for "and".**  A six on the first die *and* a six on the second.
One roll in six has a six on the first die: that is the bottom row of the
grid, six squares.  Of those six, one has a six on the second die.  One in six
of one in six is one in 36, and the grid agrees: a sum of 12 has one square.

The multiplying worked because the second die does not know what the first one
did.  That is what "does not affect the other" means, and there is a plain
test for it: **if I told you how the first one came out, would you change what
you expect of the second?**  For dice, no.  Then multiply.

## Back to the two chairs

If the twins were two dice, the teacher would multiply.  One day in twenty for
him, one day in twenty for her, both out one day in 400.  That reads as eight
or nine heads.  It would happen about once in two school years, and a Monday
with both chairs empty would be close to a second look.

Her attendance book says otherwise.  Last year the twins were both out on 6
days of 180.  That is one day in 30, thirteen times as often as the
multiplying said, and it reads as five heads, which is not much.

Use the test.  On the 9 days the brother was out, the sister was out on 6 of
them: two days in three, not one in twenty.  Knowing he is out changes what
you expect of her a great deal.  They share a house, a car, and every cold.
One *does* affect the other, and multiplying is the wrong sum.

Nothing was wrong with "one day in twenty".  What was wrong was treating two
children from one family as two dice.  The repair is to stop multiplying and
give the pair its own line on the list, with a likelihood from the record:
both out, one day in 30.

## What a list does not say

A list is not the truth about the class.  It is what you expect, written so
that it can turn out wrong.  That is its use.

When multiplying fails, it nearly always fails in the same direction.  Things
that travel together make "both at once" far more common than the product
says.  If you multiply anyway, an ordinary Monday looks like eight or nine
heads, and you go looking for a cause that is not there.  Colds in a
classroom travel together.  So do calls in an ice storm, residents at the
same table, and parts from one bad batch.

What to do: before you multiply, ask the question in bold above.  If the
answer is yes, or maybe, count the two things together in your own records
instead.

## Two residents and their pills

An aide at a nursing home expects each resident to take the evening pills
without being asked twice about seven nights in ten.  For two residents who
eat at different tables, the list of what could happen tonight has three
lines.

| what could happen | how it is figured | nights in 100 |
|---|---|---|
| both take them | $0.7 \times 0.7$ | 49 |
| one of them does | $0.7 \times 0.3$, either way round: two ways | 42 |
| neither does | $0.3 \times 0.3$ | 9 |

Multiply for "and", count the ways, add for "or", and the list adds up to 100
nights in 100.  Chapter 4 does the same thing for twenty residents and lets
the spreadsheet do the counting.  If the two residents share a table, and one
tends to refuse when the other does, this list is wrong for the same reason
the twins' was.

**Spreadsheet.**  The grid: type 1 to 6 across B1 to G1 and down A2 to A7.
Put `=$A2+B$1` in B2 and fill it across and down to G7.  The list: type 2 to
12 down I2 to I12, put `=COUNTIF($B$2:$G$7,I2)` in J2 and `=J2/36` in K2, and
fill both down to row 12.  Then `=SUM(K2:K12)` should say 1.  Make a habit of
that last cell.  A list that does not add up to one is not finished.

The aide's three lines are `=0.7*0.7`, `=0.7*0.3+0.3*0.7` and `=0.3*0.3`.
The teacher's product is `=(1/20)*(1/20)`, and `=1/((1/20)*(1/20))` says it
as one in 400.

**Ask the agent.**  "Here is what I expect, in my own words.  Write it as a
list of everything that could happen, with how likely each is.  Tell me every
place you multiplied, and what you assumed does not affect what."  **Check**
two things.  Add up its list: it must come to one.  Then read each thing it
multiplied and ask the question in bold yourself.  The agent does not know
that those two children are twins.  You do.

**Try it.**

1. On the grid, count the ways to roll a sum of 5 or less.  Say it as "one
   roll in so many".
2. Doubles (both dice the same) are 6 squares of 36.  A sum of 8 is 5 squares
   of 36.  Can you multiply those to get "doubles *and* a sum of 8"?  Count the
   squares on the grid before you answer, and use the test in bold.
3. A child is out one day in twenty.  Multiplying gives a child about three
   chances in four of being here all five days of a week.  What did that
   multiplying assume about Tuesday, given Monday?  Is it true of a child with
   the flu?
4. Write your own list for one thing you look after: everything that could
   happen tomorrow, and how many days in a hundred you expect each.  Does it
   add up to a hundred?
5. Name two things in your work that travel together, and two that do not.
   For the pair that travel together, say which of your records would show it.
