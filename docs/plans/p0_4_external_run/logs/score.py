#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P0-4 A4 五类评分 + 表 A–E（模板 = plans/random_blind_20261221/scripts/05_score.py）

口径（预注册 §5.3 照录）：
  五类 = same_cl / subsumed / mismatch / abstain / unmappable；五类之和 = N
  主轨（承重宽口径）= (same_cl + subsumed)/N；严格档 = same_cl/N（并列，不承重）
  coverage = (same_cl+subsumed+mismatch)/N；abstain/unmappable 留在分母
  kb_lacks_class = mismatch 的单列子项（不并入）
臂：kb（主）、tree_cnv2（并列主树臂）、baseline（公平 marker 基线）；
    tree_cnv3 = 诊断臂（闸 OUT_OF_DOMAIN），读数另表，不得称准确率。
"""
import collections
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
import anndata as ad

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = os.path.join(RUN, "08_score")
REPO = "/home/ubuntu/EYEKB_REPO"
ALIGN = os.path.join(REPO, "kb/markers/markers_cl_alignment_v2_unified.json")
LEAF2CL = {
    "tree_cnv2": "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json",
    "tree_cnv3": "/mnt/D/EyeKB/plans/cornea_on_gap_20261207/CN-v3__leaf_to_cl.json",
}
TREEMAP = {
    "tree_cnv2": os.path.join(RUN, "06_tree/A4_CN-v2/work/map.json"),
    "tree_cnv3": os.path.join(RUN, "06_tree/A4_CN-v3/work/map.json"),
}
VERDICTS = ["same_cl", "subsumed", "mismatch", "abstain", "unmappable"]
SEED, NBOOT = 42, 1000

sys.path.insert(0, "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts")
import s0_common as SC  # noqa: E402

terms = SC.load_cl(SC.OBO_BASE)
memo = {}


def rel(tcl, pcl, present):
    if not present:
        return "abstain"
    if not tcl or not pcl:
        return "unmappable"
    return SC.relate(tcl, pcl, terms, memo)


def sub_direction(tcl, pcl, verdict):
    """subsumed 的方向拆分：we_finer = 预测比真值更细（真值是预测的祖先）。"""
    if verdict != "subsumed":
        return ""
    if tcl in SC.ancestors(pcl, terms, memo):
        return "we_finer"
    if pcl in SC.ancestors(tcl, terms, memo):
        return "we_coarser"
    return "unknown"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pct(a, b):
    return round(100.0 * a / b, 2) if b else float("nan")


# ------------------------------------------------------------------ inputs
truth = pd.read_csv(os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv"), sep="\t", dtype=str)
lmapdf = pd.read_csv(os.path.join(OUT, "LABEL_MAP_A4_v1.tsv"), sep="\t", dtype=str).fillna("")
lmap = {r["label"]: (r["cl_id"] or "") for _, r in lmapdf.iterrows()}

proc = ad.read_h5ad(os.path.join(RUN, "05_kb/A4_run1/stage_a/processed.h5ad"), backed="r")
cc = proc.obs[["cluster"]].copy()
cc.index = cc.index.astype(str)
cc["cluster"] = cc["cluster"].astype(str)
cc.to_csv(os.path.join(OUT, "cell_cluster.tsv"), sep="\t", index_label="cell_id")

df = truth.merge(cc.reset_index(), on="cell_id", how="inner")
print(f"[score] truth cells={len(truth)} processed={len(cc)} labelled_joined={len(df)}")
assert len(df) == len(truth), "every rds (author-labelled) cell must be in processed.h5ad"
n_unlabelled = len(cc) - len(df)
print(f"[score] processed cells without author label (dropped by authors' QC): {n_unlabelled}")

align = json.load(open(ALIGN, encoding="utf-8"))["labels"]


def align_cl(name):
    if not name:
        return None, "no_candidate"
    base = name.split("::")[-1]
    rec = align.get(base) or align.get(name)
    if rec is None:
        return None, "not_in_alignment"
    if rec.get("status") == "mapped" and rec.get("cl_id"):
        return rec["cl_id"], "mapped"
    return None, rec.get("status") or "unmapped"


rep = json.load(open(os.path.join(RUN, "05_kb/A4_run1/annotation_evidence_report.json"), encoding="utf-8"))
kb_by_cl = {str(c["cluster"]): c for c in rep["clusters"]}

leaf2cl = {}
for arm, p in LEAF2CL.items():
    d = json.load(open(p, encoding="utf-8"))
    m = d.get("map", d)
    base_map = {k: (v.get("cl_id") if isinstance(v, dict) else v) or "" for k, v in m.items()}
    # CN-v3 的 leaf_to_cl 键带 "Major::leaf" 前缀（前缀内后缀唯一，实测 14 键无冲突）→ 加后缀别名
    out = dict(base_map)
    suf = {}
    for k, v in base_map.items():
        suf.setdefault(k.split("::")[-1], []).append(v)
    for k, vs in suf.items():
        if len(set(vs)) == 1:
            out.setdefault(k, vs[0])
    leaf2cl[arm] = out

tree_agg = {}
for arm, mp in TREEMAP.items():
    agg, nmap = SC.aggregate_cluster(mp, os.path.join(OUT, "cell_cluster.tsv"))
    tree_agg[arm] = agg
    print(f"[score] {arm} aggregated clusters={len(agg)} mapped_cells={nmap}")

base = pd.read_csv(os.path.join(RUN, "07_baseline/BASELINE_TOP1.tsv"), sep="\t", dtype=str)
base_top = dict(zip(base["cluster"].astype(str), base["baseline_top1"]))

# KB 类 → CL 全集（用于 kb_lacks_class）
kb_class_cl = {rec["cl_id"] for rec in align.values()
               if isinstance(rec, dict) and rec.get("status") == "mapped" and rec.get("cl_id")}
desc_index = {}


def kb_has_lineage(tcl):
    """真值 CL 支系在 KB 候选类里有没有任何类（自身 / 祖先链 / 后代）。"""
    if tcl in kb_class_cl:
        return True
    anc = SC.ancestors(tcl, terms, memo)
    if anc & kb_class_cl:
        return True
    desc = SC.descendants(tcl, terms, desc_index)
    if desc & kb_class_cl:
        return True
    return False


# ------------------------------------------------------------------ per cluster
cl_total = cc["cluster"].value_counts().to_dict()
rows = []
for cl, g in df.groupby("cluster", sort=lambda x: sorted(x, key=int)):
    cl = str(cl)
    n = len(g)
    cnt = collections.Counter(g["author_label"])
    top = cnt.most_common()
    modal, modal_n = top[0]
    tied = [k for k, v in top if v == modal_n]
    tcl = lmap.get(modal, "")

    c = kb_by_cl.get(cl, {})
    ranking = ((c.get("kb_marker") or {}).get("celltype_ranking") or [])
    kb_raw = ranking[0]["cell_type"] if ranking else ""
    kb_nsh = ranking[0].get("n_shared") if ranking else ""
    kb_pcl, kb_st = align_cl(kb_raw if kb_raw else None)
    kb_v = rel(tcl, kb_pcl, bool(kb_raw))

    braw = base_top.get(cl, "")
    b_pred = "" if braw in ("", "abstain") else braw
    b_pcl, b_st = align_cl(b_pred if b_pred else None)
    b_v = rel(tcl, b_pcl, bool(b_pred))

    rec = dict(cluster=cl, n_cells=n, n_cells_total_cluster=int(cl_total.get(cl, n)),
               n_cells_minus_labelled=int(cl_total.get(cl, n)) - n,
               modal_author_label=modal,
               modal_frac=round(modal_n / n, 4),
               mixed_cluster=int(modal_n / n < 0.80),
               tie_labels=";".join(tied), n_author_labels=len(cnt),
               truth_cl=tcl,
               kb_top_candidate_raw=kb_raw, kb_top_candidate=(kb_raw.split("::")[-1] if kb_raw else ""),
               kb_top_n_shared=kb_nsh, kb_align_status=kb_st, kb_pred_cl=kb_pcl or "", kb_verdict=kb_v,
               baseline_top1=braw, baseline_align_status=b_st, baseline_pred_cl=b_pcl or "",
               baseline_verdict=b_v, kb_lacks_class="")
    for arm in ("tree_cnv2", "tree_cnv3"):
        a = tree_agg[arm].get(cl)
        leaf = a["leaf"] if a else ""
        pcl = leaf2cl[arm].get(leaf, "")
        v = rel(tcl, pcl, bool(leaf))
        rec[f"{arm}_leaf"] = leaf
        rec[f"{arm}_vote_frac"] = a["vote_frac"] if a else ""
        rec[f"{arm}_pred_cl"] = pcl or ""
        rec[f"{arm}_verdict"] = v
    if kb_v == "mismatch":
        rec["kb_lacks_class"] = "NA_truth_unmappable" if not tcl else ("YES" if not kb_has_lineage(tcl) else "NO")
    rows.append(rec)

pc = pd.DataFrame(rows)
arm_cols = {"kb": "kb_verdict", "tree_cnv2": "tree_cnv2_verdict",
            "baseline": "baseline_verdict", "tree_cnv3": "tree_cnv3_verdict"}
for arm, col in arm_cols.items():
    pc[f"{arm}_wide"] = pc[col].isin(["same_cl", "subsumed"]).astype(int)
    pc[f"{arm}_strict"] = (pc[col] == "same_cl").astype(int)
pc.to_csv(os.path.join(OUT, "PER_CLUSTER.tsv"), sep="\t", index=False)

N_CL = len(pc)
N_CELLS = int(pc["n_cells"].sum())

# ------------------------------------------------------------------ cell-level frame (pred = cluster-level)
cell = df[["cell_id", "cluster", "author_label", "donor", "sample"]].copy()
cell["truth_cl"] = [lmap.get(x, "") for x in cell["author_label"]]
predmap = {}
for arm, col in arm_cols.items():
    if arm == "kb":
        predmap[arm] = dict(zip(pc["cluster"], pc["kb_pred_cl"]))
    elif arm.startswith("tree"):
        predmap[arm] = dict(zip(pc["cluster"], pc[f"{arm}_pred_cl"]))
    else:
        predmap[arm] = dict(zip(pc["cluster"], pc["baseline_pred_cl"]))

for arm in arm_cols:
    pcl = cell["cluster"].map(predmap[arm]).fillna("")
    tcl = cell["truth_cl"].fillna("")
    v = [rel(t, p, bool(p)) for t, p in zip(tcl, pcl)]
    cell[f"{arm}_verdict"] = v
    cell[f"{arm}_wide"] = np.isin(v, ["same_cl", "subsumed"]).astype(int)
    cell[f"{arm}_strict"] = (np.asarray(v) == "same_cl").astype(int)

# ------------------------------------------------------------------ Table A
def five_counts(verdicts, n):
    c = collections.Counter(verdicts)
    out = {}
    for v in VERDICTS:
        out[f"n_{v}"] = int(c.get(v, 0))
        out[f"pct_{v}"] = pct(int(c.get(v, 0)), n)
    return out


ta_rows = []
for arm in ("kb", "tree_cnv2", "baseline", "tree_cnv3"):
    # cluster weight
    v = pc[arm_cols[arm]].tolist()
    res = five_counts(v, N_CL)
    wide_n = int(pc[f"{arm}_wide"].sum())
    strict_n = int(pc[f"{arm}_strict"].sum())
    res.update(dict(arm=arm, weight="cluster", denom=N_CL, wide_n=wide_n, wide_pct=pct(wide_n, N_CL),
                    strict_n=strict_n, strict_pct=pct(strict_n, N_CL),
                    coverage_pct=pct(N_CL - res["n_abstain"] - res["n_unmappable"], N_CL),
                    n_kb_lacks_class=int((pc["kb_lacks_class"] == "YES").sum()) if arm in ("kb", "tree_cnv2", "baseline", "tree_cnv3") else 0,
                    n_off_scope=0,
                    denom_rule=f"N = frozen Leiden clusters ({N_CL}) of blind input; abstain/unmappable kept in denominator"))
    if arm == "kb":
        res["n_kb_lacks_class"] = int((pc["kb_lacks_class"] == "YES").sum())
    else:
        res["n_kb_lacks_class"] = ""
    ta_rows.append(res)
    # cell weight
    v = cell[f"{arm}_verdict"].tolist()
    res = five_counts(v, N_CELLS)
    wide_n = int(cell[f"{arm}_wide"].sum())
    strict_n = int(cell[f"{arm}_strict"].sum())
    res.update(dict(arm=arm, weight="cell", denom=N_CELLS, wide_n=wide_n, wide_pct=pct(wide_n, N_CELLS),
                    strict_n=strict_n, strict_pct=pct(strict_n, N_CELLS),
                    coverage_pct=pct(N_CELLS - res["n_abstain"] - res["n_unmappable"], N_CELLS),
                    n_kb_lacks_class=int((pc.loc[pc["kb_lacks_class"] == "YES", "n_cells"]).sum()) if arm == "kb" else "",
                    n_off_scope=0,
                    denom_rule="N_cells = QC-passed cells with author label (22,042 of 26,329 processed; 4,287 h5 cells dropped by authors' QC have no truth); cluster-level prediction, per-cell truth"))
    ta_rows.append(res)

ta = pd.DataFrame(ta_rows)
# subsumed 方向拆分（cluster 级）
d1, d2 = [], []
for _, r in pc.iterrows():
    for arm in ("kb", "tree_cnv2", "baseline", "tree_cnv3"):
        pass
subdir = {}
for arm in ("kb", "tree_cnv2", "baseline", "tree_cnv3"):
    c = collections.Counter()
    tcol = "truth_cl"
    pcol = {"kb": "kb_pred_cl", "tree_cnv2": "tree_cnv2_pred_cl", "baseline": "baseline_pred_cl",
            "tree_cnv3": "tree_cnv3_pred_cl"}[arm]
    for _, r in pc.iterrows():
        d = sub_direction(r[tcol], r[pcol], r[arm_cols[arm]])
        if d:
            c[d] += 1
    subdir[arm] = c
ta["n_subsumed_we_finer_cluster"] = [subdir.get(r["arm"], collections.Counter()).get("we_finer", "") if r["weight"] == "cluster" else "" for _, r in ta.iterrows()]
ta["n_subsumed_we_coarser_cluster"] = [subdir.get(r["arm"], collections.Counter()).get("we_coarser", "") if r["weight"] == "cluster" else "" for _, r in ta.iterrows()]

cols = ["arm", "weight", "denom", "n_same_cl", "pct_same_cl", "n_subsumed", "pct_subsumed",
        "n_mismatch", "pct_mismatch", "n_abstain", "pct_abstain", "n_unmappable", "pct_unmappable",
        "wide_n", "wide_pct", "strict_n", "strict_pct", "coverage_pct", "n_kb_lacks_class",
        "n_off_scope", "n_subsumed_we_finer_cluster", "n_subsumed_we_coarser_cluster", "denom_rule"]
# 主表 = 非诊断臂；cn-v3 另表
main_arms = ("kb", "tree_cnv2", "baseline")
ta[ta["arm"].isin(main_arms)][cols].to_csv(os.path.join(OUT, "FIVE_CATEGORY.tsv"), sep="\t", index=False)
ta[ta["arm"] == "tree_cnv3"][cols].to_csv(os.path.join(OUT, "DIAGNOSTIC_CNv3_FIVE_CATEGORY.tsv"), sep="\t", index=False)

# union upper bound (non-primary) — 单列一行
uni_w = (pc["kb_wide"] | pc["tree_cnv2_wide"]).astype(int)
uni_s = (pc["kb_strict"] | pc["tree_cnv2_strict"]).astype(int)
with open(os.path.join(OUT, "UNION_UPPER_BOUND.tsv"), "w") as f:
    f.write("note\tweight\tn\tdenom\tpct\n")
    f.write(f"union_upper_bound(NON_PRIMARY; KB∪tree_CN-v2)\tcluster\t{int(uni_w.sum())}\t{N_CL}\t{pct(int(uni_w.sum()), N_CL)}\n")
    f.write(f"union_upper_bound(NON_PRIMARY; KB∪tree_CN-v2)\tcell\t{int(pc.loc[uni_w==1,'n_cells'].sum())}\t{N_CELLS}\t{pct(int(pc.loc[uni_w==1,'n_cells'].sum()), N_CELLS)}\n")
    f.write(f"union_strict_upper_bound(NON_PRIMARY)\tcluster\t{int(uni_s.sum())}\t{N_CL}\t{pct(int(uni_s.sum()), N_CL)}\n")
    f.write(f"union_strict_upper_bound(NON_PRIMARY)\tcell\t{int(pc.loc[uni_s==1,'n_cells'].sum())}\t{N_CELLS}\t{pct(int(pc.loc[uni_s==1,'n_cells'].sum()), N_CELLS)}\n")

# ------------------------------------------------------------------ Table B (endpoints)
tb = []
for arm in main_arms:
    for w in ("cluster", "cell"):
        base_row = ta[(ta["arm"] == arm) & (ta["weight"] == w)].iloc[0].to_dict()
        for ep in ("TOP1", "VERDICT"):
            r = {"arm": arm, "weight": w, "endpoint": ep,
                 "note": ("VERDICT≡TOP1：默认态无独立 verdict 字段（预注册 §5.1 允许并须写理由）" if ep == "VERDICT" else "")}
            for k in ("denom", "n_same_cl", "n_subsumed", "n_mismatch", "n_abstain", "n_unmappable",
                      "wide_pct", "strict_pct", "coverage_pct"):
                r[k] = base_row[k]
            tb.append(r)
pd.DataFrame(tb).to_csv(os.path.join(OUT, "TABLE_B_endpoints.tsv"), sep="\t", index=False)

# ------------------------------------------------------------------ Table D (per donor + bootstrap CI)
rng = np.random.default_rng(SEED)
donors = sorted(cell["donor"].unique().tolist())
td = []
for arm in main_arms:
    for d in donors:
        g = cell[cell["donor"] == d]
        c = collections.Counter(g[f"{arm}_verdict"])
        n = len(g)
        row = {"metric": f"{arm}__cell_weight", "donor_id": d, "donor_n": n,
               "n_same_cl": int(c.get("same_cl", 0)), "n_subsumed": int(c.get("subsumed", 0)),
               "n_mismatch": int(c.get("mismatch", 0)), "n_abstain": int(c.get("abstain", 0)),
               "n_unmappable": int(c.get("unmappable", 0)),
               "wide_pct": pct(int(g[f"{arm}_wide"].sum()), n),
               "strict_pct": pct(int(g[f"{arm}_strict"].sum()), n)}
        td.append(row)
    # donor bootstrap CI (seed=42, n=1000)
    cells_d = cell[cell["donor"].isin(donors)]
    boot_w, boot_s = [], []
    for _ in range(NBOOT):
        pick = rng.choice(donors, size=len(donors), replace=True)
        sub = pd.concat([cells_d[cells_d["donor"] == p] for p in pick])
        boot_w.append(100.0 * sub[f"{arm}_wide"].sum() / len(sub))
        boot_s.append(100.0 * sub[f"{arm}_strict"].sum() / len(sub))
    ci_w = (np.percentile(boot_w, 2.5), np.percentile(boot_w, 97.5))
    ci_s = (np.percentile(boot_s, 2.5), np.percentile(boot_s, 97.5))
    td.append({"metric": f"{arm}__donor_bootstrap_CI(seed={SEED},n={NBOOT})", "donor_id": "ALL3",
               "donor_n": len(cells_d), "n_same_cl": "", "n_subsumed": "", "n_mismatch": "",
               "n_abstain": "", "n_unmappable": "",
               "wide_pct": f"[{ci_w[0]:.2f}, {ci_w[1]:.2f}]",
               "strict_pct": f"[{ci_s[0]:.2f}, {ci_s[1]:.2f}]"})
pd.DataFrame(td).to_csv(os.path.join(OUT, "TABLE_D_per_donor.tsv"), sep="\t", index=False)

# ------------------------------------------------------------------ PAIRED_2x2
b = int(((pc["kb_wide"] == 1) & (pc["tree_cnv2_wide"] == 1)).sum())
k = int(((pc["kb_wide"] == 1) & (pc["tree_cnv2_wide"] == 0)).sum())
t = int(((pc["kb_wide"] == 0) & (pc["tree_cnv2_wide"] == 1)).sum())
n = int(((pc["kb_wide"] == 0) & (pc["tree_cnv2_wide"] == 0)).sum())
with open(os.path.join(OUT, "PAIRED_2x2.tsv"), "w") as f:
    f.write("cell\tweight\tn\tdenom\tpct\n")
    for name, v in (("both_wide", b), ("kb_only_wide", k), ("tree_only_wide", t), ("neither_wide", n)):
        f.write(f"{name}\tcluster\t{v}\t{N_CL}\t{pct(v, N_CL)}\n")
    f.write(f"union_upper_bound(NON_PRIMARY)\tcluster\t{int(uni_w.sum())}\t{N_CL}\t{pct(int(uni_w.sum()), N_CL)}\n")

# ------------------------------------------------------------------ summary print
print(ta[ta["arm"].isin(main_arms)][["arm", "weight", "denom", "n_same_cl", "n_subsumed", "n_mismatch",
                                      "n_abstain", "n_unmappable", "wide_pct", "strict_pct", "coverage_pct"]].to_string(index=False))
print("\nPAIRED_2x2: both=%d kb_only=%d tree_only=%d neither=%d (N=%d)" % (b, k, t, n, N_CL))
print("[score] DONE")
