#!/usr/bin/env python3
"""Independent-cohort re-annotation of GSE245561 (PDR fibrovascular membrane, 4 surgical samples).

WHAT THIS IS AND IS NOT
-----------------------
This is NOT an accuracy measurement.  GSE245561 ships MTX only; there is no author-level
per-cell annotation to score against.  What it gives us is the one thing the working cohort
(GSE165784) could not: a **second, independent set of PDR membranes**, so the KB label set can be
tested for whether it reproduces on tissue it has never seen.

The comparison anchor is the paper's own cluster description (JCI Insight 2023;8:e172062,
PMID 37917183, PMC10896003): 6 main clusters — macrophages (CD68/IBA1), T cells (CCL5/CD3),
endothelial (CLDN5/VWF), and stromal (PDGFRb/CSPG4/ACTA2).  Those are author-level statements
about what the tissue contains; they are coarse, and they are the only truth-ish anchor available.

EVERY PARAMETER BELOW IS FIXED IN ADVANCE AND NEVER TUNED.  No resolution search, no marker
selection after seeing the result.  If it reproduces, it reproduces at these settings.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scanpy as sc
import scipy.io
import scipy.sparse as sp

DATA = Path("/mnt/D/OcularKB/data/GSE245561/extracted")
OUT = Path(os.environ.get("GSE245561_OUT", "/mnt/D/EyeKB/plans/membrane_ext_20261211/GSE245561"))
PANEL = Path("/mnt/D/EyeKB/kb/markers/markers_membrane_v1.json")

MIN_GENES = 200
MAX_MITO_PCT = 20.0
N_HVG = 2000
N_PCS = 30
N_NEIGHBORS = 15
LEIDEN_RES = 0.5
TOP_N_MARKERS = 50

# author-level anchor: cluster -> marker symbols as stated in the paper
AUTHOR_ANCHORS = {
    "macrophage": ["CD68", "AIF1"],          # IBA1 == AIF1
    "T cell": ["CCL5", "CD3D", "CD3E"],
    "endothelial": ["CLDN5", "VWF"],
    "stromal": ["PDGFRB", "CSPG4", "ACTA2"],
}
SAMPLE_NAMES = {
    "GSM7845000_AF-TD-FAW-1": "FAW-1",
    "GSM7845001_AF-TD-FAW-2": "FAW-2",
    "GSM7845002_AF-TD-TED-2": "TED-2",
    "GSM7845003_AF-TTF-1": "TTF-1",
}


def load_one(stem: str):
    mtx = scipy.io.mmread(str(DATA / f"{stem}_matrix.mtx.gz")).T.tocsr()  # cells x genes
    feat = pd.read_csv(DATA / f"{stem}_features.tsv.gz", sep="\t", header=None, dtype=str)
    genes = feat[1].astype(str).str.upper().values
    bar = pd.read_csv(DATA / f"{stem}_barcodes.tsv.gz", sep="\t", header=None, dtype=str)[0].values
    a = sc.AnnData(X=mtx.astype(np.float32))
    a.obs_names = [f"{SAMPLE_NAMES.get(stem, stem)}_{b}" for b in bar]
    a.var_names = genes
    a.obs["sample"] = SAMPLE_NAMES.get(stem, stem)
    return a


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    stems = sorted({p.name[: -len("_matrix.mtx.gz")] for p in DATA.glob("*_matrix.mtx.gz")})
    if not stems:
        print("FAIL: no matrices found")
        return 1

    parts = []
    raw_counts = {}
    for s in stems:
        a = load_one(s)
        a.var_names_make_unique()
        raw_counts[str(a.obs["sample"].iloc[0])] = int(a.n_obs)
        parts.append(a)
    ad = sc.concat(parts, join="outer", fill_value=0, index_unique=None)
    print(f"loaded {ad.n_obs} cells x {ad.n_vars} genes from {len(parts)} samples")
    print("  per sample:", raw_counts)

    # --- QC (fixed thresholds) ---
    ad.var["mt"] = ad.var_names.str.startswith("MT-")
    sc.pp.calculate_qc_metrics(ad, qc_vars=["mt"], inplace=True, percent_top=None)
    n0 = ad.n_obs
    keep = (ad.obs["n_genes_by_counts"] >= MIN_GENES) & (ad.obs["pct_counts_mt"] <= MAX_MITO_PCT)
    ad = ad[keep].copy()
    print(f"QC: {n0} -> {ad.n_obs} cells ({100*ad.n_obs/n0:.1f}% kept)")

    # --- standard pipeline, fixed ---
    sc.pp.normalize_total(ad, target_sum=1e4)
    sc.pp.log1p(ad)
    sc.pp.highly_variable_genes(ad, n_top_genes=N_HVG, batch_key="sample")
    adh = ad[:, ad.var["highly_variable"]].copy()
    sc.pp.scale(adh, max_value=10)
    sc.tl.pca(adh, n_comps=N_PCS, svd_solver="arpack", random_state=0)
    sc.pp.neighbors(adh, n_neighbors=N_NEIGHBORS, n_pcs=N_PCS, random_state=0)
    sc.tl.leiden(adh, resolution=LEIDEN_RES, key_added="cluster", flavor="igraph",
                 n_iterations=2, directed=False, random_state=0)
    ad.obs["cluster"] = adh.obs["cluster"].values
    print(f"clusters: {ad.obs['cluster'].nunique()}")

    # --- markers per cluster (wilcoxon, fixed) ---
    sc.tl.rank_genes_groups(ad, "cluster", method="wilcoxon", n_genes=TOP_N_MARKERS)
    df = sc.get.rank_genes_groups_df(ad, group=None)
    df.to_csv(OUT / "cluster_markers.tsv", sep="\t", index=False)

    # The panel file carries the display set in "markers" and, per class, the genes that must not
    # contribute to a positive call in "scoring_exclude".  MYL9 and TPM2 were demoted on 2026-12-11:
    # both are expressed at comparable magnitude in the pericyte control cluster of GSE165784
    # (MYL9 19.08 vs 12.59 UMI, TPM2 14.91 vs 8.48), so neither can discriminate a myofibroblast.
    # They stay in "markers" so that a reader still sees them, but they are removed from the score.
    raw_panel = json.loads(PANEL.read_text(encoding="utf-8"))
    panel_full = {k: {g.upper() for g in v} for k, v in raw_panel["markers"].items()}
    panel_excl = {k: {g.upper() for g in v} for k, v in raw_panel.get("scoring_exclude", {}).items()}
    panel = {k: (geneset - panel_excl.get(k, set())) for k, geneset in panel_full.items()}

    rows = []
    grp_col = "group" if "group" in df.columns else "cluster"
    for cl, sub in df.groupby(grp_col):
        top = [g.upper() for g in sub.head(TOP_N_MARKERS)["names"].tolist()]
        topset = set(top)
        scores = sorted(
            ((len(topset & geneset), len(geneset), name) for name, geneset in panel.items()),
            reverse=True,
        )
        winner = scores[0][2]
        full_hits = sorted(topset & panel_full[winner])
        excluded_hits = sorted(topset & panel_excl.get(winner, set()))
        # A tie at the top must not be resolved silently.  Ranking equal hit counts by panel length
        # prefers the larger (less specific) panel and can flip a label when a panel shrinks - which is
        # exactly what the MYL9/TPM2 demotion did to cluster 17 on 2026-12-11.  Record the ranking, and
        # record a separate, explicit call field: the class name when unique, otherwise the tied set, and
        # "no panel hit" when nothing in any panel matched (cluster 7, 92 erythroid cells, is the case
        # that exposed this: it used to be labelled Mac_DAM_LAM off a 0-versus-0 tie).
        top_hits = scores[0][0]
        tied = sorted({name for hits, _size, name in scores if hits == top_hits})
        if top_hits == 0:
            kb_call = "UNDECIDED:no_panel_hit"
        elif len(tied) > 1:
            kb_call = "TIE:" + "|".join(tied)
        else:
            kb_call = winner
        n_cells = int((ad.obs["cluster"] == cl).sum())
        anchor = {}
        for name, gl in AUTHOR_ANCHORS.items():
            hit = [g for g in gl if g in topset]
            anchor[name] = hit
        rows.append(
            {
                "cluster": cl,
                "n_cells": n_cells,
                "kb_top1": scores[0][2],
                "kb_call": kb_call,
                "kb_top1_shared": scores[0][0],
                "kb_top1_panel_size": scores[0][1],
                "kb_top2": scores[1][2],
                "kb_top2_shared": scores[1][0],
                "top_markers": ",".join(top[:12]),
                "author_anchor_hits": "; ".join(f"{k}:{'+'.join(v)}" for k, v in anchor.items() if v),
                "kb_top1_scoring_genes": ",".join(sorted(topset & panel[winner])),
                "kb_top1_display_shared": len(full_hits),
                "kb_top1_panel_full_size": len(panel_full[winner]),
                "excluded_genes_hit": ",".join(excluded_hits),
                "excluded_genes_list": ",".join(sorted(panel_excl.get(winner, set()))),
            }
        )
    res = pd.DataFrame(rows).sort_values("n_cells", ascending=False)
    res.to_csv(OUT / "cluster_annotation.tsv", sep="\t", index=False)

    summary = {
        "cohort": "GSE245561",
        "samples": list(raw_counts),
        "cells_raw": int(n0),
        "cells_after_qc": int(ad.n_obs),
        "n_clusters": int(ad.obs["cluster"].nunique()),
        "params_fixed": {
            "min_genes": MIN_GENES, "max_mito_pct": MAX_MITO_PCT, "n_hvg": N_HVG,
            "n_pcs": N_PCS, "n_neighbors": N_NEIGHBORS, "leiden_res": LEIDEN_RES,
            "markers": "wilcoxon top %d" % TOP_N_MARKERS,
        },
        "not_an_accuracy": "no author per-cell annotation exists; this is reproduction on an "
                           "independent cohort, anchored only to the paper's coarse cluster list",
        "author_anchor": AUTHOR_ANCHORS,
        "scoring_exclude": {k: sorted(v) for k, v in panel_excl.items()},
        "tie_policy": "kb_call is the class name only when the hit count is unique; equal top hit counts "
                      "are reported as TIE:<classes> and a zero-hit top is reported as "
                      "UNDECIDED:no_panel_hit. kb_top1 remains the mechanical ranking and must not be "
                      "quoted on its own.",
    }
    (OUT / "run_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    print("\n=== per cluster ===")
    print(res.to_string(index=False))
    print(f"\nOK -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())