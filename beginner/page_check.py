"""Checks the arithmetic of the Beginner's Luck page, docs/beginner/luck.js,
against the book's own numbers (kit.py) and against python/stages.py.

Run: pixi run -e test python beginner/page_check.py     (check.py runs it too)

The page's functions are run in node.  Where node is absent this prints a
line saying so and checks nothing."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "python"))
import stages  # noqa: E402
from kit import combine, ladder, luck, pois  # noqa: E402

PAGE = HERE.parent / "docs" / "beginner" / "luck.js"

# Each case names lists the way the page builds them: ["count", n, chance] or ["crowd", m].
RUNNER = """
const B = require(process.argv[1]);
const build = g => g[0] === "count" ? B.countList(g[1], g[2]) : B.crowdList(g[1]);
const out = JSON.parse(require("fs").readFileSync(0, "utf8")).map(q => {
  const lists = q.groups.map(build);
  if (q.ask === "list") return Array.from(q.total ? B.totalList(lists) : lists[0]);
  const r = q.ask === "together" ? B.luckOfGroups(lists, q.counts)
          : B.luckOfList(q.total ? B.totalList(lists) : lists[0], q.counts[0]);
  return Object.assign(r, { words: B.ladder(r.L, r.upper).words, n: B.ladder(r.L, r.upper).n });
});
console.log(JSON.stringify(out));
"""


def page(cases):
    done = subprocess.run(["node", "-e", RUNNER, str(PAGE)], input=json.dumps(cases),
                          capture_output=True, text=True, check=True, timeout=300)
    return json.loads(done.stdout)


def build(group):
    if group[0] == "count":
        return stats.binom.pmf(np.arange(group[1] + 1), group[1], group[2])
    return pois(group[1])


def joint(groups, counts):
    """The luck of the counts read together, by python/stages.py."""
    lists = [build(g) for g in groups]
    lists = [p[:np.flatnonzero(p > 0).max() + 1] for p in lists]
    model = stages.build(None, len(lists), lambda t, state: [(float(p), None) for p in lists[t] / lists[t].sum()])
    tables = stages.forward(model, width=1 / 256, most=stages.span(model)[0] + 110)   # past the page's reach of 100
    return stages.luck(model, tables, [counts], rng=np.random.default_rng(1))


def main():
    if not shutil.which("node"):
        print("node is not on the PATH: the page's arithmetic was NOT checked")
        return
    pills, unlike = [["count", 20, 0.7]], [["count", 10, 0.95], ["count", 8, 0.55], ["count", 2, 0.05]]
    crews = {"A": [["crowd", 10], ["crowd", 20]], "B": [["crowd", 16], ["crowd", 12]]}
    cattle = {"A": [["count", 24, 1 / 20], ["count", 96, 1 / 20]], "split": [["count", 24, 1 / 4], ["count", 96, 1 / 30]]}
    months = [1, 2, 0, 1, 3, 1, 2, 1, 4, 5, 3, 5]

    print("-- the page's lists are the book's lists")
    lists = page([{"ask": "list", "groups": pills}, {"ask": "list", "groups": [["crowd", 4]]},
                  {"ask": "list", "groups": unlike, "total": True}])
    assert np.allclose(lists[0], build(pills[0]), rtol=1e-10, atol=1e-300)
    assert np.allclose(lists[1], pois(4)[:len(lists[1])], rtol=1e-10, atol=1e-300) and 1 - sum(lists[1]) < 1e-15
    chances = [0.95] * 10 + [0.55] * 8 + [0.05] * 2
    by_hand = np.array([1.0])
    for c in chances:
        by_hand = np.convolve(by_hand, [1 - c, c])
    assert np.allclose(lists[2], by_hand, atol=1e-14)

    print("-- one list: every count reads as the book reads it")
    for groups, p in ((pills, build(pills[0])), ([["crowd", 4]], pois(4)), ([["count", 10, 0.25]], None)):
        p = build(groups[0]) if p is None else p
        top = groups[0][1] if groups[0][0] == "count" else 30
        got = page([{"ask": "one", "groups": groups, "counts": [k]} for k in range(top + 1)])
        for k, r in enumerate(got):
            L = luck(p, k)
            assert abs(r["L"] - L) < 1e-12, (groups, k, r, L)
            if 1 - L > 1e-9 and L > 1e-9:   # past that 1 - L loses digits in kit, not on the page
                assert r["words"] == ladder(L)[2], (groups, k, r, ladder(L))
    nights = page([{"ask": "one", "groups": pills, "counts": [k]} for k in (14, 11, 18, 20)])
    print("  chapter 4, the dessert nights:", [r["words"] for r in nights])
    assert [r["words"] for r in nights] == ["three or four tails", "three heads", "five heads", "ten or eleven heads"]
    assert page([{"ask": "one", "groups": [["crowd", 4]], "counts": [9]}])[0]["words"] == "six heads"   # chapter 5

    print("-- the total of several groups: chapter 4's residents who differ")
    got = page([{"ask": "one", "groups": unlike, "total": True, "counts": [k]} for k in (18, 20)])
    print("  pudding night and ice cream night:", [r["words"] for r in got])
    assert [r["words"] for r in got] == [ladder(luck(by_hand, k))[2] for k in (18, 20)] == ["seven heads", "17 heads"]

    print("-- each group's own count, read together: stages.py, and chapter 9's combining cell")
    cases = [(crews["A"], [17, 11]), (crews["B"], [17, 11]), (cattle["A"], [7, 1]), (cattle["split"], [7, 1]),
             ([["crowd", 2.5]] * 12, months), ([["crowd", 2.5]] * 12, [9] * 12), (pills + pills, [14, 14])]
    got = page([{"ask": "together", "groups": g, "counts": c} for g, c in cases])
    for (groups, counts), r in zip(cases, got):
        py = joint(groups, counts)
        cell = combine([luck(build(g), k) for g, k in zip(groups, counts)])
        print(f"  {counts}: the page {r['words']} ({r['n']:.1f}); stages.py {ladder(py.L[0])[1] if py.upper[0] > 1e-12 else -np.log2(py.upper[0]):.1f}; "
              f"the combining cell {ladder(cell)[2]}")
        assert r["less"] - 1e-12 <= py.L[0] + 5 * py.se[0] and py.L[0] - 5 * py.se[0] <= r["less"] + r["band"] + 1e-12
        assert abs(r["L"] - py.L[0]) <= 5 * (r["se"] + py.se[0]) + 1e-12, (r, py)
        assert abs(r["upper"] - py.upper[0]) <= 5 * (r["se"] + py.se[0]) + 1e-9 * py.upper[0], (r, py)
        if 1e-9 < cell < 1 - 1e-9 and r["n"] < 20:
            assert abs(r["n"] - ladder(cell)[1]) < 1.0, (counts, r, ladder(cell))   # the cell is within a coin
    assert got[5]["n"] > 30                                   # twelve months of nine falls: stop believing
    # what chapter 9 says the page reads: expectation A, expectation B, the heifers and cows
    assert [got[i]["words"] for i in (0, 1, 2)] == ["six or seven heads", "four tails", "14 or 15 heads"]

    print("-- what cannot happen, and what is past the page's reach")
    got = page([{"ask": "one", "groups": pills, "counts": [21]},
                {"ask": "together", "groups": pills + pills, "counts": [21, 3]},
                {"ask": "together", "groups": [["crowd", 2.5]] * 12, "counts": [40] * 12}])
    assert all(r["L"] == 1 and r["upper"] == 0 for r in got) and got[2]["past"] == 100
    print("the page agrees with the book and with stages.py")


if __name__ == "__main__":
    main()
