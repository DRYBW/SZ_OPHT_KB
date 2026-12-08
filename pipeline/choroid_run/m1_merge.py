#!/usr/bin/env python3
"""Independent run · step 1 — merge the 7 raw cellbender h5ad files into one counts object.

Input : /mnt/D/CHOROID_CB_20261103/raw/h5ad/*.h5ad  (X = integer corrected counts, cellbender)
Output: <OUT>/merged_counts.h5ad  (obs: sample_id, age_month, batch)
Note  : nothing from the previous clustering (out/n1/obj_clustered.h5ad) is read here.
"""
from __future__ import annotations
import _paths as _P  # noqa: E402  (local path resolver)

import glob
import os
import re
import sys

import anndata as ad
import numpy as np
import scipy.sparse as sp

RAW = _P.RAW_GLOB
OUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "/mnt/D/CHOROID_CB_20261103/out/indep_20261208"
os.makedirs(OUT_DIR, exist_ok=True)

ads, keys = [], []
for f in sorted(glob.glob(RAW)):
    stem = os.path.splitext(os.path.basename(f))[0]
    m = re.match(r"M(\d+)_", stem)
    age = int(m.group(1)) if m else -1
    a = ad.read_h5ad(f)
    if sp.issparse(a.X):
        a.X = a.X.tocsr().astype("float32")
    else:
        a.X = sp.csr_matrix(np.asarray(a.X, dtype="float32"))
    a.obs["sample_id"] = stem
    a.obs["age_month"] = str(age)
    a.obs["batch"] = stem
    a.obs_names = [f"{stem}:{bc}" for bc in a.obs_names]
    a.var_names_make_unique()
    ads.append(a)
    keys.append(stem)
    print(f"[read] {stem} {a.shape} age={age} nnz={a.X.nnz}", flush=True)

merged = ad.concat(ads, join="inner", merge="same", index_unique=None)
merged.X = merged.X.tocsr().astype("float32")
merged.obs["sample_id"] = merged.obs["sample_id"].astype("category")
merged.obs["age_month"] = merged.obs["age_month"].astype("category")
print(f"[merged] {merged.shape} nnz={merged.X.nnz} genes={merged.n_vars}")

out = os.path.join(OUT_DIR, "merged_counts.h5ad")
merged.write_h5ad(out)
print(f"[write] {out}")
print("[counts] max", float(merged.X.max()), "integer_fraction",
      float(np.mean(np.abs(merged.X.data - np.round(merged.X.data)) < 1e-6)))
print("[samples]", merged.obs["sample_id"].value_counts().to_dict())