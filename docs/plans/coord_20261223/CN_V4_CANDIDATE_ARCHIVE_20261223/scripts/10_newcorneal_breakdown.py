#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 6b: breakdown of the cells that moved into a NEW corneal leaf
while their truth is NOT corneal epithelial — how many were wide-correct under CN-v2 and
whether CN-v4 keeps them wide (descendant -> subsumed) or drops them.
Writes work/reg28_newcorneal_breakdown.json.
"""
import json
import os
import sys

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
WD = "/mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir"
sys.path = ["/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts",
            "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020"] + sys.path
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import anndata as ad  # noqa: E402
import s0_common as SC  # noqa: E402
from cl_compare_high_error import relate  # noqa: E402

TERMS = SC.load_cl(SC.OBO_BASE)
MEMO = {}
NEW = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
l2c = json.load(open("/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json", encoding="utf-8"))["map"]
R1 = {k: (v or {}).get("cl_id") for k, v in l2c.items()}
R2 = dict(R1)
for lf in NEW:
    R2[lf] = "CL:0000575"
cl_by_name = {}
for k, v in TERMS.items():
    nm = (v.get("name") or "").strip().lower()
    if nm:
        cl_by_name.setdefault(nm, k)

recs = [json.loads(l) for l in open(f"{DEV}/07_reg28/run_record.jsonl", encoding="utf-8")]
vols = sorted({r["vol"] for r in recs if r["status"] == "ok"})
agg = {"new_corneal_noncorneal_truth": 0, "cnv2_wide_correct": 0,
       "cnv2_wide_correct_and_cnv4_still_wide": 0, "cnv2_wide_correct_and_cnv4_not_wide": 0,
       "cnv2_strict_correct": 0, "truth_is_generic_epithelial": 0}
by_truth = {}

for vol in vols:
    a = ad.read_h5ad(f"{WD}/{vol}/input.h5ad", backed="r")
    obs = a.obs.copy()
    a.file.close()
    tcl = np.array([cl_by_name.get(str(x).strip().lower(), "") for x in obs["cell_type"].astype(str)])
    ct = obs["cell_type"].astype(str).values
    d2 = pd.read_csv(f"{DEV}/07_reg28/cells/CN-v2__{vol}.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    d4 = pd.read_csv(f"{DEV}/07_reg28/cells/CN-v4__{vol}.tsv.gz", sep="\t", dtype=str, keep_default_na=False)
    leaf2, leaf4 = d2["leaf"].values, d4["leaf"].values
    m = (leaf2 != leaf4) & np.isin(leaf4, NEW) & (tcl != "CL:0000575")
    if not m.any():
        continue
    v2 = np.array([relate(t, R1.get(l), TERMS, MEMO) for t, l in zip(tcl[m], leaf2[m])])
    v4 = np.array([relate(t, R2.get(l), TERMS, MEMO) for t, l in zip(tcl[m], leaf4[m])])
    w2 = np.isin(v2, ["same_cl", "subsumed"])
    w4 = np.isin(v4, ["same_cl", "subsumed"])
    agg["new_corneal_noncorneal_truth"] += int(m.sum())
    agg["cnv2_wide_correct"] += int(w2.sum())
    agg["cnv2_wide_correct_and_cnv4_still_wide"] += int((w2 & w4).sum())
    agg["cnv2_wide_correct_and_cnv4_not_wide"] += int((w2 & ~w4).sum())
    agg["cnv2_strict_correct"] += int((v2 == "same_cl").sum())
    agg["truth_is_generic_epithelial"] += int((ct[m] == "epithelial cell").sum())
    for t, x, y in zip(ct[m], v2, v4):
        d = by_truth.setdefault(t, {"n": 0, "cnv2_wide": 0, "cnv4_wide": 0})
        d["n"] += 1
        d["cnv2_wide"] += int(x in ("same_cl", "subsumed"))
        d["cnv4_wide"] += int(y in ("same_cl", "subsumed"))
json.dump({"totals": agg, "by_truth_ct_top": dict(sorted(by_truth.items(), key=lambda kv: -kv[1]["n"])[:12])},
          open(f"{DEV}/work/reg28_newcorneal_breakdown.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps({"totals": agg}, ensure_ascii=False, indent=1))
