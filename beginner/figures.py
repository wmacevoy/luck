"""The two figures of beginners-luck.md, in the book's black-and-white style.

Run: pixi run -e test python beginner/figures.py
Writes ruler.pdf, ruler.png, strip.pdf and strip.png beside this file."""
import logging
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
logging.getLogger("fontTools").setLevel(logging.ERROR)  # cmr10's old timestamps; harmless
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["cmr10"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": False, "font.size": 9, "pdf.fonttype": 42,
})
ONE_IN = {1: "2", 2: "4", 3: "8", 4: "16", 5: "32", 7: "about a hundred", 10: "about a thousand",
          20: "about a million", 30: "about a billion"}


def save(fig, name):
    fig.savefig(HERE / f"{name}.pdf", metadata={"CreationDate": None})
    fig.savefig(HERE / f"{name}.png", dpi=200, metadata={"Software": None})
    plt.close(fig)


def ruler():
    """Coins on the left of the scale, 'one in so many' on the right; heads up, tails down."""
    fig, ax = plt.subplots(figsize=(4.4, 7.6))
    ax.plot([0, 0], [-30, 30], "k-", lw=1.2)
    for n in range(-30, 31):
        a = abs(n)
        if a == 0:
            continue
        major = a <= 5 or a % 5 == 0
        ax.plot([-0.22 if major else -0.12, 0], [n, n], "k-", lw=0.8 if major else 0.5)
        if major:
            ax.text(-0.3, n, f"{a} {'head' if n > 0 else 'tail'}{'s' if a > 1 else ''}", ha="right", va="center", fontsize=8)
        if a in ONE_IN:
            ax.plot([0, 0.22], [n, n], "k-", lw=0.8)
            ax.text(0.3, n, ONE_IN[a], ha="left", va="center", fontsize=8)
    ax.plot([-0.22, 0.22], [0, 0], "k-", lw=0.8)
    ax.text(-0.3, 0, "the middle", ha="right", va="center", fontsize=8)
    ax.text(-0.3, 32.3, "coins", ha="right", va="center", fontsize=9, style="italic")
    ax.text(0.3, 32.3, "one in", ha="left", va="center", fontsize=9, style="italic")
    # what to make of it, on the far right
    x = 1.75
    for lo, hi, text in ((-3, 3, "nothing"),):
        ax.plot([x - 0.1, x, x, x - 0.1], [lo, lo, hi, hi], "k-", lw=0.6)
        ax.text(x + 0.1, 0, text, ha="left", va="center", fontsize=8)
    for n, text in ((10, "a second look"), (30, "stop believing\nwhat you expected"),
                    (-10, "too tidy:\na second look"), (-30, "too tidy:\nstop believing it")):
        ax.annotate(text, xy=(x - 0.1, n), xytext=(x + 0.1, n), ha="left", va="center", fontsize=8,
                    arrowprops=dict(arrowstyle="-", lw=0.6))
    ax.text(-1.55, 15, "stranger than expected", rotation=90, ha="center", va="center", fontsize=8)
    ax.text(-1.55, -15, "closer to the most likely than expected", rotation=90, ha="center", va="center", fontsize=8)
    ax.set_xlim(-1.8, 3.3)
    ax.set_ylim(-31.5, 33.5)
    ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.99, bottom=0.01)
    save(fig, "ruler")


def strip():
    """Luck from 0 to 1, cut at three and five coins: a piece's width is how often you land there."""
    cuts = [0, 1 / 32, 1 / 8, 7 / 8, 31 / 32, 1]
    shade = ["0.45", "0.75", "1.0", "0.75", "0.45"]
    fig, ax = plt.subplots(figsize=(4.4, 1.55))
    for a, b, c in zip(cuts, cuts[1:], shade):
        ax.fill_between([a, b], 0, 1, facecolor=c, edgecolor="k", lw=0.6)
    ax.text(0.5, 0.5, "within three coins of the middle\nthree weeks in four", ha="center", va="center", fontsize=8)
    for xm, text, xt, ha in ((5 / 64, "three to five tails\n9 in 100", 0.14, "left"),
                             (1 / 64, "past five tails\n3 in 100", -0.01, "left"),
                             (59 / 64, "three to five heads\n9 in 100", 0.86, "right"),
                             (63 / 64, "past five heads\n3 in 100", 1.01, "right")):
        y = 1.75 if "three to" in text else 2.75
        ax.annotate(text, xy=(xm, 1.0), xytext=(xt, y), ha=ha, va="center", fontsize=7.5,
                    arrowprops=dict(arrowstyle="-", lw=0.5, shrinkB=0))
    for xv in (0, 0.25, 0.5, 0.75, 1):
        ax.plot([xv, xv], [0, -0.15], "k-", lw=0.6)
        ax.text(xv, -0.25, f"{xv:g}", ha="center", va="top", fontsize=8)
    ax.text(0.5, -0.95, "luck", ha="center", va="top", fontsize=9)
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-1.5, 3.3)
    ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.99, bottom=0.01)
    save(fig, "strip")


if __name__ == "__main__":
    ruler()
    strip()
