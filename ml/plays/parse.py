"""Split Gutenberg #100 (the Complete Works) into the 36 Folio plays, and
compute ml/plays/features.py's features for each.

Titles, the contents lists and the dramatis personae are dropped: the title
is an editor's verdict (DATASHEET-texts). The body starts at the play's
last "ACT I" line (an earlier one is the contents list); speech lines are lines that are not a
speaker heading, an act or scene heading, or a stage direction (a line
indented one space, or a bracketed [_..._] span).

    pixi run -e test python ml/plays/parse.py     # prints the feature table
"""

import pathlib
import re

from features import features

RAW = pathlib.Path(__file__).resolve().parent / "data" / "raw" / "pg100.txt"

# Gutenberg's title line -> the unit's short title. Pericles and The Two Noble
# Kinsmen are not units (QUESTION_v1; HANDOFF §2).
PLAYS = {
    "ALL’S WELL THAT ENDS WELL": "All's Well That Ends Well",
    "THE TRAGEDY OF ANTONY AND CLEOPATRA": "Antony and Cleopatra",
    "AS YOU LIKE IT": "As You Like It",
    "THE COMEDY OF ERRORS": "The Comedy of Errors",
    "THE TRAGEDY OF CORIOLANUS": "Coriolanus",
    "CYMBELINE": "Cymbeline",
    "THE TRAGEDY OF HAMLET, PRINCE OF DENMARK": "Hamlet",
    "THE FIRST PART OF KING HENRY THE FOURTH": "Henry IV, Part 1",
    "THE SECOND PART OF KING HENRY THE FOURTH": "Henry IV, Part 2",
    "THE LIFE OF KING HENRY THE FIFTH": "Henry V",
    "THE FIRST PART OF HENRY THE SIXTH": "Henry VI, Part 1",
    "THE SECOND PART OF KING HENRY THE SIXTH": "Henry VI, Part 2",
    "THE THIRD PART OF KING HENRY THE SIXTH": "Henry VI, Part 3",
    "KING HENRY THE EIGHTH": "Henry VIII",
    "THE LIFE AND DEATH OF KING JOHN": "King John",
    "THE TRAGEDY OF JULIUS CAESAR": "Julius Caesar",
    "THE TRAGEDY OF KING LEAR": "King Lear",
    "LOVE’S LABOUR’S LOST": "Love's Labour's Lost",
    "THE TRAGEDY OF MACBETH": "Macbeth",
    "MEASURE FOR MEASURE": "Measure for Measure",
    "THE MERCHANT OF VENICE": "The Merchant of Venice",
    "THE MERRY WIVES OF WINDSOR": "The Merry Wives of Windsor",
    "A MIDSUMMER NIGHT’S DREAM": "A Midsummer Night's Dream",
    "MUCH ADO ABOUT NOTHING": "Much Ado About Nothing",
    "THE TRAGEDY OF OTHELLO, THE MOOR OF VENICE": "Othello",
    "KING RICHARD THE SECOND": "Richard II",
    "KING RICHARD THE THIRD": "Richard III",
    "THE TRAGEDY OF ROMEO AND JULIET": "Romeo and Juliet",
    "THE TAMING OF THE SHREW": "The Taming of the Shrew",
    "THE TEMPEST": "The Tempest",
    "THE LIFE OF TIMON OF ATHENS": "Timon of Athens",
    "THE TRAGEDY OF TITUS ANDRONICUS": "Titus Andronicus",
    "TROILUS AND CRESSIDA": "Troilus and Cressida",
    "TWELFTH NIGHT; OR, WHAT YOU WILL": "Twelfth Night",
    "THE TWO GENTLEMEN OF VERONA": "The Two Gentlemen of Verona",
    "THE WINTER’S TALE": "The Winter's Tale",
}
ALL_TITLES = list(PLAYS) + ["THE SONNETS", "PERICLES, PRINCE OF TYRE", "THE TWO NOBLE KINSMEN",
                            "A LOVER’S COMPLAINT", "THE PASSIONATE PILGRIM", "THE PHOENIX AND THE TURTLE",
                            "THE RAPE OF LUCRECE", "VENUS AND ADONIS"]

ACT = re.compile(r"^ACT ([IVX]+)\.?$")
SCENE = re.compile(r"^(SCENE|Scene) [IVX]+\b")
SPEAKER = re.compile(r"^[A-Z][A-Z0-9 ,’'&\-\.]*\.$")
BRACKET = re.compile(r"\[(.*?)\]")


def split_works(text):
    lines = text.replace("\r", "").split("\n")
    starts = {}
    for i, l in enumerate(lines):
        if l in ALL_TITLES and l not in starts and i > 100:
            starts[l] = i
    end_marker = next(i for i, l in enumerate(lines) if l.startswith("*** END OF"))
    order = sorted(starts.items(), key=lambda kv: kv[1])
    out = {}
    for k, (title, s) in enumerate(order):
        e = order[k + 1][1] if k + 1 < len(order) else end_marker
        if title in PLAYS:
            out[PLAYS[title]] = lines[s:e]
    return out


def body(play_lines):
    """Acts of speech lines and of stage directions, from the play's last "ACT I" line
    (an earlier one belongs to the contents list, where there is one)."""
    start = [i for i, l in enumerate(play_lines) if l.rstrip(".") == "ACT I"][-1]
    speech, dirs = [], []
    for l in play_lines[start:]:
        m = ACT.match(l)
        if m:
            speech.append([])
            dirs.append([])
            continue
        if not speech or not l.strip() or SCENE.match(l.strip()):
            continue
        if l.startswith(" "):
            dirs[-1].append(l.strip())
            continue
        if SPEAKER.match(l.strip()):
            continue
        for d in BRACKET.findall(l):
            dirs[-1].append(d)
        s = BRACKET.sub("", l).strip()
        if s:
            speech[-1].append(s)
    return speech, dirs


def table():
    plays = split_works(RAW.read_text(encoding="utf-8"))
    assert len(plays) == 36, f"found {len(plays)} plays"
    rows = {}
    for name, ls in sorted(plays.items()):
        speech, dirs = body(ls)
        f = features(speech, dirs)
        f["acts"] = len(speech)
        f["lines"] = sum(len(a) for a in speech)
        rows[name] = f
    return rows


if __name__ == "__main__":
    for name, f in table().items():
        print(f"{name:32s} acts {f['acts']}  lines {f['lines']:5d}  wed {f['wed']:.4f}  "
              f"death {f['death']:3.0f}  prose {f['prose']:.3f}")
