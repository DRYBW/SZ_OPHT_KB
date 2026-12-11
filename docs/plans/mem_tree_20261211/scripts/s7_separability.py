#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 7: inter-leaf separability diagnostic (a diagnostic of the
reference object itself, not a validation).

Method: compute a log2CPM vector for every cell in the reference object, take
the Pearson correlation against each leaf centroid, call the highest one the
"nearest leaf", and compare it with the seed leaf assigned at build time to
produce a confusion matrix.

There is exactly one use: to show which leaves cannot be separated **inside this
reference space** in the first place (activated microglia vs macrophage, for
example), and therefore to explain the engine's observed behaviour. This is not
an accuracy figure and not an external validation: the reference object is
scoring itself.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import anndata as ad
import scipy.sparse as sp

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
REF = W / "ref_MEM-v1_counts.h5ad"


def log2cpm(X):
    X = sp.csr_matrix(X, dtype=np.float64)
    tot = np.asarray(X.sum(1)).ravel()
    tot[tot == 0] = 1.0
    D = sp.diags(1e6 / tot)
    Y = D @ X
    Y.data = np.log2(1.0 + Y.data)
    return Y


def corr_to_centroids(Y, cents):
    # Pearson correlation of every cell against every centroid, over the gene
    # axis; 15.8k x 23.4k dense is roughly 2.9 GB, which this machine can hold
    Yd = np.asarray(Y.toarray(), dtype=np.float64)
    Yc = Yd - Yd.mean(1, keepdims=True)
    yn = np.sqrt((Yc * Yc).sum(1))
    C = np.asarray(cents, dtype=np.float64)
    Cc = C - C.mean(1, keepdims=True)
    cn = np.sqrt((Cc * Cc).sum(1))
    num = Yc @ Cc.T
    return num / np.outer(yn, cn)


def main() -> int:
    a = ad.read_h5ad(REF)
    leaves = sorted(map(str, a.obs["cell_type"].unique()))
    Y = log2cpm(a.X)
    cents = np.vstack([np.asarray(Y[np.where(a.obs["cell_type"].astype(str).values == l)[0]].mean(0)).ravel()
                       for l in leaves])
    R = corr_to_centroids(Y, cents)
    pred = np.array(leaves)[R.argmax(1)]
    true = a.obs["cell_type"].astype(str).values
    ok = pred == true

    cm = pd.crosstab(pd.Series(true, name="seed_leaf"), pd.Series(pred, name="nearest_centroid"))
    cm = cm.reindex(index=leaves, columns=leaves, fill_value=0)
    cm.to_csv(W / "SEPARABILITY_confusion.tsv", sep="\t")

    rows = []
    for l in leaves:
        m = true == l
        top_conf = cm.loc[l].drop(l).sort_values(ascending=False)
        rows.append({"leaf": l, "n": int(m.sum()),
                     "self_rate": round(float(ok[m].mean()), 4),
                     "top_confusion": top_conf.index[0] if len(top_conf) else "",
                     "top_confusion_n": int(top_conf.iloc[0]) if len(top_conf) else 0})
    df = pd.DataFrame(rows).sort_values("self_rate")
    df.to_csv(W / "SEPARABILITY_by_leaf.tsv", sep="\t", index=False)

    pair = {}
    for i, x in enumerate(leaves):
        for j, y in enumerate(leaves):
            if i < j:
                pair[f"{x} | {y}"] = round(float(np.corrcoef(cents[i], cents[j])[0, 1]), 4)
    top_pairs = sorted(pair.items(), key=lambda kv: -kv[1])[:8]

    out = {"what_this_is": "inter-leaf separability of the reference object scored against itself (nearest centroid); not an accuracy figure and not an external validation",
           "metric": "Pearson r to log2CPM leaf centroid",
           "overall_self_rate": round(float(ok.mean()), 4),
           "per_leaf": df.to_dict("records"),
           "most_correlated_leaf_pairs": top_pairs}
    (W / "SEPARABILITY_SUMMARY.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"overall self_rate = {ok.mean():.4f}  (n={len(ok)})")
    print("\n=== per-leaf self rate (ascending) ===")
    print(df.to_string(index=False))
    print("\n=== most correlated centroid pairs ===")
    for k, v in top_pairs:
        print(f"  r={v:.4f}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())