#!/usr/bin/env python3
"""Read LLM genre probabilities against the judges, by luck (PLAN_v2).

    pixi run -e test python ml/plays/llm.py            # every response on disk; ledger
    pixi run -e test python ml/plays/llm.py --check    # the same, no ledger (code checks)
"""

import argparse
import json
import pathlib
import re
import sys
from datetime import datetime, timezone

import numpy as np
import scipy

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run  # noqa: E402  (load_judges, read, logloss, CATS, the ledger's provenance helpers)
import parse  # noqa: E402

RAW = HERE / "data" / "raw" / "llm"
FLOOR = 1e-3  # PLAN_v2: a stated 0.00 means "under 0.005", not "impossible"
SIMS = 500    # PLAN_v2, departure 1: worlds in which the model's p is right


def null_q(units, lp, counts, obs, rng):
    """Fraction of worlds, judges drawn from the model's own p (same J per play), whose combined C
    over all plays is below the observed one. A right model gives q uniform; q near 1 is luckier
    than a right model (overconfident), q near 0 too typical (underconfident). Needed because the
    combined C of discrete half-ties lucks is not centred on 0 when the model is right."""
    sims = [run.read(units, [lp[u] for u in units],
                     {u: rng.multinomial(counts[u].sum(), np.exp(lp[u])) for u in units})["C"]
            for _ in range(SIMS)]
    return float(np.mean(np.array(sims) < obs)), float(np.median(sims))


def closeness(units, lp, counts, rng):
    """How close the model's p sits to the judges' observed fractions (mean total variation),
    against worlds where the model is right. Returns (observed TV, right-model median TV, share of
    right worlds closer). A share near 0: p matches the observed spread more exactly than the
    judges' own sampling allows, the too-typical signature of having fitted, or read, the outcome."""
    p = {u: np.exp(lp[u]) for u in units}

    def tv(cs):
        return float(np.mean([0.5 * np.abs(cs[u] / cs[u].sum() - p[u]).sum() for u in units]))
    obs = tv(counts)
    sims = np.array([tv({u: rng.multinomial(counts[u].sum(), p[u]) for u in units}) for _ in range(SIMS)])
    return obs, float(np.median(sims)), float(np.mean(sims < obs))


def answer(path):
    """The model's JSON answer inside the CLI envelope, and the envelope's facts."""
    env = json.loads(path.read_text())
    text = env.get("result", "")
    m = re.search(r"\{.*\}", text, re.S)  # a code fence around the JSON is tolerated, nothing else
    facts = {"model": list(env.get("modelUsage", {})), "denials": len(env.get("permission_denials", [])),
             "cost_usd": env.get("total_cost_usd")}
    try:
        return json.loads(m.group(0)) if m else None, facts
    except json.JSONDecodeError:
        return None, facts


def logp_of(ans, units):
    """Per-play log-probabilities (floored, renormalised); plays missing or malformed are dropped."""
    out, dropped, floored = {}, [], 0
    for u in units:
        v = ans.get(u) if ans else None
        try:
            p = np.array([float(v[c]) for c in run.CATS])
        except (TypeError, KeyError, ValueError):
            dropped.append(u)
            continue
        if not np.all(np.isfinite(p)) or p.sum() <= 0 or np.any(p < 0):
            dropped.append(u)
            continue
        p = p / p.sum()
        floored += int(np.sum(p < FLOOR))
        p = np.maximum(p, FLOOR)
        out[u] = np.log(p / p.sum())
    return out, dropped, floored


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    units = sorted(parse.table())
    counts, votes, _ = run.load_judges(units)
    agreed = [u for u in units if np.count_nonzero(counts[u]) == 1]
    contested = [u for u in units if np.count_nonzero(counts[u]) > 1]
    groups = {}
    for f in sorted(RAW.glob("*-*-*.json")):
        prompt, model, k = f.stem.split("-")
        groups.setdefault((prompt, model), []).append((int(k), f))
    for (prompt, model), files in sorted(groups.items()):
        asks = []
        for k, f in sorted(files):
            ans, facts = answer(f)
            lp, dropped, floored = logp_of(ans, units)
            ag = [u for u in agreed if u in lp]
            co = [u for u in contested if u in lp]
            r = {"ask": k, **facts, "dropped": dropped, "floored": floored,
                 "logloss": run.logloss(list(lp), list(lp.values()), counts),
                 "agreed": run.read(ag, [lp[u] for u in ag], counts),
                 "contested": run.read(co, [lp[u] for u in co], counts),
                 "all": run.read(list(lp), list(lp.values()), counts),
                 "p": {u: np.exp(lp[u]).round(4).tolist() for u in lp}}
            r["q"], r["null median C"] = null_q(list(lp), lp, counts, r["all"]["C"],
                                                np.random.default_rng(2026 + k))
            r["tv"], r["right-model median tv"], r["share closer"] = closeness(
                list(lp), lp, counts, np.random.default_rng(3000 + k))
            asks.append(r)
        med = {s: float(np.median([r[s]["C"] for r in asks])) for s in ("agreed", "contested")}
        rng = {s: [float(min(r[s]["C"] for r in asks)), float(max(r[s]["C"] for r in asks))]
               for s in ("agreed", "contested")}
        ll = float(np.median([r["logloss"] for r in asks]))
        qs = [round(r["q"], 3) for r in asks]
        print(f"{prompt:5s} {model:6s} all 36: C {[round(r['all']['C'], 1) for r in asks]}  "
              f"right-model median {[round(r['null median C'], 1) for r in asks]}  q {qs}  "
              f"tv {[round(r['tv'], 3) for r in asks]} (right {[round(r['right-model median tv'], 3) for r in asks]}) "
              f"share closer {[round(r['share closer'], 3) for r in asks]}")
        print(f"{prompt:5s} {model:6s} n={len(asks)}  logloss {ll:.3f}  "
              f"agreed C {med['agreed']:+7.1f} {rng['agreed']}  contested C {med['contested']:+7.1f} {rng['contested']}  "
              f"model {asks[0]['model']}  dropped {sum(len(r['dropped']) for r in asks)}  floored {sum(r['floored'] for r in asks)}")
        for r in asks:
            print("   ask", r["ask"], "contested per play:",
                  {u[:14]: round(c, 1) for u, c in r["contested"]["per"].items()})
        if not a.check:
            row = {"when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "who": "Claude Opus 5.5 (ml/plays/llm.py)", "question": "PLAN_v2 P1, P2, P3 (departure 1: q; departure 2: closeness)",
                   "what": f"LLM {prompt} prompt, {model}", "would_count_against":
                   "P1: genre contested C < +5; P2: judge not less lucky than genre on contested; "
                   "P3: judge agreed |C| >= 5",
                   "split": "agreed / contested by rule; no holdout", "seed": None,
                   "data": {"judges.csv": run.commit_file(run.JUDGES),
                            "responses": {f.name: run.commit_file(f) for _, f in files}},
                   "env": f"pixi test; numpy {np.__version__}, scipy {scipy.__version__}",
                   "commit": run.commit(), "metrics": {"median C": med, "range C": rng,
                                                       "median logloss": ll, "q": qs, "asks": asks},
                   "cost": f"{sum(r['cost_usd'] or 0 for r in asks):.2f} USD", "holdout": "no"}
            with run.LEDGER.open("a") as fh:
                fh.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
