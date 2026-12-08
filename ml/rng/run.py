#!/usr/bin/env python3
"""ml/rng: the maximum test on today's common generators, run to a conclusion.

    pixi run -e test python ml/rng/run.py --predict          # the plan's predictions
    pixi run -e test python ml/rng/run.py --small            # every reading to 2**12 tests, no ledger
    pixi run -e test python ml/rng/run.py --seed N [--budget K] [--only TEXT]
    pixi run -e test python ml/rng/run.py --tex SEED         # the chapter's table, from the ledger

Each reading is one generator read one way (maxluck.py). A run reads luck at
checkpoints n = 2**6, 2**7, ... tests and stops when |C| reaches 30 plus
log2 of the looks so far, or at the budget 2**K; past the budget it doubles,
up to twice, while a trend is building (|C| >= 10, three looks growing in the
same direction). Every run appends one line to dev/docs/ledger.jsonl.
"""

import argparse
import hashlib
import json
import os
import pathlib
import random
import subprocess
import sys
from datetime import datetime, timezone
from multiprocessing import Pool

import numpy as np
import scipy

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from maxluck import (S, bit_reverse, combine_r2, flawed_top_bit_E_r2, max_log_luck,  # noqa: E402
                     maxima, predicted_crossing, radii2)

LEDGER = HERE / "dev/docs/ledger.jsonl"
BOOK = HERE.parents[1]
FIRST, BUDGET, EXTRA = 6, 28, 2
BLOCK = 2**18             # tests per block: 19 * 2**18 words, 40 MB of uint64
INTERLEAVE = 64           # streams in the sequential-seed readings
FLAW_Q = (1.0, 0.51, 0.501, 0.5003)


# --- streams: each returns words(n) -> (uint array, bits per word) ----------

def numpy_raw(name, seed):
    bg = getattr(np.random, name)(seed)
    width = 32 if name == "MT19937" else 64     # MT19937.random_raw gives 32-bit words in a uint64
    def words(n):
        w = bg.random_raw(n)
        return (w.astype(np.uint32), 32) if width == 32 else (w, 64)
    return words


def numpy_float(name, seed):
    g = np.random.Generator(getattr(np.random, name)(seed))
    return lambda n: ((g.random(n) * 2.0**53).astype(np.uint64), 53)


def python_random(seed):
    r = random.Random(seed)
    return lambda n: (np.frombuffer(r.getrandbits(32 * n).to_bytes(4 * n, "little"), np.uint32), 32)


def shake(seed, domain=b"luck/ml/rng"):
    """SHAKE-256 in counter mode: a cryptographic stream from the standard library."""
    state = {"i": 0}
    def words(n):
        key = domain + seed.to_bytes(8, "little") + state["i"].to_bytes(8, "little")
        state["i"] += 1
        return np.frombuffer(hashlib.shake_256(key).digest(8 * n), np.uint64), 64
    return words


def interleaved(make, seed):
    """One word from each of INTERLEAVE generators seeded seed, seed+1, ... in turn:
    a parallel job seeded by worker number."""
    gens = [make(seed + i) for i in range(INTERLEAVE)]
    def words(n):
        parts = [g(n // INTERLEAVE) for g in gens]
        return np.stack([p[0] for p in parts], axis=1).ravel(), parts[0][1]
    return words


def legacy_mt(seed):
    # np.random.seed(i); np.random.randint(...). Legacy seeding takes 32 bits only.
    rs = np.random.RandomState(seed)
    return lambda n: (rs.randint(0, 2**32, size=n, dtype=np.uint32), 32)


def legacy(seed):
    """The base seed for legacy seeding, which accepts only [0, 2**32): unchanged below that."""
    return seed % (2**32 - INTERLEAVE)


def pcg_raw(seed):
    return numpy_raw("PCG64", seed)


def flawed(seed, q):
    """SHAKE-256 with bit 0 of every word set with probability q (independently)."""
    base, coin = shake(seed), shake(seed, b"luck/ml/rng/flaw")
    def words(n):
        w, _ = base(n)
        u = (coin(n)[0] >> np.uint64(11)).astype(float) * 2.0**-53
        return (w & ~np.uint64(1)) | (u < q).astype(np.uint64), 64
    return words


def shake_31(seed):
    """2016's reading: 31 random bits per word, read as 32."""
    st = shake(seed)
    return lambda n: ((st(n)[0] & np.uint64(2**31 - 1)).astype(np.uint32), 32)


def mt_as_64(seed):
    """Today's twin: MT19937.random_raw's 32-bit words, read as 64-bit."""
    bg = np.random.MT19937(seed)
    return lambda n: (bg.random_raw(n), 64)


def readings():
    """name -> (kind, factory(seed)). kind: null, planted, or misread."""
    out = {}
    for g in ("PCG64", "PCG64DXSM", "MT19937", "Philox", "SFC64"):
        out[f"{g} | native"] = ("null", lambda s, g=g: numpy_raw(g, s))
        out[f"{g} | reversed"] = ("null", lambda s, g=g: numpy_raw(g, s))
        out[f"{g} | float53"] = ("null", lambda s, g=g: numpy_float(g, s))
    out["Python random | native"] = ("null", python_random)
    out["Python random | reversed"] = ("null", python_random)
    out["SHAKE-256 | native"] = ("null", shake)
    out["SHAKE-256 | reversed"] = ("null", shake)
    out["MT19937 legacy, seeds interleaved | native"] = ("null", lambda s: interleaved(legacy_mt, legacy(s)))
    out["MT19937 legacy, seeds interleaved | reversed"] = ("null", lambda s: interleaved(legacy_mt, legacy(s)))
    out["PCG64, seeds interleaved | native"] = ("null", lambda s: interleaved(pcg_raw, s))
    out["PCG64, seeds interleaved | reversed"] = ("null", lambda s: interleaved(pcg_raw, s))
    for q in FLAW_Q:
        out[f"SHAKE-256, bit 0 set w.p. {q} | native"] = ("planted", lambda s, q=q: flawed(s, q))
        out[f"SHAKE-256, bit 0 set w.p. {q} | reversed"] = ("planted", lambda s, q=q: flawed(s, q))
    out["SHAKE-256, 31 bits read as 32 | native"] = ("misread", shake_31)
    out["MT19937, 32-bit words read as 64 | native"] = ("misread", mt_as_64)
    return out


def prediction(name):
    """What the plan predicts: (first checkpoint exponent, expected C) or None."""
    kind = readings()[name][0]
    if kind == "misread":
        return FIRST, None
    if kind == "planted" and name.endswith("reversed"):
        q = float(name.split("w.p. ")[1].split(" |")[0])
        return predicted_crossing(flawed_top_bit_E_r2(q) - 1, first=FIRST)
    return None, None        # null, and a flaw read where the maximum cannot see it


# --- one run -----------------------------------------------------------------

def tests(stream, reverse, n):
    """Squared radii of n tests."""
    vals, w = stream(n * S)
    if reverse:
        vals = bit_reverse(vals)
    return radii2(*max_log_luck(maxima(vals), w))


def trend(hist):
    c = [h[1] for h in hist[-3:]]
    return len(c) == 3 and abs(c[-1]) >= 10 and (all(np.diff(c) > 0) or all(np.diff(c) < 0)) \
        and np.sign(c[0]) == np.sign(c[-1])


def run(name, seed, budget):
    kind, factory = readings()[name]
    stream, reverse = factory(seed), name.endswith("reversed")
    done, excess, hist, stop = 0, 0.0, [], "budget"
    for k in range(FIRST, budget + EXTRA + 1):
        while done < 2**k:
            b = min(2**k - done, BLOCK)
            excess += float(np.sum(tests(stream, reverse, b) - 1.0))   # sum (r**2 - 1): no cancellation
            done += b
        c = combine_r2(done + excess, done)
        hist.append((k, c))
        if abs(c) >= 30 + np.log2(len(hist)):
            stop = "crossed"
            break
        if k >= budget and not trend(hist):
            break
    else:
        stop = "budget, extended"
    return {"reading": name, "kind": kind, "seed": seed, "tests": done, "C": hist[-1][1],
            "looks": len(hist), "stop": stop, "checkpoints": hist, "predicted": prediction(name)}


# --- records -----------------------------------------------------------------

def commit():
    """HEAD, marked +dirty if the code that makes the numbers differs from it (not the docs or ledger)."""
    r = subprocess.run(["git", "-C", str(BOOK), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", str(BOOK), "status", "--porcelain", "ml/rng/maxluck.py",
                            "ml/rng/run.py", "ml/lucklib.py", "python/lethean.py"],
                           capture_output=True, text=True).stdout.strip()
    return r.stdout.strip() + ("+dirty" if dirty else "")


def lock():
    return hashlib.sha256((BOOK / "pixi.lock").read_bytes()).hexdigest()[:16]


def ledger(row, budget, n_readings, code):
    row.update({"when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "who": "Claude Opus 5.5 (ml/rng/run.py)", "question": "Q1/BAR-1, Q1/BAR-2",
                "would_count_against": "a null reading crosses; a planted reversed reading crosses more "
                "than one doubling from its predicted checkpoint, or not at all (Q1/BAR-2)",
                "S": S, "budget": budget, "readings_in_run": n_readings,
                "env": f"pixi; python {sys.version.split()[0]}, numpy {np.__version__}, scipy {scipy.__version__}",
                "lock": lock(), "commit": code})
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps(row) + "\n")


def tex(seed):
    rows = {}
    for line in LEDGER.read_text().splitlines():
        r = json.loads(line)
        if r["seed"] == seed and r["budget"] == BUDGET:
            rows[r["reading"]] = r                         # the last run of each reading wins
    out = [f"% generated by ml/rng/run.py --tex {seed} from dev/docs/ledger.jsonl; do not edit",
           "\\begin{tabular}{llrrl}", "\\toprule",
           "Generator & Reading & Tests & \\multicolumn{1}{c}{$C$} & Predicted \\\\", "\\midrule"]
    for name in readings():
        r = rows.get(name)
        if r is None:
            continue
        gen, how = name.split(" | ")
        k, _ = r["predicted"]
        pred = "none" if k is None else f"$2^{{{k}}}$"
        n = r["tests"]
        tests_s = f"$2^{{{int(np.log2(n))}}}$" if n & (n - 1) == 0 else str(n)
        c = f"{r['C']:+.1f}" if abs(r["C"]) >= 0.05 else "0.0"
        out.append(f"{gen} & {how} & {tests_s} & ${c}$ & {pred} \\\\")
    out += ["\\bottomrule", "\\end{tabular}"]
    path = BOOK / "graphics" / "rng-table.tex"
    path.write_text("\n".join(out) + "\n")
    print("wrote", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int)
    ap.add_argument("--budget", type=int, default=BUDGET)
    ap.add_argument("--only", default="")
    ap.add_argument("--small", action="store_true")
    ap.add_argument("--predict", action="store_true")
    ap.add_argument("--tex", type=int)
    ap.add_argument("--resume", action="store_true",
                    help="skip readings already in the ledger for this seed and budget")
    a = ap.parse_args()
    names = [n for n in readings() if a.only in n]
    if a.predict:
        for q in FLAW_Q:
            print(f"q={q}: E[r^2]-1 = {flawed_top_bit_E_r2(q) - 1:+.6g}")
        for n in names:
            print(f"{n:52s} {prediction(n)}")
        return
    if a.tex is not None:
        return tex(a.tex)
    seed, budget = (2**63 - 1, 12) if a.small else (a.seed, a.budget)   # a seed at the top of its range
    if a.resume:
        done = {json.loads(l)["reading"] for l in LEDGER.read_text().splitlines()
                if json.loads(l)["seed"] == seed and json.loads(l)["budget"] == budget}
        names = [n for n in names if n not in done]
        print(f"resuming: {len(done)} readings in the ledger, {len(names)} to run", flush=True)
    code = commit()                      # taken once, before any run writes the ledger
    with Pool(os.cpu_count()) as pool:
        for r in pool.imap_unordered(lambda_run, [(n, seed, budget) for n in names]):
            print(f"{r['reading']:52s} n=2^{np.log2(r['tests']):<4.0f} C={r['C']:+8.1f}  {r['stop']}"
                  f"  predicted {r['predicted']}", flush=True)
            if not a.small:
                ledger(r, budget, len(readings()), code)


def lambda_run(args):
    return run(*args)


if __name__ == "__main__":
    main()
