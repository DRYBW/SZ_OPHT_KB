#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 1b: A4 cell-level (22,042) atomic decomposition.

Cross-checks the frozen FIVE_CATEGORY.tsv cell-level counts for 4 arms.

Reads only:
  /mnt/D/EyeKB/plans/p0_4_external_run/03_blind/A4/truth_per_cell.tsv
  /mnt/D/EyeKB/plans/p0_4_external_run/08_score/cell_cluster.tsv
  /mnt/D/EyeKB/plans/p0_4_external_run/08_score/PER_CLUSTER.tsv
  /mnt/D/EyeKB/plans/p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv
Writes:
  tables/02_A4_CELL_ATOMIC_DECOMP.tsv
"""
import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
TAB = os.path.join(HERE, "tables")
ARMS = ["kb", "tree_cnv2", "baseline", "tree_cnv3"]


def main():
    pc = {r["cluster"]: r for r in csv.DictReader(
        open(f"{RUN}/08_score/PER_CLUSTER.tsv", encoding="utf-8"), delimiter="\t")}
    cc = {r["cell_id"]: r["cluster"] for r in csv.DictReader(
        open(f"{RUN}/08_score/cell_cluster.tsv", encoding="utf-8"), delimiter="\t")}
    lm = {}
    for r in csv.DictReader(open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"), delimiter="\t"):
        lm[r["label"]] = (r.get("cl_id") or "").strip()
    truth = list(csv.DictReader(open(f"{RUN}/03_blind/A4/truth_per_cell.tsv", encoding="utf-8"), delimiter="\t"))
    print("[A4 cell] truth rows", len(truth), "clusters", len(pc))

    # frozen cell-level present convention: present = bool(pred_cl)
    cnt = {a: collections.Counter() for a in ARMS}
    for t in truth:
        cid = t["cell_id"]
        cl = cc[cid]
        row = pc[cl]
        tcl = lm.get(t["author_label"], "")
        for a in ARMS:
            pcl = (row[f"{a}_pred_cl"] or "").strip()
            rel, _ = LA.atomic_relation(tcl, pcl, has_prediction=bool(pcl))
            cnt[a][rel] += 1
    rows = []
    for a in ARMS:
        c = cnt[a]
        n = sum(c.values())
        rows.append({"corpus": "A4", "unit": "cell", "arm": a, "denominator": n,
                     **{k: c.get(k, 0) for k in LA.ATOMIC6},
                     "wide_n": c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"],
                     "wide_pct": round(100.0 * (c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"]) / n, 2),
                     "strict_exact_only_n": c["exact"],
                     "strict_exact_only_pct": round(100.0 * c["exact"] / n, 2)})
        print(a, {k: c.get(k, 0) for k in LA.ATOMIC6}, "wide", rows[-1]["wide_n"], rows[-1]["wide_pct"])
    with open(os.path.join(TAB, "02_A4_CELL_ATOMIC_DECOMP.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    # frozen numbers for cross-check
    print("\n[frozen FIVE_CATEGORY cell-level]")
    for r in csv.DictReader(open(f"{RUN}/08_score/FIVE_CATEGORY.tsv", encoding="utf-8"), delimiter="\t"):
        if r["weight"] == "cell":
            print(r["arm"], "same", r["n_same_cl"], "sub", r["n_subsumed"], "mism", r["n_mismatch"],
                  "abst", r["n_abstain"], "unmap", r["n_unmappable"], "wide", r["wide_n"], r["wide_pct"])


if __name__ == "__main__":
    main()
