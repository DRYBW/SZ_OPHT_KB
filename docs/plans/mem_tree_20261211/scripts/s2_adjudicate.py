#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 2: lay out per-cluster evidence for both membrane cohorts so the
leaves can be adjudicated by hand.

Writes marker_evidence.tsv: one row per (dataset, cluster); columns are the
percent-detected rate of a fixed diagnostic panel within that cluster, the
cluster's cell count, and the largest single-donor share (this guards against
treating one donor's cells as a cell type).

This script only produces evidence. It makes no calls and writes no labels.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import anndata as ad
import scipy.sparse as sp

OUT = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
G245 = OUT / "ref_gse245561_counts.h5ad"
PVR = OUT / "ref_gse294329_counts.h5ad"

# Fixed diagnostic panel: 3-5 genes per identity, all from published markers,
# never added or removed after seeing results.
PANEL = {
    "fibro_core":      ["DCN", "PDGFRA", "COL1A1", "COL1A2", "COL3A1", "LUM"],
    "myofibro_contract": ["ACTA2", "TAGLN", "MYL9", "TPM2", "CNN1", "PDLIM3"],
    "myofibro_matrix": ["POSTN", "CTHRC1", "FAP", "FN1", "LOX", "COL8A1", "THBS2"],
    "pericyte":        ["RGS5", "KCNJ8", "ABCC9", "NOTCH3", "PDGFRB"],
    "smc":             ["MYH11", "DES", "CNN1", "ACTA2"],
    "endothelial":     ["PECAM1", "VWF", "CDH5", "CLDN5", "KDR"],
    "lymphatic":       ["LYVE1", "PROX1", "PDPN"],
    "microglia":       ["P2RY12", "TMEM119", "P2RY13", "SALL1"],
    "macrophage":      ["CD163", "MSR1", "CD68", "MRC1", "C1QA", "APOC1"],
    "monocyte":        ["FCN1", "S100A8", "S100A9", "VCAN", "CD14"],
    "tcell":           ["CD3E", "CD3D", "CD2", "TRAC", "IL7R", "CD8A"],
    "nk":              ["NKG7", "GNLY", "KLRD1", "PRF1"],
    "bcell":           ["CD79A", "MS4A1", "IGKC", "JCHAIN"],
    "dc":              ["FCER1A", "CD1C", "HLA-DRA", "CLEC9A", "LAMP3"],
    "neutrophil":      ["CSF3R", "FCGR3B", "CXCR2"],
    "mast":            ["TPSAB1", "CPA3", "KIT"],
    "erythrocyte":     ["HBB", "HBA1", "ALAS2", "AHSP"],
    "rpe":             ["RPE65", "BEST1", "TYRP1", "SERPINF1", "RBP1"],
    "rod":             ["RP1", "NR2E3", "GNAT1", "CNGB1", "PDE6A"],
    "cone":            ["PDE6H", "GUCA1B", "CNGB3", "RD3", "ARR3"],
    "muller":          ["RLBP1", "AQP4", "SLC1A3", "SOX9", "CRYAB", "GLUL"],
    "rgc":             ["RBPMS", "NEFL", "SNCG", "THY1"],
    "prolif":          ["MKI67", "TOP2A", "STMN1"],
}


def pct_detected(counts, obs_cluster, genes):
    present = [g for g in genes if g in counts.var_names]
    out = {}
    for cl in pd.unique(obs_cluster):
        idx = np.where(obs_cluster == cl)[0]
        sub = counts[idx][:, present].X
        sub = sub.toarray() if sp.issparse(sub) else np.asarray(sub)
        out[(str(cl), "n_cells")] = len(idx)
        out[(str(cl), "n_genes")] = len(present)
        for g, i in zip(present, range(len(present))):
            out[(str(cl), g)] = round(100.0 * float((sub[:, i] > 0).mean()), 2)
    return out, present


def donor_share(obs_cluster, donors):
    rows = []
    for cl in pd.unique(obs_cluster):
        idx = np.where(obs_cluster == cl)[0]
        vc = pd.Series(donors[idx]).value_counts(normalize=True)
        rows.append((str(cl), round(100 * float(vc.iloc[0]), 2), str(vc.index[0]), len(idx), len(vc)))
    return rows


def main() -> int:
    frames = []
    for name, path, ckey, dkey, layer in [
        ("GSE245561_PDR_FVM", G245, "cluster", "sample", "counts"),
        ("GSE294329_PVR_ERM", PVR, "leiden", "sample", None),
    ]:
        a = ad.read_h5ad(path)
        X = a.layers[layer] if layer and layer in a.layers else a.X
        if not sp.issparse(X):
            X = sp.csr_matrix(X)
        c = ad.AnnData(X=X.copy(), obs=a.obs[[ckey, dkey]].copy(), var=a.var[[]].copy())
        cl = c.obs[ckey].astype(str).values
        ev, present = pct_detected(c, cl, [g for gl in PANEL.values() for g in gl])
        ds = donor_share(cl, c.obs[dkey].astype(str).values)
        dsmap = {r[0]: r for r in ds}
        for k in pd.unique(cl):
            k = str(k)
            row = {"dataset": name, "cluster": k, "n_cells": ev[(k, "n_cells")],
                   "top_donor_pct": dsmap[k][1], "top_donor": dsmap[k][2],
                   "n_donors_in_cluster": dsmap[k][4]}
            for grp, gl in PANEL.items():
                hits = [g for g in gl if (k, g) in ev]
                row[".." + grp] = round(float(np.mean([ev[(k, g)] for g in hits])), 2) if hits else np.nan
                for g in hits:
                    row[g] = ev[(k, g)]
            frames.append(row)
        print(f"{name}: {a.n_obs} cells, {len(pd.unique(cl))} clusters, {len(present)} genes matched", flush=True)

    df = pd.DataFrame(frames)
    front = ["dataset", "cluster", "n_cells", "top_donor_pct", "top_donor", "n_donors_in_cluster"]
    rest = [c for c in df.columns if c not in front]
    df = df[front + rest].sort_values(["dataset", "n_cells"], ascending=[True, False])
    p = OUT / "marker_evidence.tsv"
    df.to_csv(p, sep="\t", index=False)
    print("wrote", p, df.shape)

    print("\n=== strongest identity groups per cluster (mean detection within group) ===")
    grpc = [c for c in df.columns if c.startswith("..")]
    for _, r in df.iterrows():
        tops = sorted(((r[c], c[2:]) for c in grpc if pd.notna(r[c])), reverse=True)[:4]
        print(f"{r['dataset'][:9]} c{r['cluster']:>2} n={r['n_cells']:>5} donor={r['top_donor_pct']:.0f}% | "
              + " ".join(f"{n}:{v:.0f}" for v, n in tops))
    return 0


if __name__ == "__main__":
    sys.exit(main())