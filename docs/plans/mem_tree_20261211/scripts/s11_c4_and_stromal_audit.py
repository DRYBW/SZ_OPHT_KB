#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1 follow-up audits requested by the external review (round 2026-12-11).

Three questions, one script, one pre-registered rule set each.

A. Is the PVR cluster 4 seed a defensible "macrophage" reference contributor?
   C4 has median 837 UMI versus 13,422 for C3, i.e. its per-gene detection rates
   cannot be read the same way. Steps, in order:
     A1 depth structure  - per-donor depth ratio against the donor's other cells,
                          share of cells in the global bottom UMI decile, mt%.
     A2 depth-matched program magnitude - rarefy deep PDR macrophage seeds down to
                          the C4 median depth and compare the macrophage program.
     A3 co-expression    - TMEM119 x CD163 2x2 on raw counts > 0.
     A4 composition      - top expressed genes, and the microglial program at the
                          same depth (a negative control that must come out empty).
   Pre-registered rule for A: C4 may contribute to the macrophage leaf only if
   (A2) its macrophage-program magnitude at matched depth is at least the rarefied
   deep-macrophage level AND (A4) its top expressed genes are myeloid-consistent.
   If (A2) passes but per-gene detection is uninformative at this depth, the leaf
   may keep the cells but must state that this half of the leaf supports no
   per-gene statistic.

B. Are Stromal::myofibroblast and Stromal::activated fibroblast separated by
   biology, or by cohort? The myofibroblast leaf is seeded only from PDR and the
   activated-fibroblast leaf only from PVR, so leaf identity and cohort identity
   are collinear by construction. There is no way to break that inside MEM-v1.
   What we can do is measure the contractile axis on four independent groups and
   report how much of the separation survives. Pre-registered rule for B: the two
   leaves are reported as one parent (Stromal::activated mesenchymal) whenever the
   PVR group's contractile magnitude reaches 50% of the PDR group's, because below
   that the axis is a difference of degree that a single cohort cannot attribute.

C. Why does the engine sink cells into the macrophage leaf? Report the top genes
   of each reference leaf centroid, and the overlap between the macrophage leaf
   centroid and the myeloid (mixed) seed cluster. No decision attaches to C; it is
   a mechanism read-out for the confusion matrix.

Normalisation note: cross-cohort comparisons use CPM per 10k counts, never raw UMI,
because the three cohorts were processed separately.
"""
from __future__ import annotations

import json
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
import scipy.sparse as sp

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
REF = W / "ref_MEM-v1_counts.h5ad"
G245 = W / "ref_gse245561_counts.h5ad"
PVR = W / "ref_gse294329_counts.h5ad"
G784 = Path("/mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/query_raw.h5ad")
OUT = W / "C4_AUDIT"
SEED = 20261211

MAC = ["CD163", "MRC1", "LYVE1", "F13A1", "SELENOP", "CD68", "C1QA", "APOE", "FTL", "CD14"]
MICRO = ["P2RY12", "TMEM119", "GPR34", "OLFML3", "HEXB", "CX3CR1", "SALL1", "P2RY13"]
CONTRACTILE = ["ACTA2", "TAGLN", "CNN1", "MYL9", "TPM2"]
MATRIX = ["COL1A1", "COL1A2", "POSTN", "CTHRC1", "FN1", "DCN", "LUM"]
MURAL = ["RGS5", "NOTCH3", "KCNJ8", "ABCC9", "MYH11", "PDGFRB", "CSPG4"]


def locs(a, genes):
    return [a.var_names.get_loc(g) for g in genes if g in a.var_names]


def present(a, genes):
    return [g for g in genes if g in a.var_names]


def prog(X, a, genes):
    gi = locs(a, genes)
    M = X[:, gi]
    return np.asarray(M.sum(1)).ravel(), np.asarray((M > 0).sum(1)).ravel()


def cpm_profile(X, a, genes):
    """Per-gene CPM per 10k counts, plus detection percentage."""
    gi = locs(a, genes)
    names = present(a, genes)
    tot = np.asarray(X.sum(1)).ravel()
    tot = np.maximum(tot, 1)
    M = X[:, gi]
    mean = np.asarray(M.sum(0)).ravel() / tot.sum() * 1e4
    det = np.asarray((M > 0).mean(0)).ravel() * 100
    return {g: (round(float(c), 2), round(float(d), 1)) for g, c, d in zip(names, mean, det)}


def rarefy(X, a, genes, target, n_cells, seed):
    gi = locs(a, genes)
    rng = np.random.default_rng(seed)
    X = X.tocsr()
    rows = rng.choice(X.shape[0], min(n_cells, X.shape[0]), replace=False)
    us, gs = [], []
    for r in rows:
        row = X.getrow(r)
        nz, vals = row.indices, row.data.astype(float)
        tot = vals.sum()
        if tot <= 0:
            continue
        p = np.clip(vals / tot, 0, 1)
        p /= p.sum()
        v = np.zeros(X.shape[1])
        v[nz] = rng.multinomial(target, p)
        seg = v[gi]
        us.append(seg.sum())
        gs.append((seg > 0).sum())
    return np.array(us), np.array(gs)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    pvr = ad.read_h5ad(PVR)
    g245 = ad.read_h5ad(G245)
    ref = ad.read_h5ad(REF)
    Xp = sp.csr_matrix(pvr.X)
    Xg = sp.csr_matrix(g245.X)
    Xr = sp.csr_matrix(ref.X)
    res = {}

    umi_p = np.asarray(Xp.sum(1)).ravel()
    pvr.obs["umi"] = umi_p
    c4 = (pvr.obs["leiden"].astype(str).values == "4")
    c3 = (pvr.obs["leiden"].astype(str).values == "3")
    c7 = (pvr.obs["leiden"].astype(str).values == "7")

    # ---------- A1 depth structure ----------
    per_donor = []
    for s, g in pvr.obs.groupby("sample", observed=True):
        i4 = g["leiden"].astype(str) == "4"
        a4, ao = g.loc[i4, "umi"], g.loc[~i4, "umi"]
        per_donor.append({"donor": s, "n_C4": int(i4.sum()), "C4_median_umi": float(a4.median()),
                          "other_median_umi": float(ao.median()),
                          "ratio": round(float(a4.median() / ao.median()), 3) if ao.median() else None})
    q10 = float(np.quantile(umi_p, 0.1))
    mt = [g for g in pvr.var_names if g.startswith("MT-")]
    mt_gi = locs(pvr, mt)
    mt_frac = {}
    for name, mask in [("C3", c3), ("C4", c4), ("C7", c7)]:
        sub = Xp[mask]
        mtc = np.asarray(sub[:, mt_gi].sum(1)).ravel()
        tot = np.maximum(np.asarray(sub.sum(1)).ravel(), 1)
        mt_frac[name] = round(float(np.median(100 * mtc / tot)), 2)
    a1 = {"per_donor": per_donor,
          "global_bottom_decile_umi_threshold": q10,
          "C4_share_in_bottom_decile_pct": round(float((umi_p[c4] <= q10).mean() * 100), 1),
          "C7_share_in_bottom_decile_pct": round(float((umi_p[c7] <= q10).mean() * 100), 1),
          "median_pct_mt": mt_frac}
    res["A1_depth"] = a1
    print("[A1]", json.dumps(a1, ensure_ascii=False))

    # ---------- A2 depth-matched magnitude ----------
    c0 = g245.obs["cluster"].astype(str).values == "0"
    target = int(np.median(umi_p[c4]))
    ru, rg = rarefy(Xg[c0], g245, MAC, target, 300, SEED)
    mu4, gd4 = prog(Xp[c4], pvr, MAC)
    mu7, gd7 = prog(Xp[c7], pvr, MAC)
    mu0, gd0 = prog(Xg[c0], g245, MAC)
    a2 = {"match_depth_umi": target,
          "pdr_macrophage_c0_observed": {"macro_umi_median": float(np.median(mu0)), "genes_median": float(np.median(gd0))},
          "pdr_macrophage_c0_rarefied": {"macro_umi_median": float(np.median(ru)), "genes_median": float(np.median(rg))},
          "pvr_C4_observed": {"macro_umi_median": float(np.median(mu4)), "genes_median": float(np.median(gd4))},
          "pvr_C7_shallow_control": {"macro_umi_median": float(np.median(mu7)), "genes_median": float(np.median(gd7))}}
    a2["C4_at_or_above_rarefied_macrophage"] = bool(np.median(mu4) >= np.median(ru))
    res["A2_depth_matched"] = a2
    print("[A2]", json.dumps(a2, ensure_ascii=False))

    # ---------- A3 co-expression ----------
    def twobytwo(X, a, mask):
        t = np.asarray(X[mask][:, a.var_names.get_loc("TMEM119")].todense()).ravel() > 0
        c = np.asarray(X[mask][:, a.var_names.get_loc("CD163")].todense()).ravel() > 0
        n = int(len(t))
        f = {"both": (t & c).sum(), "tmem_only": (t & ~c).sum(), "cd163_only": (~t & c).sum(), "neither": (~t & ~c).sum()}
        return {"n": n, **{k: int(v) for k, v in f.items()},
                **{k + "_pct": round(float(v) / n * 100, 2) for k, v in f.items()}}
    a3 = {"C4": twobytwo(Xp, pvr, c4), "C3_reference": twobytwo(Xp, pvr, c3)}
    res["A3_coexpression"] = a3
    print("[A3]", json.dumps(a3, ensure_ascii=False))

    # ---------- A4 composition and negative control ----------
    mean = np.asarray(Xp[c4].mean(0)).ravel()
    top = np.argsort(mean)[::-1][:15]
    mi3, gi3 = rarefy(Xp[c3], pvr, MICRO, target, 300, SEED + 1)
    mi4, gi4 = prog(Xp[c4], pvr, MICRO)
    a4 = {"C4_top_genes": [[pvr.var_names[i], round(float(mean[i]), 1)] for i in top],
          "micro_program_at_matched_depth": {
              "pvr_C3_rarefied_umi_median": float(np.median(mi3)), "pvr_C3_rarefied_genes_median": float(np.median(gi3)),
              "pvr_C4_observed_umi_median": float(np.median(mi4)), "pvr_C4_observed_genes_median": float(np.median(gi4))}}
    myeloid_top = [g for g, _ in a4["C4_top_genes"][:10] if g.upper().startswith(("CD74", "HLA-", "SPP1", "FTL", "CTS", "APOE", "C1Q", "B2M", "TYROBP", "AIF1"))]
    a4["C4_top10_myeloid_consistent"] = len(myeloid_top) >= 5
    a4["C4_per_gene_detection_macrophage_panel"] = cpm_profile(Xp[c4], pvr, MAC)
    a4["pdr_c0_per_gene_detection_macrophage_panel"] = cpm_profile(Xg[c0], g245, MAC)
    res["A4_composition"] = a4
    print("[A4] top10 myeloid-consistent:", a4["C4_top10_myeloid_consistent"],
          "| C4 top5:", a4["C4_top_genes"][:5])

    keep = a2["C4_at_or_above_rarefied_macrophage"] and a4["C4_top10_myeloid_consistent"]
    res["A_verdict"] = {
        "keep_C4_as_macrophage_contributor": bool(keep),
        "statement": ("C4 stays in the macrophage leaf but this half supports no per-gene detection statistic; "
                      "only magnitude-level statements are allowed") if keep else
                     ("C4 must leave the macrophage leaf; the leaf keeps PDR seeds only"),
    }
    print("[A verdict]", res["A_verdict"])

    # ---------- B stromal de-confounding ----------
    g784 = ad.read_h5ad(G784)
    X784 = sp.csr_matrix(g784.X)
    groups = {
        "MEM_myofibroblast_PDRseed": ref[ref.obs["leaf"].astype(str).values == "Stromal::myofibroblast"],
        "MEM_activated_fibroblast_PVRseed": ref[ref.obs["leaf"].astype(str).values == "Stromal::activated fibroblast"],
        "MEM_pericyte_PDRseed": ref[ref.obs["leaf"].astype(str).values == "Mural::pericyte"],
        "GSE294329_C9_PVRquery": pvr[pvr.obs["leiden"].astype(str).values == "9"],
        "GSE165784_C06_PDRquery": g784[g784.obs["leiden"].astype(str).values == "6"],
    }
    mats = {"MEM_myofibroblast_PDRseed": (Xr[ref.obs["leaf"].astype(str).values == "Stromal::myofibroblast"], ref),
            "MEM_activated_fibroblast_PVRseed": (Xr[ref.obs["leaf"].astype(str).values == "Stromal::activated fibroblast"], ref),
            "MEM_pericyte_PDRseed": (Xr[ref.obs["leaf"].astype(str).values == "Mural::pericyte"], ref),
            "GSE294329_C9_PVRquery": (Xp[pvr.obs["leiden"].astype(str).values == "9"], pvr),
            "GSE165784_C06_PDRquery": (X784[g784.obs["leiden"].astype(str).values == "6"], g784)}
    genes = CONTRACTILE + MATRIX + MURAL
    b = {"n_cells": {k: int(v.n_obs) for k, v in groups.items()}, "profiles": {}}
    for k, (X, a) in mats.items():
        b["profiles"][k] = {"cpm_det_pct": cpm_profile(X, a, genes)}
    # contractile summary vs the PDR myofibroblast reference
    def cmean(profile, glist):
        vals = [profile[g][0] for g in glist if g in profile]
        return round(float(np.mean(vals)), 2) if vals else None
    b["contractile_index"] = {k: cmean(v["cpm_det_pct"], CONTRACTILE) for k, v in b["profiles"].items()}
    b["matrix_index"] = {k: cmean(v["cpm_det_pct"], MATRIX) for k, v in b["profiles"].items()}
    b["mural_index"] = {k: cmean(v["cpm_det_pct"], MURAL) for k, v in b["profiles"].items()}
    ref_ci = b["contractile_index"]["MEM_myofibroblast_PDRseed"]
    pvr_ci = b["contractile_index"]["GSE294329_C9_PVRquery"]
    b["pvr_query_over_pdr_reference_contractile"] = round(pvr_ci / ref_ci, 3) if ref_ci else None
    b["verdict"] = ("report as one parent (Stromal::activated mesenchymal) with the two leaves kept as shadow "
                    "sub-labels") if (b["pvr_query_over_pdr_reference_contractile"] or 0) >= 0.5 else \
                   ("the two leaves carry a real contractile difference and may be reported separately, "
                    "but the cohort/leaf collinearity must be stated in every caption")
    res["B_stromal"] = b
    print("[B] contractile_index:", b["contractile_index"], "| mural:", b["mural_index"])
    print("[B] PVR/PDR contractile ratio:", b["pvr_query_over_pdr_reference_contractile"], "->", b["verdict"])

    # ---------- C leaf centroid overlap (mechanism read-out) ----------
    leaves = ref.obs["leaf"].astype(str).values
    cent = {}
    for lf in ["Immune::macrophage", "Immune::myeloid (mixed)", "Immune::dendritic cell", "Immune::NK cell"]:
        m = leaves == lf
        if m.sum() < 20:
            continue
        mu = np.asarray(Xr[m].mean(0)).ravel()
        top = np.argsort(mu)[::-1][:20]
        cent[lf] = [[ref.var_names[i], round(float(mu[i]), 3)] for i in top]
    mac_top = {g for g, _ in cent.get("Immune::macrophage", [])[:20]}
    mye_top = {g for g, _ in cent.get("Immune::myeloid (mixed)", [])[:20]}
    res["C_centroids"] = {"per_leaf_top20": cent,
                          "macrophage_x_myeloid_overlap": sorted(mac_top & mye_top),
                          "overlap_n": len(mac_top & mye_top)}
    print("[C] macrophage x myeloid centroid overlap:", len(mac_top & mye_top), sorted(mac_top & mye_top)[:12])

    json.dump(res, open(OUT / "C4_STROMAL_AUDIT.json", "w"), ensure_ascii=False, indent=1)
    print("\nwritten:", OUT / "C4_STROMAL_AUDIT.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())