#!/usr/bin/env python3
"""dm: the data-mining guide's command-line companion, beside se.py in a repository that follows both.

  dm --doctor   Is the data work here sound? Runs SE1's doctor (se.py, found beside this file, or by
                SE_PY, SE_GUIDE, .se1/, or ../software-engineering/) and adds the rows DM1 asks to be
                mechanical rather than told: both working agreements loaded and the SE1 release the data
                one extends against the SE1 copy present, the question and its
                one-way doors, the plan, where the holdout lives and whether it is in reach, a
                datasheet per source with every column's knowable-at, raw read-only, the one command
                from raw to report, the ledger and who writes it, the model card and its bias audit,
                the recorded environment, citations of the question, and, unless --offline, the
                logged-in Claude account's training setting, read from the account (DM1/A8, A10). Read-only.
                "none yet" is a true answer: a guide, or work on day one, has none of these.
                "n/a" is a row the question sets aside, with a reason, for its kind of claim (DM1/R12).
                One check reads one question's directory: in a repository of several, --repo <directory>, and the agreements
                are looked for upward, as far as the repository's root, where SE1's rows run.

Standard library only, Python 3.9 or later. This copy is from the guide release named in RELEASE.
Every threshold and heuristic here is invented. It has met two real repositories and neither trained a model (GAPS.md, 7).
"""
import argparse
import csv
import datetime
import glob
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
from collections import namedtuple
from pathlib import Path

RELEASE = "v1.5"
GUIDE_REPO = "wmacevoy/data-mining"
SE_REPO = "wmacevoy/software-engineering"

Finding = namedtuple("Finding", "name ids state text fix")  # state: pass | n/a | warn | none yet | fail
PASS, NA, WARN, NONE, FAIL = "pass", "n/a", "warn", "none yet", "fail"
WORST = {PASS: 0, NA: 0, NONE: 1, WARN: 2, FAIL: 3}
# DM1/R12. What a kind of claim must fix, and the rows it may set aside with a reason. The rest always bind: the
# datasheet above all, which the first field report wished it had written. Invented, like every threshold (GAPS.md, 7).
KINDS = ("predicted", "described", "explained", "extracted")
DOORS = {"UNIT": "the unit", "OUT": "the outcome", "PRED": "the prediction point"}
KIND_DOORS = {"predicted": ("UNIT", "OUT", "PRED"), "explained": ("UNIT", "OUT"), "described": ("UNIT",), "extracted": ("UNIT",)}
SET_ASIDE = {"predicted": (), "explained": ("holdout", "model card"),
             "described": ("plan", "holdout", "ledger", "model card"), "extracted": ("plan", "holdout", "ledger", "model card")}
LABEL_RE = re.compile(r"This copy is\s+from\s+\*\*(v\d+\.\d+)\*\*")
# The SE1 release a DM1 copy was written against: the link to SE1's AGENTS.md its header carries.
EXTENDS_RE = re.compile(r"software-engineering/blob/(v\d+\.\d+(?:\.\d+)?)/AGENTS\.md")
DM_NAME, SE_NAME = "AGENTS-DM.md", "AGENTS.md"  # the guide's names for the two copies; any name is accepted
ID_RE = re.compile(r"\*\*([A-Z]{2,}-\d+)\*\*\s*\*\(since v(\d+)\)\*")
PLACEHOLDER_RE = re.compile(r"_(…|\.\.\.|path|command|name|date|yyyy-mm-dd|who|whom|what)[^_\n]{0,40}_|^_[^_\n]+_$|^\s*$")
CODE_SUFFIXES = {".py", ".r", ".jl", ".js", ".ts", ".sh", ".sql", ".ipynb", ".mk", ".ps1", ""}
LOCKS = ("pixi.lock", "conda-lock.yml", "environment.yml", "environment.yaml", "requirements.txt",
         "requirements.lock", "poetry.lock", "uv.lock", "Pipfile.lock", "renv.lock", "package-lock.json")


# ---------------------------------------------------------------- small helpers (no se.py needed)

def read(path):
    try:
        return Path(path).read_text(encoding="utf8", errors="replace")
    except OSError:
        return ""


def run(cmd, cwd=None, timeout=20):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout)
        return p.returncode, p.stdout.decode("utf8", errors="replace")
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""


def tracked_files(repo):
    rc, out = run(["git", "ls-files", "-z"], cwd=repo)
    if rc != 0:
        return [p for p in Path(repo).rglob("*") if p.is_file() and ".git" not in p.parts]
    return [Path(repo) / f for f in out.split("\0") if f]


def is_text(path):
    return path.suffix.lower() in {".md", ".txt", ".py", ".r", ".jl", ".js", ".ts", ".sh", ".yml", ".yaml", ".toml",
                                   ".json", ".sql", ".cfg", ".ini", ".ps1", ".ipynb", ""}


def placeholder(value):
    """True for a template field nobody filled in: `_…_`, `_path_`, `_command_`, or nothing at all."""
    return bool(PLACEHOLDER_RE.search(value.strip()))


def parse_tables(text):
    """Every Markdown table in the text, as a list of row dicts with lowercased headers."""
    tables, rows, header = [], [], None
    for line in text.splitlines() + [""]:
        if not line.strip().startswith("|"):
            if header is not None:
                tables.append(rows)
            rows, header = [], None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        rows.append(dict(zip(header, cells)))
    return tables


def real_rows(rows):
    """Table rows that are not the template's italic example row."""
    return [r for r in rows if not all(placeholder(v) or (v.startswith("_") and v.endswith("_")) for v in r.values() if v)]


def section(text, heading):
    """The text under `## heading` (any level), to the next heading of the same or higher level."""
    m = re.search(rf"^(#+)\s*{re.escape(heading)}\b.*$", text, re.I | re.M)
    if not m:
        return None
    level = len(m.group(1))
    rest = text[m.end():]
    n = re.search(rf"^#{{1,{level}}}\s", rest, re.M)
    return rest[: n.start()] if n else rest


def field(text, name):
    """The value after `**Name:**` on its line (and continuation lines), or None."""
    m = re.search(rf"\*\*{re.escape(name)}:?\*\*:?\s*(.*)", text, re.I)
    if not m:
        return None
    value, lines = m.group(1), text[m.end():].splitlines()[1:]  # [0] is the rest of the matched line: empty
    for line in lines:
        if line.startswith("  ") and not line.lstrip().startswith(("-", "*", "|")):
            value += " " + line.strip()
        else:
            break
    return value


def backtick_paths(value):
    return [p for p in re.findall(r"`([^`]+)`", value or "") if not placeholder(p)]


def named_paths(repo, value):
    """The backticks on a line that name paths. One with a space that is not there is a command (`make split`):
    a bare-word command still reads as a path, and is reported as one that is not here."""
    return [p for p in backtick_paths(value) if not re.search(r"\s", p.strip()) or (Path(repo) / os.path.expanduser(p)).exists()]


def expand(repo, name):
    """What a named path or pattern (`inputs/*.zip`) holds here: the paths that exist."""
    path = Path(os.path.expanduser(name))
    path = path if path.is_absolute() else Path(repo) / path
    if re.search(r"[*?\[]", name):
        return [Path(g) for g in sorted(glob.glob(str(path), recursive=True))]
    return [path] if path.exists() else []


def claude_imports(claude_md):
    out = []
    for line in read(claude_md).splitlines():
        m = re.match(r"^@(\S+)", line.strip())
        if m:
            p = Path(os.path.expanduser(m.group(1)))
            out.append(p if p.is_absolute() else Path(claude_md).parent / p)
    return out


def latest_doc(repo, stem):
    """(path, version) of the highest STEM_vN.md in dev/docs/, docs/, or the root, or (None, 0). dev/docs/ first:
    docs/ is often published (SE1/W10)."""
    found = []
    for rank, d in enumerate((Path(repo) / "dev" / "docs", Path(repo) / "docs", Path(repo))):
        for p in d.glob(f"{stem}_v*.md"):
            m = re.search(r"_v(\d+)\.md$", p.name)
            if m:
                found.append((int(m.group(1)), -rank, p))
    if not found:
        return None, 0
    v, _, p = max(found)
    return p, v


SKIP_DIRS = {"templates", "node_modules", "site-packages"}  # the guide's own templates; other people's files


def find_docs(repo, patterns):
    """Working-set documents matching the glob patterns. Dot-directories (.pixi, .venv, .git) and installed
    packages are not the work: the first real repository offered a library's model_card_template.md."""
    repo = Path(repo)
    out = []
    for pat in patterns:
        for p in sorted(repo.glob(pat)):
            parts = p.relative_to(repo).parts[:-1]
            if p.is_file() and p not in out and not any(d.startswith(".") or d in SKIP_DIRS for d in parts):
                out.append(p)
    return out


def rel(repo, path):
    """A path as the report prints it: relative to the repository, forward slashes on every platform."""
    try:
        return Path(path).resolve().relative_to(Path(repo).resolve()).as_posix()
    except ValueError:
        return Path(path).as_posix()


def worst(states):
    return max(states, key=lambda s: WORST[s]) if states else PASS


# ---------------------------------------------------------------- finding se.py

def find_se(repo):
    """SE1's se.py: beside this file, then SE_PY, SE_GUIDE/se.py, the repository, .se1/, ../software-engineering/.
    Returns (module, path) or (None, None)."""
    here = Path(__file__).resolve().parent
    cands = [here / "se.py"]
    if os.environ.get("SE_PY"):
        cands.append(Path(os.environ["SE_PY"]))
    if os.environ.get("SE_GUIDE"):
        cands.append(Path(os.environ["SE_GUIDE"]) / "se.py")
    cands += [Path(repo) / "se.py", Path(repo) / ".se1" / "se.py", here.parent / "software-engineering" / "se.py"]
    for c in cands:
        if c.is_file():
            try:
                spec = importlib.util.spec_from_file_location("se", c)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "doctor"):
                    return mod, c
            except Exception:  # a stub copy, or a broken one: the row below says so
                continue
    return None, None


# ---------------------------------------------------------------- the rows

def find_copies(repo):
    """(dm_path, dm_label, se_path, se_label): the DM1 and SE1 working agreements, wherever they are and whatever
    they are called, told apart by which guide they link to (the guide's names: AGENTS.md for SE1's, AGENTS-DM.md)."""
    repo = Path(repo)
    cands = [p for pat in ("AGENTS*.md", "dev/docs/AGENTS*.md", "docs/AGENTS*.md", ".claude/AGENTS*.md") for p in sorted(repo.glob(pat))]
    cands += claude_imports(repo / "CLAUDE.md")
    dm, se, seen = (None, None), (None, None), set()
    for c in cands:
        try:
            r = c.resolve()
        except OSError:
            continue
        if r in seen or not c.is_file():
            continue
        seen.add(r)
        t = read(c)
        m = LABEL_RE.search(t)
        label = m.group(1) if m else None
        if GUIDE_REPO in t and dm[0] is None:
            dm = (c, label)
        elif SE_REPO in t and dm[0] != c and se[0] is None:
            se = (c, label)
    return dm + se


def agreements_home(repo):
    """Where the working agreements are for this run: here, or above, as far as the repository's root and no further.
    One check reads one directory (GAPS.md), and a repository of several questions keeps one pair of agreements at its root."""
    repo = Path(repo).resolve()
    rc, out = run(["git", "rev-parse", "--show-toplevel"], cwd=repo)
    top = Path(out.strip()).resolve() if rc == 0 and out.strip() else repo
    chain = [repo, *repo.parents]
    if top not in chain:
        return repo
    for d in chain[: chain.index(top) + 1]:
        if find_copies(d)[0]:
            return d
    return repo


def check_agreements(repo):
    checked = Path(repo).resolve()
    repo = agreements_home(checked)
    above = "" if repo == checked else ("; this is for a session started at the root, and one started in "
                                        f"{checked.name} has not been observed")
    dm, dm_label, se, se_label = find_copies(repo)
    name, ids = "data working agreement", "DM1/A1, SE1/A11"
    if not dm:
        return Finding(name, ids, FAIL, "no copy of the data-mining AGENTS.md: none at the root, in dev/docs/ or docs/, or imported by CLAUDE.md",
                       f"copy it from the guide ({GUIDE_REPO}) as {DM_NAME} beside SE1's {SE_NAME}, and import both from CLAUDE.md")
    if not dm_label:
        return Finding(name, ids, FAIL, f"{rel(repo, dm)} carries no release label",
                       "re-copy it from a release: a copy that cannot say which release it is cannot say it is behind")
    if not se:
        return Finding(name, ids, FAIL, f"{rel(repo, dm)} is {dm_label}, but the SE1 AGENTS.md it extends is not here",
                       "copy SE1's AGENTS.md beside it (SE1's ADOPT.md, step 1); every SE1 rule it leans on is in that file")
    claude = repo / "CLAUDE.md"
    if claude.is_file():
        imports = [p.resolve() for p in claude_imports(claude) if p.exists()]
        missing = [rel(repo, p) for p in (dm, se) if p.resolve() not in imports]
        if missing:
            return Finding(name, ids, FAIL, f"CLAUDE.md does not import {', '.join(missing)}",
                           "a CLAUDE.md switches off Claude Code's own AGENTS.md read; import both copies from inside the working directory")
        names = "" if (dm.name, se.name) == (DM_NAME, SE_NAME) else f" (the guide's names are {SE_NAME} for SE1's and {DM_NAME} for this one)"
        return Finding(name, ids, PASS, f"[Claude Code configuration] {rel(repo, dm)} ({dm_label}) and {rel(repo, se)} "
                       f"({se_label or 'no label'}), both imported by CLAUDE.md from inside the working directory: configured, "
                       f"not observed; the phrase test is how loading is observed{names}{above}", "")
    loaded = [p for p in (dm, se) if p.resolve() == (repo / "AGENTS.md").resolve()]
    other = [rel(repo, p) for p in (dm, se) if p not in loaded]
    return Finding(name, ids, FAIL, f"[Claude Code configuration] no CLAUDE.md: AGENTS.md is read by itself and nothing loads {', '.join(other)}",
                   "add a CLAUDE.md that imports both copies by name")


def check_extends(repo):
    """The DM1 copy says which SE1 release it was written against; the SE1 copy here says which it is."""
    repo = agreements_home(repo)
    dm, dm_label, se, se_label = find_copies(repo)
    name, ids = "extends", "SE1/U7, SE1/U9"
    if not dm or not se:
        return Finding(name, ids, NONE, "needs both copies to compare", "")
    m = EXTENDS_RE.search(read(dm))
    if not m:
        return Finding(name, ids, WARN, f"{rel(repo, dm)} does not say which SE1 release it extends", "re-copy it from a release whose header links SE1's AGENTS.md at a tag")
    pin = m.group(1)
    if not se_label:
        return Finding(name, ids, WARN, f"{rel(repo, dm)} extends SE1 {pin}; {rel(repo, se)} carries no label to compare", "re-copy SE1's AGENTS.md from a release")
    minor = lambda v: tuple(int(x) for x in v[1:].split(".")[:2])
    if minor(se_label) > minor(pin):
        return Finding(name, ids, WARN, f"{rel(repo, dm)} ({dm_label}) extends SE1 {pin}; the SE1 copy here is {se_label}: what changed between them, this guide has not reviewed",
                       f"read SE1's CHANGELOG from {pin}; the guide's next release says what it reframed, declined, or confirmed")
    if minor(se_label) < minor(pin):
        return Finding(name, ids, FAIL, f"{rel(repo, se)} is SE1 {se_label}, older than the {pin} this guide's copy extends: rules it leans on are missing",
                       f"re-copy SE1's AGENTS.md at {pin} or newer")
    return Finding(name, ids, PASS, f"{rel(repo, dm)} ({dm_label}) extends SE1 {pin}; the SE1 copy here is {se_label}", "")


def question_kind(text):
    """(kind, written): what KIND-n says, or None if it names none of them. A question with no KIND-n is read as
    predicted, which is what the guide assumed of every question before DM1/R12."""
    m = re.search(r"\*\*KIND-\d+\*\*(?:\s*\*\(since v\d+\)\*)?([^\n]*)", text or "")
    if not m:
        return "predicted", False
    said = m.group(1).split(":", 1)[-1]
    named = re.search(r"\b(" + "|".join(KINDS) + r")\b", said, re.I)
    return (named.group(1).lower() if named else None), True


def not_applicable(text):
    """{row: why} from the question's *Not applicable* table; the template's italic row sets nothing aside."""
    rows = [r for t in parse_tables(section(text or "", "Not applicable") or "") for r in real_rows(t)]
    return {list(r.values())[0].strip().lower(): (list(r.values())[1].strip() if len(r) > 1 else "") for r in rows if r}


def set_aside(findings, text):
    """Apply the question's *Not applicable* table to the rows. It can quiet a row that has nothing to report, never a
    failure, and only for a kind of claim that allows it, so a table cannot be how work stops being checked."""
    kind, _ = question_kind(text)
    kind = kind or "predicted"
    waived = not_applicable(text)
    out = []
    for f in findings:
        why = waived.get(f.name)
        if why is None:
            out.append(f)
        elif not why or placeholder(why):
            out.append(f._replace(state=worst([f.state, WARN]), text=f"{f.text}; the question says not applicable, and gives no reason"))
        elif f.name not in SET_ASIDE[kind]:
            out.append(f._replace(state=worst([f.state, WARN]), text=f"{f.text}; the question says not applicable, and a {kind} claim cannot set this row aside (DM1/R12)"))
        elif f.state in (FAIL, PASS):
            out.append(f._replace(text=f"{f.text}; the question says not applicable ({why}), and this is here"))
        else:
            out.append(f._replace(state=NA, text=why, fix=""))
    return out


def check_question(repo):
    q, v = latest_doc(repo, "QUESTION")
    name = "question"
    if not q:
        here = sorted({p.relative_to(repo).parts[0] for pat in ("*/docs/QUESTION_v*.md", "*/dev/docs/QUESTION_v*.md") for p in Path(repo).glob(pat)
                       if not p.relative_to(repo).parts[0].startswith(".")})
        also = f"; {', '.join(here)} has one: one check reads one question's directory, so run with --repo {here[0]}" if here else ""
        return Finding(name, "DM1/R1, DM1/R2, DM1/W6", NONE, f"no QUESTION_vN.md in dev/docs/ or docs/{also}",
                       "treat the task's text as the question, marked (inferred); the decision and the kind of claim come first"), None, 0, {}
    text = read(q)
    ids = {m.group(1): int(m.group(2)) for m in ID_RE.finditer(text)}
    kind, written = question_kind(text)
    doors = KIND_DOORS.get(kind, KIND_DOORS["predicted"])
    unset = [f"{p}-n ({DOORS[p]})" for p in doors if not any(i.startswith(p + "-") for i in ids)]
    blank = []
    for m in ID_RE.finditer(text):
        line = text[m.start(): text.find("\n", m.end()) if text.find("\n", m.end()) != -1 else len(text)]
        if placeholder(line.split("*", 4)[-1] if "*" in line else line):
            blank.append(m.group(1))
    if unset:
        return Finding(name, "DM1/R2", FAIL, f"QUESTION_v{v} leaves a one-way door unset: {', '.join(unset)}",
                       "fix these before anything else; a claim with no outcome names its kind (DM1/R12)"), q, v, ids
    if blank:
        return Finding(name, "DM1/R2, DM1/R3", FAIL, f"QUESTION_v{v}: {', '.join(blank[:4])} still carry the template's placeholder",
                       "a definition that is not written is decided privately by whoever writes the first join"), q, v, ids
    if kind is None:
        return Finding(name, "DM1/R12", FAIL, f"QUESTION_v{v}: KIND-n names none of {', '.join(KINDS)}",
                       "the kind decides what the claim can be checked against"), q, v, ids
    if not any(i.startswith("BAR-") for i in ids):
        return Finding(name, "DM1/R3", FAIL, f"QUESTION_v{v} sets no bar (BAR-n) before results are seen",
                       "write the metric, the split, and the number that would count as failure, now"), q, v, ids
    if not any(i.startswith("BIAS-") for i in ids):
        return Finding(name, "DM1/R10", FAIL, f"QUESTION_v{v} names no bias measure (BIAS-n)",
                       "bias is always a requirement; choosing the measure belongs to people"), q, v, ids
    if section(text, "Not for") is None:
        return Finding(name, "DM1/R11", WARN, f"QUESTION_v{v} has no *Not for* section",
                       "say what the model is not for; it will still answer there"), q, v, ids
    if not written:
        return Finding(name, "DM1/R12", WARN, f"QUESTION_v{v} does not name its kind of claim (KIND-n), so it is read as predicted",
                       "predicted, described, explained, or extracted: the kind decides what it can be checked against"), q, v, ids
    fixed = ", ".join(DOORS[p] for p in doors)
    return Finding(name, "DM1/R2, DM1/R3, DM1/R10, DM1/R12", PASS,
                   f"QUESTION_v{v}: {len(ids)} IDs; a {kind} claim; {fixed}, bar, and bias measure set; Not for present", ""), q, v, ids


def check_plan(repo, have_question, kind="predicted"):
    p, v = latest_doc(repo, "PLAN")
    name = "plan"
    if not p:
        if have_question:
            return Finding(name, "DM1/F6, DM1/R3", WARN, "no PLAN_vN.md in dev/docs/ or docs/: the split, metric, baseline, and slices are being chosen as results arrive",
                           "write it before the outcome is examined; departing from it later is normal, departing silently is the problem")
        return Finding(name, "DM1/F6", NONE, "no PLAN_vN.md in dev/docs/ or docs/", "")
    text = read(p)
    m = re.search(r"Outcome examined yet\??\s*:?\s*\**\s*([^·\n]*)", text, re.I)
    examined = m.group(1).strip(" _*") if m else "?"
    holdout = field(text, "Holdout")
    if holdout is None or placeholder(holdout):
        return Finding(name, "DM1/F5", FAIL, f"PLAN_v{v}: the holdout has no stated home, reader, or spending rule",
                       "say where it is kept, who may read it, and when it will be spent")
    baseline = field(text, "Baseline")
    notes = []
    says_none = kind != "predicted" and baseline is not None and re.match(r"\s*(none|not applicable)\b", baseline, re.I)
    if not says_none and (baseline is None or placeholder(baseline) or not re.search(r"\d{4}-\d{2}-\d{2}", baseline)):
        notes.append("baseline not yet scored on a date")
    slices = section(text, "Slices") or ""
    n_slices = sum(len(real_rows(t)) for t in parse_tables(slices))
    if n_slices == 0:
        notes.append("no slices chosen before results")
    if notes:
        return Finding(name, "DM1/T1, DM1/T9", WARN, f"PLAN_v{v}: " + "; ".join(notes) + f"; outcome examined: {examined.strip()}",
                       "the baseline and the slices are chosen now so they are not chosen to flatter")
    return Finding(name, "DM1/F5, DM1/T1, DM1/T9", PASS,
                   f"PLAN_v{v}: holdout named, baseline scored, {n_slices} slice(s); outcome examined: {examined.strip()}", "")


def holdout_sources(repo):
    """Lines that say where the holdout lives: the plan's Holdout field and CONTRIBUTING's."""
    out = []
    p, _ = latest_doc(repo, "PLAN")
    if p:
        h = field(read(p), "Holdout")
        if h is not None:
            out.append((rel(repo, p), h))
    for guide in ("CONTRIBUTING.md", "CLAUDE.md"):
        h = field(read(Path(repo) / guide), "The holdout") or field(read(Path(repo) / guide), "Holdout")
        if h is not None:
            out.append((guide, h))
    return out


def check_holdout(repo):
    repo = Path(repo).resolve()
    name, ids = "holdout", "DM1/F5, DM1/A4"
    sources = holdout_sources(repo)
    tracked = tracked_files(repo)
    named = [rel(repo, f) for f in tracked if "holdout" in f.name.lower() and f.suffix.lower() not in (".md", ".py", ".txt")]
    states, texts = [], []
    if named:
        states.append(FAIL)
        texts.append(f"a tracked file is named holdout ({named[0]}): in every clone, and in every agent's reach")
    if not sources:
        if not named:
            return Finding(name, ids, NONE, "no plan or CONTRIBUTING line says where the holdout lives", "")
    said_none = [src for src, line in sources if re.match(r"\s*none\b", line, re.I)]  # a statement, and its backticks are not paths
    sources = [(src, line) for src, line in sources if src not in said_none]
    if said_none and not sources and not named:
        return Finding(name, ids, NONE, f"{said_none[0]} says there is none", "")
    paths = [(src, p) for src, line in sources for p in named_paths(repo, line)]
    filled = [(src, line) for src, line in sources if not placeholder(line)]
    if filled and not paths:
        states.append(WARN)
        texts.append(f"{filled[0][0]} names the holdout without a path: {filled[0][1][:60]!r}")
    for src, p in paths:
        path = Path(os.path.expanduser(p))
        path = path if path.is_absolute() else repo / path
        try:
            inside = str(path.resolve()).startswith(str(repo) + os.sep) or path.resolve() == repo
        except OSError:
            inside = False
        if not inside:
            states.append(PASS)
            texts.append(f"{p}: outside the working directory")
            continue
        rc, _ = run(["git", "ls-files", "--error-unmatch", "--", str(path)], cwd=repo)
        if path.exists() and rc == 0:
            states.append(FAIL)
            texts.append(f"{p}: tracked by git, so in every clone and every agent's reach")
        elif path.exists() and os.access(path, os.R_OK):
            states.append(FAIL)
            texts.append(f"{p}: present and readable from the working directory")
        elif path.exists():
            states.append(PASS)
            texts.append(f"{p}: present, not readable by this user")
        else:
            # a pattern like `data/holdout/` matches only a directory; an absent path is one if it was written with a slash
            rc, _ = run(["git", "check-ignore", "-q", "--", str(path) + ("/" if p.rstrip().endswith("/") else "")], cwd=repo)
            if rc == 0:
                states.append(PASS)
                texts.append(f"{p}: not here, and git-ignored")
            else:
                states.append(WARN)
                texts.append(f"{p}: not here, and not git-ignored: if it appears it will be tracked")
    if not states:  # every line that could say is still the template's: an empty list is not a pass
        return Finding(name, ids, NONE, f"{sources[0][0]}'s holdout line is still the template's placeholder: nobody has said where it lives", "")
    state = worst(states)
    fix = "" if state == PASS else "keep it outside the working directory, or behind a permission the agent lacks; spend it yourself, at a decision"
    return Finding(name, ids, state, "; ".join(texts), fix)


def check_datasheets(repo):
    name, ids = "datasheets", "DM1/R5, DM1/R6, DM1/D13"
    sheets = find_docs(repo, ("dev/docs/datasheets/*.md", "dev/docs/DATASHEET*.md", "docs/datasheets/*.md", "docs/DATASHEET*.md", "**/DATASHEET*.md", "**/datasheet*.md"))
    if not sheets:
        return Finding(name, ids, NONE, "no datasheet", "one per source, drafted as a proposal rather than guessed (AGENTS.md: Before you start)")
    bad, unsigned, cols = [], [], 0
    for s in sheets:
        text = read(s)
        tables = [t for t in parse_tables(text) if t and any("knowable" in k for k in t[0])]
        if not tables:
            bad.append(f"{rel(repo, s)}: no Columns table with a *Knowable at* column")
            continue
        rows = real_rows(tables[0])
        if not rows:  # zero columns would otherwise all "say when they become knowable"
            bad.append(f"{rel(repo, s)}: no columns listed, only the template's example")
        for row in rows:
            cols += 1
            col = next(iter(row.values()), "?")  # the first cell names it: a column, or a part of a document
            know = next((v for k, v in row.items() if "knowable" in k), "")
            if placeholder(know):
                bad.append(f"{rel(repo, s)}: column {col} does not say when it becomes knowable")
        if field(text, "This sheet") is None:
            unsigned.append(rel(repo, s))
    if bad:
        return Finding(name, ids, FAIL, f"{len(sheets)} datasheet(s); " + "; ".join(bad[:3]) + (" ..." if len(bad) > 3 else ""),
                       "the knowable-at column is the leakage check that runs before any model exists")
    if unsigned:
        return Finding(name, "SE1/U9", WARN, f"{len(sheets)} datasheet(s), {cols} columns, every one says when it becomes knowable; "
                       f"{unsigned[0]} does not say who wrote it or what would show it wrong", "the template's *This sheet* line")
    return Finding(name, ids, PASS, f"{len(sheets)} datasheet(s), {cols} columns, every one says when it becomes knowable", "")


def check_raw(repo):
    repo = Path(repo).resolve()
    name, ids = "raw is read-only", "DM1/D6"
    line = field(read(repo / "CONTRIBUTING.md"), "Raw data")
    if line is None:
        return Finding(name, ids, NONE, "CONTRIBUTING.md has no *Raw data* line saying where raw lives", "templates/CONTRIBUTING.md, Data rules")
    paths = named_paths(repo, line)
    if not paths:
        return Finding(name, ids, NONE, "CONTRIBUTING.md's *Raw data* line names no path", "fill in the template's placeholder")
    p, others = paths[0], paths[1:]  # a line also names what is not raw: the first path is the claim, the rest are said
    also = f"; also on the line, not checked: {', '.join(others)}" if others else ""
    held = expand(repo, p)
    if not held:
        return Finding(name, ids, NONE, f"raw ({p}) is not present here{also}", "fetched on demand? then the fetch records when and from where (DM1/D2)")
    files = [f for x in held for f in (x.rglob("*") if x.is_dir() else [x]) if f.is_file()]
    if not files:
        return Finding(name, ids, NONE, f"raw ({p}) is empty{also}", "")
    writable = [f for f in files if os.access(f, os.W_OK)]
    if writable:
        return Finding(name, ids, FAIL, f"{len(writable)} of {len(files)} files under {p} are writable ({rel(repo, writable[0])} ...){also}",
                       f"chmod a-w what it names ({p}), or keep raw in a store the pipeline cannot write; derived data is rebuilt, never hand-edited")
    return Finding(name, ids, PASS, f"{len(files)} file(s) under {p}, none writable{also}", "")


def check_raw_to_report(repo):
    name, ids = "raw to report", "DM1/D6, DM1/W7"
    text = read(Path(repo) / "CONTRIBUTING.md")
    if not text:
        return Finding(name, ids, NONE, "no CONTRIBUTING.md", "write one from templates/CONTRIBUTING.md")
    line = field(text, "Raw to report")
    if line is None:
        return Finding(name, ids, NONE, "CONTRIBUTING.md names no command from raw to report", "you cannot check a number you cannot regenerate")
    if re.match(r"\s*none\b", line, re.I):
        return Finding(name, ids, NONE, "CONTRIBUTING.md says there is none yet", "you cannot check a number you cannot regenerate")
    cmds = backtick_paths(line)
    if not cmds:
        return Finding(name, ids, FAIL, "CONTRIBUTING.md's *Raw to report* line still holds the template's placeholder",
                       "name the one command, and about how long it takes at full size")
    made = backtick_paths(field(text, "Main product"))
    if not made:
        return Finding(name, ids, WARN, f"`{cmds[0]}`: configured, not run here, and nothing says it makes the main product",
                       "add a *Main product* line naming what this work delivers; this row cannot tell whether the command makes it")
    return Finding(name, ids, PASS, f"`{cmds[0]}` makes `{made[0]}`: configured, not run by this doctor, which has only read the line", "")


def ledger_rows(path):
    text = read(path)
    if path.suffix.lower() == ".jsonl":
        rows = []
        for line in text.splitlines():
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    rows.append({"_unparsed": line})
        return rows
    if path.suffix.lower() == ".csv":
        return list(csv.DictReader(io.StringIO(text)))
    if path.suffix.lower() in (".log", ".txt"):
        return [line for line in text.splitlines() if line.strip()]
    return [r for t in parse_tables(text) for r in real_rows(t)]


def spent(row):
    if not isinstance(row, dict):  # a line of a plain log of reads or searches: no split to spend
        return False
    for k, v in row.items():
        v = str(v).strip().lower()
        if "holdout" in str(k).lower() and v and v not in ("no", "false", "0", "n", "—", "-", ""):
            return True
        if str(k).lower() == "split" and "holdout" in v:
            return True
    return False


def check_ledger(repo):
    name, ids = "ledger", "DM1/F6, DM1/A3"
    guide = read(Path(repo) / "CONTRIBUTING.md")
    line = field(guide, "The ledger") or field(guide, "Ledger")  # the work's own logs of reads and searches count
    named = named_paths(repo, line)
    ledgers = [f for p in named for f in expand(repo, p) if f.is_file()]
    if named and not ledgers:
        return Finding(name, ids, WARN, f"CONTRIBUTING.md names {named[0]} as the ledger, and it is not here", "a count that is not written down is a claim")
    if not ledgers:
        files = find_docs(repo, ("dev/docs/ledger.*", "dev/docs/LEDGER*", "docs/ledger.*", "docs/LEDGER*", "ledger.*", "LEDGER*", "**/ledger.jsonl", "**/ledger.csv"))
        if not files:
            return Finding(name, ids, NONE, "no ledger", "one line appended by the code each time anything is scored; the count is part of every result")
        machine = [f for f in files if f.suffix.lower() in (".jsonl", ".csv")]
        ledgers = [machine[0] if machine else files[0]]
    rows = [r for ledger in ledgers for r in ledger_rows(ledger)]
    own = {f.resolve() for f in ledgers}
    writers = [rel(repo, f) for f in tracked_files(repo)
               if f.suffix.lower() in CODE_SUFFIXES and f.resolve() not in own and any(ledger.name in read(f) for ledger in ledgers)
               and f.name not in ("dm.py", "se.py")]  # the doctors name the ledger; they do not write it
    n_spent = sum(1 for r in rows if spent(r))
    where = ", ".join(rel(repo, ledger) for ledger in ledgers)
    if not rows:
        return Finding(name, ids, NONE, f"{where}: empty" + (f"; written by {writers[0]}" if writers else ""), "")
    if not writers:
        return Finding(name, ids, WARN, f"{where}: {len(rows)} rows, holdout spent {n_spent} time(s); no code references it: appended from memory?",
                       "the code that scores appends the line; a summary's count is a claim")
    return Finding(name, ids, PASS, f"{where}: {len(rows)} rows, holdout spent {n_spent} time(s); written by {writers[0]}", "")


def check_model_cards(repo, question_text):
    name, ids = "model card", "DM1/D10, DM1/R10, DM1/O9"
    cards = find_docs(repo, ("dev/docs/model_cards/*.md", "dev/docs/MODEL_CARD*.md", "docs/model_cards/*.md", "docs/MODEL_CARD*.md", "**/MODEL_CARD*.md", "**/model_card*.md"))
    if not cards:
        return Finding(name, ids, NONE, "no model card", "before a model decides anything: what it was trained on, how well by slice, how it fails")
    groups = field(question_text or "", "Groups that matter")
    names_groups = groups is not None and not placeholder(groups)
    bad, unsigned = [], []
    for c in cards:
        text = read(c)
        for f in ("Data version", "Code commit", "Seed(s)"):
            v = field(text, f)
            if v is None or placeholder(v.split("·")[0]):
                bad.append(f"{rel(repo, c)}: {f} not recorded")
                break
        audit = section(text, "Bias audit") or ""
        if names_groups and not any(real_rows(t) for t in parse_tables(audit)):
            bad.append(f"{rel(repo, c)}: bias audit empty while the question names groups ({groups.strip()[:40]})")
        if field(text, "This card") is None:
            unsigned.append(rel(repo, c))
    if bad:
        return Finding(name, ids, FAIL, f"{len(cards)} card(s); " + "; ".join(bad[:3]), "a model that scores people ships with its audit, or does not ship")
    if unsigned:
        return Finding(name, "SE1/U9", WARN, f"{len(cards)} card(s), identity and audit present; {unsigned[0]} does not say who wrote it or what would retire it",
                       "the template's *This card* line")
    return Finding(name, ids, PASS, f"{len(cards)} card(s), identity recorded" + (", bias audit filled" if names_groups else ", no groups named in the question"), "")


def check_environment(repo):
    repo = Path(repo).resolve()
    name, ids = "environment", "DM1/O1, DM1/D6"
    tracked = {rel(repo, f) for f in tracked_files(repo)}
    present = [n for n in LOCKS if (repo / n).is_file()]
    if not present:
        return Finding(name, ids, NONE, "no lock or environment file at the root", "a result records the environment it ran in, resolved")
    kept = [n for n in present if n in tracked]
    if kept:
        return Finding(name, ids, PASS, f"{kept[0]} tracked", "")
    return Finding(name, ids, WARN, f"{present[0]} present but not tracked (the guide's GAPS 6)",
                   "then each result must record its resolved environment some other way, and the model card says where")


# ---------------------------------------------------------------- the hosted model's training setting

# DM1/A8, A10: "which service sees it, under what terms". On a consumer Claude account the terms include the
# "Help improve our AI models" setting, which /privacy-settings shows but a script cannot run. This reads the same
# value the way that dialog does. The endpoint is undocumented (issue 2), so every failure reads as unknown, never off.
# The provider keeping to the setting is a K4, chosen and not tested here (SE1/U4).
SETTINGS_URL = "https://api.anthropic.com/api/oauth/account/settings"
CONSUMER_PLANS = ("free", "pro", "max")


def claude_account(env=None):
    """What the training row needs to know about the login, without the token leaving this function's caller.
    Returns (kind, detail, token): kind is api-key | none | commercial | consumer."""
    env = os.environ if env is None else env
    if env.get("ANTHROPIC_API_KEY"):
        return "api-key", "ANTHROPIC_API_KEY is set", None
    path = Path(env.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / ".credentials.json"
    try:
        oauth = json.loads(path.read_text(encoding="utf-8")).get("claudeAiOauth") or {}
    except (OSError, ValueError):
        return "none", f"no readable {path.name} (macOS keeps the login in the Keychain)", None
    plan = str(oauth.get("subscriptionType") or "unknown")
    if plan not in CONSUMER_PLANS:
        return "commercial", f"plan {plan}", None
    return "consumer", f"plan {plan}", oauth.get("accessToken")


def fetch_settings(token, timeout=10):
    """GET the account settings with the login token; returns (status, body or None). Raises nothing."""
    import urllib.error
    import urllib.request
    req = urllib.request.Request(SETTINGS_URL, headers={
        "Authorization": "Bearer " + token, "anthropic-beta": "oauth-2025-04-20", "User-Agent": f"dm/{RELEASE}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:  # offline, DNS, timeout, a body that is not JSON: all unknown
        return None, None


def check_training(repo, online=True, account=claude_account, fetch=fetch_settings, now=None):
    name, ids = "training setting", "DM1/A8, DM1/A10"
    look = "check it with /privacy-settings"
    required = (field(read(Path(repo) / "CONTRIBUTING.md"), "Training setting") or "").strip().lower()
    required = required.split()[0].strip("_.,;:") if required else ""
    must_be_off = required == "off"
    if not online:
        return Finding(name, ids, NONE, "not read: offline", look)
    kind, detail, token = account()
    if kind == "api-key":
        return Finding(name, ids, NA, f"{detail}: API terms, not the consumer setting", "")
    if kind == "commercial":
        return Finding(name, ids, NA, f"{detail}: commercial terms, not the consumer setting", "")
    if kind == "none" or not token:
        return Finding(name, ids, FAIL if must_be_off else WARN, f"unknown: {detail}", look)
    status, body = fetch(token)
    value = body.get("grove_enabled", "absent") if isinstance(body, dict) else "absent"
    if status != 200 or value not in (True, False, None):
        why = f"HTTP {status}" if status else "no answer"
        return Finding(name, ids, FAIL if must_be_off else WARN, f"unknown: {why} from the account settings", look)
    since = str(body.get("grove_updated_at") or "")[:10] or "a date not given"
    when = (now or datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%d %H:%M UTC")
    read_at = f"read from the account {when}, {detail}"
    if value is False:
        return Finding(name, ids, PASS, f"off since {since}, {read_at}", "")
    if value is None:
        return Finding(name, ids, FAIL if must_be_off else WARN, f"never chosen, {read_at}", look)
    state = FAIL if must_be_off else WARN
    asked = "CONTRIBUTING.md's *Training setting* says off" if must_be_off else "data sent in a session may be trained on"
    return Finding(name, ids, state, f"on since {since}, {read_at}: {asked}", "turn it off with /privacy-settings, or write the decision")


def check_citations(repo, q, version, ids):
    name = "question citations"
    if not ids:
        return Finding(name, "DM1/R2, SE1/R10", NONE, "no question IDs to cite", "")
    bare, stale, ahead = [], [], []
    pat = re.compile(r"(?:(Q(\d+))/)?\b(" + "|".join(map(re.escape, ids)) + r")\b")
    for f in tracked_files(repo):
        r = rel(repo, f)
        if f.resolve() == q.resolve() or not is_text(f) or f.name.startswith(("QUESTION_v", "AGENTS")) or f.name in ("dm.py", "se.py"):
            continue
        if "templates" in Path(r).parts:
            continue
        for i, line in enumerate(read(f).splitlines(), 1):
            for m in pat.finditer(line):
                where = f"{r}:{i}"
                if not m.group(1):
                    bare.append(where)
                elif int(m.group(2)) < ids[m.group(3)]:
                    stale.append(f"{where} Q{m.group(2)}/{m.group(3)} (since v{ids[m.group(3)]})")
                elif int(m.group(2)) > version:
                    ahead.append(where)
    if bare or stale or ahead:
        parts = []
        if stale:
            parts.append(f"{len(stale)} stale (the definition moved): {stale[0]}")
        if bare:
            parts.append(f"{len(bare)} unversioned: {bare[0]}")
        if ahead:
            parts.append(f"{len(ahead)} ahead of v{version}: {ahead[0]}")
        return Finding(name, "DM1/R2, SE1/R10", FAIL, "; ".join(parts), "cite the question version that last changed the definition: Qn/ID, never a bare ID")
    return Finding(name, "DM1/R2, SE1/R10", PASS, f"every citation of the {len(ids)} question IDs is versioned and current", "")


def dm_rows(repo):
    repo = Path(repo).resolve()
    out = [check_agreements(repo), check_extends(repo)]
    qf, q, version, ids = check_question(repo)
    question_text = read(q) if q else ""
    out.append(qf)
    out.append(check_plan(repo, q is not None, question_kind(question_text)[0] or "predicted"))
    out.append(check_holdout(repo))
    out.append(check_datasheets(repo))
    out.append(check_raw(repo))
    out.append(check_raw_to_report(repo))
    out.append(check_ledger(repo))
    out.append(check_model_cards(repo, question_text))
    out.append(check_environment(repo))
    out.append(check_citations(repo, q, version, ids) if q else Finding("question citations", "DM1/R2, SE1/R10", NONE, "no question", ""))
    return set_aside(out, question_text)


def doctor(repo, online=True, cache_dir=None, se=None, today=None):
    """SE1's rows first, when se.py is at hand, then DM1's."""
    repo = Path(repo).resolve()
    out = []
    if se is not None:
        out += se.doctor(agreements_home(repo), online=online, cache_dir=cache_dir, today=today)  # SE1's rows are about the repository
    else:
        out.append(Finding("SE1 doctor", "SE1/U7", NONE, "se.py not found: SE1's rows did not run",
                           "copy se.py from the SE1 guide beside dm.py, or set SE_GUIDE to a checkout of it"))
    return out + dm_rows(repo) + [check_training(repo, online)]


def python_kind():
    exe = sys.executable or ""
    kind = "pixi" if ".pixi" in exe else "conda" if ("conda" in exe or "miniforge" in exe or "mamba" in exe) else "system"
    return f"python {sys.version.split()[0]} ({kind}: {exe})"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dm", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--doctor", action="store_true", help="check the data work here (the default)")
    ap.add_argument("--repo", default=".", help="the repository, or a directory in it that holds a question, to check (default: here)")
    ap.add_argument("--offline", action="store_true", help="do not try the network: SE1's release check, the training setting")
    ap.add_argument("--training", action="store_true", help="only the training-setting row, as a start-up hook prints it; always exits 0")
    ap.add_argument("--dm-only", action="store_true", help="only DM1's rows, even if se.py is at hand")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--version", action="store_true")
    a = ap.parse_args(argv)
    repo = Path(a.repo).resolve()
    se, se_path = (None, None) if a.dm_only else find_se(repo)
    if a.version:
        print(f"dm {RELEASE} · se {se.RELEASE + ' at ' + str(se_path) if se else 'not found'} · {python_kind()}")
        return 0
    if a.training:
        f = check_training(repo, online=not a.offline)
        fix = f"  → {f.fix}" if f.fix and f.state != PASS else ""
        print(f"dm --training · [{f.state}] the hosted model's training setting ({f.ids}): {f.text}{fix}")
        return 0
    findings = doctor(repo, online=not a.offline, se=se)
    if a.json:
        print(json.dumps([f._asdict() for f in findings], indent=2))
    else:
        print(f"dm --doctor · {repo} · dm {RELEASE} · se {se.RELEASE if se else 'not found'} · {python_kind()}")
        for f in findings:
            fix = f"  → {f.fix}" if f.fix and f.state != PASS else ""
            print(f"[{f.state:>8}] {f.name:<22} ({f.ids})  {f.text}{fix}")
        bad = sum(1 for f in findings if f.state == FAIL)
        print(f"{len(findings)} checks, {bad} failed" + ("" if bad else "; none yet is a true answer"))
    return 1 if any(f.state == FAIL for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
