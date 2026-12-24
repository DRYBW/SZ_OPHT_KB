#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 1: A4 (18 clusters) atomic-relation decomposition.

Reads only:
  /mnt/D/EyeKB/plans/p0_4_external_run/08_score/PER_CLUSTER.tsv
  /mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo
Writes (new analysis files only):
  tables/02_A4_ATOMIC_PER_CLUSTER.tsv
  tables/02_A4_ATOMIC_DECOMP.tsv

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；
严格档只作并列，不得用于承重或判阴性。
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

PC = "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/PER_CLUSTER.tsv"
TAB = os.path.join(HERE, "tables")
ARMS = ["kb", "tree_cnv2", "baseline", "tree_cnv3"]
# column holding the raw candidate label (non-empty = a prediction was returned)
CAND_COL = {"kb": "kb_top_candidate_raw", "baseline": "baseline_top1",
            "tree_cnv2": "tree_cnv2_leaf", "tree_cnv3": "tree_cnv3_leaf"}


def main():
    rows = list(csv.DictReader(open(PC, encoding="utf-8"), delimiter="\t"))
    assert len(rows) == 18, len(rows)
    out = []
    mismatches = []
    for r in rows:
        cl = r["cluster"]
        tcl = (r["truth_cl"] or "").strip()
        for arm in ARMS:
            pcl = (r[f"{arm}_pred_cl"] or "").strip()
            fv = (r[f"{arm}_verdict"] or "").strip()
            has_pred = (r.get(CAND_COL[arm]) or "").strip().lower() not in ("", "abstain", "none", "na", "nan")
            rel, h = LA.atomic_relation(tcl, pcl, has_prediction=has_pred)
            # cross-check against the frozen 5-bucket verdict
            if rel == "exact":
                b = "same_cl"
            elif rel in ("predicted_ancestor", "predicted_descendant"):
                b = "subsumed"
            elif rel == "incompatible_branch":
                b = "mismatch"
            else:
                b = rel
            if b != fv:
                mismatches.append((cl, arm, tcl, pcl, rel, fv, b))
            direction = ""
            if rel == "predicted_ancestor":
                direction = "we_coarser"
            elif rel == "predicted_descendant":
                direction = "we_finer"
            out.append({
                "corpus": "A4", "unit": "cluster", "cluster": cl,
                "n_cells": r["n_cells"], "truth_cl": tcl, "arm": arm,
                "pred_label": r.get(CAND_COL[arm], ""), "pred_cl": pcl,
                "frozen_verdict": fv, "atomic_relation": rel,
                "isa_hops": "" if h is None else h, "direction": direction,
                "unmappable_side": LA.unmappable_side(tcl, pcl, has_pred),
            })
    print("[A4] verdict cross-check mismatches:", len(mismatches), mismatches[:6])

    with open(os.path.join(TAB, "02_A4_ATOMIC_PER_CLUSTER.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)

    dec = []
    for arm in ARMS:
        rs = [o for o in out if o["arm"] == arm]
        cnt = {k: 0 for k in LA.ATOMIC6}
        for o in rs:
            cnt[o["atomic_relation"]] += 1
        n = len(rs)
        side = {}
        for o in rs:
            if o["unmappable_side"]:
                side[o["unmappable_side"]] = side.get(o["unmappable_side"], 0) + 1
        wide = cnt["exact"] + cnt["predicted_ancestor"] + cnt["predicted_descendant"]
        dec.append({
            "corpus": "A4", "unit": "cluster", "arm": arm, "denominator": n,
            **{k: cnt[k] for k in LA.ATOMIC6},
            "unmappable_pred": side.get("pred", 0), "unmappable_truth": side.get("truth", 0),
            "unmappable_both": side.get("both", 0),
            "wide_n": wide, "wide_pct": round(100.0 * wide / n, 2),
            "strict_exact_only_n": cnt["exact"],
            "strict_exact_only_pct": round(100.0 * cnt["exact"] / n, 2),
            "strict_same_plus_pred_ancestor_n": cnt["exact"] + cnt["predicted_ancestor"],
            "strict_same_plus_pred_ancestor_pct": round(100.0 * (cnt["exact"] + cnt["predicted_ancestor"]) / n, 2),
        })
    with open(os.path.join(TAB, "02_A4_ATOMIC_DECOMP.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dec[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(dec)

    for d in dec:
        print(d["arm"], {k: d[k] for k in LA.ATOMIC6}, "wide", d["wide_n"],
              "strict_exact", d["strict_exact_only_n"],
              "strict_same+anc", d["strict_same_plus_pred_ancestor_n"],
              "side", d["unmappable_pred"], d["unmappable_truth"], d["unmappable_both"])

    pairs = [o for o in out if o["atomic_relation"] in ("predicted_ancestor", "predicted_descendant")]
    print("[A4] subsumed pairs:", len(pairs))
    for p in pairs:
        print("  ", p["cluster"], p["arm"], p["truth_cl"], "<->", p["pred_cl"],
              p["atomic_relation"], "hops=", p["isa_hops"], p["direction"])


if __name__ == "__main__":
    main()
