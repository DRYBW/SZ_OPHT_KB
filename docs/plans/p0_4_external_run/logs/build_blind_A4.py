#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P0-4 A4 盲件构建（RUNBOOK §4.1；仅 RNA=Gene Expression；obs 只留 sample/donor）

输入：01_download/A4/GSE299152_Donor{2046,2206,3748}_filtered_feature_bc_matrix.h5
输出：03_blind/A4/input_blind.h5ad  (obs: sample, donor；cell_id = "<Donor>__<barcode>")
     02_audit/A4_<file>.h5ad      （原样全特征 h5ad，供 audit_obs 用，RUNBOOK §3.1）
     03_blind/A4/BUILD_SUMMARY_step1.json

不做：不从 rds 读任何标签（truth 由 06_join_truth 单独做）。
"""
import hashlib
import json
import os
import sys

import anndata as ad
import numpy as np
import pandas as pd
import scanpy as sc
import scipy.sparse as sp

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
SRC = os.path.join(RUN, "01_download/A4")
AUD = os.path.join(RUN, "02_audit")
BLD = os.path.join(RUN, "03_blind/A4")
DONORS = ["Donor2046", "Donor2206", "Donor3748"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    os.makedirs(AUD, exist_ok=True)
    os.makedirs(BLD, exist_ok=True)
    blocks, obs_rows, per_file = [], [], []
    var_ref = None
    for d in DONORS:
        f = f"GSE299152_{d}_filtered_feature_bc_matrix.h5"
        p = os.path.join(SRC, f)
        a = sc.read_10x_h5(p, gex_only=False)
        ft = a.var["feature_types"].astype(str)
        counts = ft.value_counts().to_dict()
        # 原样落一份（全特征）供 obs 审计
        a.write_h5ad(os.path.join(AUD, f"A4_{f}.h5ad"))
        keep = (ft == "Gene Expression").values
        g = a[:, keep].copy()
        if var_ref is None:
            var_ref = list(map(str, g.var_names))
        else:
            assert list(map(str, g.var_names)) == var_ref, f"var order mismatch {d}"
        bc = list(map(str, g.obs_names))
        cid = [f"{d}__{b}" for b in bc]
        obs = pd.DataFrame({"sample": d, "donor": d}, index=pd.Index(cid, name="cell_id"))
        obs_rows.append(obs)
        X = g.X
        per_file.append({
            "file": f, "donor": d, "n_cells": int(g.n_obs), "n_genes_gex": int(g.n_vars),
            "feature_types": counts, "X_dtype": str(X.dtype), "X_max": float(X.max()),
            "integer_fraction": float(np.mean(np.mod(X.data[:200000], 1) == 0)),
            "barcode_first3": bc[:3],
        })
        blocks.append(sp.csr_matrix(X))
        print(f"[blind] {d} cells={g.n_obs} gex_genes={g.n_vars} ft={counts}", flush=True)

    obs = pd.concat(obs_rows)
    X = sp.vstack(blocks, format="csr").astype(np.float32)
    var = pd.DataFrame(index=pd.Index(var_ref))
    A = ad.AnnData(X=X, obs=obs, var=var)
    # 仅为留档：D2 counting definition 判据（h5 无 exon/intron 层）→ unknown（论文写于 Methods，见 02_audit）
    A.uns["p0_4"] = {
        "source": "GSE299152 filtered_feature_bc_matrix.h5 x3 (human RNA, Gene Expression only)",
        "label_columns_in_obs": 0,
        "obs_cols": list(map(str, A.obs.columns)),
        "input_representation": "raw integer counts (10x filtered_feature_bc_matrix), Gene Expression only",
        "n_var_duplicated_names": int(pd.Index(var_ref).duplicated().sum()),
    }
    out = os.path.join(BLD, "input_blind.h5ad")
    A.write_h5ad(out)
    s = {
        "n_obs": int(A.n_obs), "n_var": int(A.n_vars),
        "obs_columns": list(map(str, A.obs.columns)),
        "author_label_columns_in_obs": 0,
        "per_file": per_file,
        "sha256_input_blind_h5ad": sha256(out),
        "cells_per_donor": {k: int(v) for k, v in A.obs["donor"].value_counts().to_dict().items()},
        "n_duplicated_gene_names": int(pd.Index(var_ref).duplicated().sum()),
    }
    json.dump(s, open(os.path.join(BLD, "BUILD_SUMMARY_step1.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(s, ensure_ascii=False, indent=1)[:2500])
    print("[blind] DONE")


if __name__ == "__main__":
    main()
