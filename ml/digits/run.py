#!/usr/bin/env python3
"""ml/digits, phase 1: MNIST 1s and 7s, every number (PLAN_v1).

    pixi run -e test python ml/digits/run.py --small      # 500 per class: checks the code
    pixi run -e test python ml/digits/run.py              # full: validation readings
    pixi run -e test python ml/digits/run.py --holdout "why"   # spends the holdout (once)

Fits L2-regularised logistic regression on the 784 pixels at 8 strengths and
3 seeds (24 configurations) plus the prior baseline, chooses on validation
log loss, and reads luck after (never used to choose). Appends one ledger line
per scored configuration to dev/docs/ledger.jsonl.
"""

import argparse
import json
import pathlib
import subprocess
import sys
from datetime import datetime, timezone

import numpy as np
import scipy
from scipy.optimize import minimize

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from lucklib import C, calibration_luck, error_luck, fit_luck, log_sigmoid  # noqa: E402

RAW = HERE / "data" / "derived" / "train17.npz"
HOLDOUT = HERE.parents[2] / "luck-holdout" / "digits" / "test17.npz"
LEDGER = HERE / "dev/docs/ledger.jsonl"
LAMBDAS = np.logspace(-6, 2, 8)
SEEDS = (0, 1, 2)
MAXITER = 5000


def commit():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                           cwd=HERE).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "."], capture_output=True,
                               text=True, cwd=HERE).stdout.strip()
        return h + ("+dirty" if dirty else "")
    except OSError:
        return "unknown"


def raw_version():
    m = json.loads((HERE / "data" / "raw" / "MANIFEST.json").read_text())
    return {k: v["sha256"][:12] for k, v in m["files"].items()}


def design(x):
    return np.hstack([x / 255.0, np.ones((len(x), 1))])


def fit(X, y, lam):
    n, p = X.shape

    def f(w):
        z = X @ w
        loss = np.mean(np.logaddexp(0.0, z) - y * z) + 0.5 * lam * np.dot(w[:-1], w[:-1])
        g = X.T @ (np.exp(log_sigmoid(z)) - y) / n
        g[:-1] += lam * w[:-1]
        return loss, g

    r = minimize(f, np.zeros(p), jac=True, method="L-BFGS-B", options={"maxiter": MAXITER, "ftol": 1e-15, "gtol": 1e-10})
    return r.x, bool(r.success), int(r.nit)


def readings(z, y):
    """Every luck reading of one model on one set, plus log loss and accuracy."""
    z = np.asarray(z, float)
    ll = float(np.mean(np.logaddexp(0.0, z) - y * z))
    acc = float(np.mean((z > 0) == (y == 1)))
    Ccal, dcal, bins = calibration_luck(z, y)
    lL, lU, D, ED = fit_luck(z, y)
    eL, eU, k, ek = error_luck(z, y)
    return {"n": int(len(y)), "logloss": ll, "acc": acc,
            "C_cal": Ccal, "d_cal": dcal, "C_fit": C(lL, lU), "D": D, "E_D": ED,
            "C_err": C(eL, eU), "errors": k, "E_errors": ek,
            "bins": [list(map(float, b)) for b in bins]}


def right_model(z, y, rng, sims=300):
    """Each reading against worlds where the model is right (PLAN_v1, departure of 2026-12-07,
    after ml/plays PLAN_v2 departures 1 and 2): labels drawn from Bernoulli(p_i), the model's own p.
    q is the share of worlds whose C is below the observed one (ties half): uniform if the model
    is right; near 1 lucky, near 0 too typical. Lucky is not itself a direction of confidence."""
    obs = readings(z, y)
    p = np.exp(log_sigmoid(np.asarray(z, float)))
    keys = ("C_cal", "C_fit", "C_err")
    sim = {k: [] for k in keys}
    for _ in range(sims):
        r = readings(z, (rng.random(len(p)) < p).astype(float))
        for k in keys:
            sim[k].append(r[k])
    out = {}
    for k in keys:
        a = np.array(sim[k])
        out[k] = {"C": obs[k], "right-model median C": float(np.median(a)),
                  "q": float(np.mean(a < obs[k]) + 0.5 * np.mean(a == obs[k]))}
    return out


def slices(z, y, ink, ink_cuts):
    """PLAN_v1 slices, read separately: error luck in each (predicted class replaces
    true class; see Departures)."""
    out = {}
    q = np.digitize(ink, ink_cuts)
    masks = {"pred 1": z <= 0, "pred 7": z > 0, "conf > 0.99": np.abs(z) > np.log(99)}
    masks.update({f"ink Q{i + 1}": q == i for i in range(4)})
    for name, m in masks.items():
        if m.sum() == 0:
            continue
        eL, eU, k, ek = error_luck(z[m], y[m])
        out[name] = {"n": int(m.sum()), "errors": k, "E_errors": ek, "C_err": C(eL, eU)}
    return out


def ledger(row):
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps(row) + "\n")


def base_row(what, split, seed, metrics, holdout, cost):
    return {"when": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "who": "Claude Opus 5.5 (ml/digits/run.py)", "question": "Q1/BAR-1, Q1/BAR-2",
            "what": what, "would_count_against": "hard fit not too typical in-sample, or not lucky on new "
            "writers (Q1/BAR-1); best-log-loss model not ordinary, |C| >= 5 (Q1/BAR-2)",
            "split": split, "seed": seed, "data": raw_version(),
            "env": f"pixi test; numpy {np.__version__}, scipy {scipy.__version__}",
            "commit": commit(), "metrics": metrics, "cost": cost, "holdout": holdout}


def fmt(r):
    return (f"ll {r['logloss']:.4f} acc {r['acc']:.4f}  C_cal {r['C_cal']:+8.1f} (d={r['d_cal']})"
            f"  C_fit {r['C_fit']:+8.1f}  C_err {r['C_err']:+8.1f} ({r['errors']} vs {r['E_errors']:.1f})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true", help="500 per class, no ledger")
    ap.add_argument("--holdout", metavar="WHY", help="spend the holdout, with the decision it serves")
    ap.add_argument("--again", metavar="WHY", help="allow a second holdout spending, with the reason")
    ap.add_argument("--right", action="store_true",
                    help="read prior, hard fit and chosen against right-model worlds (train, validation; "
                         "seed 0); one ledger row, the search is not re-logged")
    a = ap.parse_args()

    data = np.load(RAW)
    x, y = data["x"], data["y"].astype(float)
    if a.small:
        rng = np.random.default_rng(99)
        keep = np.concatenate([rng.choice(np.flatnonzero(y == c), 500, replace=False) for c in (0, 1)])
        x, y = x[keep], y[keep]
    X = design(x)
    ink = x.sum(axis=1).astype(float)
    print(f"data: {len(y)} images, {int(y.sum())} sevens" + ("  [small]" if a.small else ""))

    results = {}   # (lam or 'prior', seed) -> (w, train readings, val readings, val index)
    for seed in SEEDS:
        perm = np.random.default_rng(seed).permutation(len(y))
        nv = len(y) // 6
        va, tr = perm[:nv], perm[nv:]
        prior = np.log(y[tr].mean() / (1 - y[tr].mean()))
        zt, zv = np.full(len(tr), prior), np.full(len(va), prior)
        rt, rv = readings(zt, y[tr]), readings(zv, y[va])
        results[("prior", seed)] = (None, rt, rv, tr, va)
        if not (a.small or a.holdout or a.right):
            ledger(base_row("baseline: prior P(7)", "train/validation (same writers)", seed,
                            {"train": rt, "validation": rv}, "no", "seconds"))
        for lam in LAMBDAS:
            w, ok, nit = fit(X[tr], y[tr], lam)
            rt, rv = readings(X[tr] @ w, y[tr]), readings(X[va] @ w, y[va])
            rt["converged"], rt["iterations"] = ok, nit
            results[(float(lam), seed)] = (w, rt, rv, tr, va)
            if not (a.small or a.holdout or a.right):
                ledger(base_row(f"logistic, pixels, L2 lambda={lam:.3g}", "train/validation (same writers)",
                                seed, {"train": rt, "validation": rv}, "no", "about a minute"))
        print(f"seed {seed} done")

    print("\nmean over seeds; train is in-sample, validation shares writers with train")
    keys = ["prior"] + [float(l) for l in LAMBDAS]
    mean_ll = {}
    for k in keys:
        rs = [results[(k, s)] for s in SEEDS]
        mean_ll[k] = np.mean([r[2]["logloss"] for r in rs])
        name = "prior" if k == "prior" else f"lambda {k:.3g}"
        print(f"\n{name}")
        for which, i in (("  train", 1), ("  valid", 2)):
            for s, r in zip(SEEDS, rs):
                print(f"{which} s{s}  {fmt(r[i])}")
    chosen = min((k for k in keys if k != "prior"), key=lambda k: mean_ll[k])
    hard = float(LAMBDAS[0])
    print(f"\nchosen on validation log loss: lambda {chosen:.3g}; hard fit: lambda {hard:.3g}")

    ink_cuts = np.quantile(ink[results[("prior", 0)][3]], [0.25, 0.5, 0.75])
    for name, k in (("hard fit", hard), ("chosen", chosen)):
        w, _, _, _, va = results[(k, 0)]
        print(f"\nslices, validation, seed 0, {name}:")
        for s, r in slices(X[va] @ w, y[va], ink[va], ink_cuts).items():
            print(f"  {s:12s} n={r['n']:5d}  errors {r['errors']:4d} vs {r['E_errors']:7.1f}  C_err {r['C_err']:+8.1f}")

    if a.right:
        if a.holdout:
            sys.exit("--right reads training and validation only; the holdout is not read again")
        out = {}
        for name, k in (("prior", "prior"), ("hard fit", hard), ("chosen", chosen)):
            w, _, _, tr, va = results[(k, 0)]
            for split, idx in (("train", tr), ("validation", va)):
                z = X[idx] @ w if w is not None else np.full(len(idx), np.log(y[tr].mean() / (1 - y[tr].mean())))
                r = right_model(z, y[idx], np.random.default_rng(2026))
                out[f"{name}, {split}"] = r
                print(f"right-model  {name:8s} {split:10s} " + "  ".join(
                    f"{c} {r[c]['C']:+7.1f} (right {r[c]['right-model median C']:+6.1f}) q {r[c]['q']:.3f}"
                    for c in r))
        if not a.small:
            ledger(base_row("right-model re-read: prior, hard fit, chosen (seed 0)",
                            "train/validation (same writers)", 0, out, "no", "about 20 minutes"))

    if a.holdout:
        if a.small:
            sys.exit("--holdout is not allowed with --small")
        spent = [json.loads(l) for l in LEDGER.read_text().splitlines()
                 if json.loads(l)["holdout"] != "no"] if LEDGER.exists() else []
        if spent and not a.again:
            sys.exit(f"the holdout was spent {len(spent)} time(s) already; pass --again WHY")
        h = np.load(HOLDOUT)
        Xh, yh = design(h["x"]), h["y"].astype(float)
        inkh = h["x"].sum(axis=1).astype(float)
        print(f"\nHOLDOUT ({len(yh)} images, new writers), seed-0 models:")
        for name, k in (("hard fit", hard), ("chosen", chosen)):
            w = results[(k, 0)][0]
            r = readings(Xh @ w, yh)
            sl = slices(Xh @ w, yh, inkh, ink_cuts)
            print(f"  {name:9s} {fmt(r)}")
            for s, q in sl.items():
                print(f"      {s:12s} n={q['n']:5d}  errors {q['errors']:4d} vs {q['E_errors']:7.1f}  C_err {q['C_err']:+8.1f}")
            why = a.holdout + (f" (again: {a.again})" if a.again else "")
            ledger(base_row(f"HOLDOUT: {name}, logistic lambda={k:.3g}, seed 0", "holdout (MNIST test)", 0,
                            {"holdout": r, "slices": sl}, f"yes: {why}", "about a minute"))


if __name__ == "__main__":
    main()
