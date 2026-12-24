#!/usr/bin/env python3
import csv, json

M = "/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN"
meta = json.load(open(f"{M}/02_meta/B1_97fc8fab_meta_summary.json"))
st = json.load(open(f"{M}/02_meta/B1_97fc8fab_struct_checks.json"))
ov = json.load(open(f"{M}/02_meta/GATE4_overlap_predownload.json"))
dm = json.load(open(f"{M}/02_meta/obs_donor_set_equals_metadata.json"))

rows = [
 {
  "gate_no": "G1",
  "gate_name": "研究问题匹配：存在明确要验证的胎视网膜 / 跨输入模式（snRNA）系统主张（对应 DEV-RET-v1 / DEV-EYE-v1，不是成人 RET-v1 / CN 眼表）",
  "verdict": "PASS",
  "measured": "预注册 FROZEN v1.0（sha256 40673153…，落盘 2026-12-22 02:59，早于下载 2026-12-23 17:35）§3.1/§5.6/§6 写死待验证主张与臂：树主臂 DEV-RET-v1（tissue=retina,fetal 路由命中，ROUTING_PROBES.tsv）+ 副臂 DEV-EYE-v1；KB 臂 gate_applicable=NOT_APPLICABLE_MARKER_ONLY；2×2 表里 B1 占「匹配格 (B,B)」（查询 snRNA intronic ↔ 参考 snRNA intronic）；§5.7 禁止用成人树（RET-v1/RPE-v7/CN-v2）。REVIEWER_LLM §6.2 列的价值问题：EyeKB 胎视网膜适用性 / 发育期单核域适配与拒判 / 跨研究跨供者泛化边界。",
  "evidence": "plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md (§3.1,§5.6,§6,§5.7); work/ROUTING_PROBES.tsv; REVIEWER_LLM/OUT_CNV4_RULING_20261223.md §6.2",
  "note": "B1=备选卷，A4 已于 12-22 跑完（p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md）；PI 12-23 批 B1 主卷下载。无 PMID/DOI（未发表）；10 粗类。本轮只预筛，不评不测。"
 },
 {
  "gate_no": "G2",
  "gate_name": "输入可用：计数层可用、单核计数来源明确、基因标识与预处理记录齐",
  "verdict": "CONDITIONAL",
  "measured": f"计数层=raw/X（{meta['raw_X']['shape']}，{meta['raw_X']['dtype']}，整数 max 抽样 {st['raw_max']:.0f}，integer={st['raw_is_integer']}，每核 counts 中位 {st['raw_rows_total_counts_median']:.1f}、检出基因中位 {st['raw_rows_genes_detected_median']:.0f}）→ 可用；⚠ X 本体是归一化值（{meta['X']['dtype']}，max {meta['X_max']:.3f}，integer_fraction {meta['X_integer_fraction']:.4f}，≈log1p(CP10k) max|Δ|={st['X_vs_log1p_cp10k_maxabs']:.4f}）不是 counts，管线必须取 raw/X；单核来源明确：suspension_type=nucleus {meta['obs_suspension_type']['nucleus']:,}/{meta['n_obs']:,}、assay=10x 3' v3 (EFO:0009922)；基因标识齐：var index=gene_ids=Ensembl（ENSG…）+ gene_symbols 列，n_vars={meta['n_vars']}，feature_biotype=gene；预处理记录【缺】：h5ad 内无 QC 列（无 n_counts/n_genes）、uns 无 preprocessing/method 键，只有 CXG schema 7.1.0 + is_primary_data=True + CXG 元数据 mean_genes_per_cell=1320.87；D2 计数定义（exon/intron）=unknown（无分层可判）",
  "evidence": "02_meta/INPUT_METADATA_AUDIT.tsv (counts_layer/X_stats_sampled/preprocessing_record/D2_counting_definition); 02_meta/B1_97fc8fab_meta_summary.json; 02_meta/B1_97fc8fab_struct_checks.json",
  "note": "四要素中三项齐、『预处理记录』缺 → 条件通过（条件：若进入主评估，须把 QC/预处理口径写成披露并声明计数定义 unknown；不得假设 X 是 counts）。"
 },
 {
  "gate_no": "G3",
  "gate_name": "作者标签可用：能拿到足够粒度的作者原始标注，不只是平台统一 CL 标签（核实 CXG cell_type 是不是 author-submitted）",
  "verdict": "PASS",
  "measured": f"obs 有 author_cell_type（10 值：Retinal Ganglion Cells 173,346 / Retinal Progenitor Cells 125,475 / Amacrine & Horizontal Cells 44,800 / Photoreceptors 26,192 / Mesenchymal Cells 15,888 / Retinal Pigment Epithelium 7,318 / Glial Cells 4,987 / Bipolar Cells 3,371 / Vascular Endothelial Cells 1,330 / Lens 286）；与 CXG cell_type + cell_type_ontology_term_id 10 类 1:1 对应（逐类计数相同）→ CXG cell_type 即作者标注的 CL 映射，不是平台推断；另有作者 cluster 列 43 个（每簇单作者类纯度=1.0，43/43），即作者细分簇保留在 obs 里。粒度判定：类级 10 粗类（无命名亚型）；更细的只有匿名簇号 c1..c43。",
  "evidence": "02_meta/B1_97fc8fab_label_values.tsv; 02_meta/B1_97fc8fab_author_x_cxg_celltype.tsv; 02_meta/B1_97fc8fab_cluster_majority.tsv; 02_meta/B1_97fc8fab_obs_columns.tsv",
  "note": "粒度=粗（10 类），与预注册 §1.2/§4.3 的 10 类标签空间一致；REVIEWER_LLM §6.2 G3 的『足够粒度』判 PASS 但披露『仅粗类、无命名亚型』。"
 },
 {
  "gate_no": "G4",
  "gate_name": "独立性可审计：研究 / 供者 / 参考来源 / 隐性标签转移循环可检查（30 供者 vs 基线供者池 0/603 重叠复核）",
  "verdict": "PASS",
  "measured": f"obs donor_id 30 个，与 CXG 元数据 30 个 donor_id 集合完全相等（{dm['donor_set_equal']}）；vs baseline_donors.tsv（rows={ov['baseline']['rows']}, uniq 供体值={ov['baseline']['uniq_raw']}, norm={ov['baseline']['uniq_norm']}, family={ov['baseline']['uniq_family']} 含 NaN 78）交集 raw={ov['baseline']['hits_raw']} / norm={ov['baseline']['hits_norm_ci']} / family={ov['baseline']['hits_family_ci']}；vs DEV-RET-v1（{len(ov['dev_ret_v1_donors'])} 供者）0；vs DEV-EYE-v1（{len(ov['dev_eye_v1_donors'])} 供者）0；无 PMID/DOI（未发表，collection_doi=None）→ literature_db v3.1 检索 0 命中（chedotal/c8cba7d2/4fdc4108），kb/ 下 c8cba7d2|97fc8fab 0 命中；36 sample 全部嵌套在 30 donor 内（0 sample 跨供者，6 供者各 2 个 N/T 样本）",
  "evidence": "02_meta/obs_donor_set_equals_metadata.json; 02_meta/GATE4_overlap_predownload.json; 02_meta/B1_97fc8fab_sample_to_donor.tsv; 02_meta/B1_97fc8fab_per_donor_cells.tsv",
  "note": "BRIEF 里『0/603』无法从 baseline_donors.tsv 复算（预注册 §8 已登记，本文件现算=369 行/341 值/234 norm/78 family）→ 按现算值登记，不引 603。dim4/dim8=INDEPENDENT（无 DOI/无 PMID）。"
 },
 {
  "gate_no": "G5",
  "gate_name": "评价单位可用：能做供者级 / 研究级归因（不是只有一个巨大细胞级百分比）",
  "verdict": "PASS",
  "measured": f"供者数=30（1 研究 / 30 供者 / 36 样本 / 402,993 核）；每供者核数 1,199–48,204（中位 11,990）；每类供者覆盖：≥10 细胞 3–30 供者、≥100 细胞 1–30 供者 — 最薄的 lens epithelial（286 核，≥10 细胞 3 供者，≥100 细胞 1 供者；bipolar ≥100 细胞 8 供者；endothelial ≥100 细胞 3 供者）；retina_region：whole 268,346 / temporal 79,360 / nasal 55,287；每供者只有一个发育阶段（12 标签，9–15 pcw + Carnegie 18–22）",
  "evidence": "02_meta/B1_97fc8fab_per_donor_cells.tsv; 02_meta/B1_97fc8fab_donor_x_celltype_counts.tsv; 02_meta/B1_97fc8fab_sample_to_donor.tsv; 02_meta/B1_97fc8fab_obs_columns.tsv",
  "note": "统计单位=供者 30（不是样本 36、不是核）；donor bootstrap CI（seed=42,n=1000）可报（预注册 §5.5，只作描述）；低支撑类按预注册 §5.4 不出局、照实披露。"
 },
 {
  "gate_no": "G6",
  "gate_name": "域适配规则已冻结：适用于胎期 snRNA 输入的评价协议已预先写死（不得把成人眼表 CN 的兼容性直接移植）",
  "verdict": "PASS",
  "measured": "预注册 PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md（FROZEN v1.0，sha256 406731535affcff4b01bd7aac0b3d33ae70b0bbda6e86908447024f2a176e440，mtime 2026-12-22 02:59，早于本卡下载 2026-12-23 17:35）逐条写死：§3.2 闸阈值 C1≥0.90、C2≤0.25、C3≥0.60（只记录）；§3.3 三状态+处置（胎期闸不过→OUT_OF_DOMAIN 停，不得改用 DEV-EYE-v1 当主臂）；§5.2 N 冻结（frozen pipeline 默认 --resolution 1.0 --min-genes 200 --max-pct-mt 20.0 --seed 20260929）；§5.6 四条臂；§5.7 禁成人树；§7 ST-B1-1..3；§4.3 10 类 CL 预备解析（回核 OBO 10/10）；上游 EVAL_PROTOCOL_M1_20261221.md v1.0 sha256 4b3e50c606b09962273c2a625bb090606f10805aaac96311d7068cfdd8e54a8b（与 [P01] 一致）",
  "evidence": "plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md; work/SHA_FROZEN_INPUTS.tsv; work/LABELMAP_DRAFT_B1_v0.tsv",
  "note": "协议在下载前已冻结且可复算（sha 现算一致）；域适配针对胎期 snRNA + DEV-RET-v1/DEV-EYE-v1，未把 CN 成人眼表口径移植。"
 },
]

with open(f"{M}/03_gates/SIX_GATES_PRESCREEN.tsv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["gate_no", "gate_name", "verdict", "measured", "evidence", "note"], delimiter="\t")
    w.writeheader()
    w.writerows(rows)
print("wrote SIX_GATES_PRESCREEN.tsv")
print("\n".join(f"{r['gate_no']} {r['verdict']}" for r in rows))
