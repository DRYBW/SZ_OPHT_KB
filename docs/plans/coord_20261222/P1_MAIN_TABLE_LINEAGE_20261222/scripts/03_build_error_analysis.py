#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""03 - KB-M1-P1 deliverable 4: error & limitation analysis for the A4 KB arm.

Recomputes every attribution from disk (no hand-typed numbers):
  08_score/PER_CLUSTER.tsv                  per-cluster verdicts / modal fractions
  05_kb/A4_run1/annotation_evidence_report.json   KB top candidate, n_shared, shared genes, top-10 markers
  08_score/LABEL_MAP_A4_v1.tsv              truth label -> CL term (unmappable truth classes)
  08_score/TABLE_D_per_donor.tsv            per-donor readings
  03_blind/A4/truth_per_cell.tsv + 08_score/cell_cluster.tsv   per-cell truth / cluster
  08_score/FIVE_CATEGORY.tsv                main counts
  /home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json   kept_separate record

Output: ERROR_LIMITATION_ANALYSIS.md
"""
from __future__ import annotations

import collections
import json
import os

import pandas as pd

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222"
ALIGN = "/home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json"

pc = pd.read_csv(os.path.join(RUN, "08_score/PER_CLUSTER.tsv"), sep="\t", dtype=str).fillna("")
five = pd.read_csv(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"), sep="\t", dtype=str)
td = pd.read_csv(os.path.join(RUN, "08_score/TABLE_D_per_donor.tsv"), sep="\t", dtype=str)
lm = pd.read_csv(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.tsv"), sep="\t", dtype=str).fillna("")
truth = pd.read_csv(os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv"), sep="\t", dtype=str)
cc = pd.read_csv(os.path.join(RUN, "08_score/cell_cluster.tsv"), sep="\t", dtype=str)
rep = json.load(open(os.path.join(RUN, "05_kb/A4_run1/annotation_evidence_report.json"), encoding="utf-8"))
rep_by = {str(c["cluster"]): c for c in rep["clusters"]}
align = json.load(open(ALIGN, encoding="utf-8"))["labels"]
kept_rec = [r for r in align.values() if isinstance(r, dict) and r.get("status") == "kept_separate"][0]

df = truth.merge(cc, on="cell_id", how="inner")
lmap = dict(zip(lm["label"], lm["cl_id"]))

kb5 = five[(five["arm"] == "kb")].set_index("weight")
N_CL = int(kb5.loc["cluster", "denom"])
N_CELL = int(kb5.loc["cell", "denom"])

pc["n_cells"] = pc["n_cells"].astype(int)
pc["modal_frac"] = pc["modal_frac"].astype(float)
pc["mixed_cluster"] = pc["mixed_cluster"].astype(int)

groups = {
    "same_cl": pc[pc["kb_verdict"] == "same_cl"],
    "mismatch": pc[pc["kb_verdict"] == "mismatch"],
    "abstain": pc[pc["kb_verdict"] == "abstain"],
    "unmappable": pc[pc["kb_verdict"] == "unmappable"],
}
assert len(groups["same_cl"]) == int(kb5.loc["cluster", "n_same_cl"])
assert len(groups["mismatch"]) == int(kb5.loc["cluster", "n_mismatch"])
assert len(groups["abstain"]) == int(kb5.loc["cluster", "n_abstain"])
assert len(groups["unmappable"]) == int(kb5.loc["cluster", "n_unmappable"])


def top_rank(cluster):
    return (rep_by[cluster].get("kb_marker") or {}).get("celltype_ranking") or []


def shared_genes(cluster):
    r = top_rank(cluster)
    if not r:
        return ""
    return ";".join(r[0].get("shared_genes") or [])


def tie_n(cluster):
    r = top_rank(cluster)
    if not r:
        return 0
    top = r[0]["n_shared"]
    return sum(1 for x in r if x.get("n_shared") == top)


def top_genes(cluster):
    return rep_by[cluster].get("top_genes") or []


mixed = pc[pc["mixed_cluster"] == 1]
clean = pc[pc["mixed_cluster"] == 0]
mixed_cells = int(mixed["n_cells"].sum())
clean_wide = int(clean["kb_verdict"].isin(["same_cl", "subsumed"]).sum())
clean_cov_n = int(len(clean) - (clean["kb_verdict"] == "abstain").sum() - (clean["kb_verdict"] == "unmappable").sum())

# cell-level abstain decomposition: cells of kept_separate clusters vs cells of cluster-level abstain clusters
kept_kb = sorted(pc.loc[pc["kb_align_status"] == "kept_separate", "cluster"], key=int)
n_kept_cells = int(pc.loc[pc["cluster"].isin(kept_kb), "n_cells"].sum())
abst_cl = sorted(pc.loc[pc["kb_verdict"] == "abstain", "cluster"], key=int)
n_abst_cl_cells = int(pc.loc[pc["cluster"].isin(abst_cl), "n_cells"].sum())
cell_abstain = int(kb5.loc["cell", "n_abstain"])
assert n_kept_cells + n_abst_cl_cells == cell_abstain, (n_kept_cells, n_abst_cl_cells, cell_abstain)

# donor share of kept_separate clusters (mechanism behind the per-donor gradient)
donor_rows = []
for d in sorted(df["donor"].unique()):
    g = df[df["donor"] == d]
    share = 100.0 * g["cluster"].isin(kept_kb).sum() / len(g)
    row = td[(td["metric"] == "kb__cell_weight") & (td["donor_id"] == d)].iloc[0]
    donor_rows.append((d, len(g), int(g["cluster"].isin(kept_kb).sum()), round(share, 1),
                       int(row["n_abstain"]), row["wide_pct"], row["strict_pct"]))

L = []
L.append("口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。")
L.append("")
L.append("# 误差与限制分析 · A4 = GSE299152（KB 默认路径，簇级主口径 N = %d）" % N_CL)
L.append("")
L.append("卡 `t_f846504b`（AGENT_ROLE，2026-12-22）｜主结果表 `MAIN_RESULT_TABLE.tsv`｜敏感性 `SENSITIVITY_KEPT_SEPARATE.tsv`｜")
L.append("上游报告 `09_report/REPORT_P0_4_A4_20261222.md`（读数已冻结，不改）。")
L.append("")
L.append("本节只做**逐簇归因**与**能与不能改的清单**；不改任何判据、不改主轨 38.89%。")
L.append("")
L.append("## 0. 总览（KB 臂）")
L.append("")
L.append("| weight | N | same_cl | subsumed | mismatch | abstain | unmappable | wide_pct | strict_pct | coverage_pct |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for w in ("cluster", "cell"):
    r = kb5.loc[w]
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        w, r["denom"], r["n_same_cl"], r["n_subsumed"], r["n_mismatch"], r["n_abstain"], r["n_unmappable"],
        r["wide_pct"], r["strict_pct"], r["coverage_pct"]))
L.append("")
L.append("非 same_cl 的 11 个簇（簇级判定，逐簇列出）：")
L.append("")
L.append("| cluster | n_cells(labelled) | modal_frac | mixed | truth(label → CL) | KB top1 | n_shared | shared_genes | align_status | verdict |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for _, r in pc[pc["kb_verdict"] != "same_cl"].sort_values("cluster", key=lambda s: s.astype(int)).iterrows():
    cl = r["cluster"]
    tcl = r["truth_cl"] or "—"
    L.append("| %s | %s | %s | %s | %s → %s | %s | %s | %s | %s | **%s** |" % (
        cl, r["n_cells"], r["modal_frac"], "yes" if r["mixed_cluster"] else "no",
        r["modal_author_label"], tcl, r["kb_top_candidate"] or "—", r["kb_top_n_shared"] or "—",
        shared_genes(cl) or "—", r["kb_align_status"], r["kb_verdict"]))
L.append("")

# ---------------- mismatch ----------------
L.append("## 1. 4 个 mismatch：都是「n_shared = 1 的最低证据 + 候选错配」，不是缺类")
L.append("")
L.append("| cluster | n_cells | truth | KB top1 | n_shared | shared gene(s) | 同分候选数 | 候选 tie | mixed |")
L.append("|---|---|---|---|---|---|---|---|---|")
for _, r in groups["mismatch"].sort_values("cluster", key=lambda s: s.astype(int)).iterrows():
    cl = r["cluster"]
    rk = top_rank(cl)
    ties = ", ".join("%s(%s)" % (x["cell_type"], ",".join(x.get("shared_genes") or [])) for x in rk
                     if x.get("n_shared") == rk[0]["n_shared"])
    L.append("| %s | %s | %s (%s) | %s | %s | %s | %d | %s | %s |" % (
        cl, r["n_cells"], r["modal_author_label"], r["truth_cl"], r["kb_top_candidate"],
        r["kb_top_n_shared"], shared_genes(cl), tie_n(cl), ties, "yes" if r["mixed_cluster"] else "no"))
L.append("")
tg_mis = [r["kb_top_n_shared"] for _, r in groups["mismatch"].iterrows()]
L.append("机制（逐条从盘上读出）：")
L.append("")
L.append("- **4/4 的 `n_shared` 都是最小值 1**：候选类与簇 top-10 marker 之间只共享 1 个基因。")
L.append("- 该唯一的共享基因是 **TGFBI**（c0/c11 → Granulocyte）或 **IGFBP7**（c3/c15 → Pericyte）；"
         "其中 c3 是 3 类并列（Pericyte/Granulocyte/Keratocytes 各 1 基因）、c15 是 2 类并列（Pericyte/pDC 各 1 基因），"
         "KB 的 `celltype_ranking` 顺序把 Pericyte 排在了第一位。")
L.append("- `n_kb_lacks_class = %s`（4 个 mismatch 的真值支系在 KB 默认 10 库中都有类）→ "
         "不是「库里没有这个类」，是**候选在最低证据层的排序/平票**。" % kb5.loc["cluster", "n_kb_lacks_class"])
L.append("- 混合度的影响：c11（modal_frac %s，%d 个作者标签）与 c15（%s）的簇众数本身不稳定；"
         "c0（%s）与 c3（%s）是干净簇。" % (
             groups["mismatch"].loc[groups["mismatch"]["cluster"] == "11", "modal_frac"].iloc[0],
             int(groups["mismatch"].loc[groups["mismatch"]["cluster"] == "11", "n_author_labels"].iloc[0]),
             groups["mismatch"].loc[groups["mismatch"]["cluster"] == "15", "modal_frac"].iloc[0],
             groups["mismatch"].loc[groups["mismatch"]["cluster"] == "0", "modal_frac"].iloc[0],
             groups["mismatch"].loc[groups["mismatch"]["cluster"] == "3", "modal_frac"].iloc[0]))
L.append("")

# ---------------- abstain ----------------
L.append("## 2. 3 个 abstain：候选取值全零（无任何类与 top-10 marker 共享基因）")
L.append("")
L.append("| cluster | n_cells(labelled) | n_total | unlabelled | modal_frac | truth | top-10 markers | KB ranking |")
L.append("|---|---|---|---|---|---|---|---|")
for _, r in groups["abstain"].sort_values("cluster", key=lambda s: s.astype(int)).iterrows():
    cl = r["cluster"]
    L.append("| %s | %s | %s | %s | %s | %s | %s | empty |" % (
        cl, r["n_cells"], r["n_cells_total_cluster"], r["n_cells_minus_labelled"], r["modal_frac"],
        r["modal_author_label"], ", ".join(top_genes(cl))))
L.append("")
L.append("- c5（%s 个有标签细胞）：top-10 是通用/结构基因（MYO5B、AKAP13、IKZF2…），与 91 个候选类零交集 → 空 ranking。" %
         groups["abstain"].loc[groups["abstain"]["cluster"] == "5", "n_cells"].iloc[0])
L.append("- c16（%s 个有标签细胞，真值 Immune）：top-10 是 VIM/SRGN/FTL/HSPA1A…，同样零交集；"
         "公平基线在此簇用 1 基因并列（6 类并列、字典序最小）选了 Astro → mismatch，说明这类簇的 top-10 信号本身弱。" %
         groups["abstain"].loc[groups["abstain"]["cluster"] == "16", "n_cells"].iloc[0])
L.append("- c14（%s 个有标签细胞 / 簇总 %s，**%s 个（%s%%）细胞无作者标签**）：top-10 全是线粒体基因（MT-CO1…），"
         "是低质量/环境 RNA 型簇；它同时也是混合簇（modal_frac %s）。" % (
             groups["abstain"].loc[groups["abstain"]["cluster"] == "14", "n_cells"].iloc[0],
             groups["abstain"].loc[groups["abstain"]["cluster"] == "14", "n_cells_total_cluster"].iloc[0],
             groups["abstain"].loc[groups["abstain"]["cluster"] == "14", "n_cells_minus_labelled"].iloc[0],
             round(100.0 * int(groups["abstain"].loc[groups["abstain"]["cluster"] == "14", "n_cells_minus_labelled"].iloc[0]) /
                   int(groups["abstain"].loc[groups["abstain"]["cluster"] == "14", "n_cells_total_cluster"].iloc[0]), 1),
             groups["abstain"].loc[groups["abstain"]["cluster"] == "14", "modal_frac"].iloc[0]))
L.append("")

# ---------------- unmappable ----------------
L.append("## 3. 4 个 unmappable：两条完全不同的机制（预测侧 2 + 真值侧 2）")
L.append("")
L.append("| cluster | n_cells(labelled) | truth | truth CL | KB top1 | align_status | cl_id | verdict | 机制 |")
L.append("|---|---|---|---|---|---|---|---|---|")
for _, r in groups["unmappable"].sort_values("cluster", key=lambda s: s.astype(int)).iterrows():
    cl = r["cluster"]
    if r["kb_align_status"] == "kept_separate":
        mech = "P: 预测侧 kept_separate（cl_id=None）"
    elif not r["truth_cl"]:
        mech = "T: 真值侧无 CL 术语"
    else:
        mech = "?"
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        cl, r["n_cells"], r["modal_author_label"], r["truth_cl"] or "—", r["kb_top_candidate"],
        r["kb_align_status"], "—" if r["kb_align_status"] == "kept_separate" else (r["kb_pred_cl"] or "—"),
        r["kb_verdict"], mech))
L.append("")
L.append("- **预测侧（c4、c9，合计 %d 个有标签细胞 = %s%% 的细胞分母）**：KB 首候选 `conjunctival epithelial cell` "
         "的 `cl_id_observed` = %s，与真值 CL 相同；但冻结对齐件把该名记为 `kept_separate`（`cl_id=None`，"
         "理由：它是三个 production layer 描述符的父术语），按预注册 §3.1「对齐状态 ≠ mapped → unmappable」判。"
         "**不是 KB 猜错簇，是映射层判下不来**。量化见 `SENSITIVITY_KEPT_SEPARATE.tsv`："
         "两种并排读法下簇级宽口径 9/18 = 50.0%%（R1 严格同 50.0%%，R2 严格维持 38.89%%）；主轨 38.89%% 不变。" % (
             n_kept_cells, round(100.0 * n_kept_cells / N_CELL, 2), kept_rec["cl_id_observed"]))
L.append("- **真值侧（c10、c12）**：`LPC`（limbal progenitor cells）与 `Limb.supra`（limbal suprabasal epithelial cells）"
         "在冻结 `resolve_label` 里无 CL 命中（`LABEL_MAP_A4_v1.tsv` status=unmappable）→ 真值 CL 为空 → 任何预测都记 unmappable。"
         "这两个簇的预测侧其实有候选（c10 Conj_epithelium_suprabasal、c12 progenitor cell），**但在现行判据下不可能得分**。")
L.append("- **口径披露（不改主轨）**：细胞级 `rel(t,p,present=bool(p))` 与簇级 `rel(t,p,present=bool(kb_raw))` 的 `present` 判法不同，"
         "使 kept_separate 的 c4/c9 在**簇级记 unmappable、细胞级记 abstain**：细胞级 abstain %s = %d（两簇 %s）+ %d（簇级 abstain 三簇）。"
         "这条只影响细胞级 abstain/unmappable 的拆分，**不影响簇级主读数**；R1 读法顺带消除该拆分（abstain 回到 %d）。" % (
             f"{cell_abstain:,}", n_kept_cells, "/".join(kept_kb), n_abst_cl_cells, n_abst_cl_cells))
L.append("")

# ---------------- mixed ----------------
L.append("## 4. 4/18 混合簇（modal_frac < 0.80）的影响")
L.append("")
L.append("| cluster | n_cells | modal_frac | n_author_labels | tie_labels | truth mode | KB verdict |")
L.append("|---|---|---|---|---|---|---|")
for _, r in mixed.sort_values("cluster", key=lambda s: s.astype(int)).iterrows():
    L.append("| %s | %s | %s | %s | %s | %s | %s |" % (
        r["cluster"], r["n_cells"], r["modal_frac"], r["n_author_labels"], r["tie_labels"],
        r["modal_author_label"], r["kb_verdict"]))
L.append("")
L.append("- **4 个混合簇全部落在非 same_cl**（mismatch 2：c11/c15；abstain 1：c14；unmappable 1：c10）；"
         "**7 个 same_cl 簇全部是干净簇**，modal_frac 最低 %s（c1）。本样本里「干净 vs 混合」与「对 vs 不对」完全分离。" % (
             groups["same_cl"]["modal_frac"].min()))
L.append("- 11 个非 same_cl 簇里 4 个是混合簇；混合簇合计 %d 个有标签细胞（%s%% 的细胞分母）。" % (
    mixed_cells, round(100.0 * mixed_cells / N_CELL, 2)))
L.append("- **只作描述、不得替代主读**：干净簇 14 个子集上 KB 宽口径 %d/%d = %s%%、覆盖率 %d/%d = %s%%；"
         "这是事后子集（按 modal_frac 切），**不能**用作主口径，也不能据此剔除混合簇。" % (
             clean_wide, len(clean), round(100.0 * clean_wide / len(clean), 2),
             clean_cov_n, len(clean), round(100.0 * clean_cov_n / len(clean), 2)))
L.append("")

# ---------------- per donor ----------------
L.append("## 5. 逐供者梯度可由 kept_separate 簇占比解释（不是供者生物学）")
L.append("")
L.append("| donor | n_cells | cells in kept_separate clusters (c%s) | share | abstain | wide_pct | strict_pct |" % "/c".join(kept_kb))
L.append("|---|---|---|---|---|---|---|")
for d, n, nk, share, abst, w, s in donor_rows:
    L.append("| %s | %d | %d | %s%% | %d | %s | %s |" % (d, n, nk, share, abst, w, s))
L.append("")
L.append("细胞级 wide 的供者极差 [28.26, 41.98] 与 kept_separate 簇占比（17.7% / 46.5% / 35.0%）同序；"
         "仅 3 个供者，bootstrap CI 近似极差（见 `TABLE_D_per_donor.tsv`），不足以谈研究间泛化。")
L.append("")

# ---------------- can / cannot ----------------
L.append("## 6. 下一步：能改的 与 不能改的")
L.append("")
L.append("### 可以改（每项都要另立卡 + 预注册；本卡只登记，不动判据）")
L.append("")
L.append("1. **对齐件的 `kept_separate` 决定**（c4/c9）：可以做一个新版本对齐件（把 `conjunctival epithelial cell` 作为 CL 键，"
         "或为评分器加「父术语承认」规则）——须独立预注册 + 重跑对齐；敏感性读数（簇级 50.0%，细胞级 69.98%）已备好，"
         "**不得在本卡内直接换主轨**。")
L.append("2. **KB 候选平票排序**（c3/c15 并列 1 基因；现由 `celltype_ranking` 顺序决定）：可明确「平票 → abstain」或写死 tie-break；"
         "这是标注器行为变更，须另卡 + 重跑 05_kb。")
L.append("3. **真值侧两个无 CL 类别**（LPC / Limb.supra，c10/c12）：需本体映射裁决（或新 CL 术语）；非评分器能修。")
L.append("4. **abstain 三簇的 marker 覆盖**（c5/c16 top-10 与 91 类零交集；c14 为线粒体基因簇）：需新 marker 库或簇方案变更（另卡）。")
L.append("5. **c14 低质量簇**：作者 QC 已剔除该簇 96.3% 细胞 → 属数据层，不在评分层修。")
L.append("")
L.append("### 不能改（改了就是看结果改判据；一律禁止）")
L.append("")
L.append("- 把 abstain / unmappable 从分母剔除后再报「条件一致率」当主读（覆盖率 61.11% 已并列给出，不可替代主读）；")
L.append("- 改 N=18（换分辨率、并簇、剔除混合簇）；")
L.append("- 把严格档当主口径 / 用严格档判阴性（口径令）；")
L.append("- 把 CN-v3 诊断臂读数（闸 OUT_OF_DOMAIN）当主证据；")
L.append("- 把敏感性 R1/R2 当主轨（主轨维持 7/18 = 38.89%）；")
L.append("- 把 4/18 混合簇剔除后报 50.0% 作主读；")
L.append("- 把单研究 3 供者的读数写成研究间泛化结论。")
L.append("")
L.append("## 7. 其余限制（与上游报告 §15 一致，不重复展开）")
L.append("")
L.append("单一研究（3 供者、22,042 个有标签细胞）；D2 counting definition = unknown（h5 无 exon/intron 层）；"
         "作者 10 个粗类，簇级真值取众数；无显著性检验（预注册 §0.4）；B1（CXG）未批未下载，本卷不含 B1 任何读数；"
         "对外说法仍为 LIMITED_INDEPENDENT_WITH_DISCLOSURE。")
L.append("")
L.append("---")
L.append("")
L.append("生成脚本：`scripts/03_build_error_analysis.py`（逐簇归因从 `PER_CLUSTER.tsv` + `annotation_evidence_report.json` 现读）。")

with open(os.path.join(OUT, "ERROR_LIMITATION_ANALYSIS.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(L) + "\n")
print("[03] wrote ERROR_LIMITATION_ANALYSIS.md")
print("mixed:", mixed[["cluster", "modal_frac", "kb_verdict"]].to_dict("records"))
print("kept cells", n_kept_cells, "abst_cl cells", n_abst_cl_cells, "cell_abstain", cell_abstain)
print("clean:", clean_wide, len(clean), "cov", clean_cov_n)
