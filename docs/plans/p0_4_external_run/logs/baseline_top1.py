#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公平 marker 基线（RUNBOOK §9；预注册 §5.6 #3）。

规则（冻结，写死）：
  输入 = 同一份 05_kb/A4_run1/stage_a/cluster_markers.csv 的每簇 rank<=10 gene 集合 G_c
  候选类集合 = 默认态 query_marker() 的类清单（10 个默认库；EYEKB_* 全 unset）
  每个类 k 的候选 marker 集 M_k（基因大写）
  n_shared(c,k) = |G_c ∩ M_k|；argmax；平票 -> 字典序最小类名；全 0 -> abstain
输出：
  07_baseline/BASELINE_TOP1.tsv  (cluster, baseline_top1, n_shared_max, n_tied, n_genes_input)
  07_baseline/CANDIDATE_SET.tsv  (class_name + n_markers + source_lib)
"""
import csv
import hashlib
import json
import os
import sys

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
CM = os.path.join(RUN, "05_kb/A4_run1/stage_a/cluster_markers.csv")
OUTD = os.path.join(RUN, "07_baseline")
TOP_N = 10

sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
import eyekb_core as EK  # noqa: E402


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build_markers():
    """按 query_marker() 同一循环建 class -> [UPPER genes]（含 library::class 冲突别名）。"""
    dbs = EK._load_marker_dbs("all")
    markers, owner, seen_upper = {}, {}, {}
    for name, path, db in dbs:
        for ct, gs in db.get("markers", {}).items():
            up = ct.upper()
            if up in seen_upper:
                alt = f"{name}::{ct}"
                markers[alt] = [g.upper() for g in gs]
                owner[alt] = str(path)
                continue
            markers[ct] = [g.upper() for g in gs]
            owner[ct] = str(path)
            seen_upper[up] = ct
    return markers, owner, dbs


def main():
    os.makedirs(OUTD, exist_ok=True)
    markers, owner, dbs = build_markers()
    inv = EK.query_marker()
    inv_classes = list(inv.get("cell_types") or [])
    assert set(inv_classes) == set(markers.keys()), "candidate set != query_marker class list"
    # CANDIDATE_SET.tsv
    with open(os.path.join(OUTD, "CANDIDATE_SET.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["class_name", "n_markers", "source_lib"])
        for c in inv_classes:
            w.writerow([c, len(markers[c]), owner[c]])

    # 读 cluster_markers.csv
    per_cl = {}
    with open(CM, newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            if float(row["rank"]) > TOP_N:
                continue
            per_cl.setdefault(row["cluster"], set()).add(row["gene"].upper())

    rows = []
    for cl in sorted(per_cl, key=int):
        G = per_cl[cl]
        scores = {c: len(G & set(markers[c])) for c in inv_classes}
        mx = max(scores.values())
        if mx == 0:
            rows.append({"cluster": cl, "baseline_top1": "abstain", "n_shared_max": 0,
                         "n_tied": len(inv_classes), "n_genes_input": len(G),
                         "tied_classes": ""})
            continue
        tied = sorted([c for c, v in scores.items() if v == mx])
        rows.append({"cluster": cl, "baseline_top1": tied[0], "n_shared_max": mx,
                     "n_tied": len(tied), "n_genes_input": len(G),
                     "tied_classes": ";".join(tied[:10])})

    op = os.path.join(OUTD, "BASELINE_TOP1.tsv")
    with open(op, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cluster", "baseline_top1", "n_shared_max", "n_tied",
                                          "n_genes_input", "tied_classes"], delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    meta = {
        "rule": "per cluster: G_c = top-10 (rank<=10) markers; for each candidate class k: n_shared = |G_c ∩ M_k|; argmax; ties -> lexicographically smallest class name; all-zero -> abstain",
        "candidate_set_n": len(inv_classes),
        "candidate_set_sha256": sha(os.path.join(OUTD, "CANDIDATE_SET.tsv")),
        "marker_libs": [{"name": n, "path": str(p), "sha256": sha(str(p))} for n, p, d in dbs],
        "cluster_markers_input": CM, "cluster_markers_sha256": sha(CM),
        "top_n": TOP_N,
        "n_clusters": len(rows), "n_abstain": sum(1 for r in rows if r["baseline_top1"] == "abstain"),
        "n_ties": sum(1 for r in rows if r["n_tied"] > 1),
    }
    json.dump(meta, open(os.path.join(OUTD, "BASELINE_META.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False, indent=1)[:1200])
    for r in rows:
        print(r["cluster"], r["baseline_top1"], r["n_shared_max"], r["n_tied"])
    print("wrote", op)


if __name__ == "__main__":
    main()
