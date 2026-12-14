#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare the engine's composition on GSE165784 with what is published for that cohort.

Why this exists
---------------
`VERIFY_GSE165784_20261214.md` left one question open: 83.1% of cells landing in
`Immune::macrophage` was checked marker-by-marker per cluster, but never compared
against any published composition for the same dataset. This script closes that
gap with two things that can be recomputed from disk:

1. composition of the engine's calls, overall and per sample;
2. detection rates of the *microglia* markers (TMEM119, P2RY12, P2RY13, GPR34,
   CX3CR1) inside the cells the engine calls macrophage, set against the same
   rates measured on MEM-v1's own macrophage and myeloid leaves.

Point 2 is the crux of the published dispute about this dataset: Hu et al.
(Diabetes 2022;71:762-773) labelled the dominant immune compartment "microglia",
and Corano Scheri & Fawzi (Diabetes 2024;73:e6-e8) reanalysed the same deposited
matrix and argued those cells are macrophages because TMEM119/P2RY12 are barely
detected. A detection table settles which side the engine agrees with, without
needing a per-cell truth set.

Reads:
  /mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/query_raw.h5ad
  /mnt/D/EyeKB/plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad
  <repo>/pipeline/choroid_tree_engine/run_tree_work/MEM-v1_cli/map.json
Writes into plans/mem_tree_20261211/composition_vs_published/.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import anndata as ad
import numpy as np

REPO = Path("/home/ubuntu/EYEKB_REPO")
W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
OUT = W / "composition_vs_published"
QUERY = Path("/mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/query_raw.h5ad")
REF = W / "ref_MEM-v1_counts.h5ad"
MAP = REPO / "pipeline/choroid_tree_engine/run_tree_work/MEM-v1_cli/map.json"

MICROGLIA = ["TMEM119", "P2RY12", "P2RY13", "GPR34", "CX3CR1"]
MACROPHAGE = ["CD68", "CD163", "MSR1", "MRC1", "C1QA", "CD14"]
MARKERS = MICROGLIA + MACROPHAGE


def det_rates(adata, genes, rows=None):
    """Fraction of the selected cells with counts > 0, per gene."""
    var = list(map(str, adata.var_names))
    vindex = {g: i for i, g in enumerate(var)}
    out = {}
    X = adata.X
    idx = np.arange(adata.n_obs) if rows is None else np.asarray(rows, dtype=int)
    for g in genes:
        if g not in vindex:
            out[g] = None
            continue
        col = X[idx, vindex[g]]
        arr = col.toarray().ravel() if hasattr(col, "toarray") else np.asarray(col).ravel()
        out[g] = float((arr > 0).mean())
    return out


def co_detect(adata, genes, rows):
    """Fraction of cells in which *all* listed genes are detected."""
    var = list(map(str, adata.var_names))
    vindex = {g: i for i, g in enumerate(var)}
    keep = [g for g in genes if g in vindex]
    if not keep:
        return None
    X = adata.X
    idx = np.asarray(rows, dtype=int)
    allpos = np.ones(len(idx), dtype=bool)
    for g in keep:
        col = X[idx, vindex[g]]
        arr = col.toarray().ravel() if hasattr(col, "toarray") else np.asarray(col).ravel()
        allpos &= arr > 0
    return float(allpos.mean())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    q = ad.read_h5ad(QUERY)
    samples = list(map(str, q.obs["sample"]))
    disease = list(map(str, q.obs["disease"]))
    leiden = list(map(str, q.obs["leiden"]))
    obs_ids = list(map(str, q.obs_names))
    row_of = {c: i for i, c in enumerate(obs_ids)}

    res = json.load(open(MAP))["results"]
    engine = {str(r["cell_id"]): r["cell_type"]["assignment"] for r in res}
    missing = [c for c in engine if c not in row_of]
    if missing:
        raise SystemExit(f"{len(missing)} map cell_ids absent from the query object")

    leaves = [engine.get(c, "UNMAPPED") for c in obs_ids]
    n = len(leaves)

    # ---- composition, overall and per sample -------------------------------
    overall = Counter(leaves)
    per_sample = defaultdict(Counter)
    for smp, lf in zip(samples, leaves):
        per_sample[smp][lf] += 1

    order = [k for k, _ in overall.most_common()]
    with open(OUT / "COMPOSITION_BY_SAMPLE.tsv", "w") as fh:
        fh.write("leaf\tn_total\tpct_total\t" + "\t".join(sorted(per_sample)) + "\n")
        for lf in order:
            row = [lf, str(overall[lf]), f"{100*overall[lf]/n:.2f}"]
            row += [str(per_sample[s][lf]) for s in sorted(per_sample)]
            fh.write("\t".join(row) + "\n")

    # ---- same composition, stratified by disease (PDR vs control) ----------
    # The single control sample contributes 29% of all cells and is itself 95%
    # macrophage, so the all-cell figure is not the figure to compare with
    # published PDR membrane compositions.
    by_dis = defaultdict(Counter)
    for smp, ds, lf in zip(samples, disease, leaves):
        by_dis[ds][lf] += 1
    tot_dis = {d: sum(c.values()) for d, c in by_dis.items()}
    with open(OUT / "COMPOSITION_BY_DISEASE.tsv", "w") as fh:
        fh.write("leaf\tn_all\tpct_all\tn_PDR\tpct_PDR\tn_control\tpct_control\n")
        for lf in order:
            fh.write("\t".join([
                lf, str(overall[lf]), f"{100*overall[lf]/n:.2f}",
                str(by_dis["PDR"][lf]), f"{100*by_dis['PDR'][lf]/tot_dis['PDR']:.2f}",
                str(by_dis["RRD_control"][lf]),
                f"{100*by_dis['RRD_control'][lf]/tot_dis['RRD_control']:.2f}",
            ]) + "\n")

    # published set of coarse categories, so the comparison is like for like
    GROUPS = {
        "myeloid (macrophage+myeloid mixed)": ["Immune::macrophage", "Immune::myeloid (mixed)"],
        "stromal (myofibroblast+activated fibroblast)": ["Stromal::myofibroblast",
                                                        "Stromal::activated fibroblast"],
        "endothelial": ["Vascular::endothelial cell"],
        "pericyte": ["Mural::pericyte"],
        "T cell": ["Immune::T cell"],
        "dendritic cell": ["Immune::dendritic cell"],
        "B/NK": ["Immune::B cell", "Immune::NK cell"],
    }
    grouped = {}
    for gname, mem in GROUPS.items():
        grouped[gname] = {
            "all": 100 * sum(overall[m] for m in mem) / n,
            "PDR_only": 100 * sum(by_dis["PDR"][m] for m in mem) / tot_dis["PDR"],
        }

    # ---- microglia vs macrophage marker detection --------------------------
    macro_rows = [row_of[c] for c, lf in zip(obs_ids, leaves) if lf == "Immune::macrophage"]
    myeloid_rows = [row_of[c] for c, lf in zip(obs_ids, leaves) if lf == "Immune::myeloid (mixed)"]
    qry = {
        "engine_macrophage (GSE165784)": det_rates(q, MARKERS, macro_rows),
        "engine_myeloid_mixed (GSE165784)": det_rates(q, MARKERS, myeloid_rows),
        "all_cells (GSE165784)": det_rates(q, MARKERS),
    }

    r = ad.read_h5ad(REF)
    ref_leaf = list(map(str, r.obs["leaf"]))
    ridx_macro = [i for i, lf in enumerate(ref_leaf) if lf == "Immune::macrophage"]
    ridx_mye = [i for i, lf in enumerate(ref_leaf) if lf == "Immune::myeloid (mixed)"]
    ref = {
        "MEM-v1 macrophage leaf": det_rates(r, MARKERS, ridx_macro),
        "MEM-v1 myeloid (mixed) leaf": det_rates(r, MARKERS, ridx_mye),
    }

    with open(OUT / "MICROGLIA_VS_MACROPHAGE_MARKERS.tsv", "w") as fh:
        fh.write("gene\tpanel\t" + "\t".join(list(qry) + list(ref)) + "\n")
        for g in MARKERS:
            panel = "microglia" if g in MICROGLIA else "macrophage"
            vals = [f"{qry[k][g]*100:.1f}" if qry[k][g] is not None else "NA" for k in qry]
            vals += [f"{ref[k][g]*100:.1f}" if ref[k][g] is not None else "NA" for k in ref]
            fh.write("\t".join([g, panel] + vals) + "\n")

    # ---- RRD sample share inside the macrophage leaf -----------------------
    rrd_macro = sum(1 for s, lf in zip(samples, leaves)
                    if lf == "Immune::macrophage" and disease[samples.index(s)] == "RRD_control")

    result = {
        "cohort": "GSE165784",
        "cells": n,
        "samples": dict(Counter(samples)),
        "engine_overall": dict(overall.most_common()),
        "grouped_pct": grouped,
        "engine_per_sample": {s: dict(c.most_common()) for s, c in per_sample.items()},
        "marker_detection_pct": {"query": qry, "reference": ref},
        "co_detection_TMEM119_and_P2RY12": {
            "engine_macrophage_GSE165784": co_detect(q, ["TMEM119", "P2RY12"], macro_rows),
            "MEM-v1_macrophage_leaf": co_detect(r, ["TMEM119", "P2RY12"], ridx_macro),
            "MEM-v1_myeloid_mixed_leaf": co_detect(r, ["TMEM119", "P2RY12"], ridx_mye),
        },
        "note_sample_naming": (
            "obs['sample'] carries 'RRD-ERM1' with disease 'RRD_control', matching the deposited "
            "matrix file name GSM5049904_RRD-ERM1_matrix.tsv.gz; the GEO series page titles the "
            "same sample 'PVR-FM'. Both denote a non-diabetic fibrotic membrane used as control. "
            "The label is left as deposited; it is not resolved here."
        ),
    }
    json.dump(result, open(OUT / "COMPOSITION_VS_PUBLISHED.json", "w"), indent=1)

    print(f"[cells] {n}")
    for lf, ct in overall.most_common(6):
        print(f"  {lf:44s} {ct:6d}  {100*ct/n:5.2f}%")
    print("\n[markers] detection % (query vs reference)")
    hdr = ["gene"] + list(qry) + list(ref)
    print("  " + " | ".join(h[:26] for h in hdr))
    for g in MARKERS:
        vals = [f"{qry[k][g]*100:5.1f}" for k in qry] + [f"{ref[k][g]*100:5.1f}" for k in ref]
        print(f"  {g:10s} " + " | ".join(f"{v:>26s}" for v in vals))
    print("\n[co-detect TMEM119+P2RY12]",
          {k: (f"{v*100:.2f}%" if v is not None else None)
           for k, v in result["co_detection_TMEM119_and_P2RY12"].items()})
    print(f"\n[written] {OUT}")
    print("\n[grouped] % of cells, all vs PDR-only")
    for gname, v in grouped.items():
        print(f"  {gname:48s} all={v['all']:6.2f}  PDR={v['PDR_only']:6.2f}")


if __name__ == "__main__":
    main()