"""Text features for ml/plays (PLAN_v1, Search budget), fixed before any text was read.

Written 2026-12-07, before the Gutenberg texts were downloaded. The word lists
below are the plan's commitment: changing them after reading a text is a
departure, logged in PLAN_v1.

Each feature reads a play's speech and stage-direction text with titles,
headers and the dramatis personae removed (DATASHEET-texts: the title is a
judge's verdict and must not be read).

  wed   share of Act 5 lines containing a marriage word
  death count of Act 5 stage directions containing a death word
  prose share of speech lines that begin with a lower-case letter (the
        continuation of a wrapped prose line; verse lines begin with a capital)

Where a play has no act markers, Act 5 is its last fifth of lines (PLAN_v1,
Missing data).
"""

import re

MARRIAGE = ("marry", "married", "marriage", "wed", "wedded", "wedding", "nuptial", "nuptials",
            "bride", "bridegroom", "husband", "hymen", "espouse", "espoused", "betrothed", "contract")
DEATH = ("dies", "die", "dead", "death", "slain", "kills", "killed", "stabs", "stabbed", "body",
         "bodies", "poison", "poisoned", "corpse", "falls", "expires")

WORD = re.compile(r"[a-z]+")


def words(line):
    return WORD.findall(line.lower())


def has_any(line, vocab):
    v = set(vocab)
    return any(w in v for w in words(line))


def features(acts, directions):
    """acts: list of acts, each a list of speech lines. directions: list of acts, each a
    list of stage-direction strings. Returns dict of the three features."""
    last = acts[-1]
    wed = sum(has_any(l, MARRIAGE) for l in last) / max(len(last), 1)
    death = sum(has_any(d, DEATH) for d in directions[-1])
    lines = [l for a in acts for l in a if l.strip()]
    prose = sum(l.lstrip()[:1].islower() for l in lines) / max(len(lines), 1)
    return {"wed": wed, "death": float(death), "prose": prose}
