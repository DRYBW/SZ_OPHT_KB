#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""N_FROZEN.json（预注册 §5.2）：N = 冻结 pipeline 默认参数下剥标签自聚类得到的 Leiden 簇数。

来源：05_kb/A4_run1/stage_a/cluster_sizes.csv + processed.h5ad。
写死之后不改。
"""
import hashlib
import json
import os

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
CSV = os.path.join(RUN, "05_kb/A4_run1/stage_a/cluster_sizes.csv")
PROC = os.path.join(RUN, "05_kb/A4_run1/stage_a/processed.h5ad")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


rows = [l.strip().split(",") for l in open(CSV).read().splitlines()[1:] if l.strip()]
sizes = {r[0]: int(r[1]) for r in rows}
out = {
    "N_clusters": len(sizes),
    "n_cells_qc": int(sum(sizes.values())),
    "cluster_sizes_csv": CSV,
    "cluster_sizes_sha256": sha(CSV),
    "processed_h5ad": PROC,
    "processed_sha256": sha(PROC),
    "cluster_sizes": sizes,
    "frozen_params": {"resolution": 1.0, "min_genes": 200, "max_pct_mt": 20.0,
                      "seed": 20260929, "top_genes_n": 10, "llm_assist": False},
    "note": "N = Leiden cluster count from run_pipeline default (zero-LLM) path; frozen before scoring",
}
p = os.path.join(RUN, "08_score/N_FROZEN.json")
os.makedirs(os.path.dirname(p), exist_ok=True)
json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
