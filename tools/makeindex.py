#!/usr/bin/env python3
"""A small makeindex (portable; Python 3.9+, stdlib only).

tectonic does not run makeindex, and conda-forge does not package it, so the
pixi toolchain uses this instead.  It reads a .idx written by makeidx/hyperref
and writes a .ind in makeindex's default style, which is what \\printindex
expects.

usage: makeindex.py <in.idx> [-o out.ind]

Supported (makeindex syntax, default quote/escape characters):
  key!sub!subsub        up to three levels
  sort@display          separate sort key and display text
  key|encap             page wrapped as \\encap{page}  (hyperref: |hyperpage)
  key|(  ...  key|)     explicit page range
  key|see{x}            cross reference: \\see{x}{page}, as makeindex writes it
  "!  "@  "|  ""        a quoted literal character
Consecutive pages with the same encap are merged into a range a--b, as
makeindex does.  Pages must be arabic numerals or roman numerals.
"""

import argparse
import re
import sys
from pathlib import Path

ENTRY_RE = re.compile(r"^\\indexentry\{(.*)\}\{([^{}]*)\}\s*$")
LEVEL_PREFIX = ["\n  \\item ", "\n    \\subitem ", "\n      \\subsubitem "]


def split_unquoted(s, ch):
    """Split s on ch, skipping characters quoted with '"' (kept unquoted)."""
    parts, cur, i = [], [], 0
    while i < len(s):
        c = s[i]
        if c == '"' and i + 1 < len(s):
            cur.append('"' + s[i + 1])  # keep quoting until unquote()
            i += 2
            continue
        if c == ch:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
        i += 1
    parts.append("".join(cur))
    return parts


def unquote(s):
    return re.sub(r'"(.)', r"\1", s)


def roman_value(s):
    vals = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100, "d": 500, "m": 1000}
    total = 0
    for a, b in zip(s.lower(), s.lower()[1:] + " "):
        v = vals[a]
        total += -v if vals.get(b, 0) > v else v
    return total


def page_key(page):
    """Roman pages sort before arabic ones, as in makeindex's default order."""
    if page.isdigit():
        return (1, int(page))
    if re.fullmatch(r"[ivxlcdmIVXLCDM]+", page):
        return (0, roman_value(page))
    return (2, page)


def sort_key(text):
    """makeindex: symbols < numbers < letters; letters case-insensitive."""
    t = text.lstrip()
    if not t:
        return (0, "", text)
    c = t[0]
    group = 2 if c.isalpha() else 1 if c.isdigit() else 0
    return (group, t.lower(), t)


def group_of(text):
    t = text.lstrip()
    if not t:
        return "sym"
    c = t[0]
    return c.lower() if c.isalpha() else "num" if c.isdigit() else "sym"


class Entry:
    def __init__(self):
        self.pages = []  # (page, encap, kind) kind in "", "(", ")"


def parse(lines):
    entries = {}  # tuple of (sort, display) per level -> Entry
    for n, line in enumerate(lines, 1):
        m = ENTRY_RE.match(line)
        if not m:
            if line.strip():
                print(f"makeindex: line {n} ignored: {line.strip()}", file=sys.stderr)
            continue
        body, page = m.group(1), m.group(2)
        key_part, *enc = split_unquoted(body, "|")
        encap = enc[0] if enc else ""
        levels = []
        for lvl in split_unquoted(key_part, "!")[:3]:
            sp = split_unquoted(lvl, "@")
            sort, disp = (sp[0], sp[1]) if len(sp) > 1 else (sp[0], sp[0])
            levels.append((unquote(sort), unquote(disp)))
        # Every ancestor of a sub-entry exists as an entry, maybe without pages.
        for i in range(1, len(levels)):
            entries.setdefault(tuple(levels[:i]), Entry())
        e = entries.setdefault(tuple(levels), Entry())
        encap = unquote(encap)
        if encap.startswith("("):
            e.pages.append((page, encap[1:], "("))
        elif encap.startswith(")"):
            e.pages.append((page, encap[1:], ")"))
        else:
            e.pages.append((page, encap, ""))
    return entries


def wrap(page, encap):
    return f"\\{encap}{{{page}}}" if encap else page


def format_pages(pages):
    """Merge duplicates and consecutive runs into ranges, like makeindex."""
    singles = {}
    explicit = []
    open_ranges = {}
    for page, encap, kind in pages:
        if kind == "(":
            open_ranges[encap] = page
        elif kind == ")":
            start = open_ranges.pop(encap, page)
            explicit.append((page_key(start), start, page, encap))
        else:
            singles.setdefault((page_key(page), page, encap), None)
    items = sorted(singles)
    runs = []
    for key, page, encap in items:
        if (runs and runs[-1]["encap"] == encap and key[0] == 1
                and runs[-1]["key"][0] == 1 and key[1] == runs[-1]["key"][1] + 1):
            runs[-1]["end"] = page
            runs[-1]["key"] = key
            runs[-1]["n"] += 1
        else:
            runs.append({"start": page, "end": page, "key": key, "encap": encap,
                         "n": 1, "skey": key})
    pieces = []
    for r in runs:
        if r["n"] == 1:
            pieces.append((r["skey"], wrap(r["start"], r["encap"])))
        elif r["n"] == 2:
            pieces.append((r["skey"], wrap(r["start"], r["encap"])))
            pieces.append((r["key"], wrap(r["end"], r["encap"])))
        else:
            pieces.append((r["skey"], wrap(f"{r['start']}--{r['end']}", r["encap"])))
    for skey, start, end, encap in explicit:
        text = start if start == end else f"{start}--{end}"
        pieces.append((skey, wrap(text, encap)))
    return [p for _, p in sorted(pieces, key=lambda x: x[0])]


def render(entries):
    keys = sorted(entries, key=lambda k: [sort_key(s) + (d,) for s, d in k])
    chunks = ["\\begin{theindex}\n"]
    prev_group = None
    for k in keys:
        e = entries[k]
        depth = len(k) - 1
        if depth == 0:
            g = group_of(k[0][0])
            if prev_group is not None and g != prev_group:
                chunks.append("\n\n  \\indexspace\n")
            prev_group = g
        line = LEVEL_PREFIX[depth] + k[-1][1]
        refs = format_pages(e.pages)
        if refs:
            line += ", " + ", ".join(refs)
        chunks.append(line)
    chunks.append("\n\n\\end{theindex}\n")
    return "".join(chunks)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("idx", type=Path)
    ap.add_argument("-o", "--output", type=Path)
    args = ap.parse_args(argv)
    out = args.output or args.idx.with_suffix(".ind")
    lines = args.idx.read_text(encoding="utf-8", errors="replace").splitlines()
    entries = parse(lines)
    out.write_text(render(entries), encoding="utf-8")
    print(f"makeindex: {len(entries)} entries -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
