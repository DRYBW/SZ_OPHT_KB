#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 3: A4 (GSE299152) 18-cluster per-cluster scoring of the
DEV tree arm CN-v4, paired against the frozen CN-v2 tree-arm column.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

READ-ONLY w.r.t. every frozen artefact (REPORT_P0_4_A4_20261222.md / PER_CLUSTER.tsv /
CN-v2__leaf_to_cl.json / alignment json).  Output = dev-only tables under cn_v4_dev/tables/.

Two parallel leaf->CL readings for the 3 NEW corneal sub-leaves:
  R1 (name-resolution, the same rule CN-v2__leaf_to_cl.json was built with -- leaf name matched
      against the CL lexicon): the author-layer leaf names are NOT CL terms -> unresolved ->
      pred_cl = '' -> verdict = unmappable.
  R2 (dev-only concept fallback, declared): a corneal epithelial subtype leaf IS a corneal
      epithelial cell -> CL:0000575.  Justification is ontological (CL:0000575 'corneal
      epithelial cell' is the CL concept of the parent class), decided from the reference side
      only, never from A4 scores.
R1 is reported in parallel; R2 is the dev reading quoted in the report (it is the only reading
under which the card's stated wide upper bound of 15/18 can even be tested).
"""
import collections
import csv
import json
import os
import sys

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
S0 = "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts"
sys.path.insert(0, S0)
sys.path.insert(0, "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020")
import pandas as pd  # noqa: E402
from s0_common import aggregate_cluster  # noqa: E402
from cl_compare_high_error import relate  # noqa: E402
import s0_common as SC  # noqa: E402

TERMS = SC.load_cl(SC.OBO_BASE)
MEMO = {}
NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
FALLBACK_CL = "CL:0000575"

OUT = DEV + "/tables"


def rd(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    # --- CN-v2 frozen per-cluster column (read-only) ---
    pc2 = {r["cluster"]: r for r in rd(f"{RUN}/08_score/PER_CLUSTER.tsv")}
    # --- CN-v2 leaf->CL map (frozen sidecar, read-only) ---
    l2c2 = json.load(open("/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json",
                          encoding="utf-8"))
    leaf2cl_v2 = {k: ((v.get("cl_id") if isinstance(v, dict) else v) or "")
                  for k, v in l2c2["map"].items()}
    assert len(leaf2cl_v2) == 19, len(leaf2cl_v2)

    # --- CN-v4 map.json -> per-cluster majority leaf (same device as the frozen scorer) ---
    agg, nmap = aggregate_cluster(f"{DEV}/05_a4_tree/a4_CN-v4/work/map.json",
                                  f"{RUN}/08_score/cell_cluster.tsv")
    print(f"[agg] CN-v4 clusters={len(agg)} mapped_cells={nmap}")

    # leaf -> CL, R1 (name resolution) and R2 (concept fallback for the 3 new leaves)
    leaf2cl_R1 = dict(leaf2cl_v2)
    for lf in NEW_LEAVES:
        leaf2cl_R1[lf] = ""
    leaf2cl_R2 = dict(leaf2cl_R1)
    for lf in NEW_LEAVES:
        leaf2cl_R2[lf] = FALLBACK_CL

    rows = []
    for cl in sorted(pc2, key=lambda x: int(x)):
        tcl = pc2[cl]["truth_cl"]
        a = agg.get(cl)
        leaf = a["leaf"] if a else ""
        vfrac = a["vote_frac"] if a else ""
        pcl1, pcl2 = leaf2cl_R1.get(leaf, ""), leaf2cl_R2.get(leaf, "")
        v1 = relate(tcl, pcl1, TERMS, MEMO)
        v2 = relate(tcl, pcl2, TERMS, MEMO)
        v2_old = pc2[cl]["tree_cnv2_verdict"]
        rows.append({
            "cluster": cl, "n_cells": pc2[cl]["n_cells"],
            "modal_author_label": pc2[cl]["modal_author_label"],
            "truth_cl": tcl,
            "cnv2_leaf": pc2[cl]["tree_cnv2_leaf"],
            "cnv2_vote_frac": pc2[cl]["tree_cnv2_vote_frac"],
            "cnv2_pred_cl": pc2[cl]["tree_cnv2_pred_cl"],
            "cnv2_verdict": v2_old,
            "cnv4_leaf": leaf, "cnv4_vote_frac": vfrac,
            "cnv4_pred_cl_R1_namemap": pcl1, "cnv4_verdict_R1_namemap": v1,
            "cnv4_pred_cl_R2_conceptfallback": pcl2, "cnv4_verdict_R2_conceptfallback": v2,
            "cnv2_wide": int(v2_old in ("same_cl", "subsumed")),
            "cnv2_strict": int(v2_old == "same_cl"),
            "cnv4_wide_R2": int(v2 in ("same_cl", "subsumed")),
            "cnv4_strict_R2": int(v2 == "same_cl"),
            "cnv4_wide_R1": int(v1 in ("same_cl", "subsumed")),
            "cnv4_strict_R1": int(v1 == "same_cl"),
            "top1_changed_vs_cnv2": "yes" if leaf != pc2[cl]["tree_cnv2_leaf"] else "no",
            "verdict_changed_R2_vs_cnv2": "yes" if v2 != v2_old else "no",
        })
    df = pd.DataFrame(rows)
    df.to_csv(f"{OUT}/T04_A4_CN_V4_PER_CLUSTER_DEV.tsv", sep="\t", index=False)

    n = len(df)
    summ = {
        "denominator": n,
        "cn_v2_frozen": {"wide": int(df.cnv2_wide.sum()), "strict": int(df.cnv2_strict.sum()),
                         "wide_pct": round(100.0 * df.cnv2_wide.sum() / n, 2),
                         "strict_pct": round(100.0 * df.cnv2_strict.sum() / n, 2)},
        "cn_v4_R2_conceptfallback": {"wide": int(df.cnv4_wide_R2.sum()),
                                     "strict": int(df.cnv4_strict_R2.sum()),
                                     "wide_pct": round(100.0 * df.cnv4_wide_R2.sum() / n, 2),
                                     "strict_pct": round(100.0 * df.cnv4_strict_R2.sum() / n, 2)},
        "cn_v4_R1_namemap": {"wide": int(df.cnv4_wide_R1.sum()),
                             "strict": int(df.cnv4_strict_R1.sum())},
        "verdict_counts_cn_v4_R2": dict(collections.Counter(df.cnv4_verdict_R2_conceptfallback)),
        "verdict_counts_cn_v2": dict(collections.Counter(df.cnv2_verdict)),
        "n_top1_changed": int((df.top1_changed_vs_cnv2 == "yes").sum()),
        "n_verdict_changed_R2": int((df.verdict_changed_R2_vs_cnv2 == "yes").sum()),
        "changed_clusters": df.loc[df.verdict_changed_R2_vs_cnv2 == "yes",
                                   ["cluster", "modal_author_label", "truth_cl",
                                    "cnv2_leaf", "cnv2_verdict", "cnv4_leaf",
                                    "cnv4_verdict_R2_conceptfallback"]].to_dict("records"),
        "upper_bound_note": ("宽口径上限：CN-v2 现 14/18=77.78；加叶最多到 15/18（簇 1）或 16/18（若簇 17 也变对；本轮不建 goblet 叶，17 不可能变对）"),
    }
    json.dump(summ, open(f"{DEV}/work/a4_cn_v4_dev_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    print(df[["cluster", "truth_cl", "cnv2_leaf", "cnv2_verdict", "cnv4_leaf",
              "cnv4_verdict_R2_conceptfallback", "cnv4_vote_frac"]].to_string(index=False))


if __name__ == "__main__":
    main()
