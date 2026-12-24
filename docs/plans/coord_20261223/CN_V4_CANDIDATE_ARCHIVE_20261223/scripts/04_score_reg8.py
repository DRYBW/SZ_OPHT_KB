#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 4: 8-volume / 185-cluster TREE-ARM paired regression.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

Baseline = CN-v2 replayed with the same device in the same environment (verified bit-identical
to the frozen runs_all/CN-v2__*.tsv at n_processors=4 -> 7/7 volumes identical).
New arm  = CN-v4 run the same way (n_processors=4).

Scoring follows the frozen 8-volume convention (score_all.py):
  truth  = W7_BEFORE_AFTER_PER_CLUSTER.tsv (truth_ct / truth_cl)
  relation = same / pred_ancestor / pred_descendant / off_branch / no_answer
  wide   = same | pred_ancestor | pred_descendant   (carrying)
  strict = same | pred_ancestor                     (parallel only)

Leaf->CL for the 3 new corneal leaves:
  R1 (name-resolution, as CN-v2__leaf_to_cl.json was built)  -> unresolved -> no_answer
  R2 (concept fallback, declared dev-only)                    -> CL:0000575
"""
import collections
import csv
import json
import os
import sys

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
S0 = "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts"
sys.path = [S0] + sys.path
import pandas as pd  # noqa: E402
import s0_common as SC  # noqa: E402

TRUTH = "/mnt/D/EyeKB/plans/tree_wire_decide_20261206/w7_before_after/W7_BEFORE_AFTER_PER_CLUSTER.tsv"
V2MAP = "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json"
NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
FALLBACK_CL = "CL:0000575"

terms = SC.load_cl(SC.OBO_BASE)
memo = {}


def anc(t):
    if t in memo:
        return memo[t]
    seen, st = set(), list(terms.get(t, {}).get("parents", []))
    while st:
        p = st.pop()
        if p in seen or p not in terms:
            continue
        seen.add(p)
        st.extend(terms[p].get("parents", []))
    memo[t] = seen
    return seen


def rel_kind(pred, truth):
    if not truth:
        return "unmappable_truth"
    if not pred:
        return "no_answer"
    if pred == truth:
        return "same"
    if pred in anc(truth):
        return "pred_ancestor"
    if truth in anc(pred):
        return "pred_descendant"
    return "off_branch"


def read_run(path):
    d = {}
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
        d[str(r["cluster"])] = r
    return d


def main():
    l2c = json.load(open(V2MAP, encoding="utf-8"))["map"]
    leaf2cl_R1 = {k: (v or {}).get("cl_id") for k, v in l2c.items()}
    leaf2cl_R2 = dict(leaf2cl_R1)
    for lf in NEW_LEAVES:
        leaf2cl_R2[lf] = FALLBACK_CL

    truth = {}
    for r in csv.DictReader(open(TRUTH, encoding="utf-8"), delimiter="\t"):
        truth[(r["vol"].strip(), str(r["cluster"]).strip())] = r

    vols = sorted({k[0] for k in truth})
    rows = []
    for vol in vols:
        p2 = f"{DEV}/06_reg8/runs_cnv2_replay/CN-v2__{vol}.tsv"
        p4 = f"{DEV}/06_reg8/runs_cnv4/CN-v4__{vol}.tsv"
        if not (os.path.exists(p2) and os.path.exists(p4)):
            print(f"[skip] {vol}: missing arm file")
            continue
        r2, r4 = read_run(p2), read_run(p4)
        for (v, cl), tr in sorted(truth.items()):
            if v != vol:
                continue
            tcl = (tr.get("truth_cl") or "").strip()
            leaf2 = r2.get(cl, {}).get("leaf", "")
            leaf4 = r4.get(cl, {}).get("leaf", "")
            k2 = rel_kind(leaf2cl_R1.get(leaf2), tcl)
            k4_1 = rel_kind(leaf2cl_R1.get(leaf4), tcl)
            k4_2 = rel_kind(leaf2cl_R2.get(leaf4), tcl)
            rows.append({
                "vol": vol, "cluster": cl, "n_cells": tr.get("n_cells", ""),
                "truth_ct": tr.get("truth_ct", ""), "truth_cl": tcl,
                "cnv2_leaf": leaf2, "cnv2_vote_frac": r2.get(cl, {}).get("vote_frac", ""),
                "cnv4_leaf": leaf4, "cnv4_vote_frac": r4.get(cl, {}).get("vote_frac", ""),
                "cnv2_kind": k2, "cnv2_wide": int(k2 in ("same", "pred_ancestor", "pred_descendant")),
                "cnv2_strict": int(k2 in ("same", "pred_ancestor")),
                "cnv4_kind_R1": k4_1,
                "cnv4_wide_R1": int(k4_1 in ("same", "pred_ancestor", "pred_descendant")),
                "cnv4_strict_R1": int(k4_1 in ("same", "pred_ancestor")),
                "cnv4_kind_R2": k4_2,
                "cnv4_wide_R2": int(k4_2 in ("same", "pred_ancestor", "pred_descendant")),
                "cnv4_strict_R2": int(k4_2 in ("same", "pred_ancestor")),
                "leaf_changed": "yes" if leaf2 != leaf4 else "no",
            })
    df = pd.DataFrame(rows)
    df.to_csv(f"{DEV}/tables/T05_REG8_PER_CLUSTER_CNV4_VS_CNV2.tsv", sep="\t", index=False)

    out = {"n_clusters": int(len(df)), "n_volumes": int(df.vol.nunique())}
    for tag, w, s in [("cn_v2_baseline_replay", "cnv2_wide", "cnv2_strict"),
                      ("cn_v4_R2_conceptfallback", "cnv4_wide_R2", "cnv4_strict_R2"),
                      ("cn_v4_R1_namemap", "cnv4_wide_R1", "cnv4_strict_R1")]:
        out[tag] = {"wide": int(df[w].sum()), "strict": int(df[s].sum()),
                    "wide_pct": round(100.0 * df[w].sum() / len(df), 2),
                    "strict_pct": round(100.0 * df[s].sum() / len(df), 2)}
    d = df
    out["paired_R2"] = {
        "n_leaf_changed": int((d.leaf_changed == "yes").sum()),
        "correct_to_wrong_strict": int(((d.cnv2_strict == 1) & (d.cnv4_strict_R2 == 0)).sum()),
        "wrong_to_correct_strict": int(((d.cnv2_strict == 0) & (d.cnv4_strict_R2 == 1)).sum()),
        "correct_to_wrong_wide": int(((d.cnv2_wide == 1) & (d.cnv4_wide_R2 == 0)).sum()),
        "wrong_to_correct_wide": int(((d.cnv2_wide == 0) & (d.cnv4_wide_R2 == 1)).sum()),
    }
    ch = d[(d.cnv2_strict != d.cnv4_strict_R2) | (d.cnv2_wide != d.cnv4_wide_R2)
           | (d.leaf_changed == "yes")]
    out["changed_rows"] = ch[["vol", "cluster", "n_cells", "truth_ct", "truth_cl", "cnv2_leaf",
                              "cnv4_leaf", "cnv2_kind", "cnv4_kind_R1", "cnv4_kind_R2"]].to_dict("records")
    out["kind_counts_cnv2"] = dict(collections.Counter(d.cnv2_kind))
    out["kind_counts_cnv4_R2"] = dict(collections.Counter(d.cnv4_kind_R2))
    json.dump(out, open(f"{DEV}/work/reg8_paired_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "changed_rows"}, ensure_ascii=False, indent=1))
    print(ch[["vol", "cluster", "truth_ct", "cnv2_leaf", "cnv4_leaf", "cnv2_kind",
              "cnv4_kind_R2"]].to_string(index=False))


if __name__ == "__main__":
    main()
