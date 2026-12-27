# 4. Counts

**The question.**  Does the dessert matter?

Twenty residents get their evening pills with dessert.  *What did you expect?*
About seven in ten take them without being asked twice: fourteen on a usual
night.  The list is every count from 0 to 20, and the spreadsheet has it:
`=BINOM.DIST(k,20,0.7,FALSE)`.

| the night | took them | luck | left over | reads as |
|---|---|---|---|---|
| plain cake | 14 | 0.10 | one in 10 | three or four tails |
| fruit cup | 11 | 0.88 | one in 9 | three heads |
| pudding | 18 | 0.96 | one in 26 | five heads |
| ice cream | 20 | 1.00 | one in 1500 | ten or eleven heads |

Fruit cup night was low and pudding night was high, and neither is past five
heads: nights like those come without any help from the kitchen.  Ice cream
night is the one for a second look.  One night is still one night.  Whether
pudding is *reliably* better takes a month of nights, and chapter 11 reads
them.

The teacher's version of the same sheet: a ten-question quiz with four
choices.  A student who guesses gets one in four.  Five right reads as three
heads: a guesser does that.  Eight right reads as twelve heads, and that
student is not guessing.

> **FILL:** when "the same chance for each resident" is a poor expectation (it
> usually is: some always take them, some never do), and why the reading still
> helps.
