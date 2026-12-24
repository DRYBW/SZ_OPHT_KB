#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S07：把 obs/rds 审计 + 闸 + 标签映射的结果回填独立性登记（dim2/dim3/dim5/dim6）。"""
import csv
import json
import os

PRE = "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/INDEPENDENCE_REGISTRY_A4_filled.tsv"
RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = os.path.join(RUN, "02_audit/INDEPENDENCE_REGISTRY_A4_updated.tsv")

bs = json.load(open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json")))
gate = json.load(open(os.path.join(RUN, "04_gate/MODE_GATE.json")))
lm = json.load(open(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json")))
g_primary = next(a for a in gate["arms"] if a["role"] == "PRIMARY")
g_alt = next(a for a in gate["arms"] if a["role"] == "ALT_diagnostic")

rows = list(csv.DictReader(open(PRE, encoding="utf-8"), delimiter="\t"))
r = rows[0]

r["dim2_donor_independence_status"] = "INDEPENDENT"
r["dim2_donor_independence_evidence"] = (
    "名字层：3 供者 Donor3748/2046/2206 [A10]；与 cn_ref_v2 45 供者 [T23][T33]、ref_CN-v3_raw 22 供者 [T27][T34]、"
    "baseline_donors 341 值 [B27] 交集 0。下载后实证：rds meta.data 的 orig.ident 取值 = "
    + str({k: v["n_rds_cells"] for k, v in bs["barcode_alignment_per_donor"].items()})
    + "（3 个）；barcode 对齐 rds→h5 3/3 供者 = 100%（22,042/22,042，"
      "BUILD_SUMMARY.json barcode_alignment_per_donor）⇒ 3 个 h5 文件 ↔ 3 个供者可证（OBS-3 PASS），"
      "报告单位写「供者数」")

r["dim3_truth_independence_status"] = "INDEPENDENT"
r["dim3_truth_independence_evidence"] = (
    "rds meta.data 列（02_audit/A4_rds_meta_cols.tsv）：celltype（10 个水平，逐细胞；取值= 论文 10 粗类的缩写）"
    "与簇号分列（RNA_snn_res.1 22 簇）且与 lectin 聚类分列（Lectin_clusters 5 / Lectins1）"
    "⇒ 逐细胞作者注释，非簇号、非 lectin 聚类、非我方产出列（OBS-1 PASS，ST-2 未触发）；"
    "标签计数 " + str(bs["author_label_counts"]))

r["dim5_technical_comparability_status"] = "INDEPENDENT"
r["dim5_technical_comparability_evidence"] = (
    f"D1=whole_cell、D2=3prime（10x 3' v3.1 + 3' Feature Barcode）[A06][A07]；"
    f"C1/C2 实测（04_gate/MODE_GATE.json，主臂 {g_primary['arm']} vs CN-v2）：C1={g_primary['query']['C1']}、"
    f"C2={g_primary['query']['C2']}、C3(参考侧核糖体)={g_primary['ref']['ribo_detection_median']} → "
    f"gate_state={g_primary['gate_state']}（C1∧C2）。副臂 {g_alt['arm']} (CN-v3)：C1={g_alt['query']['C1']}、"
    f"C2={g_alt['query']['C2']} → {g_alt['gate_state']}（预注册 §6 预期的跨计数模式诊断臂，只作诊断）；"
    f"D2 counting definition = unknown（h5 为基因级 counts，无 exon/intron 层，见 BUILD_SUMMARY.json）")

r["dim6_label_comparability_status"] = "INDEPENDENT"
r["dim6_label_comparability_evidence"] = (
    f"obs 实际字符串（10 个论文缩写）按 OBS-2「可解释的别名」做字符串展开到论文 10 粗类名后，"
    f"以冻结程序（LABELMAP_PROCEDURE sha {lm['procedure_sha256'][:12]}…，逐字同 resolve_label）对 cl-base.obo 重跑："
    f"{lm['mapped']} mapped / {lm['unmappable']} unmappable（LPC→limbal progenitor cells、"
    f"Limb.supra→limbal suprabasal epithelial cells 无 CL 命中，留 N）"
    f"—— 与预注册 §4.3 预测完全一致；见 08_score/LABEL_MAP_A4_v1.tsv")

r["full_production_eval_allowed"] = "YES (dim3=INDEPENDENT, dim5=COMPATIBLE, dim6=8 mapped/2 unmappable; 对外说法仍受 overall_independence_class 约束)"
r["pending_checks_postdownload"] = "已全部核完（2026-12-22）：①dim3 rds 逐细胞 celltype 列（PASS）；②dim2 orig.ident 3 供者 + barcode 100%（PASS）；③dim5 闸 C1/C2（COMPATIBLE）；④dim6 8/2 映射；⑤D2 counting definition = unknown（记限制）"
r["filled_at"] = "2026-12-22 (post-download audit)"
r["filled_by"] = "AGENT_ROLE (card t_05a4000b, 2026-12-22)"

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(r.keys()), delimiter="\t")
    w.writeheader()
    w.writerow(r)
print("wrote", OUT)
for k in ("dim2_donor_independence_status", "dim3_truth_independence_status",
          "dim5_technical_comparability_status", "dim6_label_comparability_status",
          "full_production_eval_allowed", "overall_independence_class"):
    print(k, "=", r[k][:160])
