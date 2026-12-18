#!/usr/bin/env python3
"""The climate chapter's total, read against a model in which stations are dependent
(Wild Luck, "Climate change: counting record years", section "The joint model").

R/climate.R gives each station a luck for its pattern of record years, turns it into the
radius of a one-dimensional normal outcome, and adds the squared radii to a total T.  Read
against chi-square on one dimension per station, T assumes the stations are independent.
They are not: a warm year is warm at many stations at once.

The joint model here: the years are exchangeable, and every station shares one calendar.
Sampling it is one shuffle of the calendar years, applied at every station, so whatever
stations share within a year is kept.  The reading is unchanged (the same T, so an unlucky
station still pulls it down); only the measure is the model's: T is ranked among shuffles.

    python climate_joint.py                 # 1,000,000 shuffles, the chapter's numbers (~20 min)
    python climate_joint.py --shuffles N
    python climate_joint.py --check         # short run with assertions; skips without data

Reads the kept stations from R/climate_sites.csv and their daily files from R/data/ (the
files R/climate.R downloads; not tracked).  Prints three things: (a) that this file
reproduces R's total; (b) a control, stations shuffled independently, where T must be
chi-square; (c) the joint model.
"""
import csv
import math
import os
import sys

import numpy as np
from scipy.stats import chi2, kstest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NSIM = 1_000_000        # patterns simulated for each station's luck, as R/climate.R
FLOOR = 5e-7            # resolution limit of that luck, as R/climate_luck.R


def annual(path):
    """Annual mean of daily maximum, by R/climate_data.R's rules: values that failed a
    quality check dropped, 20 valid days a month, 12 valid months a year."""
    months = {}
    for line in open(path):
        if line[17:21] != "TMAX":
            continue
        year, month, vals = int(line[11:15]), int(line[15:17]), []
        for d in range(31):
            s = 21 + 8 * d
            v = int(line[s:s + 5])
            if v != -9999 and line[s + 6] == " ":
                vals.append(v / 10)
        if len(vals) >= 20:
            months.setdefault(year, {})[month] = sum(vals) / len(vals)
    years = sorted(y for y, m in months.items() if len(m) == 12)
    return np.array(years), np.array([sum(months[y][m] for m in range(1, 13)) / 12 for y in years])


class Reading:
    def __init__(self, rng):
        self.rng = rng
        self.tables = {}

    def table(self, n):
        """Sorted log-probabilities of NSIM record patterns of an n-year series."""
        if n not in self.tables:
            p = 1 / np.arange(1, n + 1)
            with np.errstate(divide="ignore"):
                lq = np.log1p(-p)
            lq[0] = 0                                  # year 1 is always a record
            w = np.log(p) - lq
            out = np.empty(NSIM)
            for i in range(0, NSIM, 100_000):
                out[i:i + 100_000] = (self.rng.random((100_000, n)) < p) @ w + lq.sum()
            self.tables[n] = (np.sort(np.round(out, 9)), w, lq.sum())
        return self.tables[n]

    def radius2(self, series):
        """Squared d=1 radius of each row's record luck, and its number of records.
        series is (rows, years), each row one ordering of a station's annual means."""
        rows, n = series.shape
        srt, w, c = self.table(n)
        run = np.maximum.accumulate(series, axis=1)
        rec = np.ones((rows, n), bool)
        rec[:, 1:] = series[:, 1:] > run[:, :-1]
        lp = np.round(rec @ w + c, 9)
        lo, hi = np.searchsorted(srt, lp, "left"), np.searchsorted(srt, lp, "right")
        eq = np.maximum(hi - lo, NSIM * np.exp(lp))    # a pattern is at least as likely as itself
        L = np.clip((NSIM - hi + eq / 2) / NSIM, FLOOR, 1 - FLOOR)
        U = np.clip((lo + eq / 2) / NSIM, FLOOR, 1 - FLOOR)
        return np.where(L <= U, chi2.ppf(L, 1), chi2.isf(U, 1)), rec.sum(axis=1)


def coin(t, df):
    return (chi2.logcdf(t, df) - chi2.logsf(t, df)) / math.log(2)


def run(shuffles, check=False):
    sites = list(csv.DictReader(open(os.path.join(ROOT, "R", "climate_sites.csv"))))
    paths = [os.path.join(ROOT, "R", "data", s["id"] + ".dly") for s in sites]
    if check and not all(os.path.exists(p) for p in paths):
        print("climate_joint: station files not downloaded (run R/climate.R); skipped")
        return
    rng = np.random.default_rng(20261218)
    reading = Reading(rng)
    data = [annual(p) for p in paths]
    k = len(sites)

    # (a) this file against R
    obs = [reading.radius2(t[None, :]) for _, t in data]
    t_obs = float(sum(o[0][0] for o in obs))
    records = sum(int(o[1][0]) for o in obs)
    t_r = sum(float(s["r"])**2 for s in sites)
    years_differ = sum(len(y) != int(s["years"]) for s, (y, _) in zip(sites, data))
    print(f"(a) {k} stations, {records} records (R: {sum(int(s['records']) for s in sites)}), "
          f"{years_differ} year counts differ from R")
    print(f"    total T = {t_obs:.1f} (R: {t_r:.1f}); against chi-square on {k}: C = {coin(t_obs, k):+.1f}")

    allyears = np.array(sorted(set(np.concatenate([y for y, _ in data]))))
    cols = [np.searchsorted(allyears, y) for y, _ in data]

    def shuffled(joint):
        total = np.zeros(shuffles)
        for i in range(0, shuffles, 10_000):
            b = min(10_000, shuffles - i)
            keys = rng.random((b, len(allyears))) if joint else None
            for (y, t), c in zip(data, cols):
                key = keys[:, c] if joint else rng.random((b, len(y)))
                total[i:i + b] += reading.radius2(t[np.argsort(key, axis=1)])[0]
        return total

    def report(name, total):
        m, v = total.mean(), total.var()
        scale, dims = v / (2 * m), 2 * m * m / v       # the scaled chi-square with this mean and variance
        above = int((total >= t_obs).sum())
        print(f"{name}: {shuffles} shuffles")
        print(f"    T has mean {m:.1f} and variance {v:.1f} (independent stations: {k}, {2 * k}); "
              f"largest {total.max():.1f}; at or above the observed {t_obs:.1f}: {above}")
        print(f"    direct: upper tail below {3 / shuffles:.1e} at 95% confidence, C > {math.log2(shuffles / 3):.1f}")
        tails = ", ".join(f"{q:g}: {(total / scale > chi2.isf(q, dims)).mean():.1e}" for q in (1e-2, 1e-3, 1e-4))
        print(f"    fitted: T/{scale:.2f} on {dims:.1f} dimensions (Kolmogorov distance "
              f"{kstest(total / scale, chi2(dims).cdf).statistic:.4f}); shuffles past the fit's level, "
              f"nominal: observed  {tails}")
        print(f"    fitted: observed C = {coin(t_obs / scale, dims):+.1f} on d_f = {dims:.1f}  (an extrapolation)")
        return m, v, above

    independent = report("(b) control, stations shuffled independently", shuffled(False))
    joint = report("(c) joint model, one calendar for all stations", shuffled(True))
    if check:
        assert years_differ == 0 and abs(t_obs - t_r) < 1.0, "does not reproduce R/climate_sites.csv"
        assert abs(independent[0] - k) < 1 and abs(independent[1] / (2 * k) - 1) < 0.15, "control is not chi-square"
        assert joint[1] > 2 * independent[1], "joint model shows no dependence"
        assert joint[2] == 0, "a shuffle reached the observed total"
        print("climate_joint: check passed")


def main(argv):
    if "--check" in argv:
        return run(2000, check=True)
    n = int(argv[argv.index("--shuffles") + 1]) if "--shuffles" in argv else 1_000_000
    run(n)


if __name__ == "__main__":
    main(sys.argv[1:])
