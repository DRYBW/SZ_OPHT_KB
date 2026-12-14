#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Apply the anchor layer to GSE165784 — a cohort that was NOT used to build MEM-v1.

Why this cohort and not GSE245561: MEM-v1's reference object is built from
GSE245561 (4 donors) and GSE294329 (5 donors). GSE245561 is therefore inside the
reference and cannot serve as a hold-out. GSE165784 (10,067 cells, 6 samples,
5 PDR + 1 RRD control) is absent from the reference object, so it is the only
independent surface on disk.

What this can and cannot report
-------------------------------
There is no author-level per-cell annotation for GSE165784 in this repository, so
nothing here is an accuracy figure. What is reported is behaviour on unseen tissue:
how the engine distributes cells, how many the anchor layer overrules, where those
cells go, and whether the moves are concentrated in particular clusters (a
cluster-level problem) or spread thin (cell-level noise).

Reads:
  /mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/query_raw.h5ad
  <repo>/pipeline/choroid_tree_engine/run_tree_work/MEM-v1_cli/map.json
Writes into plans/mem_tree_20261211/verify_gse165784/.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import anndata as ad
import numpy as np

REPO = Path("/home/ubuntu/EYEKB_REPO")
sys.path.insert(0, str(REPO / "pipeline" / "choroid_tree_engine"))
from anchor_layer import ANCHORS, apply_layer, classify, demote_weak_clusters, summarize  # noqa: E402

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
OUT = W / "verify_gse165784"
QUERY = Path("/mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/query_raw.h5ad")
MAP = REPO / "pipeline/choroid_tree_engine/run_tree_work/MEM-v1_cli/map.json"

# union of every gene named in the frozen anchor table
GENES = sorted({g for a in ANCHORS.values() for g in a["pos"] + a["neg"]})


def detection_matrix(adata, genes):
    var = list(map(str, adata.var_names))
    vindex = {g: i for i, g in enumerate(var)}
    missing = [g for g in genes if g not in vindex]
    cols = [vindex[g] for g in genes if g in vindex]
    present = [g for g in genes if g in vindex]
    X = adata.X
    det = np.zeros((adata.n_obs, len(cols)), dtype=np.int8)
    for j, col in enumerate(cols):
        colvals = X[:, col]
        arr = colvals.toarray().ravel() if hasattr(colvals, "toarray") else np.asarray(colvals).ravel()
        det[:, j] = (arr > 0).astype(np.int8)
    return det, present, missing


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = ad.read_h5ad(QUERY)
    obs_ids = list(map(str, a.obs_names))
    det, genes, missing = detection_matrix(a, GENES)
    row_of = {c: i for i, c in enumerate(obs_ids)}
    print(f"[data] {a.n_obs} cells x {a.n_vars} genes; anchor genes present={len(genes)}"
          f" missing={missing}", flush=True)

    res = json.load(open(MAP))["results"]
    engine = {str(r["cell_id"]): r["cell_type"]["assignment"] for r in res}
    miss = [c for c in engine if c not in row_of]
    if miss:
        raise SystemExit(f"{len(miss)} map cell_ids not in the query object, e.g. {miss[:3]}")

    new, moves, silent = apply_layer(engine, det, genes, row_of)
    s = summarize(moves)

    # cluster-level guard (the cell-level pass cannot see a whole weak cluster)
    leiden_all = list(map(str, a.obs["leiden"]))
    cluster_of = {c: leiden_all[i] for i, c in enumerate(obs_ids)}
    new2, demotions = demote_weak_clusters(new, det, genes, row_of, cluster_of)
    n_demoted = sum(d["n_cells"] for d in demotions)

    # engine distribution
    eng_dist = Counter(engine.values())
    new_dist = Counter(new2.values())

    # where do the moved cells sit in the unsupervised clusters and samples?
    leiden = list(map(str, a.obs["leiden"]))
    sample = list(map(str, a.obs["sample"]))
    by_cluster = defaultdict(Counter)
    for m in moves:
        i = row_of[m["cell_id"]]
        by_cluster[leiden[i]][f"{m['engine']} -> {m['layer']}"] += 1
    by_sample = defaultdict(Counter)
    for m in moves:
        i = row_of[m["cell_id"]]
        by_sample[sample[i]][f"{m['engine']} -> {m['layer']}"] += 1

    # anchor evidence carried by each moved group
    groups = defaultdict(list)
    for m in moves:
        groups[(m["engine"], m["layer"])].append(row_of[m["cell_id"]])
    evidence = []
    for (e, l), idxs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        idx = np.array(idxs)
        a_e = ANCHORS.get(e, {})
        a_l = ANCHORS.get(l, {})
        evidence.append({
            "engine": e, "layer": l, "n": int(len(idx)),
            "engine_leaf_pos_rate": {g: round(float(det[idx, genes.index(g)].mean()), 3)
                                    for g in a_e.get("pos", [])},
            "engine_leaf_neg_rate": {g: round(float(det[idx, genes.index(g)].mean()), 3)
                                    for g in a_e.get("neg", [])},
            "layer_leaf_pos_rate": {g: round(float(det[idx, genes.index(g)].mean()), 3)
                                   for g in a_l.get("pos", [])},
        })

    out = {
        "what_this_is": (
            "behaviour of the MEM-v1 tree with and without the anchor layer on GSE165784, "
            "a cohort absent from the reference object; not an accuracy figure because "
            "no author-level per-cell annotation exists for this cohort here"
        ),
        "cohort": {"cells": int(a.n_obs), "samples": sorted(set(sample)),
                   "clusters": len(set(leiden))},
        "reference_contains_this_cohort": False,
        "anchor_genes_present": genes,
        "anchor_genes_missing": missing,
        "engine_leaf_distribution": dict(eng_dist.most_common()),
        "layer_leaf_distribution": dict(new_dist.most_common()),
        "n_engine_calls_overruled": s["n_moved"],
        "overrule_share_pct": round(100.0 * s["n_moved"] / len(engine), 2),
        "n_cells_demoted_by_cluster_rule": n_demoted,
        "cluster_demotion_share_pct": round(100.0 * n_demoted / len(engine), 2),
        "total_cells_changed": s["n_moved"] + n_demoted,
        "total_changed_share_pct": round(100.0 * (s["n_moved"] + n_demoted) / len(engine), 2),
        "cluster_demotions": demotions,
        "n_cells_left_silent": silent,
        "silent_share_pct": round(100.0 * silent / len(engine), 2),
        "by_move": s["by_move"],
        "into_sinks": s["into_sinks"],
        "moved_by_leiden_cluster": {k: dict(v) for k, v in
                                    sorted(by_cluster.items(), key=lambda kv: -sum(kv[1].values()))},
        "moved_by_sample": {k: dict(v) for k, v in
                            sorted(by_sample.items(), key=lambda kv: -sum(kv[1].values()))},
        "anchor_evidence_per_move": evidence,
    }
    (OUT / "VERIFY_GSE165784.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    with open(OUT / "VERIFY_GSE165784_MOVES.tsv", "w") as fh:
        fh.write("cell_id\tsample\tleiden\tengine\tlayer\treason\n")
        for m in moves:
            i = row_of[m["cell_id"]]
            fh.write(f"{m['cell_id']}\t{sample[i]}\t{leiden[i]}\t{m['engine']}"
                     f"\t{m['layer']}\t{m['reason']}\n")

    print(json.dumps({k: out[k] for k in [
        "cohort", "n_engine_calls_overruled", "overrule_share_pct",
        "n_cells_demoted_by_cluster_rule", "total_changed_share_pct",
        "n_cells_left_silent", "silent_share_pct", "by_move", "into_sinks"]}, indent=1))
    print("\n[cluster demotions]")
    for d in demotions:
        print(f"  cluster {d['cluster']}: {d['n_cells']} cells, {d['leaf']} -> {d['to']}, "
              f"observed mean {d['observed_mean']} vs bar {d['bar_mean']} "
              f"({d['observed_pos_rate']}; below on {d['below_bar_on']})")
    print("\n[engine distribution]")
    for k, v in eng_dist.most_common():
        print(f"  {v:6d}  {k}")
    print("\n[top clusters by moves]")
    for k, v in list(out["moved_by_leiden_cluster"].items())[:6]:
        print(f"  cluster {k}: {dict(v)}")


if __name__ == "__main__":
    main()