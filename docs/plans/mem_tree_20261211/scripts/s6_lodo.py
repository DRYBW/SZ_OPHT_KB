#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 6: leave-one-donor-out (LODO) evaluation.

Per fold: drop all cells of one donor from the reference object -> rebuild
precomp/refmarkers -> annotate that donor's cells with the same engine ->
compare against the seed leaf labels used when the tree was built.

This is a **self-consistency rate**, not an accuracy figure. The leaf labels
already come from our own adjudication; holding out a donor only cuts the
cell-level leak of "the same cells serve as both reference and answer", it does
not break the label circularity. Reports always say "self-consistency rate".

Protocol (pre-registered, not adjusted after seeing results):
  * per cell, take the engine's cell_type-level assignment and compare with the seed leaf;
  * only leaves still present in that fold's reference count (if a leaf's cells
    all come from the held-out donor, that leaf sits out of the fold);
  * report macro (each leaf equal weight) and micro (cell weighted) separately,
    never merged into one number.
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import anndata as ad
import scipy.sparse as sp

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
REF = W / "ref_MEM-v1_counts.h5ad"
PY_CTM = "/mnt/D/EyeKB/envs/ctm_venv/bin/python"
PY_RUN = "/home/ubuntu/.conda/envs/pipeline_env/bin/python"
ENGINE = "/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine/run_tree.py"
TMPROOT = Path("/tmp/mem_lodo")


def run(cmd, log, env=None):
    with open(log, "w") as fh:
        fh.write("$ " + " ".join(cmd) + "\n")
        fh.flush()
        r = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, text=True, env=env)
    tail = open(log, errors="replace").read().strip().splitlines()[-3:]
    return r.returncode, " | ".join(tail)[:300]


def build_fold(ref, donor, tag):
    d = TMPROOT / tag
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    tr = ref[ref.obs["donor"].astype(str) != donor].copy()
    tr.X = sp.csr_matrix(tr.X)
    refp = d / f"ref_{tag}.h5ad"
    tr.write_h5ad(refp)
    pc = d / f"precomp_{tag}.h5"
    mk = d / f"refmarkers_{tag}"
    rc1, t1 = run([PY_CTM, "-m", "cell_type_mapper.cli.precompute_stats_scrattch",
                   "--hierarchy", '["lineage","cell_type"]', "--h5ad_path", str(refp),
                   "--normalization", "log2CPM", "--output_path", str(pc),
                   "--n_processors", "12", "--clobber", "True"], d / "log_pc.txt")
    rc2, t2 = run([PY_CTM, "-m", "cell_type_mapper.cli.reference_markers",
                   "--precomputed_path_list", json.dumps([str(pc)]),
                   "--output_dir", str(mk), "--n_processors", "12", "--clobber", "True"],
                  d / "log_mk.txt")
    # throwaway registry containing only this fold's tree
    tid = f"MEM-LODO-{tag}"
    row = {"tree_id": tid, "tissue": "membrane_reference_only", "species": "human",
           "stage": "adult(pathological)", "n_ref_cells": str(tr.n_obs), "n_leaf": str(tr.obs["leaf"].nunique()),
           "n_major": "6", "counting_mode": "log2CPM", "split_type": "none",
           "ref_source": str(refp), "scope_key": "membrane_reference_only",
           "status": "EXPERIMENT", "hierarchy_depth": "2"}
    tsv = d / "TREE_REGISTRY.tsv"
    pd.DataFrame([row]).to_csv(tsv, sep="\t", index=False)
    js = d / "TREE_REGISTRY.json"
    js.write_text(json.dumps({tid: {"precomp": {"file": str(pc),
                                                "hierarchy": ["lineage", "cell_type"],
                                                "leaf_names": sorted(map(str, tr.obs["leaf"].unique())),
                                                "normalization": "log2CPM"}}}, ensure_ascii=False), encoding="utf-8")
    idx = d / "refmarkers_index.json"
    idx.write_text(json.dumps({tid: str(mk)}), encoding="utf-8")
    return dict(dir=d, tid=tid, tsv=tsv, js=js, idx=idx, n_ref=int(tr.n_obs),
                rc=(rc1, rc2), tail=(t1, t2), leaves_excluded=sorted(
                    set(map(str, ref.obs["leaf"].unique())) - set(map(str, tr.obs["leaf"].unique()))))


def main() -> int:
    ref = ad.read_h5ad(REF)
    donors = sorted(set(map(str, ref.obs["donor"].unique())))
    print("donors:", donors, flush=True)
    rows, per_leaf_rows = [], []
    TMPROOT.mkdir(parents=True, exist_ok=True)

    for i, donor in enumerate(donors):
        tag = f"d{i}_{donor.replace('-', '')}"
        f = build_fold(ref, donor, tag)
        print(f"[{donor}] ref={f['n_ref']} rc={f['rc']} excluded_leaves={f['leaves_excluded']}", flush=True)
        if f["rc"][0] or f["rc"][1]:
            print("  FAIL precompute:", f["tail"], flush=True)
            return 2

        q = ref[ref.obs["donor"].astype(str) == donor].copy()
        q.X = sp.csr_matrix(q.X)
        qp = f["dir"] / f"qry_{tag}.h5ad"
        q.write_h5ad(qp)
        outp = f["dir"] / "call.json"
        env = dict(os.environ, EYEKB_TREE_HOME=str(W),
                   EYEKB_TREE_PYTHON=PY_CTM,
                   EYEKB_TREE_REGISTRY_TSV=str(f["tsv"]), EYEKB_TREE_REGISTRY_JSON=str(f["js"]),
                   EYEKB_REFMARKERS_INDEX=str(f["idx"]))
        rc, tail = run([PY_RUN, ENGINE, "--tree-id", f["tid"], "--adata", str(qp),
                        "--out", str(outp)], f["dir"] / "log_engine.txt", env=env)
        if rc or not outp.exists():
            print("  FAIL engine:", tail, flush=True)
            return 2
        call = json.load(open(outp))
        mp = call.get("map_json")
        if not mp or not os.path.isfile(mp):
            print("  FAIL: map.json missing", flush=True)
            return 2

        res = json.load(open(mp))["results"]
        assert len(res) == q.n_obs, (len(res), q.n_obs)
        got = [r["cell_type"]["assignment"] for r in res]
        want = list(map(str, q.obs["cell_type"].values))
        ok = np.array([g == w for g, w in zip(got, want)])
        df = pd.DataFrame({"leaf": want, "got": got, "ok": ok, "donor": donor})
        rows.append({"donor": donor, "n_cells": int(len(ok)),
                     "micro_agreement": round(float(ok.mean()), 4),
                     "leaves_in_fold": df.leaf.nunique()})
        for leaf, sub in df.groupby("leaf"):
            per_leaf_rows.append({"donor": donor, "leaf": leaf, "n": len(sub),
                                  "agreement": round(float(sub.ok.mean()), 4),
                                  "top_confusion": (sub[~sub.ok]["got"].value_counts().index[0]
                                                    if (~sub.ok).any() else "")})
        print(f"  micro_agreement={ok.mean():.4f} (n={len(ok)})", flush=True)

    dfr = pd.DataFrame(rows)
    dfl = pd.DataFrame(per_leaf_rows)
    dfr.to_csv(W / "LODO_by_donor.tsv", sep="\t", index=False)
    dfl.to_csv(W / "LODO_by_leaf.tsv", sep="\t", index=False)

    macro = dfr.micro_agreement.mean()
    # donor-equal-weight macro (compute each fold's macro first, then average)
    fold_macro = [dfl[dfl.donor == d].agreement.mean() for d in dfr.donor]
    summary = {
        "what_this_is": "self-consistency rate (seed labels of the same cells vs engine calls against a leave-one-donor-out reference); not an accuracy figure",
        "n_donors": len(donors), "donors": donors,
        "micro_cell_weighted": round(float((dfr.micro_agreement * dfr.n_cells).sum() / dfr.n_cells.sum()), 4),
        "macro_fold_then_leaf": round(float(np.mean(fold_macro)), 4),
        "per_donor": dfr.to_dict("records"),
    }
    (W / "LODO_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n=== LODO ===")
    print(dfr.to_string(index=False))
    print(json.dumps({k: v for k, v in summary.items() if k != "per_donor"}, ensure_ascii=False, indent=1))
    print("\n=== per leaf (pooled across folds) ===")
    g = dfl.groupby("leaf").apply(lambda s: pd.Series({
        "n_folds": len(s), "cells": int(s.n.sum()),
        "micro": round(float((s.agreement * s.n).sum() / s.n.sum()), 4),
        "min_fold": round(float(s.agreement.min()), 4)}), include_groups=False)
    print(g.sort_values("micro").to_string())
    g.to_csv(W / "LODO_by_leaf_summary.tsv", sep="\t")
    return 0


if __name__ == "__main__":
    sys.exit(main())