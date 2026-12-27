# 1. Heads in a row

**The question.**  How strange is strange?

Flip a coin until it comes up tails.  How many heads did you get first?

| heads in a row | happens one time in |
|---|---|
| 1 | 2 |
| 2 | 4 |
| 3 | 8 |
| 4 | 16 |
| 5 | 32 |
| 10 | about a thousand |
| 20 | about a million |
| 30 | about a billion |

Each extra coin doubles it.  That is all there is to the unit, and it works
backwards too.  If something happens one time in 32, count the doublings to
reach 32: two, four, eight, sixteen, thirty-two.  Five.  It is as strange as
five heads in a row.  One time in 30 is near enough: about five heads.

**That is the only arithmetic in this book: say it as "one in so many", then
count doublings.**

Three heads is nothing, and five is not much.  In a class of thirty where
everyone flips five coins, someone gets five the same about six times in seven
($0.86$).

Tails are for the other direction.  Something can be strange because it is too
close to what you expected: the chart where every reading is the same, the
count that comes out exactly on target every single month.  Those are counted
the same way and called tails.  Five tails is as *tidy* as five heads is
strange.

![The ruler: coins on the left, "one in so many" on the right.](ruler.png)

The ruler is the table as a picture.  Find "one in so many" on the right and
read the coins on the left.  Within three coins of the middle, either way, is
nothing.  Around ten is worth a second look.  At thirty, stop believing what
you expected.

> **FILL:** the story that opens the chapter.  A feel for ten and for twenty.
> The ruler again on a card at the back of the book.

**Spreadsheet.**  A column of `=IF(RAND()<0.5,"H","T")`, two hundred rows.
Find the longest run.  Press recalculate and find it again.

> **FILL:** what the reader should notice (runs of six and seven are ordinary
> in two hundred flips); exercises.
