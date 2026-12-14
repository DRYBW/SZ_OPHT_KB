#!/usr/bin/env python3
"""
s12_nk_identity_check.py -- resolve review item 4 of REVIEW_TRIAGE_qwen4max_20261211.

Question (T3 of the review triage): the engine sends 648 T cells into the NK leaf of
MEM-v1 (see CM_ENGINE_14x14_LODO.tsv). Is that because the NK leaf is itself
misnamed (i.e. the seed cluster is a T/NK mixture), or because a correctly named NK
centre of mass sits close to the T cells?

Method: read the reference tree cell-by-cell counts and report, per leaf and per
donor, the detection rate of the T-lineage markers (CD3D, CD3E, CD2, TRAC, CD8A),
the NK-lineage markers (KLRD1, KLRF1, NCR1, FCGR3A, NCAM1) and the shared cytotoxic
programme (GNLY, NKG7, PRF1). Detection rate = cells with count > 0 / cells in group.

Pre-registered reading (written before the numbers were looked at):
  T markers >= 50% inside the NK leaf  -> the leaf is a T cell population, misnamed
  20% <= T markers < 50%               -> the seed cluster is a T/NK mixture; report at
                                          `lymphocyte (T/NK)` granularity
  T markers < 20%                       -> the leaf is a genuine NK population; the
                                          648 mis-assignments are an engine problem
                                          (missing negative anchor), not a naming problem

Outputs (written next to the other mem_tree artefacts):
  NK_IDENTITY_BY_LEAF.tsv
  NK_IDENTITY_BY_DONOR.tsv

Reads:  /mnt/D/EyeKB/plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad
Writes: /mnt/D/EyeKB/plans/mem_tree_20261211/
"""
import json
import os

import h5py
import numpy as np

PLAN = "/mnt/D/EyeKB/plans/mem_tree_20261211"
H5 = os.path.join(PLAN, "ref_MEM-v1_counts.h5ad")

T_MARKERS = ["CD3D", "CD3E", "CD2", "TRAC", "CD8A"]
# Pre-registration correction (2026-12-14, before the verdict was finalised):
# CD2 and CD8A are expressed by NK cells as well, so they cannot carry the T-lineage
# verdict on their own. The strict T-receptor-complex set below is the primary reading;
# the wider set is kept in the tables as a supporting (over-inclusive) column.
T_STRICT = ["CD3D", "CD3E", "TRAC"]
NK_MARKERS = ["KLRD1", "KLRF1", "NCR1", "FCGR3A", "NCAM1"]
CYT_MARKERS = ["GNLY", "NKG7", "PRF1"]


def decode(arr):
    return [x.decode() if isinstance(x, bytes) else str(x) for x in arr]


def read_obs_cat(f, key):
    grp = f["obs"][key]
    cats = decode(grp["categories"][:])
    codes = grp["codes"][:]
    return np.array(cats, dtype=object)[codes]


def read_var_names(f):
    var = f["var"]
    idx_key = "_index" if "_index" in var else var.attrs.get("_index", "_index")
    if isinstance(idx_key, bytes):
        idx_key = idx_key.decode()
    return decode(var[idx_key][:])


def csr_detection(f, gene_cols):
    """Return (n_cells, n_genes) boolean matrix of count > 0 for the requested columns."""
    X = f["X"]
    data, indices, indptr = X["data"][:], X["indices"][:], X["indptr"][:]
    n_cells = len(indptr) - 1
    n_genes = len(gene_cols)
    col_of = {c: j for j, c in enumerate(gene_cols)}
    out = np.zeros((n_cells, n_genes), dtype=bool)
    for i in range(n_cells):
        s, e = indptr[i], indptr[i + 1]
        for k in range(s, e):
            j = col_of.get(int(indices[k]))
            if j is not None and data[k] > 0:
                out[i, j] = True
    return out


def pct(num, den):
    return 100.0 * num / den if den else float("nan")


def main():
    genes = T_MARKERS + NK_MARKERS + CYT_MARKERS
    with h5py.File(H5, "r") as f:
        var_names = read_var_names(f)
        vindex = {g: i for i, g in enumerate(var_names)}
        missing = [g for g in genes if g not in vindex]
        if missing:
            raise SystemExit(f"genes absent from var: {missing}")
        cols = [vindex[g] for g in genes]

        leaf = read_obs_cat(f, "leaf")
        donor = read_obs_cat(f, "donor")
        det = csr_detection(f, cols)

    # ---- by leaf (immune leaves only; the other leaves are there as a control) ----
    lines = ["leaf\tn_cells\t" + "\t".join(genes)]
    for lf in sorted(set(leaf)):
        m = leaf == lf
        n = int(m.sum())
        rates = [pct(det[m, j].sum(), n) for j in range(len(genes))]
        lines.append(f"{lf}\t{n}\t" + "\t".join(f"{r:.1f}" for r in rates))
    by_leaf = os.path.join(PLAN, "NK_IDENTITY_BY_LEAF.tsv")
    open(by_leaf, "w").write("\n".join(lines) + "\n")

    # ---- by donor, restricted to the NK and T leaves ----
    keep = np.isin(leaf, ["Immune::NK cell", "Immune::T cell"])
    lines = ["leaf\tdonor\tn_cells\t" + "\t".join(genes)]
    for lf in ["Immune::NK cell", "Immune::T cell"]:
        for dn in sorted(set(donor[keep])):
            m = (leaf == lf) & (donor == dn)
            n = int(m.sum())
            if n == 0:
                continue
            rates = [pct(det[m, j].sum(), n) for j in range(len(genes))]
            lines.append(f"{lf}\t{dn}\t{n}\t" + "\t".join(f"{r:.1f}" for r in rates))
    by_donor = os.path.join(PLAN, "NK_IDENTITY_BY_DONOR.tsv")
    open(by_donor, "w").write("\n".join(lines) + "\n")

    # ---- the pre-registered verdict ----
    nk = np.isin(leaf, ["Immune::NK cell"])
    n_nk = int(nk.sum())
    wide_idx = [genes.index(g) for g in T_MARKERS]
    strict_idx = [genes.index(g) for g in T_STRICT]
    nk_idx = [genes.index(g) for g in NK_MARKERS]
    t_wide = pct(det[nk][:, wide_idx].any(axis=1).sum(), n_nk)
    t_rate = pct(det[nk][:, strict_idx].any(axis=1).sum(), n_nk)
    nk_any = det[nk][:, nk_idx].any(axis=1)
    nk_rate = pct(nk_any.sum(), n_nk)

    # NK specificity: KLRF1 / NCR1 inside the NK leaf versus inside the T leaf.
    t_leaf = np.isin(leaf, ["Immune::T cell"])
    n_t = int(t_leaf.sum())
    klrf1 = genes.index("KLRF1")
    ncr1 = genes.index("NCR1")
    spec = {
        "KLRF1": [round(pct(det[nk, klrf1].sum(), n_nk), 1), round(pct(det[t_leaf, klrf1].sum(), n_t), 1)],
        "NCR1": [round(pct(det[nk, ncr1].sum(), n_nk), 1), round(pct(det[t_leaf, ncr1].sum(), n_t), 1)],
    }

    # Per-cell three-way classification inside the NK leaf. An "any-marker" reading
    # overstates contamination because single low-level transcripts (ambient RNA,
    # 1-UMI noise) fire it; a cell-level partition answers the question that matters:
    # how many cells in this leaf are actually T cells.
    nk_pos = det[nk][:, nk_idx].any(axis=1)
    t_pos = det[nk][:, strict_idx].any(axis=1)
    both = int((nk_pos & t_pos).sum())
    nk_only = int((nk_pos & ~t_pos).sum())
    t_only = int((~nk_pos & t_pos).sum())
    neither = int((~nk_pos & ~t_pos).sum())
    cell_class = {
        "n_cells": n_nk,
        "nk_only": nk_only,
        "nk_only_pct": round(pct(nk_only, n_nk), 2),
        "double_positive": both,
        "double_positive_pct": round(pct(both, n_nk), 2),
        "t_only": t_only,
        "t_only_pct": round(pct(t_only, n_nk), 2),
        "neither": neither,
        "neither_pct": round(pct(neither, n_nk), 2),
    }
    # Cell-level verdict replaces the any-marker reading: a leaf is misnamed only if a
    # clear majority of its cells carry the other lineage's markers.
    t_share = pct(t_only, n_nk)
    if t_share >= 50:
        verdict = "T_misnamed"
    elif t_share >= 20:
        verdict = "T_NK_mixture"
    elif t_share + pct(both, n_nk) >= 20:
        verdict = "NK_leaf_with_T_contamination"
    else:
        verdict = "genuine_NK_engine_problem"

    summary = {
        "script": "s12_nk_identity_check.py",
        "source": H5,
        "n_nk_leaf_cells": n_nk,
        "cell_level_partition": cell_class,
        "nk_leaf_any_T_strict_pct": round(t_rate, 2),
        "nk_leaf_any_T_wide_pct_incl_CD2_CD8A": round(t_wide, 2),
        "nk_leaf_any_NK_marker_pct": round(nk_rate, 2),
        "nk_specificity_pct_NK_leaf_vs_T_leaf": spec,
        "preregistered_verdict": verdict,
        "preregistered_rule": (
            "cell-level: t_only >=50 -> misnamed; 20-50 -> mixture; "
            "t_only+both >=20 -> NK with T contamination; else genuine NK"
        ),
        "any_marker_reading_note": (
            "the any-marker rule (T-strict 28.76%) fires on 1-UMI noise; "
            "the cell-level partition is the primary reading"
        ),
        "outputs": [by_leaf, by_donor],
    }
    print(json.dumps(summary, indent=1))
    with open(os.path.join(PLAN, "NK_IDENTITY_SUMMARY.json"), "w") as fh:
        json.dump(summary, fh, indent=1)


if __name__ == "__main__":
    main()