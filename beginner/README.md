# Beginner's Luck

A third book, beside *Luck* (the repository root) and *Wild Luck* (`wild/`):
luck for a reader with no statistics.  It is a draft in LaTeX (tufte-book,
like the other two), one file per chapter, started 2026-12-27 and converted
from Markdown the same day.  Build it with `./build.sh beginner`; the PDF
lands in `pdfs/beginner.pdf`.  The chapters were drafted by
Claude from an outline worked out with Warren; he has not yet read them
through.

## The files

| file | what |
|---|---|
| `main.tex` | the book: preamble, parts, the `\cell` command |
| `00-who-we-think-you-are.tex` | the preamble |
| `01-…` to `08-…` | Part One: how surprised to be |
| `09-…` to `12-…` | Part Two: changing what you expect |
| `90-…`, `91-…` | appendices |
| `kit.py` | the luck of a list, the ruler in words, the combining cell |
| `numbers/chNN.py` | prints (and asserts) every number chapter NN states |
| `check.py` | runs all of `numbers/`: `pixi run -e test python beginner/check.py` |
| `sheet.py` | tries a spreadsheet formula in LibreOffice: `from sheet import calc` |
| `figures.py` | draws `ruler.pdf` and `strip.pdf`, black and white |
| `page_check.py` | checks the page's arithmetic against `kit.py` and `python/stages.py` (in node; skipped with a printed line where node is absent) |

## The page

`docs/beginner/` is the book's companion, published at
https://wmacevoy.github.io/luck/beginner/: `index.html` (the page) and
`luck.js` (its arithmetic, with no page in it, so node can run it).  The
reader writes the expectation as groups, each "a fixed number, each with the
same chance" (chapter 4) or "no fixed number: many chances, each unlikely"
(chapter 5), types what happened, and chooses the reading: the total, or each
group's own count (chapters 7 and 9).  The page gives the luck, the left over,
the coins, the ruler, the list as bars, and the reading as a recipe to do by
hand, which it will run.  Nothing typed leaves the page.

The page and the book are companions, so they change together:

- The page uses the book's words and no others.  Its "reads as" is
  `kit.ladder`, ported; `page_check.py` holds them equal.
- Its examples are the book's stories.  What a chapter says the page reads is
  asserted in `page_check.py`.
- Each group's own count, read together, is the luck of the whole row of
  counts (the method of `docs/stages.md`), not chapter 9's combining cell.
  They agree within a coin on the book's cases, and chapter 9 says so.
- The page does not read measurements (chapter 6).

## The reader

Someone with a caseload: a nurse, an aide, a teacher, a paramedic, a rancher,
a shop lead.  They look after a few dozen of something, know from experience
what an ordinary week looks like, and must decide today whether this week is
different.  They are not an analyst and never will be.  They may have taken
one statistics course and kept nothing from it.  Read
`00-who-we-think-you-are.tex` first; it is the contract with this reader.

## The words

One thing, one word.  These are the book's words; do not add others for the
same things.

- **expectation**: what the reader thinks is ordinary, written down.  "Model"
  is named once in the preamble and chapter 2; after that say expectation.
- **the list**: everything that could happen, with how likely each is.
- **luck**: the share of the list that was more likely, plus half of what was
  equally likely.  A number from 0 to 1.
- **left over**: the distance from the luck to the nearer end (0 or 1), said
  as "one in so many".
- **doublings**: how the reader turns "one in so many" into coins.  Two, four,
  eight, sixteen, thirty-two.
- **heads**: coins of strangeness (luck near 1).  **tails**: coins of tidiness
  (luck near 0).  "Five heads", "three or four tails".  Never a negative
  number, never a signed coin-luck in the body.
- **reads as**: "a sum of 3 reads as three heads".  A **reading** is also the
  choice of what to count (chapter 7).
- **the ruler**: the figure in chapter 1.  **the strip**: the figure in
  chapter 3.
- **nothing** (within three coins), **a second look** (around ten), **stop
  believing what you expected** (thirty).
- **combine**: several lucks into one, with the cell in chapter 9.
- **too tidy**: tails that matter.  A report can be too tidy (chapter 8) and
  so can an expectation fitted to what it is read on (chapter 10).  A number
  tidied against a line (a pass mark, a target, 100%) sits at the edge of its
  list and reads in heads; chapter 8 says so.

Words the body does not use: null hypothesis, p-value, significant,
distribution, variance, standard deviation (say "spread"), mean (say "middle"
or "on average"), parameter, logarithm, degrees of freedom, hypothesis test,
model (after chapter 2).  Spreadsheet function names (`BINOM.DIST`,
`POISSON.DIST`, `NORM.DIST`, `CHISQ.INV`) are fine: they are buttons, not
ideas.  "Binomial" and "Poisson" may be named once each as the name of a list.

## The voice

Warren's, as in the preamble: short declarative sentences, second person,
"we" for the authors, dry, concrete.  A trade's own nouns (the evening round,
the turnaround, circle time).  No exclamation marks, no rhetorical flourishes,
no "let's", no "simply", no "of course".  No jokes at the reader's expense.
A size is said in coins and in what is at stake, not in percentages where a
count will do ("one healthy person in twenty").  Say what a reading does *not*
show as plainly as what it shows.

## A chapter

In this order.  The headings in bold are literal.

1. `\chapter{Title}\label{ch:key}` (chapters are numbered in this book; refer
   to one as `chapter~\ref{ch:key}`)
2. **The question.**  One line, in the reader's words.
3. A short story from one trade: who, what they look after, what happened.
4. *What did you expect?*  The expectation, written down before any data.
5. The one idea of the chapter, worked on that story, with a table whose last
   columns are `luck | left over | reads as` where it has them.
6. What the reading does not say, and what to do next.
7. The same idea for a second trade, in a paragraph or two.
8. **Spreadsheet.**  The cells, exactly as typed, each tried with `sheet.py`.
   A cell is written `\cell{=BINOM.DIST(k,20,0.7,FALSE)}`: it is set like a
   URL, so `$ & % # ^ _` need no escaping and a long formula can break.
9. **The page.**  Where the page can do the chapter's reading (chapters 4, 5
   and 9): what to type and what it reads, asserted in `page_check.py`.
10. **Ask the agent.**  What to ask, and **Check**: how to verify the answer in
   a few cells or by hand.  The reader should never have to take its word.
11. **Try it.**  Three to five exercises on the reader's own numbers or on
    numbers given; no answers that need anything past this chapter.

Sections (`\section`) inside a chapter are fine where they help.  A table
too wide for the text goes in a `fullwidth` environment.  A chapter is
about 1200 to 2000 words.  One idea each.  If a second idea
turns up, it belongs to another chapter: say which in your report.

## The rules for numbers

- Every number in a chapter is printed by that chapter's `numbers/chNN.py`,
  using `kit.py`.  Write the script first, then the prose from its output.
  Where the text makes a claim ("neither is past five heads"), the script
  asserts it.
- "Reads as" comes from `kit.ladder` (through `kit.show`), never by eye.
- All data are invented, and each chapter says so once.  Fixed seeds.  No real,
  identifiable person, town, school or employer.
- Every spreadsheet formula in a chapter is tried with `sheet.calc` and agrees
  with the script; the script holds that check (skip it cleanly, with a printed
  line, when `soffice` is absent).
- Round for the reader ("one in 1500"), not in the script.

## What is settled

- Luck looks both ways.  Heads say how strange, not which direction; the
  reader looks at the number for that.
- The arithmetic the reader does is: say it as one in so many, count
  doublings.  Nothing else.  The exact signed coin-luck of the other two books
  is only in `91-the-exact-number.tex`.
- Combining is one spreadsheet cell, with one sentence of why.
- A surprising week means the reader was lucky or the expectation is wrong;
  Part Two is about changing the expectation until the surprises stop, and
  testing it on weeks it has not seen.  What had to change is "your best lead"
  on why, not a proof.
