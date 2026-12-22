#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""`annotate_matrix` 的计算子进程（TREE-WIRE W3，2026-12-06）

跨环境约定（写进 GATE_REPORT）：
  * 本脚本要 scanpy（聚类/差异基因），在 **MCP 服务进程的解释器**（training-venv）里跑；
  * 树引擎由 `run_tree.py` 自己起 **ctm_venv** 的 python 跑（`tree_query.PY` 写死在那边），
    本脚本不直接调用引擎；
  * 整卷**只跑一次**树，再逐细胞聚合成簇（W8：禁按簇多次调用，185 次冷启动 ≈22 min）。

输入：h5ad 矩阵路径（counts 或 log2CPM 皆可，按 X.max()>30 判定，与 run_tree 同规则）。
输出：JSON（逐簇树判定 + 每簇 top 基因 + 计时 + 峰值内存），由 eyekb_core 合并 KB 侧后成表。

用法：
  <mcp 解释器> tree_matrix_helper.py --matrix X.h5ad --tree-id RET-v1 --out out.json \
      [--cluster-key cluster] [--genes-per-cluster 20] [--workdir DIR] [--n-processors 8]
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import resource
import sys
import time

TREE_DIR = "/mnt/D/EyeKB/plans/tree_expand_20261203"

# 冻结的聚类参数（与 plans/tree_wire_d0_20261204/probe/01_clusters.py 完全一致）
CLUSTER_PARAMS = {"n_hvg": 2000, "n_pcs": 30, "n_neigh": 15, "resolution": 1.0,
                  "random_state": 0, "seed_note": "leiden flavor=igraph n_iterations=2 directed=False"}
MIN_CLUSTER = 50

# 没有 cluster 列时自动认的 obs 列（只认聚类列名，不拿 author/cell_type 当真值）
CLUSTER_COL_CANDIDATES = ("cluster", "clusters", "leiden", "seurat_clusters", "louvain")


def _peak_rss_mb():
    me = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    ch = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(max(me, ch) / 1024.0, 1)


def _levels(tt):
    h = tt.get("hierarchy")
    if h:
        return list(h)
    return [k for k, v in tt.items() if isinstance(v, dict) and k != "metadata"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", required=True)
    ap.add_argument("--tree-id", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cluster-key", default="")
    ap.add_argument("--genes-per-cluster", type=int, default=20)
    ap.add_argument("--skip-de", action="store_true",
                    help="只出树判定表，不算每簇 top 基因（≈省 15-20 s，KB 侧也就没有输入）")
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--n-processors", type=int, default=8)
    a = ap.parse_args()

    t0 = time.perf_counter()
    timings = {}
    os.makedirs(a.workdir, exist_ok=True)

    import anndata as ad
    import numpy as np
    import pandas as pd
    import scanpy as sc
    from scipy import sparse

    adata = ad.read_h5ad(a.matrix)
    timings["read_s"] = round(time.perf_counter() - t0, 2)

    # ---------- 聚类标签 ----------
    t = time.perf_counter()
    key = a.cluster_key or next((c for c in CLUSTER_COL_CANDIDATES if c in adata.obs.columns), "")
    X = adata.X
    mx = float(X.max()) if X.size else 0.0
    need_logn = (not a.skip_de) or (not key)
    logn = None
    if need_logn:
        logn = adata.copy()
        if mx > 30:  # 原始 counts → log 归一（与 run_tree 的判定同一条规则）
            sc.pp.normalize_total(logn, target_sum=1e4)
            sc.pp.log1p(logn)
            norm_note = "input_max>30 → normalize_total(1e4)+log1p"
        else:
            norm_note = "按 log2CPM/log 归一数据直接使用"
    else:
        norm_note = "未做归一（只出树判定表，未算差异基因）"
    if key:
        clusters = adata.obs[key].astype(str)
        cluster_source = f"obs['{key}']"
    else:
        logn.obs["cluster"] = None
        hvg = logn.copy()
        sc.pp.highly_variable_genes(hvg, n_top_genes=CLUSTER_PARAMS["n_hvg"], flavor="seurat")
        hvg = hvg[:, hvg.var["highly_variable"]].copy()
        sc.pp.scale(hvg, max_value=10)
        sc.tl.pca(hvg, n_comps=CLUSTER_PARAMS["n_pcs"], svd_solver="arpack", random_state=0)
        sc.pp.neighbors(hvg, n_neighbors=CLUSTER_PARAMS["n_neigh"], random_state=0)
        sc.tl.leiden(hvg, resolution=CLUSTER_PARAMS["resolution"], flavor="igraph",
                     n_iterations=2, directed=False, random_state=0, key_added="cluster")
        clusters = hvg.obs["cluster"].astype(str)
        cluster_source = "leiden(frozen params)"
        del hvg
    timings["cluster_s"] = round(time.perf_counter() - t, 2)

    # ---------- 逐簇差异基因（与探针同：wilcoxon / use_raw=False / 取前 N） ----------
    t = time.perf_counter()
    top_genes = {}
    if not a.skip_de:
        logn.obs["cluster"] = clusters.values
        sc.tl.rank_genes_groups(logn, groupby="cluster", method="wilcoxon",
                                n_genes=max(50, a.genes_per_cluster), use_raw=False)
        names = pd.DataFrame(logn.uns["rank_genes_groups"]["names"])
        for cl in names.columns:
            top_genes[str(cl)] = [str(x).upper() for x in names[cl].tolist()[:a.genes_per_cluster]]
    timings["de_s"] = round(time.perf_counter() - t, 2)
    n_cells = {str(k): int(v) for k, v in collections.Counter(clusters.values).items()}

    # ---------- 树：整卷一次 ----------
    if TREE_DIR not in sys.path:
        sys.path.insert(0, TREE_DIR)
    import run_tree as R
    t = time.perf_counter()
    out = R.run_tree(a.tree_id, a.matrix, workdir=os.path.join(a.workdir, "tree"),
                     tag="annotate_matrix", n_processors=a.n_processors)
    timings["tree_s"] = round(time.perf_counter() - t, 2)
    if out.get("status") != "ok":
        json.dump({"status": out.get("status"), "step": out.get("step"),
                   "detail": out.get("detail") or (out.get("stderr_tail") or "")[-800:],
                   "timings": timings}, open(a.out, "w"), ensure_ascii=False, indent=1)
        print(json.dumps({"status": out.get("status")}), file=sys.stderr)
        sys.exit(0)

    timings["tree_engine_s"] = out["timings"].get("engine_s")
    res = json.load(open(out["map_json"]))
    lv = _levels(res["taxonomy_tree"])
    maj_lv, leaf_lv = lv[0], lv[-1]
    single = (maj_lv == leaf_lv)
    per_cell = {}
    for r in res["results"]:
        per_cell[str(r.get("cell_id"))] = (str(r[leaf_lv]["assignment"]),
                                           float(r[leaf_lv]["bootstrapping_probability"]),
                                           float(r[maj_lv]["bootstrapping_probability"]))

    # ---------- 逐细胞 → 逐簇 ----------
    t = time.perf_counter()
    buckets = collections.defaultdict(list)
    # Fix 2026-12-11: `logn` is only built when DE genes or auto-clustering are
    # needed. With --skip-de plus a supplied cluster column, logn is None and the
    # previous line raised AttributeError, so annotate_matrix under its default
    # arguments (no top genes) failed for every tree. Cell order matches adata.
    cell_ids = logn.obs_names if logn is not None else adata.obs_names
    for cid, cl in zip(cell_ids, clusters.values):
        rec = per_cell.get(str(cid))
        if rec is not None:
            buckets[str(cl)].append(rec)
    rows = []
    for cl in sorted(n_cells, key=lambda s: (len(s), s)):
        recs = buckets.get(cl) or []
        if not recs:
            continue
        cnt = collections.Counter(r[0] for r in recs)
        top_n = max(cnt.values())
        tied = sorted(k for k, v in cnt.items() if v == top_n)
        if len(tied) == 1:
            vote, tie_break = tied[0], ""
        else:
            mean_p = {k: sum(r[1] for r in recs if r[0] == k) / max(1, cnt[k]) for k in tied}
            vote = sorted(tied, key=lambda k: (-mean_p[k], k))[0]
            tie_break = "mean_p_then_alpha"
        keep = [r for r in recs if r[0] == vote]
        rows.append({
            "cluster": cl, "n_cells": n_cells[cl], "n_cells_in_tree": len(recs),
            "tree_top1": vote,
            "tree_p_top1": round(sum(r[1] for r in keep) / len(keep), 6),
            "tree_off_tree_p": round(1.0 - sum(r[2] for r in recs) / len(recs), 6),
            "tree_vote_frac": round(top_n / len(recs), 4),
            "tree_tie_break": tie_break,
            "tree_leaf_layer": "absent(single-layer)" if single else leaf_lv,
            "tree_levels": lv,
            "top_genes": top_genes.get(cl, []),
        })
    timings["aggregate_s"] = round(time.perf_counter() - t, 2)
    timings["total_s"] = round(time.perf_counter() - t0, 2)

    payload = {
        "status": "ok", "tree_id": out["tree_id"], "n_cells": int(adata.n_obs),
        "n_clusters": len(rows), "cluster_source": cluster_source,
        "cluster_key": key or None, "normalization": norm_note,
        "cluster_params": CLUSTER_PARAMS if not key else None,
        "tree_result_hash": out.get("result_hash"), "tree_levels": out.get("tree_levels"),
        "leaf_layer_reported": "absent(single-layer)" if single else leaf_lv,
        "off_tree_p_def": R.OFF_TREE_P_DEF, "rng_seed": R.RNG_SEED_FROZEN,
        "min_cluster_note": f"n_cells<{MIN_CLUSTER} 的簇仍返回，但调用方可按需过滤",
        "clusters": rows, "timings": timings, "peak_rss_mb": _peak_rss_mb(),
    }
    json.dump(payload, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"status": "ok", "n_clusters": len(rows), "timings": timings}))


if __name__ == "__main__":
    main()