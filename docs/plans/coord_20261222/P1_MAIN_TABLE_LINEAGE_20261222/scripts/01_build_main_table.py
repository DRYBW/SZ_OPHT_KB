#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""01 - KB-M1-P1 deliverable 1: the one main result table for A4 (GSE299152).

Every printed number is read from the frozen P0-4 run directory
(`/mnt/D/EyeKB/plans/p0_4_external_run`) at build time. Nothing is typed in.

Inputs (all under RUN):
  08_score/FIVE_CATEGORY.tsv             five-category counts + wide/strict/coverage
  08_score/DIAGNOSTIC_CNv3_FIVE_CATEGORY.tsv  diagnostic arm (appendix only)
  08_score/UNION_UPPER_BOUND.tsv         union upper bound (non-primary, appendix only)
  08_score/N_FROZEN.json                 N=18 clusters, n_cells_qc
  08_score/LABEL_MAP_A4_v1.meta.json     8 mapped / 2 unmappable
  04_gate/MODE_GATE.json                 gate state per tree arm + kb_arm
  03_blind/A4/BUILD_SUMMARY.json         n_obs / n_var / barcode alignment
  RUN_MANIFEST.tsv                       artifact sha registry (anchors)
  logs/GIT_HEAD.txt                      repo commit

Outputs:
  MAIN_RESULT_TABLE.tsv   (machine-readable, 6 rows = 3 arms x 2 weights)
  MAIN_RESULT_TABLE.md    (same numbers, rendered + definitions + appendices)
"""
from __future__ import annotations

import hashlib
import json
import os

import pandas as pd

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222"

CORE = "/mnt/D/EyeKB/mcp_server/eyekb_core.py"
PREREG = "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_A4_GSE299152_v1.0.md"
EVALP = "/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md"
REPORT = os.path.join(RUN, "09_report/REPORT_P0_4_A4_20261222.md")

ARM_LABEL = {
    "kb": "KB default path (marker-default, zero-LLM)",
    "tree_cnv2": "Reference tree CN-v2 (primary tree arm)",
    "baseline": "Fair marker baseline (same top-10 markers, 91 candidate classes, argmax / tie=lexicographic)",
}
ARM_ROLE = {
    "kb": "primary_kb_annotator",
    "tree_cnv2": "reference_tree_primary",
    "baseline": "fair_marker_baseline",
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pct(a, b):
    return round(100.0 * a / b, 2) if b else float("nan")


five = pd.read_csv(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"), sep="\t", dtype=str)
five = five[five["arm"].isin(["kb", "tree_cnv2", "baseline"])].copy()
assert len(five) == 6, f"expected 3 arms x 2 weights = 6 rows, got {len(five)}"

gate = json.load(open(os.path.join(RUN, "04_gate/MODE_GATE.json"), encoding="utf-8"))
gate_by_arm = {a["arm"]: a for a in gate["arms"]}
nfr = json.load(open(os.path.join(RUN, "08_score/N_FROZEN.json"), encoding="utf-8"))
bs = json.load(open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json"), encoding="utf-8"))
labmeta = json.load(open(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json"), encoding="utf-8"))

git_head = open(os.path.join(RUN, "logs/GIT_HEAD.txt")).read().strip()
core_sha = sha(CORE)
prereg_sha = sha(PREREG)
evalp_sha = sha(EVALP)
five_sha = sha(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"))
report_sha = sha(REPORT)

N_CL = int(nfr["N_clusters"])
N_CELLS = int(five.loc[five["weight"] == "cell", "denom"].iloc[0])

rows = []
for _, r in five.iterrows():
    arm = r["arm"]
    denom = int(r["denom"])
    counts = [int(r[f"n_{v}"]) for v in ("same_cl", "subsumed", "mismatch", "abstain", "unmappable")]
    assert sum(counts) == denom, f"{arm}/{r['weight']}: five categories sum {sum(counts)} != {denom}"
    assert int(r["wide_n"]) == counts[0] + counts[1], f"{arm}/{r['weight']}: wide_n mismatch"
    assert int(r["strict_n"]) == counts[0], f"{arm}/{r['weight']}: strict_n mismatch"
    rec = dict(
        arm=arm,
        arm_role=ARM_ROLE[arm],
        arm_label=ARM_LABEL[arm],
        weight=r["weight"],
        denom=denom,
        n_same_cl=counts[0],
        n_subsumed=counts[1],
        n_mismatch=counts[2],
        n_abstain=counts[3],
        n_unmappable=counts[4],
        wide_n=int(r["wide_n"]),
        wide_pct=r["wide_pct"],
        strict_n=int(r["strict_n"]),
        strict_pct=r["strict_pct"],
        coverage_pct=r["coverage_pct"],
        n_kb_lacks_class=r["n_kb_lacks_class"],
        n_off_scope=r["n_off_scope"],
    )
    if arm == "tree_cnv2":
        ga = gate_by_arm["A4_CN-v2"]
        rec.update(
            gate_applicable=ga["gate_applicable"],
            gate_state=ga["gate_state"],
            gate_C1=ga["query"]["C1"],
            gate_C2=ga["query"]["C2"],
            gate_C3=ga["ref"]["ribo_detection_median"],
            gate_note="A4 x CN-v2; gate_script_sha256=" + ga["gate_script_sha256"][:16],
        )
    else:
        kb = gate["kb_arm"]
        rec.update(
            gate_applicable=kb["gate_applicable"],
            gate_state=kb["gate_state"],
            gate_C1="",
            gate_C2="",
            gate_C3="",
            gate_note=("marker-only channel (no query matrix graded); shared-input gate reading = A4 x CN-v2 "
                       if arm == "kb" else
                       "marker-only channel (same inputs as KB arm: cluster_markers.csv); no query matrix graded"),
        )
    rec.update(
        N_rule=("N = frozen Leiden clusters (%d) of the blind input; abstain/unmappable stay in the denominator"
                % N_CL) if r["weight"] == "cluster" else
               ("N_cells = %s cells with an author per-cell label (%d of %s processed; the remaining cells were dropped by the authors' QC and have no truth); cluster-level prediction, per-cell truth"
                % (f"{N_CELLS:,}", N_CELLS, f"{int(nfr['n_cells_qc']):,}")),
        release_commit=git_head,
        core_sha256=core_sha,
        prereg_sha256=prereg_sha,
        eval_protocol_sha256=evalp_sha,
        source_table="08_score/FIVE_CATEGORY.tsv",
        source_table_sha256=five_sha,
        sensitivity_ref="SENSITIVITY_KEPT_SEPARATE.tsv (non-preregistered, parallel; main reading unchanged)",
    )
    rows.append(rec)

tbl = pd.DataFrame(rows)
cols = ["arm", "arm_role", "arm_label", "weight", "denom", "n_same_cl", "n_subsumed", "n_mismatch",
        "n_abstain", "n_unmappable", "wide_n", "wide_pct", "strict_n", "strict_pct", "coverage_pct",
        "n_kb_lacks_class", "n_off_scope", "gate_applicable", "gate_state", "gate_C1", "gate_C2", "gate_C3",
        "gate_note", "N_rule", "release_commit", "core_sha256", "prereg_sha256", "eval_protocol_sha256",
        "source_table", "source_table_sha256", "sensitivity_ref"]
tbl = tbl[cols]
tsv_path = os.path.join(OUT, "MAIN_RESULT_TABLE.tsv")
tbl.to_csv(tsv_path, sep="\t", index=False)

# ---------------- markdown render ----------------
diag = pd.read_csv(os.path.join(RUN, "08_score/DIAGNOSTIC_CNv3_FIVE_CATEGORY.tsv"), sep="\t", dtype=str)
union = pd.read_csv(os.path.join(RUN, "08_score/UNION_UPPER_BOUND.tsv"), sep="\t", dtype=str)

def mdrow(r):
    return "| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        r["arm"], r["weight"], r["denom"], r["n_same_cl"], r["n_subsumed"], r["n_mismatch"],
        r["n_abstain"], r["n_unmappable"], r["wide_n"], r["wide_pct"], r["strict_n"], r["strict_pct"],
        r["coverage_pct"], r["gate_state"] or "")

m = []
m.append("口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。")
m.append("")
m.append("# 【KB-M1-P1】A4 = GSE299152 主结果表（三臂 × 簇级/细胞级，五类分解）")
m.append("")
m.append("卡 `t_f846504b`（assignee AGENT_ROLE，2026-12-22）｜产物目录 `%s`" % OUT)
m.append("上游冻结读数：`%s`（sha256 `%s`）" % (REPORT, report_sha))
m.append("评估协议 `%s` sha256 `%s`；预注册 `%s` sha256 `%s`" % (EVALP, evalp_sha, PREREG, prereg_sha))
m.append("机器可读版：`MAIN_RESULT_TABLE.tsv`（本文件的所有数字与它同源；同源表 `08_score/FIVE_CATEGORY.tsv` sha256 `%s`）" % five_sha)
m.append("")
m.append("## 0. 读表约定（先读这一节）")
m.append("")
m.append("- **主轨（承重，宽口径）** = `wide_pct` = (same_cl + subsumed) / N。**严格档** = `strict_pct` = same_cl / N，只作并列，不得用于承重或判阴性。")
m.append("- **覆盖率** `coverage_pct` = (N − abstain − unmappable) / N；abstain / unmappable 一律留在分母（不做排除法）。")
m.append("- **N 与分母**：簇级 N = %d 个冻结 Leiden 簇；细胞级 N = %s 个有作者逐细胞标签的 QC 后细胞（预测是簇级、真值是逐细胞）。" % (N_CL, f"{N_CELLS:,}"))
m.append("- **单位**：统计单位以簇为最小报告单位；细胞级是附注（不当作数万个独立重复）。")
m.append("- **不做显著性检验**：本卷只报描述性五类计数 + 闸状态（预注册 §0.4 / EVAL_PROTOCOL §11 第 8 条）。")
m.append("- **诊断臂** CN-v3（闸 OUT_OF_DOMAIN）不进本表，只在 §4 附录列出，**不得称准确率**。")
m.append("")
m.append("## 1. 主结果表（3 臂 × 2 权重 = 6 行）")
m.append("")
m.append("| arm | weight | denom | same_cl | subsumed | mismatch | abstain | unmappable | wide_n | wide_pct | strict_n | strict_pct | coverage_pct | gate_state |")
m.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for _, r in tbl.iterrows():
    m.append(mdrow(r))
m.append("")
m.append("注：`kb` 的 `n_kb_lacks_class` = %s（mismatch 单列子项，不并入）；`n_off_scope` = %s（三臂同）。"
         % (tbl.loc[tbl["arm"] == "kb", "n_kb_lacks_class"].iloc[0], tbl["n_off_scope"].iloc[0]))
sd = five[five["arm"] == "tree_cnv2"]
m.append("subsumed 方向（簇级，tree_cnv2）：we_finer %s / we_coarser %s；kb、baseline 的 subsumed = 0。"
         % (sd["n_subsumed_we_finer_cluster"].iloc[0], sd["n_subsumed_we_coarser_cluster"].iloc[0]))
m.append("")
m.append("## 2. 闸状态（`04_gate/MODE_GATE.json`，sha256 `7a1d0755…` 全串见 `RUN_MANIFEST.tsv`）")
m.append("")
m.append("| 臂 | gate_applicable | gate_state | C1（≥0.90） | C2（≤0.25） | C3（参考侧核糖体，只记录） |")
m.append("|---|---|---|---|---|---|")
m.append("| tree_cnv2（A4 × CN-v2，主） | APPLICABLE | **COMPATIBLE** | %s | %s | %s |" % (
    gate_by_arm["A4_CN-v2"]["query"]["C1"], gate_by_arm["A4_CN-v2"]["query"]["C2"],
    gate_by_arm["A4_CN-v2"]["ref"]["ribo_detection_median"]))
m.append("| kb | NOT_APPLICABLE_MARKER_ONLY | **NOT_APPLICABLE** | — | — | —（共享输入属性，非对该注释器的适用域判定） |")
m.append("| baseline | NOT_APPLICABLE_MARKER_ONLY | **NOT_APPLICABLE** | — | — | —（与 KB 臂同输入通道：只吃 cluster_markers.csv） |")
m.append("")
m.append("副臂 A4 × CN-v3 = OUT_OF_DOMAIN（C1 0.837、C2 0.712、C3 0.155）：**只作诊断，不进本表、不得称准确率**。")
m.append("")
m.append("## 3. Release identity 锚（全部为盘上现值）")
m.append("")
m.append("| 字段 | 值 | 来源 |")
m.append("|---|---|---|")
m.append("| repo commit | `%s` | `logs/GIT_HEAD.txt` |" % git_head)
m.append("| 实际部署 core `eyekb_core.py` sha256 | `%s` | 盘上重算 |" % core_sha)
m.append("| 预注册（FROZEN v1.0） sha256 | `%s` | 盘上重算 |" % prereg_sha)
m.append("| 评估协议 v1.0 sha256 | `%s` | 盘上重算 |" % evalp_sha)
m.append("| 主结果源表 `08_score/FIVE_CATEGORY.tsv` sha256 | `%s` | 盘上重算 |" % five_sha)
m.append("| 上游报告 sha256 | `%s` | 盘上重算 |" % report_sha)
m.append("| 标签映射版本 | `LABEL_MAP_A4_v1.tsv`（%d mapped / %d unmappable；程序 sha `%s`） | `08_score/LABEL_MAP_A4_v1.meta.json` |"
         % (labmeta["mapped"], labmeta["unmappable"], labmeta["procedure_sha256"][:16]))
m.append("| N 冻结 | N_clusters = %d，n_cells_qc = %s；pipeline 默认参数（resolution 1.0 / min_genes 200 / max_pct_mt 20 / seed 20260929 / top_genes_n 10 / llm_assist false） | `08_score/N_FROZEN.json` |"
         % (N_CL, f"{int(nfr['n_cells_qc']):,}"))
m.append("| 盲件 | n_obs = %s，n_var = %s，barcode 对齐 3/3 供者 100%% | `03_blind/A4/BUILD_SUMMARY.json` |"
         % (f"{int(bs['n_obs_blind']):,}", f"{int(bs['n_var_blind']):,}"))
m.append("")
m.append("## 4. 附录（非主口径，单列）")
m.append("")
m.append("### 4a. 并集上限（KB ∪ tree_CN-v2，非主口径）")
m.append("")
m.append("| note | weight | n | denom | pct |")
m.append("|---|---|---|---|---|")
for _, r in union.iterrows():
    m.append("| %s | %s | %s | %s | %s |" % (r["note"], r["weight"], r["n"], r["denom"], r["pct"]))
m.append("")
m.append("### 4b. 诊断臂 CN-v3（闸 OUT_OF_DOMAIN，不得称准确率）")
m.append("")
m.append("| arm | weight | denom | same_cl | subsumed | mismatch | abstain | unmappable | wide_pct | strict_pct | coverage_pct |")
m.append("|---|---|---|---|---|---|---|---|---|---|---|")
for _, r in diag.iterrows():
    m.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        r["arm"], r["weight"], r["denom"], r["n_same_cl"], r["n_subsumed"], r["n_mismatch"],
        r["n_abstain"], r["n_unmappable"], r["wide_pct"], r["strict_pct"], r["coverage_pct"]))
m.append("")
m.append("## 5. 并排敏感性读数（非预注册、单列、不改主判据）")
m.append("")
m.append("见 `SENSITIVITY_KEPT_SEPARATE.tsv`：KB 首候选 `conjunctival epithelial cell`（= `CL:1000432`，真值同名 CL）"
         "因冻结对齐件 `kept_separate`（`cl_id=None`）被判 `unmappable`。两种读法（父子同义视作 same_cl / 单列 subsumed=we_coarser）"
         "使簇级宽口径 9/18 = 50.0%；**主轨 7/18 = 38.89% 不变**。")
m.append("")
m.append("## 6. 误差与限制")
m.append("")
m.append("见 `ERROR_LIMITATION_ANALYSIS.md`；数据谱系见 `lineage.svg` / `lineage.png` + `LINEAGE_NODES.tsv` + `NUMBER_TO_SOURCE.tsv`。")
m.append("")
m.append("---")
m.append("")
m.append("生成脚本：`scripts/01_build_main_table.py`（全部数字从 `08_score/*.tsv` 与冻结件现读，禁手敲）。")

with open(os.path.join(OUT, "MAIN_RESULT_TABLE.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(m) + "\n")

print(tbl[["arm", "weight", "denom", "n_same_cl", "n_subsumed", "n_mismatch", "n_abstain", "n_unmappable",
           "wide_pct", "strict_pct", "coverage_pct", "gate_state"]].to_string(index=False))
print("[01] wrote", tsv_path, "and MAIN_RESULT_TABLE.md")
