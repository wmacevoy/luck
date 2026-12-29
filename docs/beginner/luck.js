// The arithmetic of the Beginner's Luck page.  No page, no network, no clock:
// lists in, luck out.  beginner/page_check.py runs these functions in node
// against the book's own numbers (beginner/kit.py) and python/stages.py.
//
// A list is an array: list[k] is how likely a count of k is.
(function (root) {
  "use strict";

  var TIE = 1e-9;          // two rows this close (as a ratio) are equally likely, as in kit.luck
  var EPS = 1.5e-8;        // two surprisals this close, in coins, are a tie, as in stages.py
  var WORDS = "no one two three four five six seven eight nine ten eleven twelve".split(" ");

  function logFactorials(n) {
    var lf = new Float64Array(n + 1);
    for (var i = 1; i <= n; i++) lf[i] = lf[i - 1] + Math.log(i);
    return lf;
  }

  // "n of them, each with the same chance, and one does not affect the next."
  function countList(n, chance) {
    var lf = logFactorials(n), list = new Float64Array(n + 1);
    for (var k = 0; k <= n; k++) {
      if (chance <= 0) list[k] = k === 0 ? 1 : 0;
      else if (chance >= 1) list[k] = k === n ? 1 : 0;
      else list[k] = Math.exp(lf[n] - lf[k] - lf[n - k] + k * Math.log(chance) + (n - k) * Math.log1p(-chance));
    }
    return list;
  }

  // "About m in all: very many chances, each one unlikely."  The list has no
  // last row; it stops where what is left is far past thirty coins.
  function crowdList(m) {
    if (m <= 0) return new Float64Array([1]);
    var last = Math.ceil(m + 12 * Math.sqrt(m) + 40);
    var lf = logFactorials(last), list = new Float64Array(last + 1);
    for (var k = 0; k <= last; k++) list[k] = Math.exp(-m + k * Math.log(m) - lf[k]);
    return list;
  }

  // The list of the total of several counts that do not affect each other.
  function totalList(lists) {
    var total = new Float64Array([1]);
    lists.forEach(function (list) {
      var next = new Float64Array(total.length + list.length - 1);
      for (var i = 0; i < total.length; i++)
        for (var j = 0; j < list.length; j++) next[i + j] += total[i] * list[j];
      total = next;
    });
    return total;
  }

  function tied(p, q) { return Math.abs(p - q) <= TIE * q; }

  // More likely, plus half of equally likely.  upper is 1 - L, added up on
  // its own so that a luck very near 1 is still read exactly.
  function luckOfList(list, k) {
    if (k < 0 || k >= list.length || !(list[k] > 0)) return { L: 1, upper: 0 };
    var more = 0, same = 0, less = 0, mine = list[k];
    for (var i = 0; i < list.length; i++) {
      if (tied(list[i], mine)) same += list[i];
      else if (list[i] > mine) more += list[i];
      else less += list[i];
    }
    return { L: more + same / 2, upper: less + same / 2 };
  }

  // A small random number generator with a seed, so that the same question
  // always gets the same answer (mulberry32).
  function randomFrom(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function drawFromList(list, random) {
    var u = random(), sum = 0;
    for (var k = 0; k < list.length; k++) { sum += list[k]; if (u < sum) return k; }
    return list.length - 1;
  }

  // The luck of several counts read together, each against its own list: the
  // outcome is the whole row of counts.  This is python/stages.py with one
  // state: a pass over the lists that keeps the mass by surprisal so far, in
  // bins, and then a sample of only the results too close to call.
  //   less <= L <= less + band always holds; se is the standard error of L.
  //   past: the counts are more than `reach` coins rarer than the most
  //   likely row; they are not followed, and the luck is 1 to that many coins.
  function luckOfGroups(lists, counts, options) {
    options = options || {};
    var width = options.width || 1 / 256, nsamps = options.nsamps || 2000;
    var reach = options.reach || 100, random = randomFrom(options.seed || 1);
    var T = lists.length, t, c, b;

    var surprisal = lists.map(function (list) {
      return Array.prototype.map.call(list, function (p) { return p > 0 ? -Math.log2(p) : Infinity; });
    });
    var mine = 0, least = 0;
    for (t = 0; t < T; t++) {
      var s = counts[t] >= 0 && counts[t] < lists[t].length ? surprisal[t][counts[t]] : Infinity;
      if (s === Infinity) return { L: 1, upper: 0, se: 0, less: 1, band: 0 };
      mine += s;
      least += Math.min.apply(null, surprisal[t]);
    }
    var slack = T * width / 2 + EPS;
    var most = least + reach;
    if (mine + slack > most) return { L: 1, upper: 0, se: 0, less: 1, band: 0, past: reach };

    var nbins = Math.ceil(most / width) + T + 1;
    var shift = surprisal.map(function (row) {
      return row.map(function (s) { return s === Infinity ? -1 : Math.round(s / width); });
    });
    var mass = [new Float64Array(nbins)], over = 0, first = 0, last = 0;
    mass[0][0] = 1;
    for (t = 0; t < T; t++) {
      var now = mass[t], next = new Float64Array(nbins), nextFirst = nbins, nextLast = 0;
      for (c = 0; c < lists[t].length; c++) {
        var k = shift[t][c], p = lists[t][c];
        if (k < 0) continue;
        for (b = first; b <= last; b++) {
          if (now[b] === 0) continue;
          if (b + k < nbins) next[b + k] += now[b] * p; else over += now[b] * p;
        }
        if (first + k < nbins) {
          nextFirst = Math.min(nextFirst, first + k);
          nextLast = Math.max(nextLast, Math.min(last + k, nbins - 1));
        }
      }
      mass.push(next); first = nextFirst; last = nextLast;
    }

    var final = mass[T], less = 0, band = 0, more = over, bandBins = [];
    for (b = first; b <= last; b++) {
      var at = b * width;
      if (at < mine - slack) less += final[b];
      else if (at > mine + slack) more += final[b];
      else { band += final[b]; bandBins.push(b); }
    }

    // Draw rows from the band, last list first, and count each by its own surprisal.
    var sum = 0, squares = 0;
    for (var i = 0; i < nsamps; i++) {
      var u = random() * band, acc = 0, bin = bandBins[bandBins.length - 1];
      for (var j = 0; j < bandBins.length; j++) { acc += final[bandBins[j]]; if (u < acc) { bin = bandBins[j]; break; } }
      var drawn = 0;
      for (t = T - 1; t >= 0; t--) {
        var before = mass[t], pick = -1;
        u = random() * mass[t + 1][bin]; acc = 0;
        for (c = 0; c < lists[t].length; c++) {
          var from = bin - shift[t][c];
          if (shift[t][c] < 0 || from < 0 || before[from] === 0) continue;
          pick = c;
          acc += before[from] * lists[t][c];
          if (u < acc) break;
        }
        drawn += surprisal[t][pick];
        bin -= shift[t][pick];
      }
      var share = drawn < mine - EPS ? 1 : Math.abs(drawn - mine) <= EPS ? 0.5 : 0;
      sum += share; squares += share * share;
    }
    var q = sum / nsamps, spread = Math.sqrt(Math.max(squares / nsamps - q * q, 0));
    return { L: less + band * q, upper: more + band * (1 - q), se: band * spread / Math.sqrt(nsamps), less: less, band: band };
  }

  // What the reader does with a luck: the left over as one in N, the
  // doublings to reach N, and the words of the ruler.  This is kit.ladder.
  function ladder(L, upper) {
    var heads = L >= 0.5, left = heads ? upper : L, side = heads ? "heads" : "tails";
    if (!(left > 0)) return { oneIn: Infinity, n: Infinity, heads: heads, words: "more " + side + " than can be counted" };
    var n = -Math.log2(left), lo = Math.floor(n), word;
    function name(i) { return i < WORDS.length ? WORDS[i] : String(i); }
    if (n - lo < 0.35) word = name(lo);
    else if (n - lo > 0.65) word = name(lo + 1);
    else word = lo + 1 < WORDS.length ? name(lo) + " or " + name(lo + 1) : lo + " or " + (lo + 1);
    return { oneIn: 1 / left, n: n, heads: heads, words: word + " " + (word === "one" ? side.slice(0, -1) : side) };
  }

  var api = {
    countList: countList, crowdList: crowdList, totalList: totalList, luckOfList: luckOfList,
    luckOfGroups: luckOfGroups, ladder: ladder, randomFrom: randomFrom, drawFromList: drawFromList
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.BeginnersLuck = api;
})(this);
