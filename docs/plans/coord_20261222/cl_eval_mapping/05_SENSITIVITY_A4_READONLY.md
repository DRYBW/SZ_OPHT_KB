口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 05 · A4 卷只读敏感性读数：「若按新评测映射判」单列（post-hoc、非主轨）

卡：R11 `t_c863f298`（KB-CL-EVALMAP，2026-12-22）｜脚本：`scripts/02_sensitivity.py`（只读；零改写任何冻结件）
产物：`05_SENSITIVITY_A4_READONLY.tsv`（16 行：4 臂 × 2 权重 × 2 reading）、`05b_GUARD_HOP_CHECK.tsv`（4 行）

> ⚠ 本表 = **检查 A4 错误案例之后的探索性、事后再分析（post-hoc），不构成独立外部验证，不进主表，不替代冻结读数**。
> 冻结主表（KB 38.89% / CN-v2 77.78% / 基线 27.78%）永久保留（`REPORT_P0_4_A4_20261222.md` §10）。本表只有 `reading_id=POSTHOC_EVALMAP` 的行是新读数，`is_main_track=NO`、`post_hoc=YES`。

---

## 1. 算了什么（改了什么、没改什么）

**唯一替换**：按评测映射解耦设计（`02_EVAL_MAPPING_SPEC_v0.1.md`），把 `markers_cl_alignment_v2_unified.json` 里
`status=kept_separate` 的 1 条 label（`conjunctival epithelial cell`，`cl_id=null`，`cl_id_observed=CL:1000432`）
在**评测侧**解析为 `evaluation_cl_id = CL:1000432`（= 其观测到的规范 CL 术语；真值侧 `Conj. ep.` 的 `cl_id` 本来就是 CL:1000432）。

**没改**：真值映射（`LABEL_MAP_A4_v1.tsv`）、冻结对齐件、候选集、排序、簇划分、五类定义、
`is_a` 关系（冻结 `cl-base.obo`，sha256 `c6274fb6…`）、分母（簇 18 / 细胞 22,042，abstain 与 unmappable 留分母）。
**同一套规则同时用于四臂**（kb / tree_cnv2 / baseline / 诊断 tree_cnv3）——不是只给 KB 臂开新口径。

---

## 2. 复算器自证（先自证再出数）

脚本先用**冻结映射（不动 kept_separate）**复算一遍，与盘上冻结读数逐值对拍：
- 簇级：4 臂 × 18 簇 = 72 个 verdict，与 `PER_CLUSTER.tsv` 的 `{arm}_verdict` 列**逐值相等**；
- 计数：4 臂 × 2 权重 × 5 类（same_cl/subsumed/mismatch/abstain/unmappable）+ wide_n + strict_n，与
  `FIVE_CATEGORY.tsv` **逐值相等**（`02_sensitivity.py` 断言通过，控制台打印 `self-check PASS`）。
- 冻结 `score.py` 的层间口径差异（簇级 `present=bool(raw candidate)`；细胞级 `present=bool(pred_cl)`，`score.py:226`）
  被脚本**逐字复刻**；因此细胞级里「簇 pred_cl 为空 → 记 abstain」的冻结行为被保留，新旧两列逐行可比。

> 说明：这一层间差异是冻结评分器的既有实现（不是本卡引起），本卡不改它，只在设计 spec §4.5 如实登记；
> 任何未来的正式重算若要统一口径，需另立口径修订冻结。

---

## 3. 主结果（新评测映射下的 post-hoc 读数；簇级与细胞级）

| 臂 | 权重 | 冻结宽口径 | post-hoc 宽口径 | Δ（百分点） | 严格档 post-hoc | 备注 |
|---|---|---:|---:|---:|---:|---|
| KB（主） | 簇级 (N=18) | 7/18 = **38.89%** | **9/18 = 50.00%** | **+11.11** | 9/18 = 50.00% | 变化簇 4、9 |
| KB（主） | 细胞级 (N=22,042) | 7,615 = 34.55% | **15,424 = 69.98%** | **+35.43** | 15,424 = 69.98% | 宽口径 +7,809 细胞；另 75 个细胞改判 mismatch(20)/unmappable(55) |
| CN-v2（树主臂） | 簇级 | 14/18 = **77.78%** | 14/18 = 77.78% | 0 | 11/18 = 61.11% | 不变（预测直接是 CL 号，不经 label 查找） |
| CN-v2（树主臂） | 细胞级 | 18,877 = 85.64% | 18,877 = 85.64% | 0 | 15,639 = 70.95% | 不变 |
| marker 基线 | 簇级 | 5/18 = **27.78%** | **10/18 = 55.56%** | **+27.78** | 10/18 = 55.56% | 变化簇 4、6、7、8、9 |
| marker 基线 | 细胞级 | 3,102 = 14.07% | **17,070 = 77.44%** | **+63.37** | 17,070 = 77.44% | 宽口径 +13,968 细胞；另 129 个细胞改判 mismatch(45)/unmappable(84) |
| CN-v3（诊断，**不得称准确率**） | 簇级 | 13/18 = 72.22% | 13/18 = 72.22% | 0 | 12/18 = 66.67% | OUT_OF_DOMAIN，仅诊断 |
| CN-v3（诊断） | 细胞级 | 19,232 = 87.25% | 19,232 = 87.25% | 0 | 18,647 = 84.60% | 同上 |

- 「严格档 post-hoc」与「宽口径 post-hoc」数值相同，因为**新增命中的 2 簇（kb）/5 簇（baseline）全部是 `same_cl`**（不是 subsumed），
  所以宽、严格同时 +2 / +5。这与外审 §3.3 的计分纠正一致：**簇 4/9 是「同一 CL 概念」，不是「我们更粗」**（后者是 K2 被否的方向）。
- 覆盖率（宽口径口径下）：kb 簇级 61.11% → 72.22%；kb 细胞级 51.21% → 86.73%；baseline 簇级 50.00% → 77.78%；
  baseline 细胞级 23.63% → 87.20%；树臂不变（88.89% / 89.60%）。
- 变化簇清单与细胞数（`01_A4_AFFECTED_CLUSTERS.tsv`）：kb 簇 4、9（7,884 个有作者标签的细胞）；
  baseline 簇 4、6、7、8、9（14,097 个）。
- 「changed_labelled_cells」与「wide_n 增量」差的原因：簇内并非全是 `Conj. ep.`（混合簇），少数细胞真值不是 CL:1000432，
  改判后成 mismatch/unmappable（kb 7,884 中 7,809 进 same_cl；baseline 14,097 中 13,968 进 same_cl）。

### 3.1 上限提醒（外审 §3.3 算术纠正）

- 不用 94.44%：它已被外审判为**算术错（重复计分）**，本卡不复述、不采用。
- 在「LPC / Limb.supra 仍为 unmappable 且留在分母」的条件下，簇级理论上限 = (18−2)/18 = **88.89%**；
  本 post-hoc 读数（kb 9/18 = 50.00%）与之不冲突。kb 臂余下：mismatch 4（簇 0、3、11、15）+ abstain 3（簇 5、14、16）+ unmappable 2（簇 10、12）。

---

## 4. 与 R7（`t_f846504b`）已出敏感性表的交叉核对

`/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/SENSITIVITY_KEPT_SEPARATE.tsv`
（sha256 `21a7198a…`）的 R1 行「parent identity treated as same_cl」= kb 簇级 9/18 50.00%、细胞 15,424/69.98%；
baseline 簇级 10/18 55.56%、细胞 17,070/77.44%。本卡 `02_sensitivity.py` 从原始表**独立重算**得到同一组数
（并额外验证冻结复算逐值等于 `FIVE_CATEGORY.tsv`）。两表一致 = 互证。
差别：R7 的 R2 行（「subsumed=we_coarser, strict unchanged」，kb 宽 9/18 50.00%、strict 7/18 38.89%）是外审**否掉**的
K2 方向读数，仅作历史并列，**不得采用**；本卡的 post-hoc 读数是 `same_cl` 方向（宽/严格都 9/18）。

---

## 5. 过宽祖先守卫对该卷的检验（`05b_GUARD_HOP_CHECK.tsv`）

- 四臂在 A4 上出现的 `subsumed` 对共 **4** 对，**全部是 2 跳**（实测 `is_a` 路径）：
  - `CL:0000575 corneal epithelial cell → CL:0000076 → CL:0000066 epithelial cell`（tree_cnv2 簇 0、3，`we_coarser`）
  - `CL:0000235 macrophage → CL:0000145 → CL:0000738 leukocyte`（tree_cnv2 簇 16、tree_cnv3 簇 16，`we_finer`）
- 根级阻断名单 `{CL:0000000 cell, CL:0000255 eukaryotic cell}` 命中 = **0**；
- `HOP_CAP=2` 下全部 **PASS**，因此守卫对 A4 现有读数**零影响**（不是靠守卫改数）；
- 作为并列审计：纯 `is_a` 无上限/无阻断名单的读数与上表同（A4 上没有 >2 跳的 subsumed）；
  `HOP_CAP=1` 会把 4 对全翻成 mismatch（树臂宽口径会从 14/18 掉到 11/18）——那是**收紧口径**，本设计**不采用**（口径令）。

---

## 6. 「树臂与 marker 基线必须同一套规则」怎么落的

- 三臂用同一个关系函数（`is_a` only，`same_cl / subsumed_we_coarser / subsumed_we_finer / mismatch / abstain / unmappable`）、
  同一个真值映射、同一个守卫、同一个宽/严格定义与分母。
- marker 基线**也**随映射件变（因为它的预测同样是标签名，查同一份评测映射）→ 基线簇级 27.78 → 55.56%、细胞级 14.07 → 77.44%。
- 树臂在 A4 不变**只是因为**它的预测直接是 CL 号（`CN-v2__leaf_to_cl.json` 的 19 个叶都已有 CL 号，其中 `conjunctival epithelial cell` 叶
  → CL:1000432），不是规则豁免。若以后有臂预测的是标签名，必须同样查评测映射。

---

## 7. 措辞与使用边界（照 `06_WORDING_AND_BOUNDARY.md`）

- 可说：**「在检查 A4 的错误案例后」的探索性 post-hoc 敏感性读数，单列，非主轨**。
- 不可说：「修复后 KB 准确率提高到 50%」「泛化性能提高 11.11 个百分点」「修订版在 A4 上得到独立外部验证」。
- 不可把本表与冻结主表混排成一张主表；不可把本表数字写进主表摘要；不可称 errata / bug 修复。
- 本表性质：**评测体系修订的敏感性读数**，不是 KB 生物学预测能力提高。

---

## 8. 引数溯源

| 数字 | 脚本 | 源文件（列） |
|---|---|---|
| 冻结宽/严格/五类（对照行） | `scripts/02_sensitivity.py`（复算 = 存储值断言） | `08_score/PER_CLUSTER.tsv`（`{arm}_verdict`、`{arm}_wide`、`{arm}_strict`、`n_cells`）、`08_score/FIVE_CATEGORY.tsv` |
| post-hoc 五类/宽/严格（新行） | `scripts/02_sensitivity.py` | 同上 + `08_score/LABEL_MAP_A4_v1.tsv`（`label`,`cl_id`）+ `03_blind/A4/truth_per_cell.tsv`（`author_label`）+ `08_score/cell_cluster.tsv`（`cluster`）+ `markers_cl_alignment_v2_unified.json`（`labels["conjunctival epithelial cell"].status`）+ `cl-base.obo`（`is_a`） |
| changed_clusters / changed_labelled_cells | `scripts/02_sensitivity.py` | `PER_CLUSTER.tsv`（`n_cells`）、`truth_per_cell.tsv`、`cell_cluster.tsv` |
| is_a 跳数 / 阻断名单 / guard PASS | `scripts/02_sensitivity.py` | `cl-base.obo`（`is_a:` 边）；`05b_GUARD_HOP_CHECK.tsv` |
| R7 交叉核对 | 只读比对本卡产物与 R7 文件 | `P1_MAIN_TABLE_LINEAGE_20261222/SENSITIVITY_KEPT_SEPARATE.tsv` |
