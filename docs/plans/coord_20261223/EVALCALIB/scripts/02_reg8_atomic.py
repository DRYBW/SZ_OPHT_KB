#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 2: 8-volume / 150-cluster atomic relations (tree arm).

Reads only:
  /mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/tables/T05_REG8_PER_CLUSTER_CNV4_VS_CNV2.tsv
  CN-v2 leaf_to_cl map + CL OBO
Writes:
  tables/02_REG8_ATOMIC_PER_CLUSTER.tsv
  tables/02_REG8_ATOMIC_DECOMP.tsv

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；
严格档只作并列，不得用于承重或判阴性。
"""
import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

T05 = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/tables/T05_REG8_PER_CLUSTER_CNV4_VS_CNV2.tsv"
TAB = os.path.join(HERE, "tables")


def main():
    r1, r2 = LA.load_leaf_maps()
    rows = list(csv.DictReader(open(T05, encoding="utf-8"), delimiter="\t"))
    print("[reg8] rows", len(rows), "vols", len({r["vol"] for r in rows}))
    out = []
    mism = []
    for r in rows:
        tcl = (r["truth_cl"] or "").strip()
        for arm, leaf_col, kind_col in (
            ("CN-v2", "cnv2_leaf", "cnv2_kind"),
            ("CN-v4_R1", "cnv4_leaf", "cnv4_kind_R1"),
            ("CN-v4_R2", "cnv4_leaf", "cnv4_kind_R2"),
        ):
            leaf = r[leaf_col]
            pcl = (r1 if arm != "CN-v4_R2" else r2).get(leaf)
            rel, h = LA.atomic_relation(tcl, pcl, has_prediction=True)
            k8 = r[kind_col]
            # 8-volume vocab -> atomic
            exp = LA.KIND8_MAP.get(k8)
            got = rel
            if exp != got:
                mism.append((r["vol"], r["cluster"], arm, k8, exp, got, tcl, pcl))
            out.append({
                "corpus": "reg8", "unit": "cluster", "vol": r["vol"], "cluster": r["cluster"],
                "n_cells": r["n_cells"], "truth_ct": r["truth_ct"], "truth_cl": tcl, "arm": arm,
                "pred_leaf": leaf, "pred_cl": pcl or "", "hist_kind": k8,
                "atomic_relation": rel, "isa_hops": "" if h is None else h,
            })
    print("[reg8] hist_kind vs atomic mismatches:", len(mism), mism[:6])

    with open(os.path.join(TAB, "02_REG8_ATOMIC_PER_CLUSTER.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)

    dec = []
    for arm in ("CN-v2", "CN-v4_R1", "CN-v4_R2"):
        rs = [o for o in out if o["arm"] == arm]
        c = collections.Counter(o["atomic_relation"] for o in rs)
        n = len(rs)
        wide = c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"]
        dec.append({
            "corpus": "reg8", "unit": "cluster", "arm": arm, "denominator": n,
            **{k: c.get(k, 0) for k in LA.ATOMIC6},
            "wide_n": wide, "wide_pct": round(100.0 * wide / n, 2),
            "strict_exact_only_n": c["exact"],
            "strict_exact_only_pct": round(100.0 * c["exact"] / n, 2),
            "strict_same_plus_pred_ancestor_n": c["exact"] + c["predicted_ancestor"],
            "strict_same_plus_pred_ancestor_pct": round(100.0 * (c["exact"] + c["predicted_ancestor"]) / n, 2),
        })
    with open(os.path.join(TAB, "02_REG8_ATOMIC_DECOMP.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dec[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(dec)
    for d in dec:
        print(d["arm"], {k: d[k] for k in LA.ATOMIC6}, "wide", d["wide_n"],
              "strict_exact", d["strict_exact_only_n"],
              "strict_same+anc", d["strict_same_plus_pred_ancestor_n"])

    # hop histogram of subsumed pairs
    subs = [o for o in out if o["atomic_relation"] in ("predicted_ancestor", "predicted_descendant")]
    print("[reg8] subsumed rows:", len(subs), "hops:", collections.Counter(o["isa_hops"] for o in subs))
    print("[reg8] subsumed by arm/hops:",
          collections.Counter((o["arm"], o["isa_hops"]) for o in subs))


if __name__ == "__main__":
    main()
