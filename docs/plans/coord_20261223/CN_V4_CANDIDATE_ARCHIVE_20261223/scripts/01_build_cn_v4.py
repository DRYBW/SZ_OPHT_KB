#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 1: build cn_ref_v4.h5ad by re-organising the `epithelial cell`
leaf into corneal epithelial sub-leaves using the author_cell_type layer that already
travels with the cells in cn_ref_v2 (and in the source D002 obs).

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

Scope (PLAN_AMENDMENT_20261222_CNv4.md §1):
  * base = cn_ref_v2.h5ad; 18 of its 19 leaves are copied verbatim (same cells, same X);
  * ONLY the `epithelial cell` leaf is re-organised. Sampling follows the cn_ref_v2 原法:
    dev-20 donor pool (same seed-2026 donor shuffle as build_cornea_splits.py), per-leaf
    cap 1500, pandas .sample(min(n,1500), random_state=2026);
  * new leaves = author_cell_type corneal branches (Corneal_superficial_TDC /
    Corneal_suprabasal_PMC / Corneal_basal_lTAC);
  * the residual `epithelial cell` leaf = cell_type=='epithelial cell' AND author not in
    the three corneal branches (the limbal LSC/LPC/eTAC/TDC_like remain) -> mutual
    exclusivity rule (external review §3.2 requirement 2): a cell belongs to exactly one leaf;
  * goblet: NO leaf (registered in the report only);
  * nothing in cn_ref_v2 / CN-v2 marker table / production repo is modified.
"""
import json
import os
import sys
import hashlib

import numpy as np
import pandas as pd
import h5py
import scipy.sparse as sp
import anndata as ad

sys.path.insert(0, "/mnt/D/EyeKB/plans/refmap_plan_20261201")
from subset_lib import read_obs, read_var_names, read_csr_rows, to_log2cpm  # noqa: E402

OUT = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
REFMAP = "/mnt/D/EyeKB/plans/refmap_plan_20261201"
REF_V2 = f"{REFMAP}/cn_ref_v2.h5ad"
D002 = "/mnt/D/OcularKB/data/D002_ocularsurface/D002_allcells_578K.h5ad"
CHEN = {"chen_cornea", "chen_limbus", "chen_sclera", "chen_pub_GSE153515"}
SEED, CAP = 2026, 1500
N_DEV = 20

CORNEAL_AUTH = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
NEW_LEAVES = CORNEAL_AUTH + ["epithelial cell"]   # residual generic leaf last
MAJOR = "Epithelium"

log = []


def P(*a):
    s = " ".join(str(x) for x in a)
    log.append(s)
    print(s)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    # ---------- 0. CN-v2 base ----------
    ref2 = ad.read_h5ad(REF_V2)
    P(f"[base] cn_ref_v2 {ref2.shape} leaves={ref2.obs['cell_type'].nunique()} "
      f"sha256={sha(REF_V2)}")
    v2_genes = list(ref2.var_names)
    v2_obs = ref2.obs.copy()
    is_epi_v2 = v2_obs["cell_type"].astype(str).values == "epithelial cell"
    P(f"[base] epithelial cell leaf in v2 = {int(is_epi_v2.sum())} cells; "
      f"other 18 leaves = {int((~is_epi_v2).sum())} cells")

    # ---------- 1. dev-20 donor pool (same seed-2026 shuffle as build_cornea_splits.py) ----------
    h = h5py.File(D002, "r")
    obs = read_obs(h)
    var_src = read_var_names(h)
    n_var = len(var_src)
    obs["_pos"] = np.arange(len(obs))
    lg = obs["celltype_legency"].astype(str).str.contains("Fetal", na=False)
    P(f"[src] D002 {len(obs):,} cells; fetal removed {int(lg.sum()):,}")
    obs = obs[~lg].copy()
    chen = obs[obs["study"].astype(str).isin(CHEN)].copy()
    donors = sorted(chen["donor_id"].astype(str).unique())
    rng = np.random.default_rng(SEED)
    rng.shuffle(donors)
    dev = set(donors[:N_DEV])
    pool = chen[chen["donor_id"].astype(str).isin(dev)].copy()
    P(f"[src] chen donors={len(donors)} dev20={len(dev)} pool={len(pool):,}")

    epi_pool = pool[pool["cell_type"].astype(str) == "epithelial cell"].copy()
    P(f"[src] dev-20 pool cell_type='epithelial cell' = {len(epi_pool):,}")
    auth_dev = epi_pool["author_cell_type"].astype(str).value_counts()
    P("[src] dev-20 epithelial author breakdown: " + json.dumps(auth_dev.to_dict(), ensure_ascii=False))

    # ---------- 2. per-leaf sampling (cn_ref_v2 原法: min(n,1500), random_state=SEED) ----------
    picked = {}
    avail = {}
    for leaf in NEW_LEAVES:
        if leaf == "epithelial cell":
            sub = epi_pool[~epi_pool["author_cell_type"].astype(str).isin(CORNEAL_AUTH)]
        else:
            sub = epi_pool[epi_pool["author_cell_type"].astype(str) == leaf]
        avail[leaf] = int(len(sub))
        s = sub.sample(min(len(sub), CAP), random_state=SEED) if len(sub) else sub
        picked[leaf] = s
        P(f"[sample] {leaf:26s} available={len(sub):7,d} sampled={len(s):5d} "
          f"donors={s['donor_id'].nunique() if len(s) else 0} studies={s['study'].nunique() if len(s) else 0}")

    allsel = pd.concat(picked.values()).sort_values("_pos")
    assert allsel.index.is_unique
    pos = allsel["_pos"].values.astype(np.int64)
    P(f"[src] reading raw counts for {len(pos):,} cells ...")
    M = read_csr_rows(h["raw"]["X"], pos, n_var)
    h.close()
    X = to_log2cpm(M)
    P(f"[norm] log2(1+CPM) max={float(X.max()):.3f}")

    # symbol dedupe (same logic as v1/v2: keep the column with the largest column sum)
    vn = np.array(var_src, dtype=object)
    uniq, cnt = np.unique(vn, return_counts=True)
    dup = uniq[cnt > 1]
    colsum = np.asarray(X.sum(axis=0)).ravel()
    keep_mask = np.ones(len(vn), bool)
    for s in dup:
        idx = np.where(vn == s)[0]
        keep_mask[idx] = False
        keep_mask[idx[np.argmax(colsum[idx])]] = True
    P(f"[genes] dedupe -{int((~keep_mask).sum())} -> {int(keep_mask.sum()):,}")

    # align to cn_ref_v2 var space
    v2_pos = {g: j for j, g in enumerate(v2_genes)}
    src_keep = np.where(keep_mask)[0]
    remap, tgt = [], []
    for s in src_keep:
        t = v2_pos.get(vn[s])
        if t is not None:
            remap.append(s)
            tgt.append(t)
    remap = np.array(remap)
    tgt = np.array(tgt)
    Xs = X[:, remap].tocoo()
    X_al = sp.csr_matrix((Xs.data, (Xs.row, tgt[Xs.col])), shape=(X.shape[0], len(v2_genes)))
    X_al = X_al.astype(np.float32)
    P(f"[align] mapped {len(remap):,}/{len(v2_genes):,} genes; v2-only zero-filled={len(v2_genes)-len(remap)}")

    # ---------- 3. assemble cn_ref_v4 ----------
    # 3a. the 18 untouched leaves, in cn_ref_v2 row order
    base_mask = ~is_epi_v2
    base_obs = v2_obs[base_mask].copy()
    base_X = ref2.X.tocsr()[base_mask]

    # 3b. the 4 re-built epithelial leaves, in source position order
    rows_new = []
    for leaf in NEW_LEAVES:
        sel = picked[leaf]
        idx_sorted = np.sort(sel.index.values)
        rows_sorted = allsel.index.get_indexer(idx_sorted)
        rows_new.append((leaf, rows_sorted, allsel.iloc[rows_sorted]))
    new_o = pd.concat([o for _, _, o in rows_new])
    new_leaf_names = np.concatenate([[leaf] * len(r) for leaf, r, _ in rows_new])
    new_rows = np.concatenate([r for _, r, _ in rows_new])

    n_new = len(new_o)
    new_obs = pd.DataFrame({
        "majorclass": MAJOR,
        "cell_type": new_leaf_names,
        "author_cell_type": new_o["author_cell_type"].astype(str).values,
        "donor_id": new_o["donor_id"].astype(str).values,
        "study": new_o["study"].astype(str).values,
        "tissue": new_o["tissue"].astype(str).values,
        "count_mode": "scRNA_exon",
        "source_file": "D002_ocularsurface/Chen4",
        "marker_n_detected": -1,
    }, index=[f"EP4{i:05d}" for i in range(n_new)])

    new_X = X_al[new_rows]
    obs4 = pd.concat([base_obs[list(new_obs.columns)], new_obs])
    X4 = sp.vstack([base_X, new_X], format="csr").astype(np.float32)
    ref4 = ad.AnnData(X=X4, obs=obs4, var=pd.DataFrame(index=pd.Index(v2_genes)))
    ref4.uns["norm"] = "log2(1+CPM) from raw counts (18 leaves inherited from cn_ref_v2; epithelial compartment re-sampled from D002 raw)"
    ref4.uns["cn_v4"] = {
        "version": "CN-v4",
        "parent": "CN-v2",
        "leaf_change": "`epithelial cell` leaf re-organised by obs.author_cell_type into 3 corneal sub-leaves + residual limbal/generic `epithelial cell`",
        "new_leaves": CORNEAL_AUTH,
        "residual_leaf": "epithelial cell (author not in " + "|".join(CORNEAL_AUTH) + ")",
        "sampling": {"donor_pool": "dev-20 (seed 2026 shuffle of 28 chen donors)", "cap": CAP, "seed": SEED,
                     "method": "pandas .sample(min(n,cap), random_state=2026) per leaf"},
        "goblet": "no leaf (registered only: 312 cells / 3 donors, donors already in CN-v2)",
    }
    op = f"{OUT}/cn_ref_v4.h5ad"
    ref4.write_h5ad(op, compression="gzip")
    P(f">> {op} {ref4.shape} leaves={ref4.obs['cell_type'].nunique()} "
      f"major={ref4.obs['majorclass'].nunique()} donors={ref4.obs['donor_id'].nunique()}")

    # ---------- 4. per-leaf accounting (n_cells / n_donors / n_studies; both 记账 lines) ----------
    rows = []
    for leaf, sub in ref4.obs.groupby("cell_type", observed=True):
        st = sub["study"].astype(str).value_counts().sort_index()
        dn = sub["donor_id"].astype(str).value_counts()
        rows.append({
            "leaf": str(leaf), "majorclass": str(sub["majorclass"].astype(str).mode()[0]),
            "n_cells": int(len(sub)), "n_donors": int(sub["donor_id"].nunique()),
            "n_studies": int(sub["study"].nunique()),
            "studies": ";".join(f"{k}:{v}" for k, v in st.items()),
            "max_cells_per_donor": int(dn.max()),
            "donor_share_top1": round(float(dn.max() / len(sub)), 3),
            "count_mode": ";".join(sorted(sub["count_mode"].astype(str).unique())),
            "cell_count_hits_cap_1500": bool(len(sub) >= CAP),
            "donor_diversity_ge_10": bool(sub["donor_id"].nunique() >= 10),
            "source_position": "new" if str(leaf) in NEW_LEAVES else "inherited_cn_ref_v2",
        })
    lt = pd.DataFrame(rows).sort_values(["source_position", "n_cells", "leaf"],
                                       ascending=[True, False, True])
    lt.to_csv(f"{OUT}/tables/T01_CN_V4_PER_LEAF.tsv", sep="\t", index=False)
    P("[leaf] per-leaf table -> T01_CN_V4_PER_LEAF.tsv")
    P("[leaf] " + lt[["leaf", "n_cells", "n_donors", "n_studies"]].to_string(index=False).replace("\n", "\n        "))

    # ---------- 5. sampling ledger (available vs sampled) + goblet registry ----------
    led = [{"leaf": k, "available_dev20_pool": avail[k], "sampled": int(len(picked[k])),
            "hit_cap": bool(avail[k] >= CAP), "shortfall_vs_cap": max(0, CAP - int(len(picked[k]))),
            "n_donors": int(picked[k]["donor_id"].nunique()),
            "n_studies": int(picked[k]["study"].nunique())} for k in NEW_LEAVES]
    pd.DataFrame(led).to_csv(f"{OUT}/tables/T02_CN_V4_SAMPLING_LEDGER.tsv", sep="\t", index=False)

    meta = {
        "cn_ref_v2_sha256": sha(REF_V2),
        "cn_ref_v4_sha256": sha(op),
        "n_cells": int(ref4.n_obs), "n_leaves": int(ref4.obs["cell_type"].nunique()),
        "n_major": int(ref4.obs["majorclass"].nunique()),
        "n_donors": int(ref4.obs["donor_id"].nunique()),
        "dev20_donors": sorted(dev),
        "available": avail, "sampled": {k: int(len(v)) for k, v in picked.items()},
        "inherited_cells": int(base_mask.sum()),
        "goblet": {"leaf_built": False,
                   "n_cells_in_source": 312, "n_donors": 3,
                   "donors": ["Hu0216", "Hu0220", "Hu0235"],
                   "reason": "312 cells / 3 donors, all 3 donors already in cn_ref_v2 -> donor-confounded; not built (plan amendment §1)"},
    }
    json.dump(meta, open(f"{OUT}/work/build_cn_v4_meta.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    open(f"{OUT}/logs/01_build_cn_v4.log", "w", encoding="utf-8").write("\n".join(log) + "\n")
    P("[done]")


if __name__ == "__main__":
    main()
