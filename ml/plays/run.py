#!/usr/bin/env python3
"""ml/plays: judges' verdicts on the 36 Folio plays, read by luck (PLAN_v1).

    pixi run -e test python ml/plays/run.py --small   # a dozen plays: checks the code, no ledger
    pixi run -e test python ml/plays/run.py           # every number

Inputs: data/raw/pg100.txt (texts, via parse.py) and data/raw/judges.csv
(play, judge, verdict_printed, citation, url, note), every cell cited.

Outcome map (PLAN_v1, Outcome space), fixed 2026-12-07 before the judges'
table was seen: a printed verdict maps by its words, in this order:
  both a comedy word and a tragedy word -> other   ("tragical-comical")
  a comedy word ("comed", "comic")       -> comedy
  a tragedy word ("trag")                -> tragedy
  history, chronicle, romance, problem   -> other
  a title page with no genre word        -> no verdict (the row is dropped)
"""

import argparse
import itertools
import json
import pathlib
import subprocess
import sys
from datetime import datetime, timezone

import numpy as np
import scipy
from scipy.optimize import minimize
from scipy.special import gammaln, logsumexp

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from lucklib import C, combine, luck_from_logpmf, radius  # noqa: E402
import parse  # noqa: E402

JUDGES = HERE / "data" / "raw" / "judges.csv"
LEDGER = HERE / "dev/docs/ledger.jsonl"
CATS = ("comedy", "tragedy", "other")
FEATS = ("wed", "death", "prose")
LAM = 1.0   # L2 on standardised feature weights, fixed in advance (PLAN_v1: not tuned)


def map_verdict(v):
    s = v.lower()
    com = "comed" in s or "comic" in s
    tra = "trag" in s
    if com and tra:
        return "other"
    if com:
        return "comedy"
    if tra:
        return "tragedy"
    if any(w in s for w in ("histor", "chronicle", "romance", "problem")):
        return "other"
    return None


def norm(t):
    t = t.lower().replace("’", "'").replace("the ", "").replace(",", "").replace(".", "")
    return " ".join(t.split())


def load_judges(units):
    import csv
    by = {norm(u): u for u in units}
    votes, rows, unmatched = {u: {} for u in units}, [], set()
    with JUDGES.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            u = by.get(norm(r["play"]))
            if u is None:
                unmatched.add(r["play"])
                continue
            v = map_verdict(r["verdict_printed"])
            rows.append((u, r["judge"], r["verdict_printed"], v))
            if v is not None:
                # one verdict per judge per play: a judge with several (quarto editions) gives
                # its first row's verdict, and the rest are recorded but not counted
                votes[u].setdefault(r["judge"], v)
    if unmatched:
        sys.exit(f"judges.csv names plays that are not units: {sorted(unmatched)}")
    counts = {u: np.array([sum(v == c for v in votes[u].values()) for c in CATS]) for u in units}
    return counts, votes, rows


def compositions(J, K):
    """All count vectors of J judges over K categories."""
    for cut in itertools.combinations(range(J + K - 1), K - 1):
        b = (-1,) + cut + (J + K - 1,)
        yield np.array([b[i + 1] - b[i] - 1 for i in range(K)])


def mn_luck(counts, logp):
    J = int(counts.sum())
    comps = list(compositions(J, len(counts)))
    lp = np.array([gammaln(J + 1) - np.sum(gammaln(c + 1)) + np.sum(c * logp) for c in comps])
    i = next(k for k, c in enumerate(comps) if np.array_equal(c, counts))
    return luck_from_logpmf(lp, i)


def fit(X, T, lam=LAM):
    """Multinomial logistic, soft targets T (rows sum to 1), L2 on weights not intercepts."""
    n, p = X.shape
    K = T.shape[1]
    Xb = np.hstack([X, np.ones((n, 1))])

    def f(wf):
        W = wf.reshape(p + 1, K)
        Z = Xb @ W
        lse = logsumexp(Z, axis=1, keepdims=True)
        loss = -np.sum(T * (Z - lse)) / n + 0.5 * lam * np.sum(W[:-1] ** 2)
        G = Xb.T @ (np.exp(Z - lse) - T) / n
        G[:-1] += lam * W[:-1]
        return loss, G.ravel()

    r = minimize(f, np.zeros((p + 1) * K), jac=True, method="L-BFGS-B",
                 options={"maxiter": 5000, "ftol": 1e-15, "gtol": 1e-10})
    W = r.x.reshape(p + 1, K)
    return lambda Xn: (np.hstack([Xn, np.ones((len(Xn), 1))]) @ W) - logsumexp(
        np.hstack([Xn, np.ones((len(Xn), 1))]) @ W, axis=1, keepdims=True)


def read(units, logps, counts):
    """Per-play luck and the combined luck of a set of plays."""
    per, radii = {}, []
    for u, lp in zip(units, logps):
        lL, lU = mn_luck(counts[u], lp)
        per[u] = C(lL, lU)
        radii.append(radius(lL, lU))
    if not radii:
        return {"C": None, "d": 0, "per": per}
    _, d, _, Cc = combine(radii)
    return {"C": float(Cc), "d": d, "per": {k: float(v) for k, v in per.items()}}


def split(units, counts):
    """The rule of PLAN_v1: agreed if every verdict maps to one category, else contested."""
    agreed = [u for u in units if np.count_nonzero(counts[u]) == 1]
    return agreed, [u for u in units if u not in agreed]


def right_model(units, lp, counts, rng, sims=500):
    """Read a model against worlds where it is right (PLAN_v2, departure 1; PLAN_v1, departure of
    2026-12-07): judges drawn from the model's own p, same J per play. q is the fraction of worlds
    whose combined C is below the observed one (ties half): uniform if the model is right, near 1 overconfident,
    near 0 underconfident. For agreed and contested, the split is re-applied in each world, since
    it selects on the outcome."""
    def three(cs):
        ag, co = split(units, cs)
        return [read(s, [lp[u] for u in s], cs)["C"] if s else np.nan for s in (units, ag, co)]
    obs = three(counts)
    sim = np.array([three({u: rng.multinomial(counts[u].sum(), np.exp(lp[u])) for u in units})
                    for _ in range(sims)])
    out = {}
    for i, name in enumerate(("all", "agreed", "contested")):
        col = sim[:, i][np.isfinite(sim[:, i])]
        out[name] = {"C": float(obs[i]), "right-model median C": float(np.median(col)),
                     "q": float(np.mean(col < obs[i]) + 0.5 * np.mean(col == obs[i]))}  # ties count half, as in luck
    return out


def logloss(units, logps, counts):
    """Mean negative log-probability per judge's verdict."""
    tot = sum(-np.sum(counts[u] * lp) for u, lp in zip(units, logps))
    return float(tot / sum(counts[u].sum() for u in units))


def spearman_luck(x, y, mc=200_000, rng=np.random.default_rng(2026)):
    """Luck of Spearman's rho under "no relation" (every ordering equally likely), two-tailed:
    a larger |rho| is the more surprising outcome, so L = P(|rho'| < |rho|) + half the ties.
    Exact enumeration for n <= 8; above that, mc random permutations (a Monte Carlo estimate)."""
    from scipy.stats import rankdata
    rx, ry = rankdata(x), rankdata(y)
    obs = float(np.corrcoef(rx, ry)[0, 1])
    n = len(y)
    if n <= 8:
        perms = np.array(list(itertools.permutations(range(n))))
        how = "exact"
    else:
        perms = np.array([rng.permutation(n) for _ in range(mc)])
        how = f"monte carlo, {mc}"
    ryp = ry[perms]
    rxc, rypc = rx - rx.mean(), ryp - ryp.mean(axis=1, keepdims=True)
    vals = np.abs((rypc @ rxc) / (np.linalg.norm(rxc) * np.linalg.norm(rypc, axis=1)))
    a, tol = abs(obs), 1e-9
    below, tie = np.mean(vals < a - tol), np.mean(np.abs(vals - a) <= tol)
    L = below + tie / 2
    return obs, C(np.log(max(L, 1e-300)), np.log(max(1 - L, 1e-300))), how


def entropy_bits(c):
    p = c[c > 0] / c.sum()
    return float(-np.sum(p * np.log2(p)))


def commit():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "."], capture_output=True, text=True, cwd=HERE).stdout.strip()
        return h + ("+dirty" if dirty else "")
    except OSError:
        return "unknown"


def ledger(what, metrics, cost="seconds"):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    row = {"when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "who": "Claude Opus 5.5 (ml/plays/run.py)", "question": "Q1/BAR-1, Q1/BAR-2, Q1/BAR-3",
           "what": what, "would_count_against": "Folio-matcher not vetoed on contested plays (Q1/BAR-1); "
           "spread-fitter not ordinary (Q1/BAR-2); a feature that predicts judges' disagreement (Q1/BAR-3)",
           "split": "leave-one-play-out; no holdout", "seed": None,
           "data": {"pg100": "eb61e33cab23", "judges.csv": commit_file(JUDGES)},
           "env": f"pixi test; numpy {np.__version__}, scipy {scipy.__version__}",
           "commit": commit(), "metrics": metrics, "cost": cost, "holdout": "no"}
    with LEDGER.open("a") as f:
        f.write(json.dumps(row) + "\n")


def commit_file(p):
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true")
    ap.add_argument("--judges", help="another judges.csv (code checks only; implies no ledger)")
    a = ap.parse_args()
    global JUDGES
    if a.judges:
        JUDGES = pathlib.Path(a.judges)
    feats = parse.table()
    units = sorted(feats)
    counts, votes, rows = load_judges(units)   # every unit: the table names all 36
    if a.small:
        units = units[::3]
    units = [u for u in units if counts[u].sum() >= 2]          # a spread needs two verdicts
    agreed = [u for u in units if np.count_nonzero(counts[u]) == 1]
    contested = [u for u in units if np.count_nonzero(counts[u]) > 1]
    print(f"units with >= 2 verdicts: {len(units)}; agreed {len(agreed)}, contested {len(contested)}")
    for u in contested:
        print(f"  contested: {u:30s} {dict(zip(CATS, counts[u].tolist()))}  {votes[u]}")
    log = not (a.small or a.judges)
    if log:
        ledger("split by rule: agreed / contested", {"agreed": agreed, "contested": contested,
               "counts": {u: counts[u].tolist() for u in units}})

    Xall = np.array([[feats[u][f] for f in FEATS] for u in units])
    mu, sd = Xall[[units.index(u) for u in agreed]].mean(0), Xall[[units.index(u) for u in agreed]].std(0) + 1e-12
    X = {u: (np.array([feats[u][f] for f in FEATS]) - mu) / sd for u in units}

    def onehot(u):
        t = np.zeros(len(CATS))
        t[np.argmax(counts[u])] = 1
        return t

    def spread(u):
        return counts[u] / counts[u].sum()

    sets = [(f,) for f in FEATS] + list(itertools.combinations(FEATS, 2))
    results = {}

    # baseline: base rate over agreed plays (LOO on agreed)
    def base_lp(train):
        c = sum(onehot(t) for t in train) + 0.5
        return np.log(c / c.sum())
    lo = [base_lp([t for t in agreed if t != u]) for u in agreed]
    lc = [base_lp(agreed)] * len(contested)
    results["baseline"] = {"loo_logloss": logloss(agreed, lo, counts), "agreed": read(agreed, lo, counts),
                           "contested": read(contested, lc, counts)}
    allp = {"baseline": dict(zip(agreed + contested, lo + lc))}

    def model_lp(fs, train, targets, test):
        idx = [FEATS.index(f) for f in fs]
        m = fit(np.array([X[t][idx] for t in train]), np.array([targets(t) for t in train]))
        return m(np.array([X[u][idx] for u in test]))

    for fs in sets:
        lo = [model_lp(fs, [t for t in agreed if t != u], onehot, [u])[0] for u in agreed]
        lc = list(model_lp(fs, agreed, onehot, contested)) if contested else []
        results["+".join(fs)] = {"loo_logloss": logloss(agreed, lo, counts),
                                 "agreed": read(agreed, lo, counts), "contested": read(contested, lc, counts)}
        allp["+".join(fs)] = dict(zip(agreed + contested, lo + lc))
    best = min((k for k in results if k != "baseline"), key=lambda k: results[k]["loo_logloss"])
    bfs = tuple(best.split("+"))

    # Folio-matcher (Q1/BAR-1): fitted to the Folio's verdict on every play, in-sample and LOO
    def folio(u):
        t = np.zeros(len(CATS))
        t[CATS.index(votes[u]["folio"])] = 1
        return t
    fol = [u for u in units if "folio" in votes[u]]
    ins = list(model_lp(bfs, fol, folio, fol))
    loo = [model_lp(bfs, [t for t in fol if t != u], folio, [u])[0] for u in fol]
    hard = list(fit_hard(bfs, fol, folio, X)) if fol else []
    results["folio-matcher"] = {"features": best,
                                "in-sample": {"agreed": read([u for u in fol if u in agreed], [ins[fol.index(u)] for u in fol if u in agreed], counts),
                                              "contested": read([u for u in fol if u in contested], [ins[fol.index(u)] for u in fol if u in contested], counts)},
                                "loo": {"agreed": read([u for u in fol if u in agreed], [loo[fol.index(u)] for u in fol if u in agreed], counts),
                                        "contested": read([u for u in fol if u in contested], [loo[fol.index(u)] for u in fol if u in contested], counts)},
                                "hard in-sample": {"agreed": read([u for u in fol if u in agreed], [hard[fol.index(u)] for u in fol if u in agreed], counts),
                                                   "contested": read([u for u in fol if u in contested], [hard[fol.index(u)] for u in fol if u in contested], counts)},
                                "folio accuracy (the 'match' metric)": float(np.mean([np.argmax(loo[i]) == CATS.index(votes[u]["folio"]) for i, u in enumerate(fol)]))}

    allp["folio-matcher LOO"] = dict(zip(fol, loo))
    allp["folio-matcher in-sample"] = dict(zip(fol, ins))
    allp["folio-matcher hard in-sample"] = dict(zip(fol, hard))

    # spread-fitter (Q1/BAR-2, departure): soft targets = judges' vote fractions, every play, LOO
    sp = [model_lp(bfs, [t for t in units if t != u], spread, [u])[0] for u in units]
    results["spread-fitter"] = {"features": best,
                                "agreed": read(agreed, [sp[units.index(u)] for u in agreed], counts),
                                "contested": read(contested, [sp[units.index(u)] for u in contested], counts)}
    allp["spread-fitter"] = dict(zip(units, sp))

    # Q1/BAR-3: does any feature track the judges' disagreement on the contested plays?
    ent = np.array([entropy_bits(counts[u]) for u in contested])
    bar3 = {}
    if len(contested) >= 4:
        for f in FEATS:
            rho, Cr, how = spearman_luck(np.array([feats[u][f] for u in contested]), ent)
            bar3[f] = {"rho": rho, "C": Cr, "how": how}
    results["Q1/BAR-3"] = bar3

    # every configuration against worlds where it is right, over the plays it gives a p for
    rights = {}
    for k, lp in allp.items():
        us = [u for u in units if u in lp]
        rights[k] = right_model(us, lp, counts, np.random.default_rng(2026))
        if k.startswith("folio-matcher"):
            results["folio-matcher"].setdefault("right-model", {})[k[len("folio-matcher "):]] = rights[k]
        else:
            results[k]["right-model"] = rights[k]

    print("\nagainst worlds where the model is right (q: share of worlds reading below; ~U(0,1) if right)")
    for k in allp:
        r = rights[k]
        print(f"  {k:30s} " + "  ".join(f"{s} C {r[s]['C']:+6.1f} (right {r[s]['right-model median C']:+6.1f}) q {r[s]['q']:.3f}"
                                         for s in ("all", "agreed", "contested")))
    print(f"\nbest feature set by LOO log loss on agreed plays: {best} (best of {len(sets)}; "
          f"charge log2({len(sets) + 2}) = {np.log2(len(sets) + 2):.1f} coin tosses)")
    for k, r in results.items():
        print(f"\n{k}: " + json.dumps({kk: vv for kk, vv in r.items()}, default=float)[:1500])
        if log:
            ledger(k, r)


def fit_hard(fs, train, targets, X):
    """The Folio-matcher fitted hard: L2 nearly off, in-sample."""
    idx = [FEATS.index(f) for f in fs]
    m = fit(np.array([X[t][idx] for t in train]), np.array([targets(t) for t in train]), lam=1e-6)
    return m(np.array([X[u][idx] for u in train]))


if __name__ == "__main__":
    main()
