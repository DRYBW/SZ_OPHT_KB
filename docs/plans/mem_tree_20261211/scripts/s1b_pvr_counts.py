#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 1b: rebuild a counts object for GSE294329 exactly, from the raw mtx.

In processed.h5ad, X is already log1p-normalised and layers is empty (counts were
never persisted). Here the raw counts are fetched again and matched to the
processed cell set cell by cell; if either side has one barcode more or less,
stop. Writes ref_gse294329_counts.h5ad (counts + leiden + sample).
"""
from __future__ import annotations
import glob, gzip, sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.io
import scipy.sparse as sp
import anndata as ad

RAW = Path("/mnt/D/OcularKB/data/GSE294329/extracted")
PVR = Path("/mnt/D/EyeKB/plans/membrane_pvr_20261211/processed.h5ad")
OUT = Path("/mnt/D/EyeKB/plans/mem_tree_20261211/ref_gse294329_counts.h5ad")
SAMPLES = ["XZH02", "WHN03", "ZWB04", "NPC05", "JT06"]


def load_one(tag):
    f = glob.glob(f"{RAW}/GSM*_{tag}_features.tsv.gz")[0]
    b = glob.glob(f"{RAW}/GSM*_{tag}_barcodes.tsv.gz")[0]
    m = glob.glob(f"{RAW}/GSM*_{tag}_matrix.mtx.gz")[0]
    with gzip.open(f, "rt") as fh:
        genes = [l.rstrip("\n").split("\t")[1] for l in fh]
    with gzip.open(b, "rt") as fh:
        bc = [l.strip() for l in fh]
    with gzip.open(m, "rb") as fh:
        M = sp.csr_matrix(scipy.io.mmread(fh).tocsc().T)
    a = ad.AnnData(X=M.astype(np.float32))
    a.var_names = pd.Index(genes)
    a.var_names_make_unique()
    a.obs_names = pd.Index([f"{tag}_{x}" for x in bc])
    a.obs["sample"] = tag
    return a


import scanpy as sc
parts = [load_one(t) for t in SAMPLES]
ad0 = sc.concat(parts, join="inner", index_unique=None)
del parts
ad0.var["mt"] = ad0.var_names.str.upper().str.startswith("MT-")
sc.pp.calculate_qc_metrics(ad0, qc_vars=["mt"], inplace=True, percent_top=None)
keep = (ad0.obs["n_genes_by_counts"] >= 200) & (ad0.obs["pct_counts_mt"] <= 20)
ad0 = ad0[keep].copy()
print("qc kept:", ad0.shape, flush=True)

import h5py
with h5py.File(PVR, "r") as fh:                 # uns/log1p is incompatible with current anndata; read obs via h5py
    o = fh["obs"]
    dec = lambda arr: np.array([x.decode() if isinstance(x, bytes) else x for x in arr])
    ref_names = pd.Index(dec(o["_index"][:]))
    leiden_cats = dec(o["leiden"]["categories"][:])
    leiden = leiden_cats[o["leiden"]["codes"][:]]
print("processed:", (len(ref_names),), flush=True)

a, b = set(ad0.obs_names), set(ref_names)
print("only_raw:", len(a - b), "only_processed:", len(b - a), flush=True)
if a != b:
    print("STOP: cell sets differ", flush=True)
    sys.exit(2)

ad0 = ad0[ref_names].copy()
out = ad.AnnData(X=ad0.X.copy(),
                 obs=pd.DataFrame({"sample": ad0.obs["sample"].values,
                                   "leiden": leiden},
                                  index=ref_names),
                 var=pd.DataFrame(index=ad0.var_names))
out.obs["leiden"] = out.obs["leiden"].astype("category")
out.write_h5ad(OUT)
print("wrote", OUT, out.shape, flush=True)

tot = np.asarray(out.X.sum(1)).ravel()
print("total counts per cell: median %.0f min %.0f max %.0f" % (np.median(tot), tot.min(), tot.max()), flush=True)
print("leiden sizes:", out.obs["leiden"].value_counts().sort_index().to_dict(), flush=True)