#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pericyte check: the one category where the engine sits clearly below published values.

GSE165784 composition from the engine (PDR-only) gives pericytes 2.38%. A published
re-analysis of the same matrix puts the pericyte share of the stromal compartment
much higher and describes a pericyte-to-myofibroblast transitioning cluster that is
MCAM+/CSPG4+ with COL5A1. If such cells exist here, they would have been routed to
`Stromal::myofibroblast`, whose reference evidence is ACTA2/TAGLN/POSTN/COL1A1 —
pericytes are ACTA2+ as well, so the two leaves are not separated by ACTA2.

This script asks one narrow question: inside the cells called myofibroblast, is there
a cluster that carries the pericyte panel (RGS5, NOTCH3, ABCC9, PDGFRB, MCAM) at a
rate comparable to MEM-v1's own pericyte leaf?

Reads the same two objects as s15. Writes into composition_vs_published/.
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

PERI = ["RGS5", "NOTCH3", "ABCC9", "PDGFRB", "MCAM", "KCNJ8"]
MYO = ["POSTN", "COL1A1", "TAGLN", "CTHRC1", "FAP", "ACTA2"]


def rates(adata, genes, rows):
    var = list(map(str, adata.var_names))
    vindex = {g: i for i, g in enumerate(var)}
    X = adata.X
    idx = np.asarray(rows, dtype=int)
    out = {}
    for g in genes:
        if g not in vindex:
            out[g] = None
            continue
        col = X[idx, vindex[g]]
        arr = col.toarray().ravel() if hasattr(col, "toarray") else np.asarray(col).ravel()
        out[g] = float((arr > 0).mean())
    return out


def main():
    q = ad.read_h5ad(QUERY)
    obs_ids = list(map(str, q.obs_names))
    leiden = list(map(str, q.obs["leiden"]))
    row_of = {c: i for i, c in enumerate(obs_ids)}
    res = json.load(open(MAP))["results"]
    engine = {str(r["cell_id"]): r["cell_type"]["assignment"] for r in res}
    leaves = [engine.get(c, "UNMAPPED") for c in obs_ids]

    r = ad.read_h5ad(REF)
    ref_leaf = list(map(str, r.obs["leaf"]))
    ref_peri = [i for i, x in enumerate(ref_leaf) if x == "Mural::pericyte"]
    ref_myo = [i for i, x in enumerate(ref_leaf) if x == "Stromal::myofibroblast"]
    ref = {
        "MEM-v1 pericyte leaf": rates(r, PERI + MYO, ref_peri),
        "MEM-v1 myofibroblast leaf": rates(r, MYO + PERI, ref_myo),
    }

    rows_by_cluster = defaultdict(list)
    for i, (c, lf) in enumerate(zip(obs_ids, leaves)):
        if lf in ("Stromal::myofibroblast", "Stromal::activated fibroblast", "Mural::pericyte"):
            rows_by_cluster[(leiden[i], lf)].append(i)

    lines = []
    for (cl, lf), rows in sorted(rows_by_cluster.items(), key=lambda kv: -len(kv[1])):
        if len(rows) < 20:
            continue
        p = rates(q, PERI, rows)
        m = rates(q, MYO, rows)
        lines.append((cl, lf, len(rows), p, m))

    with open(OUT / "PERICYTE_CHECK.tsv", "w") as fh:
        cols = [k for k in ref]
        fh.write("cluster\tengine_leaf\tn_cells\t" +
                 "\t".join(PERI + MYO) + "\t" +
                 "\t".join(f"ref::{c}" for c in cols) + "\n")
        for cl, lf, k, p, m in lines:
            fh.write("\t".join([cl, lf, str(k)] +
                               [f"{p[g]*100:.1f}" if p[g] is not None else "NA" for g in PERI] +
                               [f"{m[g]*100:.1f}" if m[g] is not None else "NA" for g in MYO] +
                               [f"{ref[c][g]*100:.1f}" if ref[c][g] is not None else "NA"
                                for c in cols for g in (PERI + MYO)]) + "\n")

    print("reference pericyte leaf:", {g: round(v * 100, 1) for g, v in ref["MEM-v1 pericyte leaf"].items() if g in PERI})
    print("reference myofibroblast leaf:", {g: round(v * 100, 1) for g, v in ref["MEM-v1 myofibroblast leaf"].items() if g in PERI})
    print()
    for cl, lf, k, p, m in lines:
        print(f"cluster {cl:>3s} {lf:32s} n={k:5d}  "
              + " ".join(f"{g}={p[g]*100:5.1f}" for g in PERI if p[g] is not None)
              + " | " + " ".join(f"{g}={m[g]*100:5.1f}" for g in MYO if m[g] is not None))
    print(f"\n[written] {OUT/'PERICYTE_CHECK.tsv'}")


if __name__ == "__main__":
    main()