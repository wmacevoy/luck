#!/usr/bin/env python3
"""Scan a LaTeX .log for warnings (portable; Python 3.9+, stdlib only).

Fatal patterns => print, delete the .pdf, exit 1 (build fails).
Soft patterns  => print as a summary so they don't get lost in build noise.

usage: check_log.py <log> <pdf> [--copy-to DEST]

With --copy-to, a PDF that passes is copied to DEST (parent dirs created),
so the Makefile needs no platform-specific cp/mkdir.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

# Silent content loss or broken output. A match in any of these = build fails.
FATAL_RE = re.compile(
    r"Missing character"
    r"|LaTeX Warning: (Reference|Citation) .* undefined"
    r"|There were undefined (references|citations)"
    r"|LaTeX Font Warning: Font shape .* undefined"
    r"|Some font shapes were not available"
)

# Other things worth surfacing but not failing on (typography, deprecations).
SOFT_RE = re.compile(
    r"^(Overfull|Underfull)"
    r"|LaTeX( Font)? Warning:"
    r"|Package [A-Za-z]+ Warning:"
)

# Known-noisy lines we deliberately ignore.
SOFT_IGNORE = re.compile(
    r"inputenc package ignored with utf8 based engines"
    r"|hooks Warning: Generic hook .* is deprecated"
    r"|csquotes Warning: No multilingual support"
)


def matching(lines, pattern, ignore=None):
    return sorted(
        {l for l in lines if pattern.search(l) and not (ignore and ignore.search(l))}
    )


def report(title, lines, stream):
    print(file=stream)
    print(title, file=stream)
    for line in lines:
        print("  " + line, file=stream)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("log", type=Path)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--copy-to", type=Path, metavar="DEST")
    args = ap.parse_args(argv)

    if not args.log.is_file():
        print(f"check-log: {args.log} not found", file=sys.stderr)
        return 1

    # TeX logs are not reliably UTF-8; never let decoding fail the check.
    lines = args.log.read_text(encoding="utf-8", errors="replace").splitlines()

    fatal = matching(lines, FATAL_RE)
    if fatal:
        report(
            f"ERROR: fatal warnings in {args.log} (build would silently lose content):",
            fatal,
            sys.stdout,
        )
        args.pdf.unlink(missing_ok=True)
        return 1

    soft = matching(lines, SOFT_RE, SOFT_IGNORE)
    if soft:
        report(f"warnings in {args.log} (non-fatal):", soft, sys.stdout)

    if args.copy_to:
        if not args.pdf.is_file():
            print(f"check-log: {args.pdf} not found", file=sys.stderr)
            return 1
        args.copy_to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.pdf, args.copy_to)
    return 0


if __name__ == "__main__":
    sys.exit(main())
