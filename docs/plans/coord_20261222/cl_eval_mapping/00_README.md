口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# R11 【KB-CL-EVALMAP】CL 生产映射 ↔ 评测映射解耦设计 + 独立审定方案（只读核查，不改冻结件）

- 卡：`t_c863f298`（assignee AGENT_ROLE）｜创建 2026-12-22｜交付目录 `/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping/`
- 上游（必读）：`../PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md`；`../OUT_REVIEW_FIX_A4_20261222.md`（§1 K1、§2 K2、§4 措辞）；
  冻结主读数 `/mnt/D/EyeKB/plans/p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md`（**未改，继续作为冻结主表**）
- 本卡做的是：**只出设计与只读核查，不落地新映射件、不改任何冻结件**

## 一句话结论

1. **现状**：`markers_cl_alignment_v2_unified.json`（v1.3）79 条 labels 里 `kept_separate` **全表只有 1 条** ——
   `conjunctival epithelial cell`（库 `antseg_v10`，`cl_id=null`，`cl_id_observed=CL:1000432`，`qualifier=parent term`），
   原因是「它是生产层 `Conj_epithelium_basal/suprabasal/superficial` 三个分层标签的父术语」；`overlap_decisions` 另有 1 条 `keep_separate`（同一 CL）。
   该条影响 **1 个候选**（91 候选行里 1 行），在 A4 卷上使 **KB 臂 2 个簇（4、9；7,884 细胞）** 与 **基线臂 5 个簇（4、6、7、8、9；14,097 细胞）** 的 top1 被记成 unmappable；树臂不受影响（预测直接是 CL 号）。
2. **设计**：另建独立、版本化的**评测映射件**（7 必填列：`production_label_key / production_cl_id / evaluation_cl_id /
   mapping_status / mapping_evidence / ontology_version / reviewer_status`），生产对齐件冻结不动；预测-真值关系**在评分阶段**按冻结 CL 版本的
   `is_a` 关系判定（`same_cl / subsumed_we_coarser / subsumed_we_finer / mismatch / unmappable / abstain`），
   禁止用 CL 数字前缀/字符串相似/共享祖先/`part_of` 替代 `is_a`；加一条**过宽祖先守卫**（根级阻断名单 `CL:0000000`/`CL:0000255` + `is_a` 跳数上限 2，并被迫并列报无上限读数）。
   树臂与 marker 基线**同一套规则**。
3. **审定方案**：两名**不知 A4 得分影响**的独立审定者盲评**全候选集 91 行**（+ A4 真值 10 行）；2/2 一致定稿，不一致交第三名匿名裁定；仍不一致 →
   `unresolved_disagreement`，评分按 unmappable（fail-closed）；不设 κ 通过线（描述性）。
4. **只读敏感性读数**（**post-hoc、非主轨、单列**）：按新评测映射判（仅把 kept_separate 那条在评测侧解为 CL:1000432）——
   KB 簇级 38.89% → **50.00%**（9/18），细胞级 34.55% → **69.98%**；
   基线簇级 27.78% → **55.56%**（10/18），细胞级 14.07% → **77.44%**；
   CN-v2 树臂不变（77.78% / 85.64%）；CN-v3 仅诊断不变。**94.44% 是外审判定的算术错，删除不复述。**
5. **定性与措辞**：这是**评测体系修订**（evaluation-mapping revision），**不是** KB 生物学能力提高，**不得称 errata / bug 修复**；
   冻结主表（KB 38.89% / CN-v2 77.78% / 基线 27.78%）永久保留；修订版 A4 重算只算探索性事后再分析，不构成独立外部验证。

## 文件清单（本目录）

| 文件 | 内容 |
|---|---|
| `00_README.md` | 本件（索引 + 结论 + 引数溯源） |
| `01_KEPT_SEPARATE_INVENTORY.md` | kept_separate 全表清点（有哪些、原因、影响多少候选/簇） |
| `01_KEPT_SEPARATE_UNIFIED.tsv` | unified 对齐件里 kept_separate 条目（labels 1 行 + overlap_decisions 1 行） |
| `01_KEPT_SEPARATE_OTHER_SENSE_INCREMENT.tsv` | 另一词义（v11/v12/v13 increment `entries[].cl_status=kept_separate`，7 条；不在 unified 表内） |
| `01_INVENTORY_COUNTS.tsv` | 状态分布 / 候选 91 行分布 / A4 受影响簇与细胞数（20 项） |
| `01_A4_AFFECTED_CLUSTERS.tsv` | A4 中被 kept_separate 顶成 unmappable 的簇（7 行：kb 2 + baseline 5） |
| `02_EVAL_MAPPING_SPEC_v0.1.md` | 独立评测映射件设计（列定义 + 评分阶段 `is_a` 判定 + 过宽祖先守卫 + 版本纪律 + 验收线） |
| `02b_EVAL_MAPPING_SCHEMA_v0.1.json` | 上述设计的机器可读 schema（列/词表/规则/守卫/冻结源 sha），`status=DESIGN_ONLY_NOT_LANDED` |
| `03_ADJUDICATION_PLAN_v0.1.md` | 独立审定方案（盲法、范围、票数/一致/分歧裁定、步骤、验收线） |
| `04_CANDIDATE_UNIVERSE_WORKLIST.tsv` | 全候选集 91 行只读工作底册（**盲评安全**：不含 A4 命中/得分列） |
| `05_SENSITIVITY_A4_READONLY.md` | A4 只读 post-hoc 敏感性读数说明（含自证、交叉核对、守卫检验） |
| `05_SENSITIVITY_A4_READONLY.tsv` | 16 行：4 臂 × 2 权重（簇级 18 / 细胞级 22,042）× 2 reading（FROZEN_MAIN 对照 / POSTHOC_EVALMAP 新读数） |
| `05b_GUARD_HOP_CHECK.tsv` | 4 个 subsumed 对的 `is_a` 跳数 / 根级阻断名单 / 守卫 PASS 检验 |
| `06_WORDING_AND_BOUNDARY.md` | 性质与措辞边界（可说/不得说、证据层级表、冻结主表保留、LPC/Limb.supra 措辞） |
| `scripts/01_inventory.py` | 清点脚本（只读，写 01/04 系列 TSV） |
| `scripts/02_sensitivity.py` | 敏感性脚本（只读，自证：冻结复算 == 盘上冻结读数） |
| `MANIFEST.sha256` | 本目录全量产物 sha256（不含自身；`sha256sum -c` 可验） |

## 复算入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping
/usr/bin/python3 scripts/01_inventory.py     # 重建 01_*.tsv / 04_CANDIDATE_UNIVERSE_WORKLIST.tsv
/usr/bin/python3 scripts/02_sensitivity.py   # 重建 05_SENSITIVITY_A4_READONLY.tsv / 05b_GUARD_HOP_CHECK.tsv（含自证断言）
sha256sum -c MANIFEST.sha256                 # 本目录产物完整性（cwd 必须在本目录）
```

## 冻结源件与哈希（只读；本卡未改其一）

| 源件 | sha256 |
|---|---|
| `kb/markers/markers_cl_alignment_v2_unified.json`（v1.3, 2026-10-20） | `cd05ad71ae779e24e38dfa5074c3517e47baead0ea10c16d6c41eda240d0c93f` |
| `kb/markers/markers_cl_alignment_v1.json` | `64f077e8ce91ad07892d66b2ec4ec6d54d27e31ccf36fbab123d8741a4b8ddc3` |
| `kb/markers/markers_v10_antseg_increment.json` | `47fa566e18ef361780169faeb813160547a55ede2eb7257e5eb1bdd17e5efe89` |
| `kb/markers/markers_v11_lensiris_increment.json` | `76ce53bd19b427bca24d529b4c67778dbbfb5d8bc24607dd3743f6a1abf44470` |
| `kb/markers/markers_v12_holefill_increment.json` | `98f01fb2ca1e1f6521e4f68c174d19ca5fed95f5867cafbcc1860ddfafac2c87` |
| `kb/markers/markers_v13_onfibro_increment.json` | `5acce05ffafc1a100674a876eb77a2d8c45b297adcbf4f5a77e7fa1a23194ab7` |
| `p0_4_external_run/08_score/PER_CLUSTER.tsv` | `9ed1c8a56d1e5aa89ca3c61a52c09c26fbe4cedd7fd8cc9c7c97a82df26aa6f4` |
| `p0_4_external_run/08_score/FIVE_CATEGORY.tsv` | `0254c56a36b5cb17ef6a355c6ff0ba15578a3815951ea85e5d469e7a4d8bfe59` |
| `p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv` | `e4e443092f3c3039e656dae75a305fbd0af772cf0ace4a2264aa4fc9d1d080f6` |
| `p0_4_external_run/08_score/CANDIDATE_SET.tsv` | `3fd46cfe4b0d8cf38d5e48f99af22f16b78f41332e7f5942615d9a401dbf5583` |
| `p0_4_external_run/03_blind/A4/truth_per_cell.tsv` | `e42918895f92cf38b6422d8ee303020f51e28f21fd4d755c55503bf5b8ac0e04` |
| `p0_4_external_run/08_score/cell_cluster.tsv` | `25f9739faef0b9a4a1b27218975818eff1101209fd6326ed96bfdfc7ffabe8c7` |
| `plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json` | `d2ec02445ae3355ad56bfa3018e1668ba5656a998c06c6caebd4271e8f028cbe` |
| `P1_MAIN_TABLE_LINEAGE_20261222/SENSITIVITY_KEPT_SEPARATE.tsv`（R7，只读比对） | `21a7198acf72bf3e57dbeec28bb25ec172ec4721d82efe962c519fa78b67b035` |
| `ontology/cl-base.obo`（data-version `cl/releases/2026-06-08`，3335 term） | `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7` |
| `devline_ont_20261002/downloads/cl.obo`（同 release 全量 18,703 term；并列复核用） | `7e19b4aef8e7fe7720b0c4474c6a5b8713c904ea9ab7b7d5d96f2cb28b8fc51f` |

## 引数溯源（本目录每个数字 → 脚本 → 源文件列）

| 数字/结论 | 脚本 | 源 |
|---|---|---|
| 79 labels → mapped 64 / no_match 14 / kept_separate 1；cl_id null 15 | `scripts/01_inventory.py` | `markers_cl_alignment_v2_unified.json` `labels[*].status` / `cl_id` |
| kept_separate 1 条（CL:1000432，antseg_v10，parent term）；overlap_decisions keep_separate 1 条 | `scripts/01_inventory.py` | 同上 `labels["conjunctival epithelial cell"]`、`overlap_decisions` |
| increment 另一词义 7 条 | `scripts/01_inventory.py` | `markers_v11/12/13_*.json` `entries[*].cl_status` |
| 候选 91 行 → mapped 79 / no_match 2 / kept_separate 1 / NOT_IN_UNIFIED_ALIGNMENT 9 | `scripts/01_inventory.py` | `CANDIDATE_SET.tsv` `class_name`、`source_lib` |
| A4 受影响：kb 2 簇 (4,9) 7,884 细胞；baseline 5 簇 (4,6,7,8,9) 14,097 细胞 | `scripts/01_inventory.py` | `PER_CLUSTER.tsv` `kb_align_status`/`baseline_align_status`、`kb_top_candidate`/`baseline_top1`、`n_cells` |
| post-hoc 五类/宽/严格读数（kb 9/18 50.00%、15,424 69.98%；baseline 10/18 55.56%、17,070 77.44%；tree 77.78%/85.64% 不变） | `scripts/02_sensitivity.py` | `PER_CLUSTER.tsv`、`FIVE_CATEGORY.tsv`、`LABEL_MAP_A4_v1.tsv`、`truth_per_cell.tsv`、`cell_cluster.tsv`、对齐件、`cl-base.obo` |
| 4 个 subsumed 对全 2 跳；根阻断名单命中 0 | `scripts/02_sensitivity.py` | `cl-base.obo` `is_a` → `05b_GUARD_HOP_CHECK.tsv` |
| CL:1000432 仅 1 父(CL:0000066)/1 子(CL:2000084) | 只读 OBO 查询 | `cl-base.obo` `is_a` |
| 与 R7 敏感性表 R1 一致 | 比对 | `SENSITIVITY_KEPT_SEPARATE.tsv` |

## 未做的事（留给后续卡）

- 未创建 `kb/eval_mapping/markers_cl_eval_mapping_v1.0.tsv`（本卡 schema 设计为 `DESIGN_ONLY_NOT_LANDED`）。
- 未执行独立审定（方案在 `03_ADJUDICATION_PLAN_v0.1.md`；审定者尚未指定、票表未发）。
- 未改任何冻结件、未重跑 A4、未改 marker 库/树/主表。
