"""Metrics helpers for KB-PARA-RETEST: two-sided Clopper-Pearson, weighted ratio estimates with
stratified bootstrap intervals, agreement/kappa, McNemar exact test."""
import collections
import math
import random

from scipy.stats import beta as _beta
from scipy.stats import binomtest

VERDICTS = ["Direct", "Partial", "Context only", "Contradictory", "Unverifiable"]


def cp_two_sided(k, n, alpha=0.05):
    """Two-sided Clopper-Pearson exact interval. Returns (lo, hi) or (None, None) if n==0."""
    if n == 0:
        return (None, None)
    lo = 0.0 if k == 0 else float(_beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(_beta.ppf(1 - alpha / 2, k + 1, n - k))
    return (round(lo, 6), round(hi, 6))


def cp_upper_one_sided(k, n, alpha=0.05):
    if n == 0:
        return None
    return 1.0 if k == n else round(float(_beta.ppf(1 - alpha, k + 1, n - k)), 6)


def wratio(rows, pred, w="weight"):
    num = sum(float(r[w]) * (1.0 if pred(r) else 0.0) for r in rows)
    den = sum(float(r[w]) for r in rows)
    return (num / den) if den else float("nan")


def strat_bootstrap(rows, pred, w="weight", stratum="stratum", B=2000, seed=20261223, alpha=0.05):
    """Stratified bootstrap (resample n_h units with replacement within each stratum; ratio
    estimator over design weights). Returns point + percentile CI. NOT a design-based CI."""
    rng = random.Random(seed)
    cells = collections.defaultdict(list)
    for r in rows:
        cells[r[stratum]].append(r)
    point = wratio(rows, pred, w)
    vals = []
    for _ in range(B):
        num = 0.0
        den = 0.0
        for k, cell in cells.items():
            n_h = len(cell)
            for _ in range(n_h):
                r = cell[rng.randrange(n_h)]
                ww = float(r[w])
                den += ww
                if pred(r):
                    num += ww
        vals.append(num / den if den else 0.0)
    vals.sort()
    lo = vals[int(alpha / 2 * B)]
    hi = vals[min(B - 1, int((1 - alpha / 2) * B))]
    return {"point": round(point, 6), "ci_low": round(lo, 6), "ci_high": round(hi, 6),
            "method": "stratified bootstrap over design weights (B=%d, seed=%d); NOT design-based" % (B, seed)}


def kappa(va, vb, cats=VERDICTS):
    n = len(va)
    if n == 0:
        return float("nan")
    po = sum(1 for x, y in zip(va, vb) if x == y) / n
    pa = collections.Counter(va)
    pb = collections.Counter(vb)
    pe = sum((pa[c] / n) * (pb[c] / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def mcnemar_exact(b, c):
    """two-sided exact McNemar p from discordant counts b (new+ old-) and c (new- old+)."""
    if b + c == 0:
        return 1.0
    return round(float(binomtest(b, b + c, 0.5).pvalue), 6)
