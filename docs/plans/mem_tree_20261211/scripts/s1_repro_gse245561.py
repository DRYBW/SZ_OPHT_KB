#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1 reference tree, step 1: rerun GSE245561 with its original fixed
parameters, save a counts object, and check that cluster sizes reproduce exactly.

Why rerun: the 12-10 pass only persisted cluster_markers / cluster_annotation
tables; it never saved the cell-to-cluster assignment as an object. A reference
tree needs per-cell cluster labels.

Parameters are unchanged (min_genes 200 / mito 20 / HVG 2000 / PCA 30 / k 15 /
leiden 0.5 / seed 0).

Hard gate: every reproduced cluster's cell count must equal the 12-10
cluster_annotation.tsv value exactly. Any mismatch -> stop, do not build a tree.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import scanpy as sc
import scipy.io

DATA = Path("/mnt/D/OcularKB/data/GSE245561/extracted")
OUT = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
PREV = Path("/mnt/D/EyeKB/plans/membrane_ext_20261211/GSE245561/cluster_annotation.tsv")

MIN_GENES, MAX_MITO_PCT = 200, 20.0
N_HVG, N_PCS, N_NEIGHBORS, LEIDEN_RES = 2000, 30, 15, 0.5

SAMPLE_NAMES = {
    "GSM7845000_AF-TD-FAW-1": "FAW-1",
    "GSM7845001_AF-TD-FAW-2": "FAW-2",
    "GSM7845002_AF-TD-TED-2": "TED-2",
    "GSM7845003_AF-TTF-1": "TTF-1",
}


def load_one(stem: str):
    mtx = scipy.io.mmread(str(DATA / f"{stem}_matrix.mtx.gz")).T.tocsr()
    feat = pd.read_csv(DATA / f"{stem}_features.tsv.gz", sep="\t", header=None, dtype=str)
    genes = feat[1].astype(str).str.upper().values
    bar = pd.read_csv(DATA / f"{stem}_barcodes.tsv.gz", sep="\t", header=None, dtype=str)[0].values
    a = sc.AnnData(X=mtx.astype(np.float32))
    a.obs_names = [f"{SAMPLE_NAMES.get(stem, stem)}_{b}" for b in bar]
    a.var_names = genes
    a.obs["sample"] = SAMPLE_NAMES.get(stem, stem)
    return a


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    stems = sorted({p.name[: -len("_matrix.mtx.gz")] for p in DATA.glob("*_matrix.mtx.gz")})
    parts, raw_counts = [], {}
    for s in stems:
        a = load_one(s)
        a.var_names_make_unique()
        raw_counts[str(a.obs["sample"].iloc[0])] = int(a.n_obs)
        parts.append(a)
    ad = sc.concat(parts, join="outer", fill_value=0, index_unique=None)
    print(f"loaded {ad.n_obs} cells x {ad.n_vars} genes", flush=True)

    ad.var["mt"] = ad.var_names.str.startswith("MT-")
    sc.pp.calculate_qc_metrics(ad, qc_vars=["mt"], inplace=True, percent_top=None)
    n0 = ad.n_obs
    keep = (ad.obs["n_genes_by_counts"] >= MIN_GENES) & (ad.obs["pct_counts_mt"] <= MAX_MITO_PCT)
    ad = ad[keep].copy()
    print(f"QC: {n0} -> {ad.n_obs}", flush=True)

    ad.layers["counts"] = ad.X.copy()          # keep raw counts for tree building

    sc.pp.normalize_total(ad, target_sum=1e4)
    sc.pp.log1p(ad)
    sc.pp.highly_variable_genes(ad, n_top_genes=N_HVG, batch_key="sample")
    adh = ad[:, ad.var["highly_variable"]].copy()
    sc.pp.scale(adh, max_value=10)
    sc.tl.pca(adh, n_comps=N_PCS, svd_solver="arpack", random_state=0)
    sc.pp.neighbors(adh, n_neighbors=N_NEIGHBORS, n_pcs=N_PCS, random_state=0)
    sc.tl.leiden(adh, resolution=LEIDEN_RES, key_added="cluster", flavor="igraph",
                 n_iterations=2, directed=False, random_state=0)
    ad.obs["cluster"] = adh.obs["cluster"].values

    got = {str(k): int(v) for k, v in ad.obs["cluster"].value_counts().items()}
    prev = pd.read_csv(PREV, sep="\t").set_index("cluster")["n_cells"].astype(int).to_dict()
    prev = {str(k): int(v) for k, v in prev.items()}

    check = {
        "n_clusters_got": len(got), "n_clusters_prev": len(prev),
        "cells_got": int(ad.n_obs), "cells_prev": int(sum(prev.values())),
        "per_cluster_equal": got == prev,
        "diff": {k: [got.get(k), prev.get(k)] for k in set(got) | set(prev) if got.get(k) != prev.get(k)},
    }
    print(json.dumps(check, ensure_ascii=False, indent=1), flush=True)

    p = OUT / "ref_gse245561_counts.h5ad"
    ad.write_h5ad(p)
    print(f"wrote {p}  {ad.shape}", flush=True)
    (OUT / "S1_REPRO_CHECK.json").write_text(json.dumps(check, ensure_ascii=False, indent=1), encoding="utf-8")

    if not check["per_cluster_equal"]:
        print("STOP: cluster sizes did not reproduce exactly; no tree built", flush=True)
        return 2
    print("OK: cluster sizes reproduced exactly", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())