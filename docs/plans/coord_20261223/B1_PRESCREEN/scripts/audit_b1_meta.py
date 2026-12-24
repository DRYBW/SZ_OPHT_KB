#!/usr/bin/env python3
# B1 main-volume metadata-only audit (t_17b480bd)
# 范围（BRIEF 条件性许可）：只做输入与元数据检查 —— obs 列名 / 供者列 / 样本数≠供者数 /
# 标签层级 / counts 层 / 基因标识 / 预处理记录。不评分、不跑注释、不碰准确率。
import hashlib, json, os, sys
from collections import Counter

import h5py
import numpy as np
import pandas as pd

H5 = "/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
OUT = "/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/02_meta"
os.makedirs(OUT, exist_ok=True)

res = {}
res["file"] = H5
res["bytes"] = os.path.getsize(H5)

print("== sha256 ==", flush=True)
sha_file = os.path.join(OUT, "B1_97fc8fab.sha256.txt")
if os.path.exists(sha_file):
    res["sha256"] = open(sha_file).read().strip()
else:
    h = hashlib.sha256()
    with open(H5, "rb") as f:
        for chunk in iter(lambda: f.read(64 << 20), b""):
            h.update(chunk)
    res["sha256"] = h.hexdigest()
    open(sha_file, "w").write(res["sha256"] + "\n")
print("bytes", res["bytes"], "sha256", res["sha256"], flush=True)

# ---------- h5 structure ----------
with h5py.File(H5, "r") as f:
    root_keys = sorted(list(f.keys()))
    res["h5_root_keys"] = root_keys
    print("root keys:", root_keys, flush=True)

    def attrs_of(obj):
        return {k: (v.decode() if isinstance(v, bytes) else v) for k, v in obj.attrs.items()}

    res["h5_root_attrs"] = attrs_of(f)
    def desc_matinfo(g):
        a_ = attrs_of(g)
        if isinstance(g, h5py.Group):
            shape = a_.get("shape")
            if shape is None and "data" in g:
                shape = [int(x) for x in a_.get("shape", [])] or None
            dt = str(g["data"].dtype) if "data" in g else None
            return {"kind": "group", "subkeys": sorted(list(g.keys())), "attrs": a_, "shape": list(shape) if shape is not None else None, "dtype": dt}
        return {"kind": "dataset", "shape": [int(x) for x in g.shape], "dtype": str(g.dtype), "attrs": a_}

    if "X" in f:
        res["X"] = desc_matinfo(f["X"])
        print("X:", res["X"], flush=True)
    if "layers" in f:
        res["layers_info"] = {k: desc_matinfo(f["layers"][k]) for k in list(f["layers"].keys())}
    if "raw" in f:
        R = f["raw"]
        res["raw_keys"] = sorted(list(R.keys()))
        if "X" in R:
            res["raw_X"] = desc_matinfo(R["X"])
        if "var" in R:
            res["raw_var_keys"] = sorted(list(R["var"].keys()))
        print("raw keys:", res["raw_keys"], res.get("raw_X"), flush=True)
    if "layers" in f:
        res["layers"] = sorted(list(f["layers"].keys()))
    if "obsm" in f:
        res["obsm"] = sorted(list(f["obsm"].keys()))
    if "varm" in f:
        res["varm"] = sorted(list(f["varm"].keys()))
    if "uns" in f:
        uns_keys = sorted(list(f["uns"].keys()))
        res["uns_keys"] = uns_keys
        print("uns keys:", uns_keys, flush=True)
    if "var" in f:
        res["var_keys"] = sorted(list(f["var"].keys()))
    if "obs" in f:
        res["obs_keys_h5"] = sorted(list(f["obs"].keys()))

# ---------- anndata backed: obs only ----------
import anndata as ad

a = ad.read_h5ad(H5, backed="r")
print("n_obs", a.n_obs, "n_vars", a.n_vars, flush=True)
res["n_obs"] = int(a.n_obs)
res["n_vars"] = int(a.n_vars)
res["var_names_first5"] = [str(x) for x in list(a.var_names[:5])]
res["var_names_all_ensembl_like"] = bool(all(str(x).startswith("ENSG") for x in a.var_names[:200]))
res["obs_names_first3"] = [str(x) for x in list(a.obs_names[:3])]
res["obs_names_joinid_like"] = bool(all("-" in str(x) for x in list(a.obs_names[:50])))

obs = a.obs.copy()
print("obs shape", obs.shape, "cols", list(obs.columns), flush=True)

rows = []
for c in obs.columns:
    s = obs[c]
    nu = int(s.nunique(dropna=False))
    try:
        vc = s.value_counts(dropna=False)
        top = "; ".join(f"{str(k)[:60]}={int(v)}" for k, v in vc.head(5).items())
    except Exception:
        top = ""
    rows.append({"col": c, "dtype": str(s.dtype), "nunique": nu, "top5": top})
obs_tbl = pd.DataFrame(rows)
obs_tbl.to_csv(os.path.join(OUT, "B1_97fc8fab_obs_columns.tsv"), sep="\t", index=False)

# label / donor / sample candidates
label_like = [c for c in obs.columns if any(k in c.lower() for k in ("cell_type", "celltype", "cluster", "label", "annot", "author"))]
donor_like = [c for c in obs.columns if any(k in c.lower() for k in ("donor", "patient", "individual", "subject"))]
sample_like = [c for c in obs.columns if any(k in c.lower() for k in ("sample", "library", "batch", "lane", "library_id", "specimen"))]
res["label_like_cols"] = label_like
res["donor_like_cols"] = donor_like
res["sample_like_cols"] = sample_like
print("label_like", label_like, "donor_like", donor_like, "sample_like", sample_like, flush=True)

# categorical value tables for label cols
lab_rows = []
for c in label_like:
    s = obs[c]
    vc = s.value_counts(dropna=False)
    for k, v in vc.items():
        lab_rows.append({"col": c, "value": str(k), "n_cells": int(v), "frac": round(float(v) / len(obs), 6)})
pd.DataFrame(lab_rows).to_csv(os.path.join(OUT, "B1_97fc8fab_label_values.tsv"), sep="\t", index=False)

# donor-level table
don_rows = []
for c in donor_like:
    s = obs[c].astype(str)
    vc = s.value_counts()
    don_rows.append({"col": c, "n_unique": int(vc.size), "min_cells": int(vc.min()), "max_cells": int(vc.max()),
                     "median_cells": float(vc.median()), "total": int(vc.sum())})
    print("donor col", c, "unique", vc.size, "min", vc.min(), "max", vc.max(), flush=True)
    if c == donor_like[0]:
        dft = vc.rename("n_cells").to_frame()
        dft.index.name = "donor_id"
        dft.to_csv(os.path.join(OUT, "B1_97fc8fab_per_donor_cells.tsv"), sep="\t")
        res["donor_ids"] = sorted(vc.index.tolist())
pd.DataFrame(don_rows).to_csv(os.path.join(OUT, "B1_97fc8fab_donor_cols.tsv"), sep="\t", index=False)

# cross-tab donor x cell_type counts (structure only, no scoring)
ct_col = "cell_type" if "cell_type" in obs.columns else (label_like[0] if label_like else None)
if ct_col and donor_like:
    ct = pd.crosstab(obs[donor_like[0]].astype(str), obs[ct_col].astype(str))
    ct.to_csv(os.path.join(OUT, "B1_97fc8fab_donor_x_celltype_counts.tsv"), sep="\t")
    res["n_donors_with_cells"] = int((ct.sum(axis=1) > 0).sum())
    res["n_cell_types_crosstab"] = int(ct.shape[1])
    # how many donors per cell type (donor coverage)
    cov = (ct > 0).sum(axis=0).to_dict()
    res["donors_per_cell_type"] = {str(k): int(v) for k, v in cov.items()}

# development stage / assay / suspension per obs (if present)
for c in ("development_stage", "assay", "suspension_type", "tissue", "tissue_type", "disease", "sex", "is_primary_data", "self_reported_ethnicity"):
    if c in obs.columns:
        vc = obs[c].astype(str).value_counts()
        res[f"obs_{c}"] = {str(k): int(v) for k, v in vc.items()}

# does any obs column look like a cluster/resolution column, or author annotation?
res["obs_has_author_cell_type"] = "author_cell_type" in obs.columns
res["obs_has_cell_type_ontology_term_id"] = "cell_type_ontology_term_id" in obs.columns
res["obs_all_columns"] = list(obs.columns)

with open(os.path.join(OUT, "B1_97fc8fab_obs_detail.json"), "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

del obs
a.file.close()

# ---------- X statistics on sampled rows (backed) ----------
a = ad.read_h5ad(H5, backed="r")
X = a.X
print("X type", type(X), flush=True)
NS = min(3000, a.n_obs)
idx = np.linspace(0, a.n_obs - 1, NS).astype(int)
sub = X[idx]
try:
    sub = sub.toarray() if hasattr(sub, "toarray") else np.asarray(sub)
except Exception:
    sub = np.asarray(sub)
sub = np.asarray(sub)
mx = float(np.nanmax(sub))
nnz = sub[sub > 0]
intfrac = float(np.mean(np.abs(sub - np.round(sub)) < 1e-6))
res["X_stats_sampled_rows"] = int(NS)
res["X_max"] = mx
res["X_integer_fraction"] = intfrac
res["X_nnz_fraction_sampled"] = float((sub > 0).mean())
res["X_sum_per_row_median_sampled"] = float(np.median(sub.sum(axis=1)))
res["X_dtype_runtime"] = str(sub.dtype)
print("X max", mx, "intfrac", intfrac, "sum/row median", res["X_sum_per_row_median_sampled"], flush=True)

if hasattr(a, "layers") and len(a.layers) > 0:
    res["layers_runtime"] = list(a.layers.keys())
    for lk in list(a.layers.keys())[:3]:
        try:
            lsub = a.layers[lk][idx]
            lsub = lsub.toarray() if hasattr(lsub, "toarray") else np.asarray(lsub)
            res[f"layer_{lk}_max"] = float(np.nanmax(np.asarray(lsub)))
            arr = np.asarray(lsub)
            res[f"layer_{lk}_integer_fraction"] = float(np.mean(np.abs(arr - np.round(arr)) < 1e-6))
        except Exception as e:
            res[f"layer_{lk}_error"] = str(e)
if a.raw is not None:
    try:
        rsub = a.raw.X[idx]
        rsub = rsub.toarray() if hasattr(rsub, "toarray") else np.asarray(rsub)
        rsub = np.asarray(rsub)
        res["raw_X_max_sampled"] = float(np.nanmax(rsub))
        res["raw_X_integer_fraction"] = float(np.mean(np.abs(rsub - np.round(rsub)) < 1e-6))
        res["raw_n_vars"] = int(a.raw.shape[1])
        print("raw X max", res["raw_X_max_sampled"], "intfrac", res["raw_X_integer_fraction"], flush=True)
    except Exception as e:
        res["raw_stats_error"] = str(e)

# uns small values
for k in (res.get("uns_keys") or []):
    try:
        v = a.uns[k]
    except Exception:
        continue
    try:
        import numpy as _np
        if isinstance(v, (str, int, float, bool, _np.integer, _np.floating, _np.bool_)):
            res[f"uns[{k}]"] = str(v)[:300]
        elif isinstance(v, dict):
            res[f"uns[{k}]_keys"] = sorted([str(x) for x in v.keys()])[:20]
        elif isinstance(v, (list, tuple)):
            res[f"uns[{k}]"] = "list:" + json.dumps([str(x)[:60] for x in list(v)[:10]], ensure_ascii=False)
    except Exception:
        pass

a.file.close()

with open(os.path.join(OUT, "B1_97fc8fab_meta_summary.json"), "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2, default=str)

print("DONE")
