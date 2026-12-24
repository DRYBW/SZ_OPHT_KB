#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 6: 28-volume paired regression (per-cell / per-stratum),
CN-v4 vs CN-v2-replay.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

Unit caveat (registered, not hidden): the frozen 28-volume corpus carries NO cell->cluster
table (oss_check_20261019/build_ledger.py §2 "无簇归属表"), so the 721-cluster unit cannot be
reconstructed for a TREE arm without re-running stage_a clustering.  This script pairs the two
arms at the finest unit that IS available — per cell (truth = obs.cell_type, CL exact name,
100% mappable) — and rolls up per volume and per (volume x cell_type) stratum.
"""
import collections
import csv
import gzip
import json
import os
import sys

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
WD = "/mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir"
S0 = "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts"
SG = "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020"
sys.path = [S0, SG] + sys.path

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import s0_common as SC  # noqa: E402
from cl_compare_high_error import relate  # noqa: E402

TERMS = SC.load_cl(SC.OBO_BASE)
MEMO = {}
NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
FALLBACK_CL = "CL:0000575"
V2MAP = "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json"
OUT = DEV + "/07_reg28"


def load_cells(tree, vol):
    p = f"{OUT}/cells/{tree}__{vol}.tsv.gz"
    df = pd.read_csv(p, sep="\t", dtype={"cell_id": str, "leaf": str}, keep_default_na=False)
    return df


def load_truth(vol):
    import anndata as ad
    a = ad.read_h5ad(f"{WD}/{vol}/input.h5ad", backed="r")
    obs = a.obs.copy()
    a.file.close()
    return obs


def main():
    l2c = json.load(open(V2MAP, encoding="utf-8"))["map"]
    leaf2cl_R1 = {k: (v or {}).get("cl_id") for k, v in l2c.items()}
    leaf2cl_R2 = dict(leaf2cl_R1)
    for lf in NEW_LEAVES:
        leaf2cl_R2[lf] = FALLBACK_CL
    # exact CL-name index for cell truth
    cl_by_name = {}
    for k, v in TERMS.items():
        nm = (v.get("name") or "").strip().lower()
        if nm:
            cl_by_name.setdefault(nm, k)

    recs = [json.loads(l) for l in open(f"{OUT}/run_record.jsonl", encoding="utf-8")]
    vols = sorted({r["vol"] for r in recs if r["status"] == "ok"})
    print(f"[vols] {len(vols)}")
    tissue = {}
    for v in vols:
        try:
            tissue[v] = json.load(open(f"{WD}/{v}/prep_record.json", encoding="utf-8")).get("tissue", "")
        except Exception:
            tissue[v] = ""

    ANTSEG = ("ocular_surface", "cornea", "conjunctiv", "lens", "iris", "ciliary", "trabecular")

    vol_rows, pair_rows, strat_rows, trans_rows, fp_rows = [], [], [], [], []
    for vol in vols:
        obs = load_truth(vol)
        tcl = np.array([cl_by_name.get(str(x).strip().lower(), "") for x in obs["cell_type"].astype(str)])
        ct = obs["cell_type"].astype(str).values
        d2 = load_cells("CN-v2", vol)
        d4 = load_cells("CN-v4", vol)
        assert len(d2) == len(d4) == len(tcl), (vol, len(d2), len(d4), len(tcl))
        # align by cell_id (both come from the same query file -> same order; verify)
        assert (d2["cell_id"].values == d4["cell_id"].values).all(), vol
        assert (d2["cell_id"].values == obs.index.astype(str).values).all(), vol
        v2 = np.array([relate(t, leaf2cl_R1.get(l), TERMS, MEMO) for t, l in zip(tcl, d2["leaf"])])
        v4_R1 = np.array([relate(t, leaf2cl_R1.get(l), TERMS, MEMO) for t, l in zip(tcl, d4["leaf"])])
        v4_R2 = np.array([relate(t, leaf2cl_R2.get(l), TERMS, MEMO) for t, l in zip(tcl, d4["leaf"])])
        wide = lambda v: np.isin(v, ["same_cl", "subsumed"])
        strict = lambda v: v == "same_cl"
        changed = d2["leaf"].values != d4["leaf"].values
        rec = {"vol": vol, "tissue": tissue.get(vol, ""),
               "is_anterior_segment": int(any(k in tissue.get(vol, "").casefold() for k in ANTSEG)),
               "n_cells": int(len(tcl)),
               "n_leaf_changed": int(changed.sum()),
               "cnv2_wide": int(wide(v2).sum()), "cnv2_strict": int(strict(v2).sum()),
               "cnv4_wide_R2": int(wide(v4_R2).sum()), "cnv4_strict_R2": int(strict(v4_R2).sum()),
               "cnv4_wide_R1": int(wide(v4_R1).sum()), "cnv4_strict_R1": int(strict(v4_R1).sum()),
               "c2w_wide_R2": int((wide(v2) & ~wide(v4_R2)).sum()),
               "w2c_wide_R2": int((~wide(v2) & wide(v4_R2)).sum()),
               "c2w_strict_R2": int((strict(v2) & ~strict(v4_R2)).sum()),
               "w2c_strict_R2": int((~strict(v2) & strict(v4_R2)).sum()),
               "c2w_wide_R1": int((wide(v2) & ~wide(v4_R1)).sum()),
               "w2c_wide_R1": int((~wide(v2) & wide(v4_R1)).sum()),
               "c2w_strict_R1": int((strict(v2) & ~strict(v4_R1)).sum()),
               "w2c_strict_R1": int((~strict(v2) & strict(v4_R1)).sum()),
               }
        vol_rows.append(rec)
        # strata: volume x cell_type
        df = pd.DataFrame({"ct": ct, "tcl": tcl, "l2": d2["leaf"].values, "l4": d4["leaf"].values,
                           "v2": v2, "v4R2": v4_R2, "v4R1": v4_R1, "changed": changed})
        for (c, t), g in df.groupby(["ct", "tcl"]):
            strat_rows.append({
                "vol": vol, "truth_ct": c, "truth_cl": t, "n_cells": int(len(g)),
                "cnv2_leaf_mode": g["l2"].mode().iat[0], "cnv4_leaf_mode": g["l4"].mode().iat[0],
                "cnv2_wide_frac": round(float(np.isin(g["v2"], ["same_cl", "subsumed"]).mean()), 4),
                "cnv4_wide_frac_R2": round(float(np.isin(g["v4R2"], ["same_cl", "subsumed"]).mean()), 4),
                "cnv2_strict_frac": round(float((g["v2"] == "same_cl").mean()), 4),
                "cnv4_strict_frac_R2": round(float((g["v4R2"] == "same_cl").mean()), 4),
                "frac_leaf_changed": round(float(g["changed"].mean()), 4),
            })
        # transitions
        if changed.any():
            tt = df[df.changed].groupby(["l2", "l4"]).size().reset_index(name="n_cells")
            for _, r in tt.iterrows():
                trans_rows.append({"vol": vol, "from_cnv2_leaf": r["l2"], "to_cnv4_leaf": r["l4"],
                                   "n_cells": int(r["n_cells"])})
        # new corneal-leaf calls outside the corneal-epithelial truth, by tissue
        m_fp = changed & np.isin(d4["leaf"].values, NEW_LEAVES) & (tcl != "CL:0000575")
        if m_fp.any():
            fp_rows.append({"vol": vol, "tissue": tissue.get(vol, ""),
                            "is_anterior_segment": int(any(k in tissue.get(vol, "").casefold() for k in ANTSEG)),
                            "n_cells_new_corneal_leaf_non_corneal_truth": int(m_fp.sum()),
                            "n_of_them_cnv2_wide_correct": int((m_fp & wide(v2)).sum()),
                            "truth_ct_top": pd.Series(ct[m_fp]).value_counts().head(3).to_dict()})
        print(f"[ok] {vol:28s} n={len(tcl):6d} changed={int(changed.sum()):6d} "
              f"wide {rec['cnv2_wide']}->{rec['cnv4_wide_R2']} strict {rec['cnv2_strict']}->{rec['cnv4_strict_R2']} "
              f"c2w={rec['c2w_wide_R2']} w2c={rec['w2c_wide_R2']}", flush=True)

    vdf = pd.DataFrame(vol_rows)
    vdf.to_csv(f"{DEV}/tables/T06_REG28_PER_VOLUME_PAIRED.tsv", sep="\t", index=False)
    sdf = pd.DataFrame(strat_rows)
    sdf.to_csv(f"{DEV}/tables/T07_REG28_PER_STRATUM_PAIRED.tsv", sep="\t", index=False)
    tdf = pd.DataFrame(trans_rows)
    tdf.to_csv(f"{DEV}/tables/T08_REG28_LEAF_TRANSITIONS.tsv", sep="\t", index=False)
    if fp_rows:
        with open(f"{DEV}/tables/T10_REG28_NEW_CORNEAL_LEAF_CALLS_NONCORNEAL_TRUTH.tsv", "w", encoding="utf-8") as f:
            f.write("vol\ttissue\tis_anterior_segment\tn_cells_new_corneal_leaf_non_corneal_truth\tn_of_them_cnv2_wide_correct\ttruth_ct_top\n")
            for r in fp_rows:
                f.write("%s\t%s\t%d\t%d\t%d\t%s\n" % (r["vol"], r["tissue"], r["is_anterior_segment"],
                                                      r["n_cells_new_corneal_leaf_non_corneal_truth"],
                                                      r["n_of_them_cnv2_wide_correct"],
                                                      json.dumps(r["truth_ct_top"], ensure_ascii=False)))
    tot = {c: int(vdf[c].sum()) for c in vdf.columns if c not in ("vol", "tissue")}
    summ = {"n_volumes": int(len(vdf)), "totals": tot,
            "new_corneal_leaf_calls_noncorneal_truth": fp_rows,
            "note": "unit = cell (721-cluster unit not reconstructible: no cell->cluster table in the corpus)"}
    json.dump(summ, open(f"{DEV}/work/reg28_paired_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
