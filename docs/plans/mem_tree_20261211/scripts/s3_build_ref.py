#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 3: assemble the reference object.

Two hard rules, fixed in code and not tunable after the fact:
  R1 Every leaf must be supported by per-gene evidence, not by a panel-group
     mean. Broadly expressed genes such as MYL9/TPM2/VCAN inflate a group mean,
     so single-gene detection rates are what count.
  R2 Every leaf must contain cells from >=2 donors (leaf-level donor coverage);
     a single-donor cluster may only enter if another donor also contributes to
     that same leaf. Each donor contributes at most 250 cells per leaf, so one
     large cluster cannot turn a leaf mean into a portrait of one person.

Clusters not admitted to the reference object are written to
rejected_clusters.tsv together with the reason. Nothing is dropped silently.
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
CAP_PER_DONOR = 250
SEED = 0

G245_ID = "GSE245561_PDR_FVM"
PVR_ID = "GSE294329_PVR_ERM"

# leaf -> (lineage, leaf_name)
LEAF = {
    "myofibroblast":            ("Stromal", "myofibroblast"),
    "activated_fibroblast":     ("Stromal", "activated fibroblast"),
    "pericyte":                 ("Mural", "pericyte"),
    "endothelial":              ("Vascular", "endothelial cell"),
    "microglia":                ("Immune", "microglial cell"),
    "macrophage":               ("Immune", "macrophage"),
    "tcell":                    ("Immune", "T cell"),
    "nk":                       ("Immune", "NK cell"),
    "bcell":                    ("Immune", "B cell"),
    "dc":                       ("Immune", "dendritic cell"),
    "rod":                      ("Neural", "retinal rod cell"),
    "cone":                     ("Neural", "retinal cone cell"),
    "muller":                   ("Neural", "Mueller cell"),
    "rpe":                      ("Pigmented", "retinal pigment epithelial cell"),
}

# (dataset, cluster) -> leaf ; the evidence string is written into the manifest
# so every seed row can be re-checked one by one
SEEDS = [
    (G245_ID, "9",  "myofibroblast",        "ACTA2 69.3 TAGLN 80.6 POSTN 55.2 COL1A1 80.4 PDLIM3 48.3 MYH11 4.0 (4 donors)"),
    (G245_ID, "10", "myofibroblast",        "ACTA2 91.1 TAGLN 95.2 POSTN 92.2 CTHRC1 71.4 FAP 81.2 COL8A1 94.3 THBS2 92.5 DCN 91.0 (TED-2 98%)"),
    (G245_ID, "17", "myofibroblast",        "ACTA2 98.8 TAGLN 100 POSTN 100 CTHRC1 95.7 FAP 93.2 COL8A1 93.2 MYH11 17.2 (FAW-2 93%)"),
    (PVR_ID,  "9",  "activated_fibroblast", "ACTA2 3.4 TAGLN 8.9 DCN 21.0 PDGFRA 15.3 POSTN 17.3 CTHRC1 25.7 LOX 59.7 FN1 66.2 (5 donors)"),
    (G245_ID, "3",  "pericyte",             "RGS5 80.2 NOTCH3 69.2 PDGFRB 72.5 ABCC9 53.1 ACTA2 70.3 MYH11 15.0 (4 donors)"),
    (G245_ID, "5",  "endothelial",          "PECAM1 86.8 CDH5 68.5 VWF 91.6 CLDN5 78.4 KDR 61.9 (4 donors)"),
    (G245_ID, "6",  "endothelial",          "PECAM1 89.1 CDH5 73.9 VWF 93.5 CLDN5 91.8 KDR 71.2 (TED-2 97%)"),
    (PVR_ID,  "3",  "microglia",            "P2RY12 20.2 TMEM119 40.2 P2RY13 49.4 CD163 88.9 MSR1 97.1 C1QA 97.3 (5 donors; activated phenotype)"),
    (G245_ID, "0",  "macrophage",           "CD68 97.3 CD163 90.6 MSR1 98.8 MRC1 76.6 C1QA 99.5 CD14 98.9 (4 donors)"),
    (G245_ID, "19", "macrophage",           "CD68 96.2 CD163 92.8 MSR1 98.0 C1QA 97.6 APOC1 83.6 (FAW-2 99%)"),
    (G245_ID, "1",  "macrophage",           "CD68 53.2 C1QA 71.5 CD14 54.0 HLA-DRA 95.8 FCER1A 2.7 (4 donors; MHC-II high)"),
    (PVR_ID,  "4",  "macrophage",           "C1QA 59.0 APOC1 61.8 MSR1 40.2 CD163 12.9 CD14 23.6 (5 donors; lipid-associated)"),
    (G245_ID, "4",  "tcell",                "CD3D 75.9 CD3E 78.7 CD2 74.7 TRAC 77.8 CD8A 32.6 IL7R 54.2 (4 donors)"),
    (PVR_ID,  "0",  "tcell",                "CD8A 82.2 CD3E 86.0 CD3D 49.8 NKG7 70.9 (5 donors)"),
    (PVR_ID,  "2",  "tcell",                "IL7R 83.9 CD3E 89.5 CD2 90.8 TRAC 87.3 (5 donors)"),
    (G245_ID, "16", "nk",                   "NKG7 50.8 GNLY 56.1 KLRD1 51.9 PRF1 42.3 CD3E 21.3 (4 donors)"),
    (G245_ID, "18", "bcell",                "CD79A 68.4 MS4A1 48.1 IGKC 54.4 JCHAIN 46.8 (4 donors)"),
    (PVR_ID,  "13", "dc",                   "FCER1A 80.0 CD1C 34.4 CLEC9A 22.4 LAMP3 22.4 HLA-DRA 100 (5 donors)"),
    (PVR_ID,  "1",  "rod",                  "RP1 97.4 NR2E3 84.7 GNAT1 92.1 CNGB1 92.1 PDE6A 92.5 (5 donors)"),
    (PVR_ID,  "5",  "rod",                  "RP1 81.9 PDE6A 83.8 GUCA1B 82.9 PDE6H 9.6 (5 donors)"),
    (PVR_ID,  "11", "cone",                 "PDE6H 97.4 GUCA1B 97.4 CNGB3 89.2 RD3 95.0 ARR3 85.9 (5 donors)"),
    (PVR_ID,  "8",  "muller",               "RLBP1 84.3 AQP4 78.7 SLC1A3 97.4 SOX9 97.8 GLUL 97.3 (5 donors)"),
    (PVR_ID,  "10", "muller",               "SOX9 94.4 GLUL 92.8 SLC1A3 66.7 CRYAB 78.2 (5 donors)"),
    (PVR_ID,  "6",  "rpe",                  "RPE65 62.4 BEST1 73.2 TYRP1 89.1 SERPINF1 95.9 RBP1 80.6 (5 donors)"),
]

REJECTED = [
    (G245_ID, "8",  "single donor 91% plus both contractile and pericyte programs (MYH11 57.2 and RGS5 96.7); no second donor available at leaf level"),
    (G245_ID, "1b", "", ""),
    (G245_ID, "12", "endothelial identity only 36% (PECAM1 44.1 VWF 44.6), the rest ambient background; scored low quality"),
    (G245_ID, "13", "doublets: PECAM1 99.6/CDH5 98.2 and ACTA2 91.5/CTHRC1 94.8 positive simultaneously"),
    (G245_ID, "14", "doublets: MKI67 95 and ACTA2/TAGLN 90 positive simultaneously"),
    (G245_ID, "15", "only 47 cells, fibrotic and Mueller evidence evenly split (myofibroblast 55 / Mueller 41); not called"),
    (G245_ID, "11", "myeloid unresolved: CD68 77.6 but FCN1 60.9/S100A8 53.4/CSF3R 52.5, monocyte and immature features mixed"),
    (G245_ID, "2",  "weak macrophage evidence (CD68 39.1) and 68% of cells from a single donor"),
    (G245_ID, "7",  "erythrocytes (HBB/HBA1/ALAS2 76%); the tree has no erythrocyte leaf"),
    (PVR_ID,  "7",  "reactive Mueller but weak identity evidence (RLBP1 20.0 AQP4 7.7 SLC1A3 29.8); including it would contaminate the Mueller leaf"),
    (PVR_ID,  "12", "proliferative mixed cluster (MKI67 94.7 and T cell 49); no callable identity"),
    (PVR_ID,  "5b", "", ""),
]
REJECTED = [r for r in REJECTED if len(r) == 3 and r[1] not in {"1b", "5b"}]


def main() -> int:
    a245 = ad.read_h5ad(G245)
    apvr = ad.read_h5ad(PVR)
    genes = a245.var_names.intersection(apvr.var_names)
    print(f"gene space: 245={a245.n_vars} pvr={apvr.n_vars} intersection={len(genes)}", flush=True)

    rows, Xs = [], []
    for ds, cl, leaf, ev in SEEDS:
        src = a245 if ds == G245_ID else apvr
        ckey = "cluster" if ds == G245_ID else "leiden"
        m = (src.obs[ckey].astype(str) == cl).values
        sub = src[m]
        donors = sub.obs["sample"].astype(str).values
        rng = np.random.default_rng(SEED)
        keep = []
        for d in pd.unique(donors):
            idx = np.where(donors == d)[0]
            if len(idx) > CAP_PER_DONOR:
                idx = rng.choice(idx, CAP_PER_DONOR, replace=False)
            keep.extend(idx.tolist())
        keep = np.sort(np.array(keep))
        X = sub.X[keep][:, [sub.var_names.get_loc(g) for g in genes]]
        X = X.tocsr() if sp.issparse(X) else sp.csr_matrix(X)
        Xs.append(X.astype(np.float32))
        sub_obs = sub.obs.iloc[keep]
        for i in range(len(keep)):
            rows.append({
                "lineage": LEAF[leaf][0],
                "cell_type_bare": LEAF[leaf][1],
                # Two-level tree convention: the leaf name carries its parent
                # (same shape as ON-v3's "AC::GABAergic amacrine cell"). Otherwise
                # the engine returns bare leaf names and the sidecar, the registry
                # and the unified CL table all fail to line up.
                "cell_type": f"{LEAF[leaf][0]}::{LEAF[leaf][1]}",
                "leaf": f"{LEAF[leaf][0]}::{LEAF[leaf][1]}",
                "dataset": ds,
                "donor": str(sub_obs["sample"].iloc[i]),
                "seed_cluster": cl,
                "evidence": ev,
            })
        print(f"  {ds} c{cl} -> {leaf}: {int(m.sum())} cells, capped to {len(keep)}", flush=True)

    X = sp.vstack(Xs).tocsr()
    obs = pd.DataFrame(rows)
    ref = ad.AnnData(X=X, obs=obs, var=pd.DataFrame(index=genes))
    ref.obs_names = [f"mem_{i:06d}" for i in range(ref.n_obs)]
    for c in ["lineage", "cell_type", "leaf", "dataset", "donor", "seed_cluster"]:
        ref.obs[c] = ref.obs[c].astype("category")
    p = OUT / "ref_MEM-v1_counts.h5ad"
    ref.write_h5ad(p)
    print("wrote", p, ref.shape, flush=True)

    man = (ref.obs.groupby(["leaf", "dataset", "seed_cluster"], observed=True)
           .agg(n_cells=("donor", "size"), n_donors=("donor", "nunique")).reset_index())
    man.to_csv(OUT / "leaf_manifest_partial.tsv", sep="\t", index=False)

    tot = (ref.obs.groupby("leaf", observed=True)
           .agg(n_cells=("donor", "size"), n_donors=("donor", "nunique"),
                donors=("donor", lambda s: ",".join(sorted(set(map(str, s)))))).reset_index())
    tot.to_csv(OUT / "leaf_manifest.tsv", sep="\t", index=False)
    rej = pd.DataFrame(REJECTED, columns=["dataset", "cluster", "reason"])
    rej.to_csv(OUT / "rejected_clusters.tsv", sep="\t", index=False)

    print("\n=== leaf summary ===")
    print(tot.to_string(index=False), flush=True)
    bad = tot[tot.n_donors < 2]
    if len(bad):
        print("STOP: leaves with fewer than 2 donors:", bad.leaf.tolist(), flush=True)
        return 2
    print(f"\nOK: {ref.n_obs} cells, {len(tot)} leaves, all with >=2 donors", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())