#!/usr/bin/env python3
"""Draw the book's figures with matplotlib, as vector PDFs in graphics/.

The Makefile regenerates a figure when this script or luck.py changes:

    python python/figures.py graphics/chi2.pdf graphics/normal-table.tex ...

Each output is chosen by its file name; any subset may be given.  Random figures
use fixed seeds, and the PDFs carry no creation date, so a rerun is byte-stable.
Ported from the Scilab and Maxima scripts that drew the old img/ rasters
(removed 2026-12-08; see git history).
"""

import logging
import sys
from math import comb
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy.special import erf, gammaln  # noqa: E402
from scipy.stats import chi2  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import luck  # noqa: E402

# fontTools complains about cmr10's old timestamps while subsetting it; harmless.
logging.getLogger("fontTools").setLevel(logging.ERROR)

# The book is set in Latin Modern; matplotlib's Computer Modern is its twin.
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
    "font.size": 9, "axes.labelsize": 9, "legend.fontsize": 8,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "lines.linewidth": 1.0,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "pdf.fonttype": 42,
})
WIDTH = 4.4  # inches; the figures are included at \linewidth
# The book prints in black and white: every line is black, told apart by its style
# (solid, dashed, dotted); histograms are grey with black edges. Where an
# approximation lies on top of the exact curve, the exact one is a thick light-grey
# line and the approximation a thin black dashed line over it, so both show.
EXACT = dict(color="0.7", lw=2.6, ls="-", solid_capstyle="butt")
APPROX = dict(color="k", lw=0.9, ls="--")


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, metadata={"CreationDate": None})
    plt.close(fig)


def arrange(path, n=8, p=0.5):
    """Luck of x heads in n fair coins: probabilities in decreasing order on [0, 1],
    L(x) at the centre of each block of equally probable outcomes (introduction.tex)."""
    probs = [comb(n, x) * p**x * (1 - p)**(n - x) for x in range(n + 1)]
    order = sorted(range(n + 1), key=lambda x: (-probs[x], x))
    fig, ax = plt.subplots(figsize=(WIDTH, 1.3))
    start, gap = 0.0, 0.004
    i = 0
    while i < len(order):
        tied = [x for x in order if abs(probs[x] - probs[order[i]]) < 1e-12]
        a, b = start, start + sum(probs[x] for x in tied)
        pos = a
        for x in tied:
            ax.plot([pos + gap, pos + probs[x] - gap], [1, 1], "k-", lw=1.5)
            if probs[x] > 0.1:
                ax.text(pos + probs[x] / 2, 1.08, f"$p={probs[x]:.2f}$", ha="center", va="bottom", fontsize=7)
            pos += probs[x]
        ax.plot([a + gap, a + gap, b - gap, b - gap], [0.9, 0.6, 0.6, 0.9], "k-", lw=0.6)
        mid = (a + b) / 2
        ax.plot([mid, mid], [0.55, 0.65], "k-", lw=0.6)
        if b - a > 0.1:
            who = r"\ \mathrm{or}\ ".join(str(x) for x in sorted(tied))
            ax.text(mid, 0.5, f"$L(x={who})={mid:.2f}$", ha="center", va="top", fontsize=7)
        elif b - a > 0.01:
            ax.text(mid, 0.5, r"$\cdots$", ha="center", va="top", fontsize=7)
        start, i = b, i + len(tied)
    ax.set_xlim(0, 1)
    ax.set_ylim(0.1, 1.35)
    ax.axis("off")
    save(fig, path)


def normal1(path):
    """Exact vs approximate 1-d normal luck (introduction.tex)."""
    x = np.linspace(0, 3, 301)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.4))
    ax.plot(x, erf(x / np.sqrt(2)), **EXACT, label="exact")
    ax.plot(x, (1 + erf(x - np.sqrt(0.5))) / 2, **APPROX, label="approximate")
    ax.set_xlabel(r"$|x-\mu|/\sqrt{\Sigma}$")
    ax.set_ylabel("$L$")
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 1)
    ax.legend(loc="lower right")
    save(fig, path)


def chi2_conj(path, k=4, x0=5.0):
    """The conjugate x* of x = 5 for chi^2_4 (chi2.tex)."""
    xs = luck.chi2conj(x0, k)
    x = np.linspace(0, 10, 400)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.2))
    ax.plot(x, chi2.pdf(x, k), "k-")
    h = chi2.pdf(x0, k)
    ax.plot([xs, xs, x0, x0], [0, h, h, 0], "k--", lw=0.8)
    ax.set_xticks([xs, k - 2, x0], ["$x^*$", f"${k - 2}$", "$x$"])
    ax.set_yticks([])
    ax.set_ylabel(rf"$\chi^2_{k}(x)$")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, None)
    save(fig, path)


def chi2_pvalue(path, k=4):
    """p-value vs L for chi^2_4 (introduction.tex, chi2.tex)."""
    x = np.linspace(0.01, (np.sqrt(k - 2) + 3)**2, 500)
    L, _ = luck.chi2luck(x, k)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
    ax.plot(x, L, "k-", label="$L$")
    ax.plot(x, chi2.sf(x, k), "k:", label="$p$-value")
    ax.plot(x, chi2.pdf(x, k), "k--", label=rf"$\chi^2_{k}(x)$")
    ax.set_xlabel("$x$")
    ax.set_xlim(0, x[-1])
    ax.set_ylim(0, 1)
    ax.legend(loc="center right")
    save(fig, path)


def chi2est(path):
    """L vs its estimate erf|sqrt(x) - sqrt(k-2)| for k = 10, 100, 1000 (chi2.tex)."""
    fig, axes = plt.subplots(3, 1, figsize=(WIDTH, 5.4))
    for ax, k in zip(axes, (10, 100, 1000)):
        x = np.linspace(max(0, np.sqrt(k - 2) - 3)**2, (np.sqrt(k - 2) + 3)**2, 600)
        L, _ = luck.chi2luck(x, k)
        ax.plot(x, L, **EXACT, label="$L$")
        ax.plot(x, erf(np.abs(np.sqrt(x) - np.sqrt(k - 2))), **APPROX, label="estimate")
        ax.set_ylabel(f"$k={k}$")
        ax.set_xlim(x[0], x[-1])
        ax.set_ylim(0, 1)
    axes[0].legend(loc="center right")
    axes[-1].set_xlabel("$x$")
    save(fig, path)


def luck_normal(path):
    """Exact vs approximate normal luck for d_f = 1, 10, 100 (normal.tex)."""
    fig, axes = plt.subplots(3, 1, figsize=(WIDTH, 5.4))
    for ax, df in zip(axes, (1, 10, 100)):
        c = np.sqrt(df - 0.5)
        R = np.linspace(max(0, c - 4), c + 4, 400)
        ax.plot(R, chi2.cdf(R**2, df), **EXACT, label="exact")
        ax.plot(R, (1 + erf(R - c)) / 2, **APPROX, label="approximate")
        ax.set_ylabel(f"$d_f={df}$")
        ax.set_xlim(R[0], R[-1])
        ax.set_ylim(0, 1)
    axes[0].legend(loc="lower right")
    axes[-1].set_xlabel("$R$")
    save(fig, path)


def two_normals(rng, d=100):
    mu = rng.random((2, d))
    A = rng.random((2, d, d))
    return mu, np.einsum("kji,kjl->kil", A, A)  # A'A


def normal_hist(path, nsamps=10000):
    """Luck of samples from two random 100-d normals, in each one's model (normal.tex)."""
    rng = np.random.default_rng(2016)
    mu, Sigma = two_normals(rng)
    x = [luck.mnsamp(nsamps, mu[i], Sigma[i], rng) for i in range(2)]
    fig, axes = plt.subplots(2, 2, figsize=(WIDTH, 3.4), sharex=True)
    names = "xy"
    for i in range(2):          # samples from distribution i
        for j in range(2):      # read in model j
            L, _ = luck.mnluck(x[i], mu[j], Sigma[j])
            ax = axes[i, j]
            ax.hist(L, bins=np.linspace(0, 1, 41), density=True, color="0.6", edgecolor="k", lw=0.3)
            ax.set_title(f"$L^{{({names[j]})}}({names[i]})$", fontsize=9)
            ax.set_xlim(0, 1)
    save(fig, path)


def normal_table(path, rows=10):
    """Table tab:normal's tabular, from the same two distributions (normal.tex)."""
    rng = np.random.default_rng(2016)
    mu, Sigma = two_normals(rng)
    x = [luck.mnsamp(rows, mu[i], Sigma[i], rng) for i in range(2)]
    L = {(i, j): luck.mnluck(x[i], mu[j], Sigma[j])[0] for i in range(2) for j in range(2)}
    head = " &\n".join(rf"\multicolumn{{1}}{{c}}{{$L^{{({m})}}({o})$}}" for o, m in ("xx", "xy", "yx", "yy"))
    lines = ["% generated by python/figures.py -- do not edit",
             r"\begin{tabular}{|S[table-format=2.10]|S[table-format=2.10]|S[table-format=2.10]|S[table-format=2.10]|}",
             head + r" \\", r"\hline"]
    for r in range(rows):
        cells = [L[(0, 0)][r], L[(0, 1)][r], L[(1, 0)][r], L[(1, 1)][r]]
        lines.append(" & ".join(f"{c:.10f}" for c in cells) + (r" \\" if r < rows - 1 else ""))
    lines.append(r"\end{tabular}")
    path.write_text("\n".join(lines) + "\n")


def compz(path, nsamps=10000, ntrials=100):
    """z errors of numerical luck estimates for a multinomial (computation.tex)."""
    rng = np.random.default_rng(1)
    p = np.array([0.1, 0.2, 0.3, 0.4])
    x = luck.mulsamp(nsamps, ntrials, p, rng)
    problns = luck.mulprobln(x, p)
    nL = luck.numluck(problns, luck.numlucksetup(problns))
    L = luck.mulluck(x, p)
    sd = np.sqrt(L * (1 - L) / nsamps)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
    ax.hist((nL - L) / sd, bins=np.linspace(-3, 3, 61), density=True, color="0.6", edgecolor="k", lw=0.3)
    ax.set_xlabel("$z$")
    ax.set_xlim(-3, 3)
    save(fig, path)
    print(f"compz: max(sd) = {sd.max():.4f}")


def estluck(path):
    """max|L - L_1| / max|L - L_2| against log10 n: the sqrt(n - 1/2) shift (proofs.tex)."""
    log10n = np.linspace(0, 5, 1000)
    ratio = []
    for n in np.floor(10**log10n):
        R = np.linspace(max(0, np.sqrt(n - 0.5) - 10), np.sqrt(n - 0.5) + 10, 2000)
        L = chi2.cdf(R**2, n)
        e1 = np.max(np.abs(L - (1 + erf(R - np.sqrt(n - 0.5))) / 2))
        e2 = np.max(np.abs(L - (1 + erf(R - np.sqrt(n))) / 2))
        ratio.append(e1 / e2)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.4))
    ax.plot(log10n, ratio, "k-", label="$E(n)$")
    ax.axhline(0.25, color="k", ls=":", lw=0.8, label="$1/4$")
    ax.set_xlabel(r"$\log_{10} n$")
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 1)
    ax.legend(loc="upper right")
    save(fig, path)


def stirling(path):
    """Stirling's and Gosper's approximations to n! (snart.tex)."""
    n = np.linspace(1e-3, 3, 400)
    fig, ax = plt.subplots(figsize=(WIDTH, 2.6))
    ax.plot(n, np.exp(gammaln(n + 1)), "k-", label=r"$\Gamma(n+1)$")
    ax.plot(n, np.sqrt(2 * np.pi) * n**(n + 0.5) * np.exp(-n), "k--", label=r"$\sqrt{2\pi}\,n^{n+1/2}e^{-n}$")
    ax.plot(n, np.sqrt(np.pi * (2 * n + 1 / 3)) * n**n * np.exp(-n), "k:", label=r"$\sqrt{\pi(2n+1/3)}\,n^n e^{-n}$")
    ax.set_xlabel("$n$")
    ax.set_xlim(0, 3)
    ax.set_ylim(0, 6)
    ax.legend(loc="upper left")
    save(fig, path)


FIGURES = {
    "arrange.pdf": arrange, "normal1.pdf": normal1, "chi2-conj.pdf": chi2_conj,
    "chi2.pdf": chi2_pvalue, "chi2est.pdf": chi2est, "luck-normal.pdf": luck_normal,
    "normal-hist.pdf": normal_hist, "normal-table.tex": normal_table, "compz.pdf": compz,
    "estluck.pdf": estluck, "stirling.pdf": stirling,
}


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    for name in argv:
        path = Path(name)
        make = FIGURES.get(path.name)
        if make is None:
            print(f"figures.py: no figure named {path.name}", file=sys.stderr)
            return 1
        make(path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
