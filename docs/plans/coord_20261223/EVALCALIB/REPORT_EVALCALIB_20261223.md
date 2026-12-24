口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-EVALCALIB】评测语义与统计口径缺口闭合 · 报告

卡 `t_711dffd2`（assignee AGENT_ROLE，2026-12-23）｜来源 `coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` T3 第一件 / T5 限制条
BRIEF `coord_20261223/BRIEF_KB_EVALCALIB_20261223.md`｜交付目录 `/mnt/D/EyeKB/plans/coord_20261223/EVALCALIB/`
**全程只读 + 新增分析件**：未改冻结主表、未改 kb/、未改 repo、未重跑任何模型（只从盘上既有预测/打分件重算）。

---

## 0. 一句话结论

1. **评价 8-元组矩阵**已落成 spec + 24 条读数登记；**`EVAL_MAPPING_v1`（评测侧 label→CL）与 CN-v4 R1/R2（预测侧 leaf→CL）是两次不同干预**，
   分行写明差在哪（§1）。
2. 三处「严」不是同一判据（8 卷 = `same+anc`；A4 = `same`；28 卷 = 材料没写、代码是 `same_cl`）→ 已统一为
   **原子六分类 + 3 个机器可读指标名**；38 个主数字从同一套原子关系记录**全部可复算（0 非匹配）**（§2）。
3. `is_a` 跳数固定 **0/1/2** 敏感性表已出；A4 的 **4 个 subsumed 对全在 2 跳边界**，逐对给 is_a 路径（§3）。
4. 28 卷 **11/28 卷宽口径净下降**逐卷归因已出，**「语义搬家」只解释其中一部分**：5 卷是上皮叶重组引起、
   4 卷是**与三新叶无关的其它叶边界重划**、2 卷仅 1–2 个细胞（噪声级）（§4）。3/28 卷严口径净下降：2 卷是
   exact→subsumed（语义搬家），1 卷是 exact→off-branch（§4）。
5. 8 卷 **7/7 逐字节重放 = 逐簇判分载荷一致（唯一差异是墙钟列 `seconds`）**；**第 8 卷 = CX17_mouse_retina_all（小鼠，35 簇）**，
   按物种规则从未被 CN-v2 评过，**「8 卷 150 簇」实为 7 个人卷 150 簇**（§5）。
6. **Go / No-Go 自查（照 REVIEWER_LLM 原句）**：① 主要数字能从同一套原子关系记录重构 → **GO**；
   ② 排名是否仍随未解决的映射选择反转 → **是（No-Go 条件命中）**：A4 上 KB vs 基线随 `EVAL_MAPPING_v1` 反转；
   CN-v4 vs CN-v2 随 R1/R2 反号（且在 0/1/2 跳 cap 下都反号）。**⇒ 论文不得把「KB 相对基线的优势」作为主要结论。**（§6）

---

## 1. ① 评价版本矩阵（spec）

**文件**：`01_EVAL_VERSION_MATRIX_SPEC_v1.md`（人读）、`01_EVAL_VERSION_MATRIX_SCHEMA_v1.json`（机器可读）
**登记表**：`tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv`（24 条读数，eval_id = `corpus/reading/arm/unit`）

八个字段（每个数字必须绑完整 8-元组，缺一不可比）：

| # | 字段 | 现役取值示例 |
|---|---|---|
| 1 | `predictor_version` | `kb` / `tree_cnv2` / `CN-v4` / `baseline` / `tree_cnv3`（诊断） |
| 2 | `reference_tree_version` | `CN-v2`（`9bfe7467…`）/ `CN-v4`（`5545ae1c…`）/ `CN-v3`（`b5ec2ed5…`，诊断）/ `none` |
| 3 | `predicted_label_mapping_version` | 树臂：`CN-v2__leaf_to_cl.json`（`d2ec0244…`）、CN-v4 的 `R1`/`R2`；label 预测器：`production_alignment_v1.3`（`cd05ad71…`）或 **`EVAL_MAPPING_v1.0`**（`e73b1ec6…`） |
| 4 | `truth_label_mapping_version` | A4：`LABEL_MAP_A4_v1.tsv`（`e4e44309…`）/`eval_truth_map_A4_v1.0.tsv`（`2061e86f…`，逐值同）；8 卷：`W7_BEFORE_AFTER`（`dff42f18…`）；28 卷：`cl-base.obo` 精确名（无独立件） |
| 5 | `cl_version` | `cl/releases/2026-06-08` / `cl-base.obo` `c6274fb6…`（3,335 terms） |
| 6 | `relation_criterion` | 原子六分类 + `wide_v1`/`strict_exact_only_v1`/`strict_same_plus_pred_ancestor_v1`；守卫：hop cap（A4 EVAL_MAPPING 读数用 `hop_cap=2` + 根级阻断名单） |
| 7 | `evaluation_unit` | `cluster`（A4 N=18、8 卷 N=150）/ `cell`（A4 N=22,042、28 卷 N=1,511,831） |
| 8 | `denominator_policy` | 全输入 N，abstain/unmappable 留分母；条件一致率只可并报 |

### 两个不同的评价干预（不得混为一项）——已在 spec §3 与 schema 内写死

| | `EVAL_MAPPING_v1` | CN-v4 `R1` / `R2` |
|---|---|---|
| 改在链条哪一侧 | **评测侧**（label→CL 对齐） | **预测侧**（参考叶→CL） |
| 受影响臂 | **KB 默认注释器、marker 基线** | **只有 CN-v4 树臂** |
| 范围 | 91 label 底册（1 条 kept_separate 落地 = `conjunctival epithelial cell→CL:1000432`；7 条审定、79 same、5 无映射） | 3 个新角膜上皮叶（R1 名称解析→unresolved；R2 dev 概念回退→`CL:0000575`） |
| 真值映射/CL 版本 | 未改 | 未改 |
| 8-元组里的位置 | 字段 3（对 label 名预测器） | 字段 3（对 CN-v4） |

**组合矩阵**：唯一缺口是「EVAL_MAPPING_v1 × CN-v4 R1/R2」这一格**没算过**（CN-v4 预测 CL id，不经 label 对齐）——
已在 §3.4 登记为缺口、**不得假称已叠加**。

---

## 2. ② 原子关系分类 + 三处「严」统一

**文件**：`02_ATOMIC_RELATION_TAXONOMY_v1.md` / `02_ATOMIC_RELATION_TAXONOMY_v1.json` /
`tables/02_HISTORICAL_STRICT_TRANSLATION.tsv` / `tables/02_METRIC_CATALOG.tsv`

### 2.1 原子六分类：`exact / predicted_ancestor / predicted_descendant / incompatible_branch / abstain / unmappable`

修掉了旧三处对「有预测但无 CL」的三种叫法（A4=unmappable、28 卷=abstain、8 卷=no_answer）：
**新契约 = `unmappable`（附 side=pred/truth/both）；`abstain` 只留给「根本没预测」**。
判定顺序与冻结 `relate()` 兼容，逐格复算无差异（A4 18簇×4臂、22,042 细胞；8 卷 150 簇×3 臂；28 卷 1,511,831 细胞×3 臂）。

### 2.2 三处「严」逐处对照

| 出处 | 材料写法 | 代码实现 | 原子成分 | 机器可读名 | 实测 |
|---|---|---|---|---|---|
| 8 卷 150 簇 tree 臂 | 「严=same+anc」 | `04_score_reg8.py` L14 | exact + predicted_ancestor | `strict_same_plus_pred_ancestor_v1` | CN-v2 47/150 (31.33%) |
| A4 冻结主表 | 「严（same）」 | `EVAL_PROTOCOL` §3.2 / `FIVE_CATEGORY strict_n` | exact | `strict_exact_only_v1` | CN-v2 11/18 (61.11%) |
| 28 卷 1,511,831 细胞 | **材料未给完整定义** | `06_score_reg28.py` L94 | exact | `strict_exact_only_v1` | CN-v2 297,321 (19.67%) |

「宽」三处**是一致的** = `wide_v1 = exact + predicted_ancestor + predicted_descendant`。
「严」的差异有多大：A4 tree_cnv2 簇级 11/18 (61.11%) vs 13/18 (72.22%)（差 11.11 pp）；8 卷 CN-v2 47/150 vs 37/150（差 10 簇）。
**禁写无修饰 `strict accuracy`**。

### 2.3 复算自证（`tables/02_ATOMIC_RECONCILIATION.tsv`）

从原子关系记录重算 **38 个主数字**（A4 冻结 cluster+cell 4 臂、A4 EVAL_MAPPING_v1 post-hoc 4 臂、A4 CN-v4 R1/R2、
8 卷 3 臂、28 卷 3 臂）→ **0 非匹配**。逐语料分解表：
`02_A4_ATOMIC_DECOMP.tsv` / `02_A4_CELL_ATOMIC_DECOMP.tsv` / `02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv` /
`02_REG8_ATOMIC_DECOMP.tsv` / `03_REG28_ATOMIC_PER_VOL.tsv`；逐条原子记录可下钻：
`02_A4_ATOMIC_PER_CLUSTER.tsv`、`02_REG8_ATOMIC_PER_CLUSTER.tsv`。

---

## 3. ③ `is_a` 跳数边界敏感性（固定 0 / 1 / 2 跳，描述性，不找最优）

**文件**：`tables/03_ISA_HOP_SENSITIVITY.tsv`、`tables/03_ISA_HOP_PAIRS_A4.tsv`

定义：`hop cap h` ⇒ `predicted_ancestor/predicted_descendant` 只在其最短 is_a 距离 ≤ h 时算宽兼容；h=0 等价 exact-only。

### 3.1 A4（cluster，N=18）

| 臂 | cap0 wide | cap1 wide | cap2 wide | strict_exact_only（不随 cap 变） | strict_same+anc cap2 |
|---|---:|---:|---:|---:|---:|
| kb | 7 (38.89%) | 7 | 7 | 7 | 7 |
| tree_cnv2 | 11 (61.11%) | 11 | **14 (77.78%)** | 11 (61.11%) | 13 (72.22%) |
| baseline | 5 (27.78%) | 5 | 5 | 5 | 5 |
| tree_cnv3 | 12 (66.67%) | 12 | **13 (72.22%)** | 12 (66.67%) | 12 |

**4 个 subsumed 对逐对（全 2 跳，`03_ISA_HOP_PAIRS_A4.tsv`）**：

| 臂/簇 | truth_cl | pred_cl | 方向 | hops | is_a 路径 | cap≤1 的后果 |
|---|---|---|---|---|---:|---|---|
| tree_cnv2 c0 | CL:0000575 corneal epithelial cell | CL:0000066 epithelial cell | predicted_ancestor (we_coarser) | 2 | CL:0000575 ← CL:0000076 squamous epithelial cell ← CL:0000066 | 翻 incompatible_branch，宽失分 |
| tree_cnv2 c3 | 同上 | 同上 | 同上 | 2 | 同上 | 同上 |
| tree_cnv2 c16 | CL:0000738 leukocyte | CL:0000235 macrophage | predicted_descendant (we_finer) | 2 | CL:0000235 ← CL:0000145 professional antigen presenting cell ← CL:0000738 | 翻 incompatible_branch |
| tree_cnv3 c16 | 同上 | 同上 | 同上 | 2 | 同上 | 同上 |

⇒ **A4 上 cap 0 与 cap 1 读数相同**（没有 1 跳对）；把 cap 从 2 收到 1 会把 4 对全部翻成 off-branch，
tree_cnv2 宽 14→11、tree_cnv3 宽 13→12。**cap=2 正好是这 4 对的边界**——如实登记，不去挑一个「最合适」的跳数。

### 3.2 8 卷 150 簇（tree 臂）

| 臂 | cap0 | cap1 | cap2 | 全量（h≤4） | strict_same+anc cap2 |
|---|---:|---:|---:|---:|---:|
| CN-v2 | 37 (24.67%) | 41 (27.33%) | 47 (31.33%) | 54 (36.00%) | 42 (28.00%) |
| CN-v4 R1 | 37 | 41 | 47 | 54 (36.00%) | 42 |
| CN-v4 R2 | 38 (25.33%) | 42 (28.00%) | 48 (32.00%) | 55 (36.67%) | 43 (28.67%) |

8 卷 subsumed 对的跳数分布（每臂）：1 跳 4 对、2 跳 6 对、3 跳 6 对、4 跳 1 对 ⇒ 跳数帽对 8 卷影响很大
（cap2 47 vs 全量 54）。**8 卷历史口径本身没有 hop cap**（只有 A4 的 EVAL_MAPPING 守卫用 cap=2），这里只是敏感性并列表。

### 3.3 28 卷 1,511,831 细胞

| 臂 | cap0 | cap1 | cap2 | 全量 | strict_exact_only |
|---|---:|---:|---:|---:|---:|
| CN-v2 | 297,321 (19.67%) | 372,224 (24.62%) | 419,009 (27.72%) | 458,882 (30.35%) | 297,321 (19.67%) |
| CN-v4 R1 | 295,273 (19.53%) | 370,359 (24.50%) | 403,413 (26.68%) | 442,756 (29.29%) | 295,273 (19.53%) |
| CN-v4 R2 | 312,007 (20.64%) | 387,093 (25.60%) | 427,650 (28.29%) | 466,993 (30.89%) | 312,007 (20.64%) |

⇒ **在 cap 0/1/2 与全量下，R1 都低于 CN-v2、R2 都高于 CN-v2**（符号不随跳数帽反转）——反转来自 R1/R2 映射选择本身，不是 hop cap。

---

## 4. ④ 28 卷逐卷逐方向配对归因（5 类 + 漏网类，R2 与 R1 都出）

**文件**：`tables/04_REG28_ATTR_PER_VOL.tsv`（28 卷 × 2 compare × 全部分类）、`04_REG28_ATTR_TOTALS.tsv`、
`04_REG28_WIDE_LOSS_COMPOSITION*.tsv`、`04_REG28_MAINCAUSE_R2_WIDE11.tsv`、`04_REG28_MAINCAUSE_R2_STRICT3.tsv`、
`04_REG28_MAINCAUSE_R1_WIDE15.tsv`

### 4.1 定义（研究给的 5 类 + 数据里确实出现但未列的 1 类）

| 类名（机器可读） | 定义 |
|---|---|
| `exact_to_subsumed` | exact → predicted_ancestor/descendant（只掉严、不掉宽） |
| `subsumed_to_incompatible_branch` | 研究说的「ancestor-compatible→off-branch」（掉宽） |
| `correct_to_unmappable` | 任一宽对 → unmappable（掉宽） |
| `error_to_different_error` | 宽错 → 宽错，且预测 CL 变了 |
| `error_to_correct` | 宽错 → 宽对 |
| **`exact_to_incompatible_branch`（补列）** | exact → off-branch（掉宽）；研究 5 类里没有，**数据里 4,252 个细胞属此类**，不补列无法穷尽 |

（另有 `subsumed_to_exact`、`error_unchanged`、`unchanged_correct`、`unchanged_unmappable`、`other` 等不变/改善类，表里全列。）

### 4.2 全 28 卷总量（R2 / R1）

| compare | exact→subsumed | sub→off | exact→off | correct→unmappable | error→diff_error | error→correct | 宽掉 total | 宽增 | 净宽 | 严掉 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CN-v2→CN-v4 **R2** | 7,407 | 6,681 | 4,252 | 0 | 181,881 | 19,044 | **10,933** | 19,044 | **+8,111** | 11,659 |
| CN-v2→CN-v4 **R1** | 2,001 | 5,036 | 3,974 | 19,761 | 188,280 | 12,645 | **28,771** | 12,645 | **−16,126** | 11,659 |

- R2 宽掉 10,933 = 6,681 + 4,252（`correct_to_unmappable`=0）；严掉 11,659 = 7,407 + 4,252。
- R1 宽掉 28,771 = 5,036 + 3,974 + 19,761（R1 下大量掉进 `unmappable` 因为三新叶无 CL）；
  严掉 11,659 = 2,001 + 3,974 + 5,684。
- 核对：与 T06 的 `c2w_wide_R2=10,933`、`w2c_wide_R2=19,044`、`c2w_strict_R2=11,659`、R1 同名字段**逐值相等**。

### 4.3 11 卷宽口径净下降各自的主因（R2，净降 = `cnv4_wide_R2 − cnv2_wide < 0`）

| 卷 | 净宽 | 宽掉 | 宽增 | 宽掉主类（计数） | 损失来自上皮叶 | 落进三新叶 | 其它叶边界 | 主因类 | top 叶跃迁（真值） |
|---|---:|---:|---:|---|---:|---:|---:|---|---|
| CX10_hiPSC_RPE | −674 | 777 | 103 | sub→off 777 | 777 | 155 | 0 | 上皮叶重组（**目标非新叶**） | epithelial cell→smooth muscle 415（RPE） |
| PRE_OA-D004 | −456 | 955 | 499 | sub→off 724 / exact→off 231 | 657 | 191 | 298 | 上皮叶重组（目标非新叶） | epithelial cell→smooth muscle 214（非色素睫状上皮） |
| PRE_OA-D002 | −382 | 600 | 218 | sub→off 421 / exact→off 179 | 355 | 428 | 171 | **上皮叶重组→三新叶** | epithelial cell→Corneal_superficial_TDC 314（结膜上皮） |
| CX07_iPSC_organoid_POAG | −347 | 434 | 87 | sub→off 434 | 434 | 252 | 0 | 上皮叶重组→三新叶 | epithelial cell→Corneal_basal_lTAC 205（RPE） |
| CX16_tabula_sapiens_eye | −134 | 458 | 324 | sub→off 328 / exact→off 130 | 307 | 363 | 85 | 上皮叶重组→三新叶 | epithelial cell→Corneal_superficial_TDC 142（结膜上皮） |
| CX17_mouse_retina_all | −55 | 140 | 85 | sub→off 140 | 1 | 1 | 138 | **其它叶边界重划**（与三新叶无关） | capillary endothelial cell→B cell 133（endothelial cell） |
| CX08_RPE_choroid_scRNA | −53 | 525 | 472 | exact→off 409 / sub→off 116 | 53 | 13 | 472 | 其它叶边界重划 | endothelial cell of venule→capillary endothelial cell 151 |
| CX01_retina_snRNA | −45 | 89 | 44 | sub→off 89 | 1 | 0 | 88 | 其它叶边界重划 | macrophage→monocyte 52（microglial cell） |
| PRE_OA-D001 | −30 | 82 | 52 | sub→off 82 | 2 | 1 | 80 | 其它叶边界重划 | macrophage→B cell 79（microglial cell） |
| CX04_cowan_organoid | −2 | 2 | 0 | sub→off 2 | 2 | 1 | 0 | 上皮叶重组→新叶（量级=2） | epithelial cell→Corneal_basal_lTAC 1 |
| CX13_lens | −1 | 1 | 0 | sub→off 1 | 1 | 0 | 0 | 上皮叶重组（量级=1） | epithelial cell→corneal endothelial cell 1 |

**回答 brief 的问句（「语义搬家只能解释严掉，解释不了宽掉」）**：对了一遍，**这个说法要分两半**：

1. **只能解释严掉的那一半**（细胞真值就是 `epithelial cell` 本身）：`exact → subsumed`，宽仍算对、严掉。
   这是 R2 严掉 11,659 里 7,407（64%）的来源，也解释了 CX12 的严掉主因（2,086/2,763）。
2. **能解释宽掉的那一半**（细胞真值是 `epithelial cell` 的**后代**，如结膜上皮 `CL:1000432`、RPE、非色素睫状上皮）：
   CN-v2 时 `epithelial cell`（CL:0000066）是它们的祖先 → `predicted_ancestor` 宽对；CN-v4 把这些细胞改判成
   角膜亚型/平滑肌/成纤维等叶 → 掉出宽。**这正是 PRE_OA-D002 / CX16 / CX07 / CX10 / PRE_OA-D004 五卷宽掉的主因**
   （它们的 loss 里 66%–100% 来自 `epithelial cell` 叶）。
3. **但仍有 4 卷（CX17 / CX08_RPE_choroid_scRNA / CX01 / PRE_OA-D001）的宽掉与三新叶无关**：loss 的
   95%–99% 是**其它叶之间的边界重划**（macrophage→monocyte/B cell、capillary endothelial→B cell、
   endothelial of venule→capillary endothelial、fibroblast→pericyte…）。这类不能用「语义搬家」解释，
   只能登记为 **CN-v4 参考细胞组成变化（+4,171 上皮细胞，27,040 vs 22,869）后分类器的边界移动**；
   **机制（为什么其它叶也动）未查明，不判**。
4. 另 2 卷（CX04_cowan_organoid −2 细胞、CX13_lens −1 细胞）量级为噪声，不赋主因。

### 4.4 3 卷严口径净下降（R2）

| 卷 | 净严 | 严掉 | 主因 | 明细（exact→subsumed / exact→off / →unmappable） |
|---|---:|---:|---|---|
| PRE_OA-D002 | −3,281 | 3,772 | 语义搬家（exact→subsumed） | 3,593 / 179 / 0 |
| CX12_ocular_surface_snRNA | −1,908 | 2,763 | 语义搬家（exact→subsumed） | 2,086 / 677 / 0 |
| CX08_RPE_choroid_scRNA | −11 | 412 | **exact→off-branch**（非语义搬家） | 3 / 409 / 0 |

### 4.5 R1 版（15 卷净宽下降）

`tables/04_REG28_MAINCAUSE_R1_WIDE15.tsv`（同 4.3 格式的 R1 版，15 卷）。
R1 下三新叶一律 **unmappable**，所以宽掉主流是 `correct_to_unmappable`（19,761 个细胞，占 R1 宽掉 28,771 的 69%），
受影响最大的卷是 CX13_central_cornea（−7,864）、CX16（−4,117）、PRE_OA-D002（−3,927）、CX12（−1,854）、
CX13_TM_corneal_scleral（−920）、PRE_GSE199013（−216）；其余 9 卷与 R2 同（多为其它叶边界重划）。
> R1 版逐卷五类计数与 R2 版同表（`04_REG28_ATTR_PER_VOL.tsv` 的 `compare=CN-v2->CN-v4_R1` 行）。

---

## 5. ⑤ 8 卷 7/7 逐字节重放 + 第 8 卷来源可比性

**文件**：`tables/05_REG8_REPLAY_AUDIT.tsv`、`tables/05_REG8_SURFACE_8VOL.tsv`、`05_VOL8_PROVENANCE.md`

- **7/7 重放**：`cn_v4_dev/06_reg8/runs_cnv2_replay` vs 冻结 `all_trees_all_volumes_20261208/runs_all`：
  7 卷 150 簇，header 相同、行数相同、**唯一差异列 = `seconds`（墙钟）**，其余列逐值相同；`result_hash` 7/7 相同。
  ⇒ 措辞应为「逐簇判分载荷逐字节一致（唯一差异是墙钟列 seconds）」，不应写成「整文件 sha 相同」（文件级 sha 不同）。
- **第 8 卷 = `CX17_mouse_retina_all`（小鼠视网膜，35 簇 / 5,906 细胞）**。
  冻结核 `score_all.py` 有**物种规则**：只给同物种的树评分（`if sp != species: continue`）；CN-v2 的 species=human，
  `TREE_MATRIX_STATUS.tsv` 里 CN-v2 只有 7 行（7 个人卷），CX17 只有 `M3-v1` / `M-RET-v1` 两棵鼠树 ⇒
  **CN-v2 从未在 CX17 上评过，8 卷面里 CN-v2 的评估面本来就是 7 卷 150 簇**（不是漏跑）。
- **可比性**：不同物种（人参考树 vs 鼠卷）；CX17 真值含鼠限定名（如 `type 6 cone bipolar cell (sensu Mus)`→CL:0000758）；
  CX17 也是 28 卷语料的一员，7 个人卷也都在 28 卷里（**数据集重叠**），但 8 卷面是重建簇（31,101 细胞）
  而 28 卷是逐细胞全量（1,511,831 细胞）→ **不是同一份细胞、也不是独立证据**，不得相加。
- **对外措辞**（可直接抄）见 `05_VOL8_PROVENANCE.md` §4。

---

## 6. Go / No-Go 自查（`tables/06_GO_NO_GO_SELFCHECK.tsv`）

| 判据（REVIEWER_LLM T3 原句） | 实测 | 判定 |
|---|---|---|
| **Go**：所有主要数字能从同一套原子关系记录重构 | 38/38 主数字复算一致（0 非匹配；`02_ATOMIC_RECONCILIATION.tsv`） | **GO** |
| **Go**：不同口径有独立版本和名称 | `01_EVAL_VERSION_MATRIX_REGISTRY.tsv`（24 条 eval_id）+ 3 个机器可读指标名 + 6 原子关系 | **GO** |
| **Go**：比较结论变化能逐项解释 | 11 卷宽掉 + 3 卷严掉逐卷归因表（§4）；4 卷为「其它叶边界重划」已如实登记为**主因未明** | **部分 GO（4 卷机制未明，不判）** |
| **No-Go**：排名是否仍随未解决的映射选择反转 | ① KB vs 基线（A4）：冻结 38.89 vs 27.78（KB 高）→ EVAL_MAPPING_v1 50.00 vs 55.56（**KB 低**）；细胞级 34.55 vs 14.07 → 69.98 vs 77.44（**反转**）。② CN-v4 vs CN-v2：R1 −16,126（−）、R2 +8,111（+）；A4 12/18 vs 15/18；在 hop cap 0/1/2 下 R1 恒负、R2 恒正（**反转仍在**） | **No-Go 条件命中** |

**⇒ 依 REVIEWER_LLM 原句：排名仍随未解决的映射选择反转 ⇒ 论文不得把「KB 相对基线优势」作为主要结论。**
（当前可写的是「映射政策可改变方法相对排名」这一方法学发现本身。）

---

## 7. 不做（照 BRIEF 第 ⑥ 条，逐条核对）

- 不把 8 卷 / 28 卷 / A4 相加当独立证据量：**未做**（§5 明列数据集重叠与单位不同；本题只做内部对账）；
- 不改冻结主表：`02_ATOMIC_RECONCILIATION` 从 `p0_4_external_run/08_score` 只读重算，冻结文件 sha 未动；
- 不改任何判据/阈值：本件全是描述性敏感性 / 归因，不设通过线（BRIEF 也没要求设线）；
- 不重跑模型：**未跑任何模型**（只读既有预测/打分件）；
- 不改 repo/kb：**零写入**（所有新件只在 `EVALCALIB/`）。

## 8. 需 PI 批（建议，未擅改）

1. **措辞修订（不涉代码）**：所有对外文本把「8 卷 150 簇」改为「7 个人卷 150 簇（8 卷面 7/7 卷，CX17 小鼠卷 35 簇不参与）」；
   把「7/7 逐字节重放」写清为「逐簇判分载荷一致，唯一差异是 seconds 墙钟列」。
2. **映射件补落盘**：CN-v4 的 R1/R2 目前没有独立映射文件（R1=复用 `CN-v2__leaf_to_cl.json`；R2=写在脚本里）——
   归档 README 已列为缺口；建议下一步单独立件（一句话的 json 即可），使 8-元组字段 3 可以指向 sha。
3. **CRITICAL 措辞**：禁止在论文里出现无修饰的 `strict accuracy`；`strict_exact_only_v1` 与
   `strict_same_plus_pred_ancestor_v1` 必须带机器名并注明出处。
4. **需 PI 定**：第 4 节 4 卷「其它叶边界重划」的机制要不要送一次归因（问：为什么上皮叶重组会带动
   macrophage→monocyte / capillary endothelial→B cell 这类重划）——本件只登记现象、**不猜机制**。
5. **需 PI 定**：No-Go 触发后「论文主结论怎么写」——本件只把判据与数字摊开，不改叙事。

## 9. 产物清单（`/mnt/D/EyeKB/plans/coord_20261223/EVALCALIB/`）

| 文件 | 内容 |
|---|---|
| `REPORT_EVALCALIB_20261223.md` | 本报告 |
| `01_EVAL_VERSION_MATRIX_SPEC_v1.md` / `01_EVAL_VERSION_MATRIX_SCHEMA_v1.json` | 8 字段 spec + machine schema |
| `02_ATOMIC_RELATION_TAXONOMY_v1.md` / `.json` | 原子六分类 + 三处「严」统一 |
| `05_VOL8_PROVENANCE.md` | 第 8 卷 + 7/7 重放说明 |
| `tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv` | 24 条读数的 8 元组 + 数字 |
| `tables/02_HISTORICAL_STRICT_TRANSLATION.tsv` / `02_METRIC_CATALOG.tsv` | 「严」对照 + 指标目录 |
| `tables/02_A4_ATOMIC_DECOMP.tsv` / `02_A4_CELL_ATOMIC_DECOMP.tsv` / `02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv` | A4 逐臂原子分解（簇/细胞/EVAL_MAPPING_v1） |
| `tables/02_A4_ATOMIC_PER_CLUSTER.tsv` / `02_REG8_ATOMIC_PER_CLUSTER.tsv` | 逐簇原子关系记录（可下钻） |
| `tables/02_REG8_ATOMIC_DECOMP.tsv` | 8 卷原子分解 |
| `tables/02_ATOMIC_RECONCILIATION.tsv` | 38 个主数字复算对账 |
| `tables/03_ISA_HOP_SENSITIVITY.tsv` / `03_ISA_HOP_PAIRS_A4.tsv` | 跳数敏感性 + 4 对逐对说明 |
| `tables/03_REG28_ATOMIC_PER_VOL.tsv` / `03_REG28_TRANSITION_PER_VOL.tsv` | 28 卷逐卷原子分解 + 状态转移 |
| `tables/04_REG28_ATTR_PER_VOL.tsv` / `04_REG28_ATTR_TOTALS.tsv` | 逐卷逐方向五类归因（R2 + R1） |
| `tables/04_REG28_WIDE_LOSS_COMPOSITION*.tsv` / `04_REG28_MAINCAUSE_*.tsv` | 宽掉成分（叶跃迁）+ 11/3/15 卷主因表 |
| `tables/05_REG8_REPLAY_AUDIT.tsv` / `05_REG8_SURFACE_8VOL.tsv` | 7/7 重放对账 + 8 卷面普查 |
| `tables/06_GO_NO_GO_SELFCHECK.tsv` | Go/No-Go 自查 |
| `scripts/01..10_*.py` | 复算脚本（只读；全部可重跑） |
| `work/*.json` | 中间汇总 |
| `MANIFEST.sha256` | 产物 sha256 清单 |
| `README.md` | 复算入口 |

### 复算入口（从本目录）

```bash
cd /mnt/D/EyeKB/plans/coord_20261223/EVALCALIB
/usr/bin/python3 scripts/01_a4_atomic.py          # A4 簇级原子分解
/usr/bin/python3 scripts/01b_a4_cell_atomic.py    # A4 细胞级原子分解
/usr/bin/python3 scripts/02_reg8_atomic.py        # 8 卷原子分解
/usr/bin/python3 scripts/03_reg28_atomic.py       # 28 卷逐细胞原子分解（约 40 s）
/usr/bin/python3 scripts/04_reg28_attribution.py   # 28 卷逐卷逐方向五类归因
/usr/bin/python3 scripts/04b_loss_composition.py   # 宽掉叶跃迁成分（R2+R1）
/usr/bin/python3 scripts/04c_maincause.py          # 11/3/15 卷主因表
/usr/bin/python3 scripts/05_hop_sensitivity.py     # 跳数敏感性
/usr/bin/python3 scripts/06_reg8_replay_audit.py   # 7/7 重放 + 8 卷面普查
/usr/bin/python3 scripts/07_evalmap_atomic.py      # A4 EVAL_MAPPING_v1 post-hoc 原子分解
/usr/bin/python3 scripts/08_reconciliation.py      # 38 主数字对账 + Go/No-Go
/usr/bin/python3 scripts/09_registry.py            # 8 元组登记表 + schema
/usr/bin/python3 scripts/10_taxonomy_catalog.py    # 三处严对照 + 指标目录
sha256sum -c MANIFEST.sha256                       # cwd 必须在本目录
```

## 10. 限制（如实登记）

1. **28 卷没有簇级单位**（语料无细胞→簇归属表，`oss_check_20261019/build_ledger.py` 自述）→ 28 卷归因是**逐细胞**单位；
   不得把它当 721 簇的替代。
2. **R1/R2 映射件未独立落盘**（R2 只写在脚本里）→ 8 元组的字段 3 目前只能引方法名不能引 sha。
3. **4 卷「其它叶边界重划」机制未明**（§4.3 第 3 条）——只登记现象，不判原因。
4. **A4 CN-v4 的细胞级读数未在 dev 档中给出**（只有簇级 12/18 与 15/18）→ 本件未补算（不重跑模型、T04 只有簇级判分）。
5. **EVAL_MAPPING_v1 × CN-v4 组合未跑**（§1 组合矩阵空格）。
6. 本件的「宽/严」两列是并列关系：**宽 = `wide_v1` 承重主轨；严 = 并列，不用于判阴性**（口径令）。
