#!/usr/bin/env python3
"""Drive-lever experiments on a linear Kalman filter (Wild Luck, Drive chapter).

Truth: 1-d constant velocity, position measured, x_k = F x_{k-1} + w,
w ~ N(0, q Qb) (continuous white-noise acceleration), y_k = x_k[0] + v,
v ~ N(0, r).  Models M(q, r) share F, H, Qb unless the scenario says otherwise.

Per step, a model's innovation nu with predicted variance S gives the exact
normal luck of e = nu / sqrt(S).  Each window of W steps accumulates two
readings, both exact under the model:
  scale: sum e^2 ~ chi^2_W   (luck CDF; + = overconfident, - = too typical)
  lag-1: sum e_k e_{k-1} / sqrt(W-1) ~ N(0,1)
combined by the book's rule (radii in quadrature, chi^2_2 read-out) into the
window's coin-luck C.

Strategies, all read on data their p was not tuned on:
  fixed    p fitted once (max likelihood, grid) on the first half
  ungated  p re-fitted on every window; read in-sample, and on the next window
  gated    one filter, r fixed at a wrong guess; q doubled/halved only when the
           window's scale |C| passes the threshold c
  swarm    N filters over (q, r); each dies with prob 1 - 2^-max(0,|C|-c);
           refill by mutation from survivors, 10% wide "explorers"
  hybrid   the swarm, but children are placed from pairs: opposite scale
           signs -> bracket (interpolate to C_scale = 0); same sign ->
           extrapolate past the better; both under c -> plain mutation
  ideal    the linear-Gaussian ideal.  Write Q = lam Q0, R = lam R0: scaling
           both leaves the gain and innovations unchanged and divides every NIS
           by lam, so lam_hat = sum NIS0 / (m n) exactly and the scale reading is
           its exact test.  Only the shape s = log10(q/r) is searched: three
           sigma-point filters at s - h, s, s + h (unit scale) give the profile
           likelihood's quadratic, hence the Newton step and the curvature.
           Evidence accumulates since the last move; lam moves to lam_hat when
           the scale reading's |C| passes c, s takes the Newton step when the
           luck of the likelihood ratio 2*gain ~ chi^2_1 passes c.
The swarm/hybrid/ideal "reporter" runs the current p, causally.

    python3 python/drive_kalman.py          # the six strategies, three scenarios
    python3 python/drive_kalman.py dose     # overfitting vs points per parameter
(needs numpy and scipy: the pixi "test" environment)
"""

import numpy as np
from scipy.stats import chi2

T, W = 8000, 200
Q_TRUE, R_TRUE, JUMP = 0.05, 1.0, 10.0
C_THR = 8.0
N_SWARM = 100
BOX = np.array([[-3.0, 1.0], [-1.5, 1.5]])   # log10 q, log10 r prior box
SEEDS = range(5)

CV = dict(F=np.array([[1.0, 1.0], [0.0, 1.0]]), H=np.array([1.0, 0.0]),
          Qb=np.array([[1 / 3, 1 / 2], [1 / 2, 1.0]]))
RW = dict(F=np.array([[1.0]]), H=np.array([1.0]), Qb=np.array([[1.0]]))  # wrong: no velocity


def simulate(rng, jump):
    q = np.where(np.arange(T) < T // 2, Q_TRUE, Q_TRUE * (JUMP if jump else 1.0))
    Lq = np.linalg.cholesky(CV["Qb"])
    x, ys = np.zeros(2), np.empty(T)
    for k in range(T):
        x = CV["F"] @ x + np.sqrt(q[k]) * (Lq @ rng.standard_normal(2))
        ys[k] = x[0] + np.sqrt(R_TRUE) * rng.standard_normal()
    return ys, q


class Bank:
    """N Kalman filters, one per (q, r), stepped together."""

    def __init__(self, model, logp):
        self.F, self.H, self.Qb = model["F"], model["H"], model["Qb"]
        n = self.F.shape[0]
        self.logp = np.array(logp, float)
        N = len(self.logp)
        self.x = np.zeros((N, n))
        self.P = np.tile(np.eye(n) * 100.0, (N, 1, 1))
        self.reset_window()

    def reset_window(self):
        N = len(self.logp)
        self.nis, self.lag, self.ll = np.zeros(N), np.zeros(N), np.zeros(N)
        self.prev, self.n = np.zeros(N), 0

    def step(self, y):
        q, r = 10.0 ** self.logp[:, 0], 10.0 ** self.logp[:, 1]
        x = self.x @ self.F.T
        P = np.einsum("ij,njk,lk->nil", self.F, self.P, self.F) + q[:, None, None] * self.Qb
        PH = P @ self.H
        S = PH @ self.H + r
        nu = y - x @ self.H
        K = PH / S[:, None]
        self.x = x + K * nu[:, None]
        self.P = P - K[:, :, None] * PH[:, None, :]
        e = nu / np.sqrt(S)
        self.nis += e * e
        if self.n > 0:
            self.lag += e * self.prev
        self.prev = e
        self.ll += -0.5 * (np.log(S) + e * e)
        self.n += 1

    def copy_member(self, dst, src, logp):
        self.x[dst], self.P[dst], self.logp[dst] = self.x[src], self.P[src], logp


def radius(lL, lU):
    lL, lU = np.minimum(lL, 0.0), np.minimum(lU, 0.0)
    a = chi2.ppf(np.exp(lL), 1)
    b = chi2.isf(np.maximum(np.exp(lU), 1e-300), 1)
    return np.sqrt(np.where(lL <= lU, a, b))


def coin(lL, lU):
    return np.clip((lL - lU) / np.log(2), -1e4, 1e4)    # finite even past float range


def window_C(bank):
    """Each member's window coin-luck for the two readings, (scale, lag).

    The readings are judged separately, not combined: translated to radii, a
    too-typical reading sits near the centre, and the radius rule lets an
    ordinary second reading absorb it (one reading at C = -30 plus an ordinary
    one combines to about C = -2).  Same-reading accumulation across windows
    has no such problem, since all of it is near the centre together."""
    w = bank.n
    Cs = coin(chi2.logcdf(bank.nis, w), chi2.logsf(bank.nis, w))
    z2 = bank.lag ** 2 / max(w - 1, 1)
    Cl = coin(chi2.logcdf(z2, 1), chi2.logsf(z2, 1))
    return Cs, Cl


def fit_C(Cs, Cl):
    """The fitness reading: whichever reading is further out, less one coin-flip
    for having looked twice (log2 of the number of readings)."""
    worst = np.where(np.abs(Cs) >= np.abs(Cl), Cs, Cl)
    return np.sign(worst) * np.maximum(0.0, np.abs(worst) - 1.0)


def combine_windows(C):
    """Book rule over windows: each window's luck -> radius, chi^2_K read-out."""
    C = np.asarray(C, float)
    lL = -np.logaddexp(0.0, -C * np.log(2))       # log L from C = log2(L/(1-L))
    lU = -np.logaddexp(0.0, C * np.log(2))
    R2 = np.sum(radius(lL, lU) ** 2)
    return coin(chi2.logcdf(R2, len(C)), chi2.logsf(R2, len(C)))


def calib(C):
    C = np.asarray(C)
    return dict(lt1=np.mean(np.abs(C) < 1), gt3=np.mean(np.abs(C) > 3),
                gtc=np.mean(np.abs(C) > C_THR), comb=combine_windows(C))


def run(seed, jump=False, model=CV):
    rng = np.random.default_rng(seed)
    ys, qtrue = simulate(rng, jump)
    K = T // W
    half = K // 2

    # Grid bank: every (q, r) on a 21 x 21 log grid, run on all the data.
    g = np.linspace(0, 1, 21)
    G = np.array([[BOX[0, 0] + a * (BOX[0, 1] - BOX[0, 0]),
                   BOX[1, 0] + b * (BOX[1, 1] - BOX[1, 0])] for a in g for b in g])
    grid = Bank(model, G)

    gated = Bank(model, [[0.0, np.log10(3.0)], [0.0, 0.0]])   # q0 = 1; r wrong (3) / right (1)
    gated_corrections = np.zeros(2, int)
    oracle = Bank(model, [[np.log10(Q_TRUE), np.log10(R_TRUE)]])
    oracle_C = []

    swarms = {}
    for name in ("swarm", "hybrid"):
        lp = np.column_stack([rng.uniform(*BOX[0], N_SWARM), rng.uniform(*BOX[1], N_SWARM)])
        swarms[name] = dict(bank=Bank(model, lp), reporter=Bank(model, [np.median(lp, 0)]),
                            deaths=0, extinct=0, cover=[], corr=[], est=[], C=[])

    # Ideal linear drive: scale lam (= r) in closed form, shape s by sigma points.
    ideal = dict(lam=1.0, s=0.0, h=0.3, moves_scale=0, moves_shape=0, C=[], est=[], cover=[],
                 settle=True)   # after (re)centring, let the sigma filters settle one window
    sig = Bank(model, [[ideal["s"] + d * ideal["h"], 0.0] for d in (-1, 0, 1)])
    ideal_rep = Bank(model, [[ideal["s"] + np.log10(ideal["lam"]), np.log10(ideal["lam"])]])
    acc = dict(nis=np.zeros(3), logS=np.zeros(3), n=0)    # shape evidence, since last shape move
    sacc = dict(nis=0.0, n=0)                             # scale evidence, since last scale move

    def ideal_window(w):
        """One window of the ideal linear drive (closure over its state)."""
        for key in ("cover", "cover_s", "cover_l"):
            ideal.setdefault(key, [])
        if ideal["settle"]:
            # Re-centred filters inherit the centre's covariance, which is wrong
            # for the outer shapes; counting that transient fakes curvature.
            ideal["settle"] = False
            for key in ("cover", "cover_s", "cover_l"):
                ideal[key].append(np.nan)
            return
        acc["nis"] += sig.nis
        acc["logS"] += -2.0 * sig.ll - sig.nis
        acc["n"] += sig.n
        sacc["nis"] += sig.nis[1]
        sacc["n"] += sig.n
        n_acc, h = acc["n"], ideal["h"]
        lam_hat = acc["nis"] / n_acc                       # m = 1 measurement
        prof = -0.5 * (n_acc * np.log(lam_hat) + acc["logS"] + n_acc)
        g = (prof[2] - prof[0]) / (2 * h)
        a = (prof[2] - 2 * prof[1] + prof[0]) / h ** 2
        if a < 0:
            delta, gain = -g / a, -g * g / (2 * a)
        else:                                              # not concave here: step to the better side
            delta, gain = np.sign(g) * h, max(prof[0], prof[2]) - prof[1]
        delta = float(np.clip(delta, -0.5, 0.5))
        C_shape = coin(chi2.logcdf(2 * gain, 1), chi2.logsf(2 * gain, 1))
        C_scale = coin(chi2.logcdf(sacc["nis"] / ideal["lam"], sacc["n"]),
                       chi2.logsf(sacc["nis"] / ideal["lam"], sacc["n"]))
        # Confidence intervals are centred on the likelihood's maximum, not on the
        # gated operating point (which waits for c coin-flips of evidence); the
        # scale is read at the shape's maximum (profile), with its exact chi^2 interval.
        se_s = 1 / np.sqrt(-a) if a < 0 else np.inf
        s_mle = ideal["s"] + (-g / a if a < 0 else 0.0)
        lam_mle = 10 ** np.interp(s_mle - ideal["s"], [-h, 0, h], np.log10(lam_hat))
        lam_lo = lam_mle * n_acc / chi2.ppf(0.975, n_acc)
        lam_hi = lam_mle * n_acc / chi2.ppf(0.025, n_acc)
        s_true = np.log10(qtrue[(w + 1) * W - 1] / R_TRUE)
        ideal["cover_s"].append(float(abs(s_mle - s_true) <= 2 * se_s))
        ideal["cover_l"].append(float(lam_lo <= R_TRUE <= lam_hi))
        ideal["cover"].append(ideal["cover_s"][-1] * ideal["cover_l"][-1])
        if C_shape > C_THR:
            ideal["s"] += delta
            ideal["lam"] = float(10 ** np.interp(delta, [-h, 0, h], np.log10(lam_hat)))
            ideal["moves_shape"] += 1
            if a < 0:
                ideal["h"] = float(np.clip(se_s, 0.05, 0.5))
            acc.update(nis=np.zeros(3), logS=np.zeros(3), n=0)
            sacc.update(nis=0.0, n=0)
            sig.logp[:, 0] = [ideal["s"] + d * ideal["h"] for d in (-1, 0, 1)]
            sig.x[:] = ideal_rep.x[0]
            sig.P[:] = ideal_rep.P[0] / ideal["lam"]
            ideal["settle"] = True
        elif abs(C_scale) > C_THR:
            ideal["lam"] = sacc["nis"] / sacc["n"]
            ideal["moves_scale"] += 1
            sacc.update(nis=0.0, n=0)

    grid_C, grid_ll = [], []
    gated_C, gated_q = [], []
    for w in range(K):
        if jump and w == K // 2:
            oracle.logp[0, 0] = np.log10(Q_TRUE * JUMP)
        for b in [grid, gated, oracle, sig, ideal_rep] + [s[k] for s in swarms.values() for k in ("bank", "reporter")]:
            b.reset_window()
        for k in range(w * W, (w + 1) * W):
            y = ys[k]
            grid.step(y)
            gated.step(y)
            oracle.step(y)
            sig.step(y)
            ideal_rep.step(y)
            for s in swarms.values():
                s["bank"].step(y)
                s["reporter"].step(y)

        grid_C.append(np.array(window_C(grid)))           # (2, members)
        grid_ll.append(grid.ll.copy())
        oracle_C.append(np.array(window_C(oracle))[:, 0])

        Cgs, Cgl = window_C(gated)
        gated_C.append(np.array([Cgs, Cgl]))              # (2, 2 variants)
        gated_q.append(gated.logp[:, 0].copy())
        move = np.abs(Cgs) > C_THR
        gated.logp[move, 0] += np.log10(2.0) * np.sign(Cgs[move])
        gated_corrections += move

        # ---- ideal linear drive ----
        ideal["C"].append(np.array(window_C(ideal_rep))[:, 0])
        ideal_window(w)
        ideal_rep.logp[0] = [ideal["s"] + np.log10(ideal["lam"]), np.log10(ideal["lam"])]
        ideal["est"].append(ideal_rep.logp[0].copy())

        for name, s in swarms.items():
            bank = s["bank"]
            s["C"].append(np.array(window_C(s["reporter"]))[:, 0])
            Cs, Cl = window_C(bank)
            C = fit_C(Cs, Cl)
            die = rng.random(len(C)) < 1.0 - 2.0 ** -np.maximum(0.0, np.abs(C) - C_THR)
            if w == 0:
                die[:] = False                            # burn-in window
            alive = np.flatnonzero(~die)
            s["deaths"] += int(die.sum())
            if alive.size == 0:
                s["extinct"] += 1
                alive = np.arange(len(C))                 # reseed from the prior
                bank.logp[:] = np.column_stack([rng.uniform(*BOX[0], len(C)),
                                                rng.uniform(*BOX[1], len(C))])
                die[:] = False
            lp = bank.logp[alive]
            lo, hi = np.percentile(lp, 5, 0), np.percentile(lp, 95, 0)
            truth = np.array([np.log10(qtrue[(w + 1) * W - 1]), np.log10(R_TRUE)])
            s["cover"].append(bool(np.all((lo <= truth) & (truth <= hi))))
            s["corr"].append(np.corrcoef(lp.T)[0, 1] if alive.size > 2 else np.nan)
            med = np.median(lp, 0)
            s["est"].append(med)
            s["reporter"].logp[0] = med
            for d in np.flatnonzero(die):
                parent = rng.choice(alive)
                child = None
                if name == "hybrid":
                    i, j = rng.choice(len(C), 2, replace=False)
                    if not (abs(C[i]) < C_THR and abs(C[j]) < C_THR):
                        li, lj = bank.logp[i], bank.logp[j]
                        if Cs[i] * Cs[j] < 0:              # bracket on the scale sign
                            t = Cs[i] / (Cs[i] - Cs[j])
                            child = li + t * (lj - li)
                        else:                              # extrapolate past the better
                            best, worse = (li, lj) if abs(C[i]) < abs(C[j]) else (lj, li)
                            child = best + 0.5 * (best - worse)
                        parent = alive[np.argmin(np.sum((bank.logp[alive] - child) ** 2, 1))]
                if child is None:
                    child = bank.logp[parent]
                sigma = 0.5 if rng.random() < 0.1 else 0.05
                child = np.clip(child + sigma * rng.standard_normal(2), BOX[:, 0], BOX[:, 1])
                bank.copy_member(d, parent, child)

    grid_C, grid_ll = np.array(grid_C), np.array(grid_ll)   # (K, 2, M), (K, M)
    best_w = np.argmax(grid_ll, 1)                        # per-window ML member
    fixed = np.argmax(grid_ll[1:half].sum(0))             # fitted once, first half
    gated_C = np.array(gated_C)                           # (K, 2 readings, 2 variants)
    out = dict(
        oracle=np.array(oracle_C[half:]),
        fixed=grid_C[half:, :, fixed],
        ungated_in=grid_C[np.arange(half, K), :, best_w[half:]],
        ungated_out=grid_C[np.arange(half + 1, K), :, best_w[half:K - 1]],
        gated_rwrong=gated_C[half:, :, 0],
        gated_rright=gated_C[half:, :, 1],
        gated_corrections=gated_corrections,
        gated_logq=gated_q[-1],
        fixed_logp=G[fixed],
    )
    swarms["ideal"] = ideal
    out["ideal_moves"] = (ideal["moves_scale"], ideal["moves_shape"])
    out["ideal_cover_sl"] = (np.nanmean(ideal["cover_s"][2:]), np.nanmean(ideal["cover_l"][2:]))
    for name, s in swarms.items():
        out[name] = np.array(s["C"][half:])
        out[name + "_deaths"] = s.get("deaths", 0)
        out[name + "_extinct"] = s.get("extinct", 0)
        out[name + "_cover"] = np.nanmean(np.array(s["cover"][2:], float))
        out[name + "_corr"] = np.nanmedian(s["corr"][2:]) if "corr" in s else np.nan
        est = np.array(s["est"])
        out[name + "_logp"] = est[-1]
        if jump:                                          # windows to recover after the jump
            tq = np.log10(Q_TRUE * JUMP)
            ok = [w for w in range(half, K)
                  if abs(est[w][0] - tq) < 0.2 and np.max(np.abs(s["C"][w])) < 3]
            out[name + "_recover"] = (ok[0] - half + 1) if ok else np.nan
    return out


def report(title, runs):
    print(f"\n=== {title} ({len(runs)} seeds; second half, {T // W // 2} windows each) ===")
    print("  per-window C, read on data p was not tuned on.  Ideal: |C|<1 0.33, |C|>3 0.22,")
    print("  combined over windows ~0 (book rule, same reading).  Medians over seeds.")
    print(f"  {'':22s} {'scale: |C|<1  |C|>3  combined':32s} {'lag: |C|>3  combined':22s}")
    for key, label in [("oracle", "oracle (true p)"), ("fixed", "fixed"),
                       ("ungated_in", "ungated (in-sample)"), ("ungated_out", "ungated (next window)"),
                       ("gated_rright", "gated, r right"), ("gated_rwrong", "gated, r wrong"),
                       ("swarm", "swarm"), ("hybrid", "hybrid"), ("ideal", "ideal (linear)")]:
        cs = [(calib(r[key][:, 0]), calib(r[key][:, 1])) for r in runs]
        m = lambda i, k: np.median([c[i][k] for c in cs])
        print(f"  {label:22s}   {m(0, 'lt1'):5.2f}  {m(0, 'gt3'):5.2f}  {m(0, 'comb'):+9.1f}"
              f"           {m(1, 'gt3'):5.2f}  {m(1, 'comb'):+9.1f}")
    f = lambda k: np.median([r[k] for r in runs], 0)
    gc, gq = f("gated_corrections"), f("gated_logq")
    print(f"  gated corrections (of {T // W} windows): r wrong {gc[0]:.0f}, r right {gc[1]:.0f};"
          f"  final log10 q: r wrong {gq[0]:+.2f}, r right {gq[1]:+.2f}")
    print(f"  fixed fit log10 (q, r) = {np.round(f('fixed_logp'), 2)}")
    for name in ("swarm", "hybrid", "ideal"):
        line = (f"  {name:6s}: final log10 (q, r) {np.round(f(name + '_logp'), 2)}  "
                f"truth covered {f(name + '_cover'):.2f}  ")
        if name == "ideal":
            mv = np.median([r["ideal_moves"] for r in runs], 0)
            cv = np.median([r["ideal_cover_sl"] for r in runs], 0)
            line += f"(shape {cv[0]:.2f}, scale {cv[1]:.2f})  moves: scale {mv[0]:.0f}, shape {mv[1]:.0f}"
        else:
            line += (f"corr(log q, log r) {f(name + '_corr'):+.2f}  "
                     f"deaths {f(name + '_deaths'):.0f}  extinctions {f(name + '_extinct'):.0f}")
        if name + "_recover" in runs[0]:
            line += f"\n          windows to recover after the jump, by seed: {[r[name + '_recover'] for r in runs]}"
        print(line)


def dose():
    """Overfitting signature vs measurements per fitted parameter: the ungated
    fit spends 2 parameters on every window, so the window size is the dose."""
    global W
    keep = W
    print("ungated fit (2 parameters per window), medians over seeds; ideal per-window")
    print("|C|<1 0.33 and |C|>3 0.22.  in = read on the window it was fitted on;")
    print("out = read on the next window.")
    print(f"  {'W':>4} {'per param':>9} | {'in |C|<1':>8} {'|C|>3':>6} | {'out |C|<1':>9} {'|C|>3':>6}")
    for W in (25, 50, 100, 200):
        rows = []
        for seed in SEEDS:
            r = run(seed)
            rows.append([calib(r["ungated_in"][:, 0])["lt1"], calib(r["ungated_in"][:, 0])["gt3"],
                         calib(r["ungated_out"][:, 0])["lt1"], calib(r["ungated_out"][:, 0])["gt3"]])
        m = np.median(rows, 0)
        print(f"  {W:4d} {W // 2:9d} | {m[0]:8.2f} {m[1]:6.2f} | {m[2]:9.2f} {m[3]:6.2f}")
    W = keep


def main():
    print(f"truth: q={Q_TRUE}, r={R_TRUE}; T={T}, W={W}, threshold c={C_THR:g}, swarm N={N_SWARM}")
    print(f"truth log10 (q, r) = ({np.log10(Q_TRUE):+.2f}, {np.log10(R_TRUE):+.2f})")
    report("steady", [run(s) for s in SEEDS])
    report(f"q jumps x{JUMP:g} at T/2 (true log10 q after: {np.log10(Q_TRUE * JUMP):+.2f})",
           [run(s, jump=True) for s in SEEDS])
    report("wrong structure: random-walk model, no velocity state", [run(s, model=RW) for s in SEEDS])


if __name__ == "__main__":
    import sys
    dose() if sys.argv[1:] == ["dose"] else main()
