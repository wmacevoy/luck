# Luck in stages: a user guide

[`python/stages.py`](https://github.com/wmacevoy/luck/blob/master/python/stages.py) computes the luck of an outcome for a model you write down
as a sequence of stages.  It gives a guaranteed bracket for the luck, and an
estimate inside the bracket whose error is small even when the luck is within
a billionth of 0 or 1.  It needs numpy and nothing else.

The book *Luck* describes the method in the chapter Computation.  This guide
is for using it.  Every example below is run by `python/test_stages.py`, which
compares what it prints with what is printed here.

## When to use it

Luck is the mass of the outcomes more probable than the one you saw, plus half
the mass of those equally probable.  For a normal or a chi-square model the
book gives a formula.  For counts, the usual choices are:

| way | good for | fails when |
|---|---|---|
| the exact sum over every outcome (`luck.mulluck`) | small models | the outcomes are too many to list |
| the large-sample approximation (`luck.mulapproxluck`) | large counts in every category | a category expects few, or the unlucky end is the question |
| a plain sample (`luck.numluck`) | anything you can sample | the luck is near 0 or 1: a billion samples for thirty coins |
| stages (this tool) | models with a small state | the state is large (see [Limits](#limits)) |

## The words

- A **stage** is one step of the model: one thing is chosen.
- A **choice** is what was chosen at a stage, numbered from 0.
- A **path** is the choices of all the stages, in order.  The path is the
  outcome: two different paths are two different outcomes.
- The **state** is what the later probabilities depend on, and nothing more.
  Many paths may pass through the same state.
- The **surprisal** of an outcome is minus the log, base 2, of its
  probability.  It is measured in coins: an outcome with a surprisal of 10 is
  as probable as one particular run of ten coin tosses.  It is the sum of the
  surprisals of the path's steps.  Less surprisal is more probable.
- The **band** is the part of the model too close in surprisal to your outcome
  for the tables to decide; it is sampled.

Surprisal and coin-luck are both counted in coins, and they are different
things.  Surprisal says how probable the outcome is.  Coin-luck says how much
of the model is more probable than it.  The most probable result of the
questionnaire below has a surprisal of 9.6 coins, because one hundred answers
can come out a great many ways, and a coin-luck of about −11, because almost
nothing is more probable.

## A first model

A questionnaire has four answers with probabilities 0.1, 0.2, 0.3 and 0.4.
One hundred people answer: 13, 15, 27 and 45.  How lucky is that?  (This is
the example of the book's chapter Computation.)

As stages: there are 100 trials left.  Stage 0 chooses how many give the first
answer, stage 1 how many of the rest give the second, stage 2 the third.  The
last count is whatever is left, so it is not a choice.  The state is the
number of trials left.  `stages.multinomial` writes these tables; a path is
the counts without the last one.

```python
import numpy as np
import stages

model = stages.multinomial(100, [0.1, 0.2, 0.3, 0.4])
tables = stages.forward(model)
r = stages.luck(model, tables, [[13, 15, 27]], rng=np.random.default_rng(1))
print(f"luck {r.L[0]:.4f}, standard error {r.se[0]:.4f}")
print(f"certainly between {r.less[0]:.4f} and {r.less[0] + r.band[0]:.4f}")
```

```text
luck 0.6286, standard error 0.0001
certainly between 0.6245 and 0.6354
```

The exact sum over all 176,851 outcomes gives 0.6287.  An ordinary result.

`forward` is the costly step and does not depend on the outcome.  Keep the
tables and read as many outcomes as you like from them.

## Reading the result

`stages.luck` returns one value per path for each of these:

| field | what |
|---|---|
| `L` | the luck |
| `upper` | 1 − luck, kept separately so that a luck very near 1 is still read exactly |
| `C` | the coin-luck, log2(L / upper): heads in a row if positive, tails in a row if negative |
| `se` | the standard error of `L` (and of `upper`) |
| `less` | mass certainly more probable than the outcome: `less <= L` |
| `band` | mass not decided by the tables: `L <= less + band` |
| `more` | mass certainly less probable: `more <= upper` |

`less`, `band` and `more` sum to 1.  They are not estimates.  Only the split
of the band between the two sides is sampled, so the error of `L` is the
error of that split times the band:

    se = band × (spread of the split) / sqrt(nsamps)

A plain sample has the same formula without the factor `band`.

The far ends are where this matters.  Here are five more results for the same
questionnaire, from the same tables:

```python
x = np.array([[10, 20, 30, 40], [13, 15, 27, 45], [20, 20, 30, 30],
              [25, 25, 25, 25], [40, 30, 20, 10]])
r = stages.luck(model, tables, x[:, :-1], rng=np.random.default_rng(1))
for xi, up, C, se in zip(x, r.upper, r.C, r.se):
    print(f"{xi}  1-L = {up:.3e} +- {se:.0e}  C = {C:+.1f}")
```

```text
[10 20 30 40]  1-L = 9.994e-01 +- 0e+00  C = -10.6
[13 15 27 45]  1-L = 3.712e-01 +- 1e-04  C = +0.8
[20 20 30 30]  1-L = 1.151e-02 +- 4e-06  C = +6.4
[25 25 25 25]  1-L = 1.343e-05 +- 5e-09  C = +16.2
[40 30 20 10]  1-L = 3.955e-20 +- 1e-23  C = +64.5
```

The expected counts read as about eleven tails: too tidy for one hundred real
answers.  The reversed counts read as about sixty-four heads.  A plain sample
cannot tell the last two rows apart, or either from a luck of 1.

The unlucky end can be sampled less well than the lucky end, because the band
around the most probable outcomes may hold much more mass than the luck does.
If `se` is not small beside `L`, use a narrower `width` (see
[Accuracy and cost](#accuracy-and-cost)).

## Writing your own model

`stages.build(start, nstages, step)` writes the tables from a function.
`step(t, state)` returns the choices open at stage `t` from `state`, in
order, as a list of `(probability, next state)`.  A state is any Python value
that can be a dictionary key.  Choice `c` of a path is entry `c` of that list.

### Stages that do not depend on each other

Two wards.  Ward A has 12 residents, each with a 1 in 10 chance of a fall in a
week; ward B has 8, each with 3 in 10.  The outcome is the number of falls on
each ward.  Nothing carries from one stage to the next, so there is one state,
here called `None`.

```python
from math import comb

wards = [(12, 0.1), (8, 0.3)]           # residents, chance each falls

def step(t, state):
    n, q = wards[t]
    return [(comb(n, k) * q**k * (1 - q)**(n - k), None) for k in range(n + 1)]

model = stages.build(None, len(wards), step)
tables = stages.forward(model, width=1 / 512)
weeks = [[1, 2], [0, 0], [4, 1], [1, 6], [6, 1]]
r = stages.luck(model, tables, weeks, rng=np.random.default_rng(1))
for week, L, C in zip(weeks, r.L, r.C):
    print(f"falls {week}  luck {L:.4f}  C = {C:+.1f}")
```

```text
falls [1, 2]  luck 0.0558  C = -4.1
falls [0, 0]  luck 0.8975  C = +3.1
falls [4, 1]  luck 0.9732  C = +5.2
falls [1, 6]  luck 0.9812  C = +5.7
falls [6, 1]  luck 0.9996  C = +11.5
```

Six falls on ward B is not the same as six on ward A: the model knows which
ward is which.

### Stages that do

A month of days, each wet or dry.  A dry day follows a dry day 8 times in 10,
and a wet day follows a wet day 6 times in 10; the first day is dry 7 times in
10.  The outcome is the whole month, day by day.  What tomorrow depends on is
today, so the state is today (`None` before the first day).

```python
first = [0.7, 0.3]                      # dry, wet
after = [[0.8, 0.2], [0.4, 0.6]]        # after a dry day; after a wet day

def step(t, today):
    row = first if today is None else after[today]
    return [(row[0], 0), (row[1], 1)]

model = stages.build(None, 30, step)
tables = stages.forward(model, width=1 / 512)
months = {"all dry": [0] * 30,
          "all wet": [1] * 30,
          "dry and wet in turn": [0, 1] * 15,
          "ten dry, five wet, twice": ([0] * 10 + [1] * 5) * 2}
r = stages.luck(model, tables, list(months.values()), rng=np.random.default_rng(1))
for name, L, C in zip(months, r.L, r.C):
    print(f"{name:25s} luck {L:.6f}  C = {C:+.1f}")
```

```text
all dry                   luck 0.000542  C = -10.8
all wet                   luck 0.402317  C = -0.6
dry and wet in turn       luck 1.000000  C = +53.4
ten dry, five wet, twice  luck 0.080805  C = -3.5
```

A month with no rain is the single most probable month, and reads as too
tidy by about eleven coins.  A month of rain every day is ordinary in its
surprisal.  Dry and wet in turn is fifty-three heads: the model expects days
to follow days.

There are about a billion possible months.  The tables have thirty stages of
three states.

## The outcome is the path

Luck depends on what you call an outcome.  The tool takes the path as the
outcome, so writing the stages is choosing the reading.  The same week on the
two wards can be read as its total instead, with a one-stage model whose
choices are the possible totals:

```python
def falls(n, q):
    return [comb(n, k) * q**k * (1 - q)**(n - k) for k in range(n + 1)]

total = np.convolve(falls(12, 0.1), falls(8, 0.3))
model = stages.build(None, 1, lambda t, state: [(pr, None) for pr in total])
tables = stages.forward(model, width=1 / 512)
r = stages.luck(model, tables, [[3], [7]], rng=np.random.default_rng(1))
for week, L, C in zip(("3 falls", "7 falls"), r.L, r.C):
    print(f"{week}  luck {L:.4f}  C = {C:+.1f}")
```

```text
3 falls  luck 0.1169  C = -2.9
7 falls  luck 0.9529  C = +4.3
```

Read by ward, `[1, 6]` and `[6, 1]` were different weeks.  Read as a total
they are the same week, seven falls.  Neither reading is wrong.  Choose it
before you look, and say which you chose.

One mistake to avoid: a model of 100 answers written as 100 stages, one answer
each, has the order of the answers as its outcome, not the counts.  Its luck
is the luck of a sequence, which is a different and usually less useful
number.  `stages.multinomial` chooses a count at each stage for this reason.

## Accuracy and cost

Three numbers set the accuracy and the cost.

| argument | of | default | effect |
|---|---|---|---|
| `width` | `forward` | 1/64 | the bin width, in coins of surprisal.  The band is about `nstages × width` wide, so halving `width` halves the band and doubles the tables. |
| `most` | `forward` | 80 coins past the least surprisal | surprisal past which paths are counted but not followed.  `luck` refuses an outcome past it, with a message; it never misreads one. |
| `nsamps` | `luck` | 2000 | paths drawn in the band for each outcome.  `nsamps=0` draws none and returns the middle of the bracket. |

The tables hold `(nstages + 1) × states × (most / width)` numbers.  `forward`
takes time in proportion to `stages × states × choices × bins`.

A model too large to list, one thousand answers in six categories:

```python
p = [0.05, 0.1, 0.15, 0.2, 0.2, 0.3]
model = stages.multinomial(1000, p)
tables = stages.forward(model)
x = np.array([[60, 90, 160, 190, 210, 290], [80, 100, 150, 200, 200, 270],
              [100, 100, 150, 200, 200, 250]])
r = stages.luck(model, tables, x[:, :-1], rng=np.random.default_rng(1))
for xi, up, C, se in zip(x, r.upper, r.C, r.se):
    print(f"{xi}  1-L = {up:.3e} +- {se:.0e}  C = {C:+.1f}")
```

```text
[ 60  90 160 190 210 290]  1-L = 4.135e-01 +- 1e-04  C = +0.5
[ 80 100 150 200 200 270]  1-L = 2.174e-03 +- 1e-06  C = +8.8
[100 100 150 200 200 250]  1-L = 3.416e-09 +- 2e-12  C = +28.1
```

This model has about eight million million outcomes.  The tables take about
300 MB and a few seconds.

The large-sample approximation (`luck.mulapproxluck`) reads the last row as
C = +35.1, seven coins more than this.  No category here expects fewer than
fifty, so the approximation is not safe in the tail even for large counts.

To check a result, change the seed and see that it moves by about `se`; halve
`width` and see that the bracket halves and still holds the result.

## A plain sample, for comparison

`stages.sample` draws paths from the model and `stages.surprisal` gives the
surprisal of any path, so the book's sample estimate (`luck.numlucksetup`,
`luck.numluck`, which take natural logs of probabilities) works on any model
written in stages:

```python
import luck

model = stages.multinomial(100, [0.1, 0.2, 0.3, 0.4])
paths = stages.sample(model, 10000, np.random.default_rng(1))
setup = luck.numlucksetup(-np.log(2) * stages.surprisal(model, paths))
mine = -np.log(2) * stages.surprisal(model, [[13, 15, 27]])
print(f"luck {luck.numluck(mine, setup)[0]:.3f}")
```

```text
luck 0.627
```

Ten thousand samples give two digits.  This needs no tables, so it is what is
left when the state is too large for them.

## How it works

1. **Surprisal adds along a path**, and luck is the share of the model with
   less surprisal than the outcome.  So the question is the distribution of a
   sum, taken stage by stage.
2. **A forward pass** carries the mass of the model by state and by surprisal
   so far, with surprisal rounded into bins.  Paths that reach the same state
   in the same bin are carried together; this is why a small state makes a
   small computation.  Surprisal only grows, so mass past `most` is added up
   and dropped.
3. **The rounding is bounded.**  Each step is rounded to the nearest bin, so a
   path's final bin is within `nstages × width / 2` of its surprisal.  A bin
   further than that below the outcome's surprisal is certainly more
   probable (`less`); further above, certainly less probable (`more`).  What
   remains is the band.
4. **The band is sampled exactly.**  The tables say how much mass arrived at
   each state and bin and from where, so a path can be drawn backward, last
   stage first, from exactly the paths whose final bin is in the band.  Each
   drawn path's own surprisal, not its bin's, is compared with the outcome's.
   The rounding decides which paths are drawn and never how one is counted,
   so the estimate is not biased by it.

## Larger models

Everything above is array arithmetic: the forward pass adds shifted rows, the
sampler gathers from tables and takes running sums over a batch of paths.  It
is written in plain numpy and has not been ported.  A port to an array library
that runs on a graphics card would change the array calls and not the method;
the forward pass is the part worth moving.

## Limits

- **A large state.**  The tables grow with the number of states.  A model
  whose state is several counts at once, or a measurement, does not fit.
  `sample` and `surprisal` still work, and the plain sample with them.
- **Measurements.**  Every choice is one of a list.  A continuous quantity has
  a density, not a list; the book's normal and chi-square chapters cover
  those.  (The surprisal of a density is in coins only once a unit of volume
  is chosen.  A different unit moves every outcome's surprisal by the same
  amount, so it does not move luck.)
- **The reading.**  The tool reads the path you wrote.  It cannot tell you
  whether that was the right thing to read.
- **The model.**  A luck of thirty coins says that the outcome or the model is
  wrong.  It does not say which.

## Functions

| function | returns |
|---|---|
| `build(start, nstages, step)` | a model from a step function |
| `multinomial(ntrials, p)` | the model of counts; a path is the counts without the last |
| `surprisal(model, paths)` | the surprisal of each path, in coins |
| `sample(model, nsamps, rng)` | paths drawn from the model |
| `span(model)` | the least and the most surprisal of any outcome, in coins |
| `forward(model, width, most)` | the tables |
| `bracket(tables, surprisals)` | `less`, `band`, `more` for each surprisal |
| `band_sample(model, tables, s0, nsamps, rng)` | surprisals of paths drawn in the band around `s0` |
| `luck(model, tables, paths, nsamps, rng)` | `L`, `upper`, `C`, `se`, `less`, `band`, `more` |

A model is the pair of tables and a starting state, `Model(logp, nxt, start)`;
you can fill the arrays yourself instead of using `build`.  `logp` holds
natural logs, as the functions of `luck.py` do; everything the tool reports is
in coins.
