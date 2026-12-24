口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 01 · EVAL VERSION MATRIX SPEC v1（评价版本矩阵 · 8 字段，冻结）

卡 `t_711dffd2`（KB-EVALCALIB，2026-12-23）｜对应 BRIEF 第 ① 条（REVIEWER_LLM 12-23 回稿 T3 第一件）
机器可读件：`01_EVAL_VERSION_MATRIX_SCHEMA_v1.json`、`tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv`

## 0. 唯一硬规则（一句话）

> **每一个进入报告 / 表格 / 图注的数字，必须绑定下面 8 个字段的完整 8-元组**（或指向
> `01_EVAL_VERSION_MATRIX_REGISTRY.tsv` 里的 `eval_id`）。**8-元组不同 = 不可直接比较、不可合并、不可同名。**

这条规则是给「禁止把三处『严』混着写」「禁止把 EVAL_MAPPING_v1 与 CN-v4 R1/R2 混为一项」的落地形态。

## 1. 八个字段（冻结定义）

| # | 字段 | 定义 | 本项目现役取值（示例，全部见 registry） | 什么算「换了」 |
|---|---|---|---|---|
| 1 | `predictor_version` | 产生 call 的注释器 / 树 | `kb`（KB 默认 marker 注释器，release 2026-12-21：repo `4c1782ee` / core `21418c65`）· `tree_cnv2`（CN-v2）· `CN-v4`（dev 候选）· `baseline`（fair marker-overlap 基线）· `tree_cnv3`（OUT_OF_DOMAIN 诊断，不得称准确率） | 换模型、换权重、换 marker 库版本、换默认路径 |
| 2 | `reference_tree_version` | 该预测用哪棵参考树 | `CN-v2`（ref sha `9bfe7467…`）· `CN-v4`（`cn_ref_v4.h5ad` sha `5545ae1c…`）· `CN-v3`（`b5ec2ed5…`，诊断）· `none`（KB 臂 / 基线臂不用参考树） | 换参考 h5ad / 换叶定义 / 换叶表 |
| 3 | `predicted_label_mapping_version` | **预测侧** label→CL 怎么定 | 树臂：`CN-v2__leaf_to_cl.json`（sha `d2ec0244…`）→ CN-v4 的 `R1`（同一程序、3 新叶 unresolved）或 `R2`（dev 概念回退：3 新叶 → `CL:0000575`）；label 名预测器（KB 臂 / 基线）：`production_alignment_v1.3`（`markers_cl_alignment_v2_unified.json` sha `cd05ad71…`）或 **`EVAL_MAPPING_v1.0`**（sha `e73b1ec6…`） | 换叶→CL 映射件 / 换对齐读数 / 换映射政策 |
| 4 | `truth_label_mapping_version` | **真值侧** label→CL 怎么定 | A4：`LABEL_MAP_A4_v1.tsv`（sha `e4e44309…`）／`eval_truth_map_A4_v1.0.tsv`（sha `2061e86f…`，逐值相同）· 8 卷：`W7_BEFORE_AFTER_PER_CLUSTER.tsv` 的 `truth_cl`（sha `dff42f18…`）· 28 卷：`cl-base.obo` 精确名解析（无独立件） | 换真值映射表 / 换真值单位（簇众数 vs 逐细胞） |
| 5 | `cl_version` | 冻结本体版本 | `cl/releases/2026-06-08` / `cl-base.obo` sha `c6274fb6…`（3,335 terms） | 换 OBO（换发布日、换 sha） |
| 6 | `relation_criterion` | 关系判据 + 指标 + 守卫 | 原子六分类 + `wide_v1` / `strict_exact_only_v1` / `strict_same_plus_pred_ancestor_v1`（见 02 号文档）；守卫留 `hop_cap` 作为参数（A4 的 EVAL_MAPPING 读数用 `hop_cap=2` + 根级阻断名单） | 换关系词表 / 换 hop cap / 换阻断名单 / 换指标组合 |
| 7 | `evaluation_unit` | 评价单位 | `cluster`（A4 N=18；8 卷 N=150）· `cell`（A4 N=22,042；28 卷 N=1,511,831）· 卷/层仅作描述性汇总 | 换单位（含把细胞级当独立重复） |
| 8 | `denominator_policy` | 分母怎么定 | 全输入 N（abstain 与 unmappable 留在 N 内）；条件一致率（`N − abstain − unmappable`）只可并报，必须同段出现原始分解与全分母 | 剔除 abstain / unmappable；换 N |

> 字段 3/4/5 是三个**独立可换**的版本位；任何一位变了，就是新 `eval_id`，旧读数保留不改。

## 2. 现有读数的 8-元组登记

`tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv`：24 条读数（eval_id 由 `corpus/reading/arm/unit` 组成）。
覆盖：
- A4 冻结主表 4 臂 × {cluster, cell}（8 条，`is_main_track=YES`）
- A4 EVAL_MAPPING_v1 post-hoc 4 臂 × {cluster, cell}（8 条，`is_main_track=NO`，单列）
- A4 CN-v4 R1 / R2 cluster（2 条，dev 单列）
- 8 卷 150 簇 3 臂（CN-v2 重放 / CN-v4 R1 / R2）
- 28 卷 3 臂（CN-v2 / CN-v4 R1 / R2，cell）

表中 `wide_reading` / `wide_pct` / `strict_exact_only` / `strict_same_plus_pred_ancestor` 四列是这条读数的核心数字，
均可从 `02_ATOMIC_RECONCILIATION.tsv` 的原子关系记录复算（38 条主数字，0 非匹配）。

## 3. 两个**不同**的评价干预（不得混为一项）

### 3.1 `EVAL_MAPPING_v1`（评测映射修订）＝ **评测侧** label→CL 对齐修订

- 改的是**评测侧**：判分时 label 名解析成哪个 CL id。
- 影响臂：**KB 默认注释器** 与 **fair marker-overlap 基线**（两者预测输出是 label 名）。
- 不影响的臂：**树臂**（CN-v2 / CN-v3 / CN-v4 预测直接是 CL id，不经 label 对齐）。
- 范围：A4 的 91 个候选 label 底册；生产对齐件 `markers_cl_alignment_v2_unified.json` 里唯一的
  `kept_separate` 行 `conjunctival epithelial cell`（cl_id 空、cl_id_observed `CL:1000432`）
  在评测侧解析为 `CL:1000432`；91 行里 7 行 `resolved_by_review`、79 行 `same_as_production`、
  5 行 `no_acceptable_cl_mapping`。
- 真值映射**未改**（`eval_truth_map_A4_v1.0.tsv` 与冻结 `LABEL_MAP_A4_v1.tsv` 逐值相同）。
- A4 效果（post-hoc 单列）：KB 簇级 38.89%→50.00%、细胞级 34.55%→69.98%；基线 27.78%→55.56%、14.07%→77.44%；
  tree_cnv2 / tree_cnv3 不变（77.78% / 72.22%）。
- 性质：**评测体系修订**，不是 errata、不是 bug 修复、不是 KB 能力提高。

### 3.2 `CN-v4 R1 / R2`（参考叶映射）＝ **预测侧** leaf→CL 映射

- 改的是**预测侧**：CN-v4 的三个新角膜上皮叶怎么变成 CL 号。
- 只影响 **CN-v4 树臂**；KB 臂 / 基线臂 / CN-v2 / CN-v3 均不经过它。
- 范围：**3 个新叶**（`Corneal_superficial_TDC` / `Corneal_suprabasal_PMC` / `Corneal_basal_lTAC`）。
  - `R1` = 名称解析程序（与 CN-v2 `leaf_to_cl.json` 同一建法）→ 3 新叶 unresolved（无 CL）。
  - `R2` = dev 概念回退 → 3 新叶 → `CL:0000575`（corneal epithelial cell）——**dev 声明、明确 post-hoc，
    不是冻结评测映射**（REVIEWER_LLM T2 裁：未来走独立审定的 R3）。
- 真值映射未改；CL 版本未改；其余 19 叶（含仍叫 `epithelial cell` 的角膜缘余集叶 → `CL:0000066`）未改。
- 效果：A4 簇级 CN-v4 宽 12/18（R1）↔ 15/18（R2）；28 卷细胞级 29.29%（R1）↔ 30.89%（R2）；
  8 卷 150 簇 54/150（R1）↔ 55/150（R2）。

### 3.3 差别对账（为什么不能合并）

| 维度 | EVAL_MAPPING_v1 | CN-v4 R1 / R2 |
|---|---|---|
| 改在链条哪一侧 | 评测侧（真值/对齐侧的 label→CL 对齐） | 预测侧（参考叶→CL） |
| 受影响臂 | KB 臂、marker 基线 | 只有 CN-v4 树臂 |
| 范围 | 91 label 底册（实际改动 1 条 kept_separate + 7 条审定） | 3 个新叶 |
| 语料 | A4（目前只在 A4 落地） | A4 + 8 卷 + 28 卷 |
| 版本号 | `markers_cl_eval_mapping_v1.0`（sha `e73b1ec6…`） | R1 = 复用 `CN-v2__leaf_to_cl.json`；R2 = dev 声明（**无独立落盘映射件**，见归档缺口） |
| 性质 | 评测体系修订 | 参考树细分的映射政策（dev） |

### 3.4 组合矩阵（哪格有数、哪格是缺口）

| | 预测侧 = CN-v2 叶映射（或 label 生产对齐） | 预测侧 = CN-v4 R1 | 预测侧 = CN-v4 R2 |
|---|---|---|---|
| 评测侧 = 冻结生产对齐 | 有（A4 冻结主表 / 8 卷 / 28 卷） | 有（A4 12/18、8 卷 54/150、28 卷 29.29%） | 有（A4 15/18、8 卷 55/150、28 卷 30.89%） |
| 评测侧 = EVAL_MAPPING_v1.0 | 有（A4 post-hoc 4 臂） | **无（未算）** | **无（未算）** |

- 「无」的两格是**登记缺口**：CN-v4 的臂预测的是 CL id（不经 label 对齐），所以 EVAL_MAPPING_v1 对其
  不发生作用——但严格说「EVAL_MAPPING_v1 与 CN-v4 R1/R2 同时应用」这个组合没有跑过；不得假称跑过，
  也不得把两表数字拼接成「已同时叠加」。
- 另：KB 臂/基线臂的 EVAL_MAPPING_v1 读数**不是** CN-v4 的读数；CN-v4 的 R1/R2 **不是** KB 读数。

## 4. 使用纪律（硬规则）

1. **不得无修饰写「strict accuracy」**——必须写成 `strict_exact_only_v1`（exact）或
   `strict_same_plus_pred_ancestor_v1`（exact+predicted_ancestor），并说明来自哪一处的历史口径。
2. **不得把 EVAL_MAPPING_v1 与 R1/R2 的效应相加、相减或互相抵消**（分属两侧、不同臂、不同范围）。
3. **不得把 8-元组不同的两行放同一列直接比较**；要比较必须先把 8-元组写成一致，或明确标注是哪种敏感性地对照。
4. 每个表/图/正文数字必须带 `eval_id`（或把 8 字段打在脚注）。
5. 任何新的映射修订 = **新版本号 + 新 eval_id + 预注册**；旧读数原样保留、不得覆盖、不得改判。

## 5. 引数溯源

| 数字/字段 | 来源文件 |
|---|---|
| 8 字段定义与值 | 本文件 §1 + `01_EVAL_VERSION_MATRIX_SCHEMA_v1.json` |
| 24 条登记读数 | `tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv`（脚本 `scripts/09_registry.py`） |
| CL 版本 sha | `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo` sha256 `c6274fb6…` |
| EVAL_MAPPING_v1 细节 | `coord_20261222/evalmap_land/markers_cl_eval_mapping_v1.0.meta.json`、`00_README.md`、`REPORT_EVALMAP_LAND_20261222.md` |
| CN-v4 R1/R2 细节 | `coord_20261222/cn_v4_dev/REPORT_CN_V4_DEV_20261222.md` §4/§6、`scripts/04_score_reg8.py` L17-20、`scripts/06_score_reg28.py` L55-59 |
| 各读数数字 | `tables/02_*_ATOMIC_DECOMP.tsv`、`tables/02_ATOMIC_RECONCILIATION.tsv` |
