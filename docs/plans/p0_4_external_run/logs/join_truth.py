#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S08 后半：rds meta → truth_per_cell.tsv + barcode 对齐率（预注册 §4.1/ST-5）+ BUILD_SUMMARY.json

- rds 行名形如 "<barcode>_1"（Seurat 后缀），去后缀后与盲件 cell_id "<Donor>__<barcode>" 对齐。
- 对齐率 3/3 供者 = 100% 才能过 ST-5。
"""
import hashlib
import json
import os
import re

import anndata as ad
import pandas as pd

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
m = pd.read_csv(os.path.join(RUN, "02_audit/A4_rds_cellmeta.tsv.gz"), sep="\t", dtype=str)
m["barcode"] = m["cell_id"].str.replace(r"_\d+$", "", regex=True)
m["key"] = m["orig.ident"] + "__" + m["barcode"]

a = ad.read_h5ad(os.path.join(RUN, "03_blind/A4/input_blind.h5ad"), backed="r")
ids = set(map(str, a.obs_names))
p = ad.read_h5ad(os.path.join(RUN, "05_kb/A4_run1/stage_a/processed.h5ad"), backed="r")
pids = set(map(str, p.obs_names))

hit = m["key"].isin(ids)
align = {}
for d, g in m.groupby("orig.ident"):
    align[d] = {"n_rds_cells": int(len(g)), "n_matched_in_blind": int(g["key"].isin(ids).sum()),
                "rate": round(float(g["key"].isin(ids).mean()), 6),
                "n_in_processed": int(g["key"].isin(pids).sum())}
overall = {"n_rds_cells": int(len(m)), "n_matched_in_blind": int(hit.sum()),
           "rate": round(float(hit.mean()), 6), "n_dup_keys": int(m["key"].duplicated().sum())}

truth = pd.DataFrame({
    "cell_id": m["key"],
    "author_label": m["celltype"],
    "donor": m["orig.ident"],
    "sample": m["orig.ident"],
    "rds_orig_ident": m["orig.ident"],
    "rds_cell_id": m["cell_id"],
})
tp = os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv")
truth.to_csv(tp, sep="\t", index=False)


def sha(x):
    h = hashlib.sha256()
    with open(x, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


s1 = json.load(open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY_step1.json")))
summary = {
    "n_obs_blind": int(a.n_obs), "n_var_blind": int(a.n_vars),
    "obs_columns": s1["obs_columns"], "author_label_columns_in_obs": 0,
    "input_representation": "raw integer counts (10x filtered_feature_bc_matrix), Gene Expression only (antigen/lectin Antibody Capture dropped)",
    "d2_counting_definition": "unknown (10x h5 is gene-level counts; no exon/intron layer; paper Methods not machine-readable here)",
    "barcode_alignment": overall, "barcode_alignment_per_donor": align,
    "st5_pass": bool(overall["rate"] == 1.0 and overall["n_dup_keys"] == 0
                     and all(v["rate"] == 1.0 for v in align.values())),
    "n_truth_cells": int(len(truth)), "n_processed_qc_cells": int(len(pids)),
    "n_processed_cells_without_author_label": int(len(pids) - truth["cell_id"].isin(pids).sum()),
    "author_label_counts": truth["author_label"].value_counts().to_dict(),
    "n_author_labels": int(truth["author_label"].nunique()),
    "sha256_input_blind_h5ad": s1["sha256_input_blind_h5ad"],
    "sha256_truth_per_cell_tsv": sha(tp),
    "rds_meta_cols_tsv": os.path.join(RUN, "02_audit/A4_rds_meta_cols.tsv"),
    "rds_meta_cols_sha256": sha(os.path.join(RUN, "02_audit/A4_rds_meta_cols.tsv")),
}
json.dump(summary, open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json"), "w"),
          ensure_ascii=False, indent=1)
print(json.dumps({k: summary[k] for k in ("n_obs_blind", "barcode_alignment", "barcode_alignment_per_donor",
                                          "st5_pass", "n_truth_cells", "n_processed_qc_cells",
                                          "n_processed_cells_without_author_label", "author_label_counts")},
                 ensure_ascii=False, indent=1))
