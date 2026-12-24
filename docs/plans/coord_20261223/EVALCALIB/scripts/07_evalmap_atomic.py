#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 7: A4 EVAL_MAPPING_v1 post-hoc reading, in the atomic taxonomy.

Recomputes (read-only) the post-hoc EVAL_MAPPING_v1 A4 readings into the same
six atomic relations used everywhere else in this deliverable, and cross-checks
them against evalmap_land/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv.

NOTE: EVAL_MAPPING_v1 is an EVALUATION-side label mapping revision (KB / baseline
arms); it is a different intervention from CN-v4 R1/R2 (a PREDICTED-side leaf
mapping).  They are never merged in any reading here.

Writes:
  tables/02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv
"""
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
TAB = os.path.join(HERE, "tables")
EVALMAP = "/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/markers_cl_eval_mapping_v1.0.tsv"
READINGS = "/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv"
ARMS = ["kb", "tree_cnv2", "baseline", "tree_cnv3"]


def main():
    pc = list(csv.DictReader(open(f"{RUN}/08_score/PER_CLUSTER.tsv", encoding="utf-8"), delimiter="\t"))
    lm = {r["label"]: (r.get("cl_id") or "").strip() for r in
          csv.DictReader(open(f"{RUN}/08_score/LABEL_MAP_A4_v1.tsv", encoding="utf-8"), delimiter="\t")}
    ev_rows = list(csv.DictReader(open(EVALMAP, encoding="utf-8"), delimiter="\t"))
    EV = {r["production_label_key"]: (r["evaluation_cl_id"] or "").strip() for r in ev_rows}
    print("[evalmap] labels", len(EV), "non-empty", sum(1 for v in EV.values() if v))

    # ---- cluster-level (N=18) ----
    cluster_atomic = {a: [] for a in ARMS}
    for r in pc:
        tcl = (r["truth_cl"] or "").strip()
        for a in ARMS:
            if a == "kb":
                raw = (r["kb_top_candidate_raw"] or "").strip()
                hasp = bool(raw)
                pcl = EV.get(raw, "") if hasp else ""
            elif a == "baseline":
                raw = (r["baseline_top1"] or "").strip()
                hasp = raw not in ("", "abstain")
                pcl = EV.get(raw, "") if hasp else ""
            else:
                leaf = (r[f"{a}_leaf"] or "").strip()
                hasp = bool(leaf)
                pcl = (r[f"{a}_pred_cl"] or "").strip()
            rel, h = LA.atomic_relation(tcl, pcl, has_prediction=hasp)
            cluster_atomic[a].append((rel, h))

    # ---- cell-level (N=22042) ----
    cc = {r["cell_id"]: r["cluster"] for r in csv.DictReader(
        open(f"{RUN}/08_score/cell_cluster.tsv", encoding="utf-8"), delimiter="\t")}
    truth = list(csv.DictReader(open(f"{RUN}/03_blind/A4/truth_per_cell.tsv", encoding="utf-8"), delimiter="\t"))
    pred_by_cluster = {}
    for a in ARMS:
        d = {}
        for r in pc:
            if a == "kb":
                raw = (r["kb_top_candidate_raw"] or "").strip()
                d[r["cluster"]] = EV.get(raw, "") if raw else ""
            elif a == "baseline":
                raw = (r["baseline_top1"] or "").strip()
                d[r["cluster"]] = EV.get(raw, "") if raw not in ("", "abstain") else ""
            else:
                d[r["cluster"]] = (r[f"{a}_pred_cl"] or "").strip()
        pred_by_cluster[a] = d
    cell_counts = {a: collections.Counter() for a in ARMS}
    for t in truth:
        cl = cc[t["cell_id"]]
        tcl = lm.get(t["author_label"], "")
        for a in ARMS:
            pcl = pred_by_cluster[a][cl]
            rel, _ = LA.atomic_relation(tcl, pcl, has_prediction=bool(pcl))
            cell_counts[a][rel] += 1

    rows = []
    for a in ARMS:
        for w, src in (("cluster", cluster_atomic[a]),
                       ("cell", None)):
            if w == "cluster":
                c = collections.Counter(x[0] for x in src)
                n = len(src)
            else:
                c = cell_counts[a]
                n = sum(c.values())
            rows.append({
                "corpus": "A4", "reading": "POSTHOC_EVALMAP_V1", "unit": w, "arm": a,
                "denominator": n, **{k: c.get(k, 0) for k in LA.ATOMIC6},
                "wide_n": c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"],
                "wide_pct": round(100.0 * (c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"]) / n, 2),
                "strict_exact_only_n": c["exact"],
                "strict_exact_only_pct": round(100.0 * c["exact"] / n, 2),
            })
    with open(os.path.join(TAB, "02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["arm"], r["unit"], {k: r[k] for k in LA.ATOMIC6}, "wide", r["wide_n"], r["wide_pct"])

    # cross-check against evalmap_land readings table (posthoc rows)
    print("\n[cross-check vs evalmap_land readings]")
    ok = True
    for r in csv.DictReader(open(READINGS, encoding="utf-8"), delimiter="\t"):
        if r["reading_id"] != "POSTHOC_EVALMAP_V1":
            continue
        a, w = r["arm"], r["weight"]
        mine = next(x for x in rows if x["arm"] == a and x["unit"] == w)
        exp = {"same": int(r["n_same_cl"]), "sub": int(r["n_subsumed"]), "mism": int(r["n_mismatch"]),
               "abst": int(r["n_abstain"]), "unmap": int(r["n_unmappable"])}
        got = {"same": mine["exact"], "sub": mine["predicted_ancestor"] + mine["predicted_descendant"],
               "mism": mine["incompatible_branch"], "abst": mine["abstain"], "unmap": mine["unmappable"]}
        match = exp == got and int(r["wide_n"]) == mine["wide_n"]
        ok = ok and match
        print(a, w, "match", match, exp, got)
    print("ALL MATCH" if ok else "MISMATCH!")


if __name__ == "__main__":
    main()
