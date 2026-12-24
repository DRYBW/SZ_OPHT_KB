#!/usr/bin/env python3
# B1 metadata structure checks (part 2): samples vs donors, cluster x author_cell_type,
# var columns / feature types / raw-var alignment, raw counts distribution.
import json, os
import numpy as np
import pandas as pd
import anndata as ad

H5 = "/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
OUT = "/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/02_meta"

a = ad.read_h5ad(H5, backed="r")
obs = a.obs
res = {}

# 1) samples vs donors
sd = obs.groupby(["sample", "donor_id"], observed=True).size().reset_index(name="n_cells")
sd.to_csv(os.path.join(OUT, "B1_97fc8fab_sample_to_donor.tsv"), sep="\t", index=False)
res["n_sample"] = int(obs["sample"].nunique())
res["n_donor"] = int(obs["donor_id"].nunique())
res["n_sample_donor_pairs"] = int(len(sd))
res["donors_with_multiple_samples"] = int((sd.groupby("donor_id").size() > 1).sum())
res["donors_with_multiple_samples_list"] = sd.groupby("donor_id").size()[lambda s: s > 1].to_dict()
res["samples_with_multiple_donors"] = int((sd.groupby("sample").size() > 1).sum())

# 2) cluster x author_cell_type
ct = pd.crosstab(obs["cluster"], obs["author_cell_type"])
ct.to_csv(os.path.join(OUT, "B1_97fc8fab_cluster_x_author_cell_type.tsv"), sep="\t")
maj = ct.idxmax(axis=1)
pur = (ct.max(axis=1) / ct.sum(axis=1)).round(4)
cl_tbl = pd.DataFrame({"cluster": ct.index, "n_cells": ct.sum(axis=1).values, "majority_author_cell_type": maj.values, "purity": pur.values})
cl_tbl["n_classes_present"] = (ct > 0).sum(axis=1).values
cl_tbl.to_csv(os.path.join(OUT, "B1_97fc8fab_cluster_majority.tsv"), sep="\t", index=False)
res["n_clusters"] = int(ct.shape[0])
res["clusters_per_author_class"] = ct.gt(0).sum(axis=0).to_dict()
res["clusters_purity_ge_0.8"] = int((pur >= 0.8).sum())
res["clusters_purity_lt_0.8"] = int((pur < 0.8).sum())

# 3) author_cell_type <-> cell_type 1:1 check
m = pd.crosstab(obs["author_cell_type"], obs["cell_type"])
m.to_csv(os.path.join(OUT, "B1_97fc8fab_author_x_cxg_celltype.tsv"), sep="\t")
res["author_vs_cxg_celltype_is_1to1"] = bool((m > 0).sum(axis=1).max() == 1 and (m > 0).sum(axis=0).max() == 1)

# 4) retina_region x cell_type
rr = pd.crosstab(obs["retina_region"], obs["cell_type"])
rr.to_csv(os.path.join(OUT, "B1_97fc8fab_retina_region_x_celltype.tsv"), sep="\t")
res["retina_region_counts"] = obs["retina_region"].astype(str).value_counts().to_dict()

# 5) var columns / feature types
v = a.var.copy()
res["var_columns"] = list(v.columns)
ft = v["feature_type"].astype(str).value_counts().to_dict() if "feature_type" in v.columns else None
res["var_feature_type_counts"] = ft
if "feature_biotype" in v.columns:
    res["var_feature_biotype_counts"] = v["feature_biotype"].astype(str).value_counts().to_dict()
if "feature_is_filtered" in v.columns:
    res["var_feature_is_filtered_counts"] = v["feature_is_filtered"].astype(str).value_counts().to_dict()
res["var_gene_symbols_first10"] = [str(x) for x in list(v["gene_symbols"][:10])] if "gene_symbols" in v.columns else None
res["var_gene_ids_first5"] = [str(x) for x in list(v["gene_ids"][:5])] if "gene_ids" in v.columns else None
res["var_index_equals_gene_ids"] = bool("gene_ids" in v.columns and all(str(x) == str(y) for x, y in zip(v.index[:2000], v["gene_ids"][:2000])))
res["var_feature_name_first5"] = [str(x) for x in list(v["feature_name"][:5])] if "feature_name" in v.columns else None

# raw var alignment
if a.raw is not None:
    rv = a.raw.var
    res["raw_var_equal_var_index"] = bool(list(map(str, rv.index[:2000])) == list(map(str, v.index[:2000])))
    res["raw_var_shape"] = list(rv.shape)

# 6) raw counts distribution (sampled rows)
NS = 2000
idx = np.linspace(0, a.n_obs - 1, NS).astype(int)
if a.raw is not None:
    r = a.raw.X[idx]
    r = r.toarray() if hasattr(r, "toarray") else np.asarray(r)
    r = np.asarray(r)
    res["raw_rows_total_counts_median"] = float(np.median(r.sum(axis=1)))
    res["raw_rows_total_counts_min"] = float(r.sum(axis=1).min())
    res["raw_rows_total_counts_max"] = float(r.sum(axis=1).max())
    res["raw_rows_genes_detected_median"] = float(np.median((r > 0).sum(axis=1)))
    res["raw_rows_zero_fraction"] = float((r == 0).mean())
    res["raw_max"] = float(r.max())
    res["raw_is_integer"] = bool(np.all(r == np.round(r)))
    res["raw_min_nonzero"] = float(r[r > 0].min()) if (r > 0).any() else None

X = a.X[idx]
X = X.toarray() if hasattr(X, "toarray") else np.asarray(X)
X = np.asarray(X)
res["X_rows_max"] = float(X.max())
res["X_rows_nonzero_min_lt1_fraction"] = float(((X > 0) & (X < 1)).mean())
res["X_is_log1p_of_raw_check"] = None
# check: is X == log1p(raw normalized to 1e4)? do a rough check on one row
if a.raw is not None:
    try:
        r0 = np.asarray(r[0]).ravel()
        x0 = np.asarray(X[0]).ravel()
        s = r0.sum()
        cand = np.log1p(r0 / s * 1e4)
        res["X_vs_log1p_cp10k_maxabs"] = float(np.max(np.abs(cand - x0)))
    except Exception as e:
        res["X_vs_log1p_err"] = str(e)

# 7) per-donor counts by cell type (donor coverage per class) - donors with >= N cells per class
if "cell_type" in obs.columns:
    dt = pd.crosstab(obs["donor_id"], obs["cell_type"])
    dt.to_csv(os.path.join(OUT, "B1_97fc8fab_donor_x_celltype_counts.tsv"), sep="\t")
    res["donors_per_class_ge100cells"] = {str(c): int((dt[c] >= 100).sum()) for c in dt.columns}
    res["donors_per_class_ge10cells"] = {str(c): int((dt[c] >= 10).sum()) for c in dt.columns}

a.file.close()
with open(os.path.join(OUT, "B1_97fc8fab_struct_checks.json"), "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)
print(json.dumps(res, ensure_ascii=False, indent=2, default=str)[:6000])
