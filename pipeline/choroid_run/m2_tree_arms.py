#!/usr/bin/env python3
"""Independent run · tree arms on MY OWN clusters (no reuse of out/n1 clustering).

Inputs
  --counts   merged_counts.h5ad           (X = integer counts, mouse symbols)
  --clusters run1/stage_a/processed.h5ad  (obs['leiden'] = this run's clusters)
  --ortho    ortholog_human_mouse_v1.tsv
Outputs (OUT)
  subsample_counts_human.h5ad / subsample_counts_mouse.h5ad
  tree_clusters_RPE-v7.tsv     (human gene space, ortholog mapped)
  tree_clusters_M-RET-v1.tsv   (mouse gene space, native symbols)
  tree_runs.json               (result_hash + top1 per tree)
"""
from __future__ import annotations
import _paths as _P  # noqa: E402  (local path resolver)

import argparse
import collections
import csv
import json
import os
import sys

import anndata as ad
import h5py
import numpy as np
import pandas as pd
import scipy.sparse as sp

TREE_DIR = _P.TREE_DIR
PRECOMP_V7 = _P.PRECOMP_V7
CAP = 240
SEED = 20261201

sys.path.insert(0, TREE_DIR)
import run_tree as R  # noqa: E402


def read_leiden(path):
    with h5py.File(path, "r") as f:
        g = f["obs"]["leiden"]
        codes = g["codes"][:]
        cats = [x.decode() if isinstance(x, bytes) else str(x) for x in g["categories"][:]]
        cells = [x.decode() if isinstance(x, bytes) else str(x)
                 for x in (f["obs"]["_index"][:] if "_index" in f["obs"] else f["obs"]["index"][:])]
    return pd.Series([cats[c] for c in codes], index=cells, name="leiden")


def subsample(leiden, cap=CAP, seed=SEED):
    rng = np.random.default_rng(seed)
    by = collections.defaultdict(list)
    for i, c in enumerate(leiden.values):
        by[c].append(i)
    keep, per = [], {}
    for c in sorted(by, key=lambda x: int(x)):
        idx = np.sort(np.array(by[c]))
        pick = np.sort(rng.choice(idx, cap, replace=False)) if len(idx) > cap else idx
        keep.extend(pick.tolist())
        per[c] = len(pick)
    return np.sort(np.array(keep)), per


def take_counts(counts_path, idx, var_keep=None):
    a = ad.read_h5ad(counts_path, backed="r")
    var = [str(x) for x in a.var_names]
    blocks, step = [], 2000
    mat = a.layers["counts"] if "counts" in a.layers else a.X
    for s in range(0, len(idx), step):
        blocks.append(np.asarray(mat[idx[s:s + step]].todense(), dtype="float32"))
    X = sp.csr_matrix(np.vstack(blocks))
    obs = a.obs.iloc[idx].copy()
    a.file.close()
    if var_keep is not None:
        cols = [i for i, g in enumerate(var) if g in var_keep]
        X = X[:, cols]
        var = [var[i] for i in cols]
    return X, obs, var


def agg_table(out, sub, leaf_lv, tag):
    res = json.load(open(out["map_json"]))
    rows = []
    for r in res["results"]:
        rows.append({
            "assign": str(r[leaf_lv]["assignment"]),
            "p_assign": float(r[leaf_lv]["bootstrapping_probability"]),
            "p_major": float(r[leaf_lv].get("major_cluster_probability", r[leaf_lv]["bootstrapping_probability"])),
            "runner_up": str((r[leaf_lv].get("runner_up_assignment") or [""])[0]),
        })
    cells = pd.DataFrame(rows)
    n = min(len(cells), sub.n_obs)
    cells = cells.iloc[:n].reset_index(drop=True)
    cells["cluster"] = sub.obs["cluster"].values[:n]
    agg = []
    for c, g in cells.groupby("cluster", sort=False):
        vc = g["assign"].value_counts()
        top = vc.index[0]
        tg = g[g["assign"] == top]
        agg.append({
            "cluster": c,
            "n_cells_judged": int(len(g)),
            "tree_leaf_layer": leaf_lv,
            "tree_top1": top,
            "tree_p_top1": round(float(tg["p_assign"].mean()), 4),
            "tree_vote_frac": round(float(vc.iloc[0] / len(g)), 4),
            "tree_runner_up": tg["runner_up"].value_counts().index[0] if tg["runner_up"].nunique() else "",
            "tree_assign_counts": json.dumps({k: int(v) for k, v in vc.items()}, ensure_ascii=False),
        })
    df = pd.DataFrame(agg).sort_values("cluster", key=lambda s: s.astype(int))
    df.insert(0, "tree_id", tag)
    return df, cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", required=True)
    ap.add_argument("--clusters", required=True)
    ap.add_argument("--ortho", default=_P.ORTHO)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="", help="RPE-v7|M-RET-v1")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    leiden = read_leiden(a.clusters)
    keep, per = subsample(leiden)
    # Hard guard: `keep` holds row positions in the clustering object.  If the
    # counts object has a different number of rows (e.g. pre-QC merged counts vs
    # post-QC processed object) the indices still fall in range and nothing raises -
    # every sampled cell is silently the wrong one.  Refuse instead.
    _n_rows = ad.read_h5ad(a.counts, backed="r").n_obs
    if _n_rows != len(leiden):
        raise SystemExit(
            f"[fatal] --counts has {_n_rows} rows but --clusters has {len(leiden)}. "
            "The subsample index is a row position in the clustering object, so the two "
            "must be the same post-QC object. Pass run1/stage_a/processed.h5ad for both.")
    sub_obs = leiden.iloc[keep]
    print(f"[sample] clusters={len(per)} cells={len(keep)} cap={CAP} "
          f"sizes={dict(sorted(((k, int(v)) for k, v in leiden.value_counts().items()), key=lambda x: int(x[0])))}",
          flush=True)

    X, obs, var = take_counts(a.counts, keep)
    X = X.tocsr()
    print(f"[load] X={X.shape} nnz={X.nnz} max={float(X.max())}", flush=True)
    runs = {}

    # ---------- arm 1: RPE-v7 (human gene space, ortholog mapped) ----------
    if a.only in ("", "RPE-v7"):
        m2h = collections.defaultdict(set)
        with open(a.ortho) as fh:
            for r in csv.DictReader(fh, delimiter="\t"):
                m2h[r["mouse_symbol"]].add(r["human_symbol"])
        with h5py.File(PRECOMP_V7, "r") as f:
            tree_genes = set(json.loads(f["col_names"][()].decode()))
        colsum = np.asarray(X.sum(axis=0)).ravel()
        best, stats = {}, collections.Counter()
        for j, g in enumerate(var):
            cand = [h for h in m2h.get(g, ()) if h in tree_genes]
            how = "ortholog"
            if not cand and g.upper() in tree_genes:
                cand, how = [g.upper()], "case_insensitive"
            if not cand:
                stats["unmapped"] += 1
                continue
            if len(cand) > 1:
                stats["ambiguous_dropped"] += 1
                continue
            h = cand[0]
            stats[how] += 1
            if h not in best or colsum[j] > best[h][1]:
                best[h] = (g, colsum[j], how)
        cols = sorted(best)
        idx = [var.index(best[h][0]) for h in cols]
        see, ci, cc = set(), [], []
        for h, j in zip(cols, idx):
            if j in see:
                continue
            see.add(j); ci.append(j); cc.append(h)
        sub = ad.AnnData(X=X[:, ci])
        sub.obs_names = obs.index.astype(str)
        sub.var_names = cc
        sub.obs["cluster"] = sub_obs.values
        sub.obs["sample_id"] = obs["sample_id"].astype(str).values
        sub.obs["age_month"] = obs["age_month"].astype(str).values
        sub.write_h5ad(os.path.join(a.out, "subsample_counts_human.h5ad"))
        json.dump({"n_mouse_genes": len(var), "n_human_used": len(cc), "ortholog_map_src": a.ortho,
                   "stats": dict(stats), "tree_gene_space": len(tree_genes),
                   "cap_per_cluster": CAP, "seed": SEED, "per_cluster_sampled": per},
                  open(os.path.join(a.out, "gene_map_report.json"), "w"), indent=1)
        print(f"[genes] {dict(stats)} usable_human={len(cc)}", flush=True)
        out = R.run_tree("RPE-v7", sub, workdir=os.path.join(a.out, "tree_work_rpe7"),
                         n_processors=8, tag="indep_run")
        runs["RPE-v7"] = {k: out.get(k) for k in ("status", "result_hash", "n_cells", "top1", "p_top1", "step")}
        if out.get("status") == "ok":
            leaf = list(json.load(open(out["map_json"]))["taxonomy_tree"]
                        .get("hierarchy", [k for k, v in json.load(open(out["map_json"]))["taxonomy_tree"].items()
                                           if isinstance(v, dict) and k != "metadata"]))[-1]
            df, cells = agg_table(out, sub, leaf, "RPE-v7")
            df.to_csv(os.path.join(a.out, "tree_clusters_RPE-v7.tsv"), sep="\t", index=False)
            cells.to_csv(os.path.join(a.out, "tree_cells_RPE-v7.tsv"), sep="\t", index=False)
            print(df[["cluster", "n_cells_judged", "tree_top1", "tree_vote_frac"]].to_string(index=False), flush=True)
        else:
            print("[tree RPE-v7] ERROR", out.get("status"), out.get("step"), str(out.get("stderr_tail"))[-500:], flush=True)

    # ---------- arm 2: M-RET-v1 (native mouse symbols) ----------
    if a.only in ("", "M-RET-v1"):
        sub = ad.AnnData(X=X)
        sub.obs_names = obs.index.astype(str)
        sub.var_names = var
        sub.obs["cluster"] = sub_obs.values
        sub.obs["sample_id"] = obs["sample_id"].astype(str).values
        sub.obs["age_month"] = obs["age_month"].astype(str).values
        sub.write_h5ad(os.path.join(a.out, "subsample_counts_mouse.h5ad"))
        out = R.run_tree("M-RET-v1", sub, workdir=os.path.join(a.out, "tree_work_mret1"),
                         n_processors=8, tag="indep_run")
        runs["M-RET-v1"] = {k: out.get(k) for k in ("status", "result_hash", "n_cells", "top1", "p_top1", "step")}
        if out.get("status") == "ok":
            tj = json.load(open(out["map_json"]))["taxonomy_tree"]
            leaf = list(tj.get("hierarchy", [k for k, v in tj.items() if isinstance(v, dict) and k != "metadata"]))[-1]
            df, cells = agg_table(out, sub, leaf, "M-RET-v1")
            df.to_csv(os.path.join(a.out, "tree_clusters_M-RET-v1.tsv"), sep="\t", index=False)
            cells.to_csv(os.path.join(a.out, "tree_cells_M-RET-v1.tsv"), sep="\t", index=False)
            print(df[["cluster", "n_cells_judged", "tree_top1", "tree_vote_frac"]].to_string(index=False), flush=True)
        else:
            print("[tree M-RET-v1] ERROR", out.get("status"), out.get("step"), str(out.get("stderr_tail"))[-500:], flush=True)

    json.dump(runs, open(os.path.join(a.out, "tree_runs.json"), "w"), indent=1)
    print("[done]", json.dumps(runs), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())