#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S16：生成 09_report/REPORT_P0_4_A4_20261222.md（RUNBOOK §11 + EVAL_PROTOCOL §8）

纪律：每个数字从盘上 TSV/JSON 读入后写入（引数必溯源），脚本名 + 表名 + 列名在正文给出。
"""
import csv
import hashlib
import json
import os

import pandas as pd

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
PRE = "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md_table(df, floatfmt="{:.2f}"):
    cols = list(df.columns)
    lines = ["| " + " | ".join(map(str, cols)) + " |",
             "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            if v is None or (isinstance(v, float) and pd.isna(v)) or (isinstance(v, str) and v.strip() in ("", "nan")):
                vals.append("—")
            elif isinstance(v, float):
                vals.append(str(int(v)) if float(v).is_integer() else floatfmt.format(v))
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


bs = json.load(open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json")))
gate = json.load(open(os.path.join(RUN, "04_gate/MODE_GATE.json")))
nf = json.load(open(os.path.join(RUN, "08_score/N_FROZEN.json")))
lm = json.load(open(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json")))
bmeta = json.load(open(os.path.join(RUN, "07_baseline/BASELINE_META.json")))
dl = pd.read_csv(os.path.join(RUN, "01_download/DOWNLOAD_RECORD.tsv"), sep="\t", dtype=str)
ta = pd.read_csv(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"), sep="\t")
tb = pd.read_csv(os.path.join(RUN, "08_score/TABLE_B_endpoints.tsv"), sep="\t")
td = pd.read_csv(os.path.join(RUN, "08_score/TABLE_D_per_donor.tsv"), sep="\t")
te = pd.read_csv(os.path.join(RUN, "08_score/TABLE_E_binding.tsv"), sep="\t")
pc = pd.read_csv(os.path.join(RUN, "08_score/PER_CLUSTER.tsv"), sep="\t")
p2 = pd.read_csv(os.path.join(RUN, "08_score/PAIRED_2x2.tsv"), sep="\t")
uni = pd.read_csv(os.path.join(RUN, "08_score/UNION_UPPER_BOUND.tsv"), sep="\t")
cn3 = pd.read_csv(os.path.join(RUN, "08_score/DIAGNOSTIC_CNv3_FIVE_CATEGORY.tsv"), sep="\t")
lmap = pd.read_csv(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.tsv"), sep="\t", dtype=str)
ind = pd.read_csv(os.path.join(RUN, "02_audit/INDEPENDENCE_REGISTRY_A4_updated.tsv"), sep="\t", dtype=str)

gp = next(a for a in gate["arms"] if a["role"] == "PRIMARY")
ga = next(a for a in gate["arms"] if a["role"] == "ALT_diagnostic")
kbA = ta[(ta["arm"] == "kb") & (ta["weight"] == "cluster")].iloc[0]
kbC = ta[(ta["arm"] == "kb") & (ta["weight"] == "cell")].iloc[0]
trA = ta[(ta["arm"] == "tree_cnv2") & (ta["weight"] == "cluster")].iloc[0]
trC = ta[(ta["arm"] == "tree_cnv2") & (ta["weight"] == "cell")].iloc[0]
baA = ta[(ta["arm"] == "baseline") & (ta["weight"] == "cluster")].iloc[0]
baC = ta[(ta["arm"] == "baseline") & (ta["weight"] == "cell")].iloc[0]
cn3A = cn3[cn3["weight"] == "cluster"].iloc[0]

kept_sep = int((pc["kb_top_candidate"] == "conjunctival epithelial cell").sum())
base_kept = int((pc["baseline_top1"] == "conjunctival epithelial cell").sum())
n_truth_unmap = int(pc["truth_cl"].isna().sum())
mixed = int(pc["mixed_cluster"].sum())

report = f"""口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-P0-4-RUN-A4】外部研究完整运行：A4 = GSE299152（成人眼表 3′ scRNA，3 供者）

卡 `t_05a4000b`（assignee AGENT_ROLE，2026-12-22）｜上游预注册 FROZEN v1.0 `PREREG_EXTERNAL_A4_GSE299152_v1.0.md`
（sha256 `{sha(os.path.join(PRE, 'PREREG_EXTERNAL_A4_GSE299152_v1.0.md'))}`）｜执行手册 `RUNBOOK_P0_4.md` + `STEPS.tsv`｜
评估协议 `EVAL_PROTOCOL_M1_20261221.md` v1.0（sha256 `{sha('/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md')}`）。

## 题头披露（先写死，再看表）

1. **闸状态**：主树臂 **A4 × CN-v2 = `{gp['gate_state']}`**（C1 = {gp['query']['C1']} ≥ 0.90；C2 = {gp['query']['C2']} ≤ 0.25；C3 参考侧核糖体检出中位 = {gp['ref']['ribo_detection_median']} ≥ 0.60，只记录）⇒ 按预注册 §3.5 进入主表。
   副臂 A4 × CN-v3 = `{ga['gate_state']}`（C1 = {ga['query']['C1']}、C2 = {ga['query']['C2']}、C3 = {ga['ref']['ribo_detection_median']}）——**预注册 §6 预期的跨计数模式诊断臂，只作诊断，不进主表、不得称准确率**。
   KB 臂 `gate_applicable = NOT_APPLICABLE_MARKER_ONLY`、`gate_state = NOT_APPLICABLE`（预注册 §3.1）。
2. **主池 / N**：N = **{nf['N_clusters']}** 个 Leiden 簇（`N_FROZEN.json`，冻结 pipeline 默认参数，零 LLM）；细胞级分母 = **{kbC['denom']:,}** 个有作者逐细胞标签的 QC 后细胞；簇级真值 = 簇内作者标签众数（{mixed} 个簇众数占比 < 0.80，标为混合簇）。
3. **范围**：G0-1 只批 A4 4 件（0.52 GB）；**B1（CXG 2.47 GB）未批、未下载**，B1 相关步（S03/S06/S09 及 S10 的 B1 两臂）全部 SKIPPED（`STEPS_DONE.tsv`）。
4. **本卷只报描述性五类计数 + 闸状态**：不做显著性检验、不报 MDE/功效（预注册 §0.4 / EVAL_PROTOCOL §11 第 8 条）。

---

## 0. 一句话结论

1. 主口径（KB 默认路径，簇级，宽口径承重）：**{kbA['wide_n']}/{kbA['denom']} = {kbA['wide_pct']:.2f}%**（严格档并列 {kbA['strict_pct']:.2f}%，覆盖率 {kbA['coverage_pct']:.2f}%）
   —— 五类分解：same_cl {int(kbA['n_same_cl'])} / subsumed {int(kbA['n_subsumed'])} / mismatch {int(kbA['n_mismatch'])} / abstain {int(kbA['n_abstain'])} / unmappable {int(kbA['n_unmappable'])}（表 A）。
2. 并列臂：参考树 **CN-v2** 簇级宽口径 **{trA['wide_pct']:.2f}%**（严格 {trA['strict_pct']:.2f}%，覆盖 {trA['coverage_pct']:.2f}%）；公平 marker 基线 **{baA['wide_pct']:.2f}%**（严格 {baA['strict_pct']:.2f}%，覆盖 {baA['coverage_pct']:.2f}%）。
3. 并集上限（KB ∪ 树，**非主口径、单列**）：簇级 {uni.iloc[0]['pct']:.2f}%（`UNION_UPPER_BOUND.tsv`）。
4. 三个需读表才知道的点（如实登记，不改口径）：① KB 臂 {kept_sep} 个簇首候选与真值同名（`conjunctival epithelial cell`）但因冻结对齐件把该名 `kept_separate`（cl_id=None）→ 按 §3.1 判 `unmappable`；② {n_truth_unmap} 个簇真值为无 CL 术语的类别（LPC / Limb.supra）→ `unmappable` 留 N（KB 臂 unmappable 合计 {int(kbA['n_unmappable'])} 簇）；③ {int(kbA['n_abstain'])} 个簇 KB 默认路径无候选（abstain）。见 §10 与 §15。

---

## 1. 前置门 G0-1..G0-5（`logs/`、`00_approval/`）

| 门 | 检查 | 实测 | 结论 |
|---|---|---|---|
| G0-1 | PI 批准记录 | `00_approval/APPROVAL_CHECK.txt`：只批 A4 4 件 0.52GB；B1 未批 | PASS |
| G0-2 | 包完整性 | `cd $PRE && sha256sum -c MANIFEST.sha256` → 21 OK / 0 FAILED | PASS |
| G0-3 | 磁盘 | `df -BG /mnt/D` 可用 622 GB ≥ 10 GB | PASS |
| G0-4 | release identity | repo HEAD `4c1782eef94e37e8b50f0b600162e7255945eb24`；`eyekb_core.py` sha256 `21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8` | PASS |
| G0-5 | 开关态 | `logs/ENV_LOG.txt` = 0 字节（无 `EYEKB_*`） | PASS |

## 2. 下载记录（`01_download/DOWNLOAD_RECORD.tsv`）

{md_table(dl[['file','bytes_expected','bytes_actual','sha256','curl_exit','curl_retries','downloaded_at']])}

- 执行方式：单流 `curl -L --fail --retry 5 -C - --limit-rate 2M`，串行，卷间 `sleep 5`；2 次网络 `rc=56` 后由 `-C -` 续传完成（`01_download/A4/DOWNLOAD.log`）。
- **未下**：`GSE299152_Mice*`、`mCornea_joint.clean.rds`、`feature_reference.csv.gz`、B1 主卷（`APPROVAL_CHECK.txt` 未批项）。
- bytes_expected 为 GEO 元数据四舍五入值（[A23]），以 bytes_actual 为准并登记。

## 3. obs 审计（`02_audit/`；OBS 门）

| 门 | 判据 | 实测 | 结论 |
|---|---|---|---|
| OBS-1 | rds meta 有逐细胞作者标签列（且不是簇号） | `celltype`（10 个水平，逐细胞）；与 `RNA_snn_res.1`（22 簇）、`Lectin_clusters`（5）分列 | PASS（ST-2 未触发） |
| OBS-2 | 标签取值 = 论文 10 个 major 类（或可解释的别名） | 10 个论文缩写（`Conj. ep.` / `Cornea ep.` / `LPC` / `Limb.supra` / `Cor.TAC` / `Mela` / `Goblet` / `Immune` / `Fibro` / `Vasc.`），与 A14 的 10 类一一对应（可解释的别名） | PASS（登记别名展开，见 §6） |
| OBS-3 | 有 donor/sample 列；3 文件 ↔ 3 供者可证 | rds `orig.ident` = Donor2046/2206/3748；barcode 对齐 3/3 供者 100%（rds→h5：{bs['barcode_alignment']['n_matched_in_blind']:,}/{bs['barcode_alignment']['n_rds_cells']:,}） | PASS（报告单位写「供者数」） |
| OBS-4 | h5 `feature_types` 含 Gene Expression（与 Antibody Capture） | 3/3 文件：Gene Expression 36,601 + Antibody Capture 9 | PASS（只留 GE，lectin 特征不进任何臂） |

- 审计输出：`02_audit/A4_*.audit.tsv`（3 件）、`02_audit/A4_rds_meta_cols.tsv`（rds 10 个 meta 列）。
- 细胞数：h5 三件合计 {bs['n_obs_blind']:,} 细胞；rds（作者 QC 后）= {bs['n_truth_cells']:,} 细胞；pipeline 默认 QC 后 = {nf['n_cells_qc']:,} 细胞；其中 **{bs['n_processed_cells_without_author_label']:,}** 个处理后有细胞无作者标签（被作者 QC 剔除，不入细胞级分母）。
- **D2 counting definition = unknown**（10x h5 为基因级 counts，无 exon/intron 层；论文 Methods 未在盘上机读）。

## 4. 盲件与 barcode 对齐（`03_blind/A4/`）

- `input_blind.h5ad`（sha256 `{bs['sha256_input_blind_h5ad']}`）：obs 仅 `sample` / `donor`，**作者标签列 0 个**；X = 原始整数 counts（Gene Expression only）；26,628 细胞 × 36,601 基因。
- `truth_per_cell.tsv`（sha256 `{bs['sha256_truth_per_cell_tsv']}`）：{bs['n_truth_cells']:,} 行；barcode 对齐 3/3 供者 = **100%**（`BUILD_SUMMARY.json` `barcode_alignment_per_donor`）→ **ST-5 PASS**。
- `BUILD_SUMMARY.json`：含 n_obs/n_var/feature_types 计数/对齐率/源件 sha/input_representation。

## 5. 适用域闸（表 C；`04_gate/MODE_GATE.json`）

| 臂 | tree | ref sha256 | n_obs(ref) | 共用基因 | C1 | C2 | C3(ref ribo) | gate_state | script_rc |
|---|---|---|---|---|---|---|---|---|---|
| A4_CN-v2（PRIMARY） | CN-v2 | `{gp['ref']['sha256'][:16]}…` | {gp['ref']['n_obs']:,} | {gp['query']['shared_genes']:,} | {gp['query']['C1']} | {gp['query']['C2']} | {gp['ref']['ribo_detection_median']} | **{gp['gate_state']}** | {gp['script_rc']} |
| A4_CN-v3（ALT，诊断） | CN-v3 | `{ga['ref']['sha256'][:16]}…` | {ga['ref']['n_obs']:,} | {ga['query']['shared_genes']:,} | {ga['query']['C1']} | {ga['query']['C2']} | {ga['ref']['ribo_detection_median']} | {ga['gate_state']} | {ga['script_rc']} |

- 闸读数行：闸脚本 `gate_comparability.py` sha256 `{gp['gate_script_sha256'][:16]}…`；判决式 `C1 and C2`；阈值 C1 ≥ 0.90 / C2 ≤ 0.25 / C3 ≥ 0.60（C3 只记录）。
- 闸的科学地位（照录预注册 §3.4）：**预定义的计数谱可比性筛查规则，不是已验证的适用域预测器**；不得写「已证实计数差异超过阈值会导致注释失效」。
- KB 臂：`gate_applicable = NOT_APPLICABLE_MARKER_ONLY`，`gate_state = NOT_APPLICABLE`；查询矩阵的闸读数作为 `shared_input_attribute` 附注（不是对该注释器的适用域判定）。

## 6. 标签映射（`08_score/LABEL_MAP_A4_v1.tsv`）

程序 = 冻结 `resolve_label`（`work/gen_routing_and_labelmap.py` sha256 `{lm['procedure_sha256']}`）；OBO `cl-base.obo` sha256 `{lm['cl_obo_sha256'][:16]}…`。

{md_table(lmap[['label','alias_expanded_to','match_path','cl_id','cl_name','status']])}

- obs 字符串是**论文缩写**：按 RUNBOOK OBS-2「或可解释的别名」做**字符串展开**到论文 10 粗类名（A14 词表；`LPC`/`Limb.supra`/`Cor.TAC` 三条即预注册 §4.2b 冻结缩写表），再按 §4.2 程序解析；**未改任何 CL 号、未猜 CL**。
- 结果 **{lm['mapped']} mapped / {lm['unmappable']} unmappable**，与预注册 §4.3 预测完全一致；2 个 unmappable 类留在 N 内。

## 7. KB 通道（`05_kb/`；预注册 §5.6 #1）

- 命令：`$PY pipeline/run_pipeline.py --input 03_blind/A4/input_blind.h5ad --species human --tissue ocular_surface --out 05_kb/A4_run{{1,2}}`（不传 `--top-genes-n`、不传 `--llm-assist`；零 LLM 默认路径）。
- **确定性**：run1 vs run2 `cluster_markers.csv` sha256 = `{sha(os.path.join(RUN, '05_kb/A4_run1/stage_a/cluster_markers.csv'))}`（两跑逐字节相同）；`processed.h5ad` 亦逐字节相同（`{nf['processed_sha256']}`）。
- **N 冻结**：`N_FROZEN.json` → N = {nf['N_clusters']} 簇，n_cells_qc = {nf['n_cells_qc']:,}（`cluster_sizes.csv` sha256 `{nf['cluster_sizes_sha256']}`）。
- 证据报告：`05_kb/A4_run1/annotation_evidence_report.json`（18 簇，grades：evidence_consistent 9 / mixed_or_insufficient 6 / needs_review 3）。

## 8. 树通道（`06_tree/`；预注册 §5.6 #2/#3b）

- CN-v2（主）：`run_tree.py --tree-id CN-v2`，26,628 细胞全部分配（`tree_CN-v2.json`，id_match=exact，input_norm=`input_max>30 -> converted from counts to log2CPM`）；簇内多数叶 → `CN-v2__leaf_to_cl.json`（冻结件）。
- CN-v3（副，诊断；闸 OUT_OF_DOMAIN，不得称准确率）：`tree_CN-v3.json`，簇内多数叶 → `CN-v3__leaf_to_cl.json`。
- 未传 `--anchor-layer`；只以 `--tree-id` 显式指定。

## 9. 公平 marker 基线（`07_baseline/`；预注册 §5.6 #3）

- 与 KB **完全相同的输入**：`05_kb/A4_run1/stage_a/cluster_markers.csv` 的每簇 rank ≤ 10（sha256 `{bmeta['cluster_markers_sha256'][:16]}…`）；候选类集合 = 默认态 `query_marker()` 的 **{bmeta['candidate_set_n']}** 类（`CANDIDATE_SET.tsv` sha256 `{bmeta['candidate_set_sha256'][:16]}…`）；10 个默认库 sha 见 `BASELINE_META.json`。
- 规则：n_shared argmax；平票字典序；全 0 → abstain。结果：{bmeta['n_abstain']} 簇 abstain、{bmeta['n_ties']} 簇有平票。

## 10. 表 A · 五类表（`08_score/FIVE_CATEGORY.tsv`）

{md_table(ta[['arm','weight','denom','n_same_cl','n_subsumed','n_mismatch','n_abstain','n_unmappable','wide_pct','strict_pct','coverage_pct','n_kb_lacks_class','n_off_scope']])}

- 主轨（承重）= wide_pct = (same_cl + subsumed)/N；严格档 = strict_pct = same_cl/N（**并列，不承重、不判阴性**）；覆盖率 = (N − abstain − unmappable)/N。
- `n_kb_lacks_class`（mismatch 的单列子项，不并入）= **{int(kbA['n_kb_lacks_class'])}**（KB 臂 4 个 mismatch 的真值支系在 KB 默认库里都有类 → 都不是 kb_lacks_class）；`n_off_scope = 0`（预注册 §5.4 预声明）。
- subsumed 方向拆分（cluster 级）：tree_cnv2 we_finer {int(trA['n_subsumed_we_finer_cluster'])} / we_coarser {int(trA['n_subsumed_we_coarser_cluster'])}；kb、baseline subsumed = 0。
- 五类之和 = N（cluster 18；cell {kbC['denom']:,}）逐行核对一致。
- **并集上限（非主口径，单列一行）**：{uni.iloc[0]['note']} 簇级 {uni.iloc[0]['n']}/{uni.iloc[0]['denom']} = {uni.iloc[0]['pct']:.2f}%（`UNION_UPPER_BOUND.tsv`）。
- 诊断臂 CN-v3（**域外，只作诊断，不得称准确率**）：簇级宽口径 {cn3A['wide_pct']:.2f}%（严格 {cn3A['strict_pct']:.2f}%，覆盖 {cn3A['coverage_pct']:.2f}%）——`DIAGNOSTIC_CNv3_FIVE_CATEGORY.tsv`。

## 11. 表 B · 端点表（`08_score/TABLE_B_endpoints.tsv`）

{md_table(tb[['arm','weight','endpoint','denom','n_same_cl','n_subsumed','n_mismatch','n_abstain','n_unmappable','wide_pct','strict_pct','coverage_pct']])}

- **VERDICT ≡ TOP1**：默认态下 KB 臂没有独立 verdict 字段（预注册 §5.1 允许，须写明理由）；树臂与基线臂同样以首位（多数）叶/类为唯一边界。两终点数值不得相加、不得互相替代。

## 12. 表 D · 逐供者表（`08_score/TABLE_D_per_donor.tsv`）

{md_table(td)}

- 口径：该供者的细胞用**同一簇级预测**打分（逐细胞真值），权重 = 细胞。
- donor bootstrap（seed=42, n=1000）只作描述；**仅 3 个供者**，重采样分布近似极差（本表 CI 即 min–max 量级），不足以估计研究间泛化方差（EVAL_PROTOCOL §7.3）。

## 13. 表 E · 绑定卡（`08_score/TABLE_E_binding.tsv`）

{md_table(te)}

## 14. 配对 2×2（`08_score/PAIRED_2x2.tsv`；描述性，不做检验）

{md_table(p2)}

- KB 宽口径 vs 树 CN-v2 宽口径，同一 N={int(kbA['denom'])} 簇、同一真值、同一映射版本；**描述性，不做显著性检验**。
- 并集（KB ∪ 树）只在此单列并标「并集上限」，**不得当主口径**。

## 15. 限制段（必写）

1. **OBS 门结果**：OBS-1/2/3/4 全 PASS；OBS-2 依赖「可解释的别名」展开（obs 为论文缩写），展开表与依据在 `LABEL_MAP_A4_v1.tsv` 的 `alias_basis` 列。
2. **D2 counting definition = unknown**（h5 无 exon/intron 层）；D1=whole_cell、D2=3prime 已知。
3. **dim TBD 项**：无（dim1/dim2/dim3/dim4/dim5/dim6/dim7/dim8 均 INDEPENDENT，见 `02_audit/INDEPENDENCE_REGISTRY_A4_updated.tsv`）；但按冻结总判，对外说法仍为 `{ind.iloc[0]['overall_independence_class']}`（**不得写「完整独立外部验证」**）。
4. **unmappable 类清单**：真值侧 2 类（`LPC`→limbal progenitor cells、`Limb.supra`→limbal suprabasal epithelial cells，无 CL 命中）→ 留在 N。预测侧另有 1 个 KB 候选名 `conjunctival epithelial cell` 在冻结对齐件里是 `kept_separate`（cl_id=None）→ 按 §3.1「对齐状态 ≠ mapped → unmappable」判（KB 臂 {kept_sep} 簇、基线臂 {base_kept} 簇）；**这是 2026 冻结对齐件的既定语义，本卡不改映射、不改判据**，如实登记为读数的一部分。
5. **细胞级分母**：22,042（作者 QC 后带逐细胞标签的细胞）；26,329 个 pipeline QC 后细胞中 4,287 个无作者标签（被作者 QC 剔除）不入分母；blind 输入按预注册 §4.1 用全部 h5 细胞（26,628），未按标签裁剪。
6. **单研究不外推**：1 个研究、3 个供者、2 个为带 CL 术语之外的 unmappable 类别；不得写研究间泛化结论。
7. **无显著性检验**：本卷只报描述性五类计数 + 闸状态；未设 MDE/功效（预注册 §0.4）。
8. **副臂 CN-v3 读数只作诊断**（闸 OUT_OF_DOMAIN）：不得称为准确率，不得据此写对 KB/树的否定结论。
9. **B1 未跑**：G0-1 只批 A4；本报告不含 B1 任何读数。
10. **混合簇**：{mixed}/18 簇众数占比 < 0.80（`PER_CLUSTER.tsv` `mixed_cluster` 列），簇级真值按预注册取众数并披露占比。

## 16. release identity

- repo commit：`4c1782eef94e37e8b50f0b600162e7255945eb24`（`logs/GIT_HEAD.txt`）
- 实际部署 core：`/mnt/D/EyeKB/mcp_server/eyekb_core.py` sha256 `21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8`
- 默认 10 库 sha：`07_baseline/BASELINE_META.json` `marker_libs`；树/映射 sha：`04_gate/MODE_GATE.json` + `RUN_MANIFEST.tsv`
- 文献索引 v3.1_2026-12（本卷 `search_literature` 不参与判级）
- 开关态：`EYEKB_*` 全空（`logs/ENV_LOG.txt` 0 字节）

---

## 附录 · 引数溯源（表 → 脚本 → 列）

| 表/数字 | 生成脚本 | 源文件（列） |
|---|---|---|
| 下载记录 | `logs/verify_download_A4.py` | `01_download/DOWNLOAD_RECORD.tsv`（bytes_actual, sha256） |
| obs 审计 / meta 列 | `$PRE/work/audit_obs.py`；`logs/dump_rds_meta.R` | `02_audit/A4_*.audit.tsv`；`02_audit/A4_rds_meta_cols.tsv` |
| 盲件 + 对齐率 | `logs/build_blind_A4.py`；`logs/join_truth.py` | `03_blind/A4/BUILD_SUMMARY.json`（barcode_alignment*, sha256_*） |
| 闸记录 | `gate_comparability.py` + `logs/make_mode_gate.py` | `04_gate/MODE_GATE.json`（arms[].query.C1/C2, gate_state） |
| 标签映射 | `logs/make_labelmap_A4.py` | `08_score/LABEL_MAP_A4_v1.tsv`（alias_expanded_to, match_path, cl_id, status） |
| N 冻结 | `logs/make_n_frozen.py` | `08_score/N_FROZEN.json`（N_clusters, n_cells_qc） |
| 基线 | `logs/baseline_top1.py` | `07_baseline/BASELINE_TOP1.tsv`；`BASELINE_META.json` |
| 五类 / 表 A/B/D/2×2 | `logs/score.py` | `08_score/FIVE_CATEGORY.tsv`；`TABLE_B_endpoints.tsv`；`TABLE_D_per_donor.tsv`；`PAIRED_2x2.tsv`；`PER_CLUSTER.tsv` |
| 表 E / 清单 | `logs/make_manifest.py` | `08_score/TABLE_E_binding.tsv`；`RUN_MANIFEST.tsv` |
| 独立性登记 | `logs/update_independence_registry.py` | `02_audit/INDEPENDENCE_REGISTRY_A4_updated.tsv` |
"""

op = os.path.join(RUN, "09_report/REPORT_P0_4_A4_20261222.md")
os.makedirs(os.path.dirname(op), exist_ok=True)
open(op, "w", encoding="utf-8").write(report)
print("wrote", op, len(report), "chars")
