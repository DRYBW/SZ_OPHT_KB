#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1 audit follow-up, parts 1-4 (reviewer B3 / T4, executed in order).

1. Provenance: re-derive the exact source cells behind every reference row and
   write them out. The reference object itself stores opaque `mem_XXXXXX` ids, so
   without this table a seed cannot be traced back to a barcode.
   Then test whether the microglial leaf's source cells are the same cluster we
   adjudicated as C3 in the PVR cohort.
2. Co-expression (not marginal rates): TMEM119 x CD163 2x2 contingency inside C3,
   on raw counts>0, stratified by per-cell UMI.
3. Ambient check: C3 vs C4 median UMI, and the raw-count distribution of
   TMEM119-positive cells.
4. Orthogonal ontology genes outside the original panel, compared across C3, C4,
   microglial seed cells and macrophage seed cells.

Decision rule is pre-registered in REVIEW_TRIAGE_qwen4max_20261211.md (T4):
  microglia call stands iff (step2 co-expression >=70%) AND (step3 excludes
  ambient contamination) AND (step4 orthogonal genes sit on the microglial side).
  Otherwise the panel-side call is withdrawn. The rule is not adjusted afterwards.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

import numpy as np
import pandas as pd
import anndata as ad
import scipy.sparse as sp
import importlib.util

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
REF = W / "ref_MEM-v1_counts.h5ad"
G245 = W / "ref_gse245561_counts.h5ad"
PVR = W / "ref_gse294329_counts.h5ad"
SCRIPTS = Path("/home/ubuntu/EYEKB_REPO/docs/plans/mem_tree_20261211/scripts/s3_build_ref.py")

spec = importlib.util.spec_from_file_location("s3_build_ref", str(SCRIPTS))
s3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s3)

OUT = W / "C3_AUDIT"


def raw_counts(a, layer=None):
    X = a.layers[layer] if layer and layer in a.layers else a.X
    return sp.csr_matrix(X)


def pct(a, genes):
    present = [g for g in genes if g in a.var_names]
    X = raw_counts(a)[:, [a.var_names.get_loc(g) for g in present]]
    det = np.asarray((X > 0).mean(0)).ravel() * 100
    return {g: round(float(v), 2) for g, v in zip(present, det)}, [g for g in genes if g not in a.var_names]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    a245 = ad.read_h5ad(G245)
    apvr = ad.read_h5ad(PVR)
    ref = ad.read_h5ad(REF)

    # ---------- part 1: provenance ----------
    rows, pos = [], 0
    for ds, cl, leaf, ev in s3.SEEDS:
        src = a245 if ds == s3.G245_ID else apvr
        ckey = "cluster" if ds == s3.G245_ID else "leiden"
        m = (src.obs[ckey].astype(str) == cl).values
        sub = src[m]
        donors = sub.obs["sample"].astype(str).values
        rng = np.random.default_rng(s3.SEED)
        keep = []
        for d in pd.unique(donors):
            idx = np.where(donors == d)[0]
            if len(idx) > s3.CAP_PER_DONOR:
                idx = rng.choice(idx, s3.CAP_PER_DONOR, replace=False)
            keep.extend(idx.tolist())
        keep = np.sort(np.array(keep))
        src_names = sub.obs_names[keep]
        for i, sn in enumerate(src_names):
            mem = ref.obs_names[pos + i]
            rows.append({"mem_id": str(mem), "dataset": ds, "seed_cluster": cl, "leaf": ref.obs["leaf"].iloc[pos + i],
                         "donor": str(sub.obs["sample"].iloc[keep[i]]), "source_cell_id": str(sn)})
        pos += len(keep)
    prov = pd.DataFrame(rows)
    assert len(prov) == ref.n_obs, (len(prov), ref.n_obs)
    assert (prov["leaf"].values == ref.obs["leaf"].astype(str).values).all(), "leaf column misaligned"
    prov.to_csv(OUT / "SEED_PROVENANCE.tsv", sep="\t", index=False)
    print(f"[1] provenance rows={len(prov)} (== reference cells), leaves={prov.leaf.nunique()}")

    micro_src = set(prov.loc[prov.leaf == "Immune::microglial cell", "source_cell_id"])
    c3_mask = (apvr.obs["leiden"].astype(str) == "3").values
    c3_names = set(apvr.obs_names[c3_mask])
    inter = micro_src & c3_names
    print(f"[1] microglial leaf source cells={len(micro_src)}; PVR cluster '3' cells={len(c3_names)}; "
          f"intersection={len(inter)} ({len(inter)/len(micro_src)*100:.1f}% of leaf, {len(inter)/len(c3_names)*100:.1f}% of C3)")
    step1 = {"micro_leaf_cells": len(micro_src), "c3_cells": len(c3_names), "intersection": len(inter),
             "leaf_from_c3_pct": round(len(inter) / len(micro_src) * 100, 2),
             "c3_covered_pct": round(len(inter) / len(c3_names) * 100, 2),
             "same_cluster": len(inter) == len(micro_src)}

    # ---------- part 2: co-expression inside C3 (and C4 for contrast) ----------
    def coexpr(cl):
        m = (apvr.obs["leiden"].astype(str) == cl).values
        sub = apvr[m]
        X = raw_counts(sub)
        t = np.asarray(X[:, [sub.var_names.get_loc("TMEM119")]].todense()).ravel() > 0
        c = np.asarray(X[:, [sub.var_names.get_loc("CD163")]].todense()).ravel() > 0
        umi = np.asarray(raw_counts(sub).sum(1)).ravel()
        tab = {"n": int(len(t)), "TMEM+CD163+": int((t & c).sum()), "TMEM+CD163-": int((t & ~c).sum()),
               "TMEM-CD163+": int((~t & c).sum()), "TMEM-CD163-": int((~t & ~c).sum())}
        frac = {k: round(v / len(t) * 100, 2) for k, v in tab.items() if k != "n"}
        # stratified by UMI tertile
        q = np.quantile(umi, [1 / 3, 2 / 3])
        strata = {}
        for name, selm in [("low", umi <= q[0]), ("mid", (umi > q[0]) & (umi <= q[1])), ("high", umi > q[1])]:
            if selm.sum():
                strata[name] = {"n": int(selm.sum()),
                                "TMEM+_pct": round(float(t[selm].mean() * 100), 2),
                                "CD163+_pct": round(float(c[selm].mean() * 100), 2),
                                "median_umi": float(np.median(umi[selm]))}
        return tab, frac, strata, float(np.median(umi))

    c3tab, c3frac, c3str, c3umi = coexpr("3")
    c4tab, c4frac, c4str, c4umi = coexpr("4")
    print(f"[2] C3 2x2 {c3tab} -> {c3frac}")
    print(f"[2] C3 co-express (both +) = {c3frac['TMEM+CD163+']}%  | exclusive TMEM+ {c3frac['TMEM+CD163-']}%"
          f" | exclusive CD163+ {c3frac['TMEM-CD163+']}% | double-neg {c3frac['TMEM-CD163-']}%")
    exclusive = c3frac["TMEM+CD163-"] + c3frac["TMEM-CD163+"]
    print(f"[2] exclusive-class fraction = {exclusive:.2f}%  (falsifier: >60% => mixed cluster)")

    # ---------- part 3: ambient / depth ----------
    X3 = raw_counts(apvr[c3_mask])
    t3 = np.asarray(X3[:, [apvr.var_names.get_loc("TMEM119")]].todense()).ravel()
    umi3 = np.asarray(X3.sum(1)).ravel()
    pos_counts = t3[t3 > 0]
    ambient = {"c3_median_umi": c3umi, "c4_median_umi": c4umi,
               "c3_tmem_pos_cells": int(len(pos_counts)),
               "c3_tmem_counts_median": float(np.median(pos_counts)) if len(pos_counts) else 0,
               "c3_tmem_counts_max": float(pos_counts.max()) if len(pos_counts) else 0,
               "c3_tmem_frac_1_2_counts": round(float((pos_counts <= 2).mean() * 100), 2) if len(pos_counts) else None,
               "c3_tmem_mean_in_pos": round(float(pos_counts.mean()), 3) if len(pos_counts) else None}
    print(f"[3] {ambient}")

    # ---------- part 4: orthogonal ontology genes ----------
    MICRO = ["SALL1", "GPR34", "OLFML3", "HEXB", "CX3CR1", "P2RY12", "TMEM119"]
    MACRO = ["MRC1", "LYVE1", "F13A1", "SELENOP", "FCN1", "S100A8", "S100A9", "PF4"]
    groups = {}
    groups["C3"] = apvr[c3_mask]
    groups["C4"] = apvr[(apvr.obs["leiden"].astype(str) == "4").values]
    mic = apvr[[n in micro_src for n in apvr.obs_names]]
    groups["seed_microglia"] = mic
    mac_src = set(prov.loc[prov.leaf == "Immune::macrophage", "source_cell_id"])
    mac_pvr = [n for n in apvr.obs_names if n in mac_src]
    if mac_pvr:
        groups["seed_macrophage_PVR"] = apvr[[n in mac_src for n in apvr.obs_names]]
    g245_mac = set(prov.loc[(prov.leaf == "Immune::macrophage") & (prov.dataset == s3.G245_ID), "source_cell_id"])
    if g245_mac:
        groups["seed_macrophage_PDR"] = a245[[n in g245_mac for n in a245.obs_names]]

    table = {}
    for g, a in groups.items():
        d1, miss1 = pct(a, MICRO)
        d2, miss2 = pct(a, MACRO)
        table[g] = {"n": int(a.n_obs), "micro_genes": d1, "macro_genes": d2,
                    "missing_micro": miss1, "missing_macro": miss2}
        mm = np.mean(list(d1.values())) if d1 else np.nan
        mf = np.mean(list(d2.values())) if d2 else np.nan
        print(f"[4] {g:24s} n={a.n_obs:5d} micro-mean={mm:6.2f} macro-mean={mf:6.2f}"
              f"  TMEM119={d1.get('TMEM119')} MRC1={d2.get('MRC1')} F13A1={d2.get('F13A1')}")

    # ---------- decision, per pre-registered rule ----------
    co_ok = c3frac["TMEM+CD163+"] >= 70.0
    amb_ok = (c3umi >= 0.8 * c4umi) and (ambient["c3_tmem_counts_median"] or 0) >= 3
    def side(a, b):
        return "micro" if a > b else ("macro" if b > a else "tie")
    c3_side = side(np.mean(list(table["C3"]["micro_genes"].values())), np.mean(list(table["C3"]["macro_genes"].values())))
    ref_micro = side(np.mean(list(table["seed_microglia"]["micro_genes"].values())),
                     np.mean(list(table["seed_microglia"]["macro_genes"].values())))
    ref_mac_key = "seed_macrophage_PVR" if "seed_macrophage_PVR" in table else "seed_macrophage_PDR"
    ref_mac = side(np.mean(list(table[ref_mac_key]["micro_genes"].values())),
                   np.mean(list(table[ref_mac_key]["macro_genes"].values())))
    orth_ok = (c3_side == ref_micro) and (c3_side != ref_mac)

    verdict = {
        "step1_seed_is_C3": step1["same_cluster"],
        "step2_coexpression_pct": c3frac["TMEM+CD163+"], "step2_threshold_70": co_ok,
        "step2_exclusive_pct": exclusive,
        "step3_depth_not_lower": amb_ok, "step3_detail": ambient,
        "step4_c3_side": c3_side, "step4_seed_micro_side": ref_micro, "step4_seed_macro_side": ref_mac,
        "step4_orthogonal_ok": orth_ok,
    }
    if co_ok and amb_ok and orth_ok:
        verdict["call"] = "activated microglia (panel side stands; tree side recorded as known engine failure)"
    elif (not co_ok) or (not orth_ok):
        verdict["call"] = "mixed cluster or macrophage (panel-side call is withdrawn)"
    else:
        verdict["call"] = "undetermined: depth/ambient criterion failed; do not cite either side"
    print("\n[VERDICT]", json.dumps(verdict, ensure_ascii=False, indent=1))

    json.dump({"step1": step1, "c3_2x2": c3tab, "c3_frac": c3frac, "c3_strata": c3str,
               "c4_2x2": c4tab, "c4_frac": c4frac, "c4_strata": c4str,
               "ambient": ambient, "gene_table": table, "verdict": verdict},
              open(OUT / "C3_AUDIT.json", "w"), ensure_ascii=False, indent=1)
    print("\nwritten:", OUT / "C3_AUDIT.json", "and SEED_PROVENANCE.tsv")
    return 0


if __name__ == "__main__":
    sys.exit(main())