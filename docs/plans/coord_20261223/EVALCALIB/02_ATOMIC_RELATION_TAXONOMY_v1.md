口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 02 · 原子关系分类与三处「严」口径统一（v1，冻结）

卡 `t_711dffd2`（KB-EVALCALIB，2026-12-23）｜对应 BRIEF 第 ② 条（REVIEWER_LLM 12-23 回稿 T3 ②）
机器可读件：`02_ATOMIC_RELATION_TAXONOMY_v1.json`、`tables/02_HISTORICAL_STRICT_TRANSLATION.tsv`、
`tables/02_METRIC_CATALOG.tsv`、`tables/02_ATOMIC_RECONCILIATION.tsv`

## 0. 结论（先看这三行）

1. **三处的「严」不是同一个判据**：8 卷「严」= `same + pred_ancestor`；A4「严」= `same_cl`；
   28 卷「严」= 材料没写，代码里是 `same_cl`。**不能无修饰统称 strict accuracy。**
2. **三处的「宽」是同一个判据**（`same + 祖先/后代` = atomic `exact + predicted_ancestor + predicted_descendant`）。
3. 新契约把判据拆成**六个原子关系**，各历史指标用**机器可读名**从原子关系组合出来（§2/§3）。

## 1. 原子六分类（互斥、穷尽，判定顺序从上到下）

| 原子关系 | 定义 | 判分角色 |
|---|---|---|
| `exact` | `truth_cl == pred_cl`（同一 CL 术语） | 计入 `wide_v1` 与 `strict_exact_only_v1` |
| `predicted_ancestor` | `pred_cl` 是 `truth_cl` 的 is_a 祖先（预测更粗） | 计入 `wide_v1` 与 `strict_same_plus_pred_ancestor_v1`；**不计入** `strict_exact_only_v1` |
| `predicted_descendant` | `pred_cl` 是 `truth_cl` 的 is_a 后代（预测更细） | 只计入 `wide_v1` |
| `incompatible_branch` | 两侧都有 CL 号，但无 is_a 关系 | 不计入任何一致率 |
| `abstain` | **系统没给出预测**（无候选 / 无叶） | 留在分母 N 内；不计入 wide/strict |
| `unmappable` | 有预测或真值但**没有 CL 号**（按侧记 `pred` / `truth` / `both`） | 留在分母 N 内；不计入 wide/strict |

**判定顺序（与冻结 `relate()` 兼容，且修掉它的一处命名混用）**：
① 预测侧无 CL：若无预测 → `abstain`；若有预测但无 CL → `unmappable(side=pred)`；
② 否则若真值无 CL → `unmappable(side=truth)`（两侧都缺记 `both`）；
③ `truth==pred` → `exact`；④ pred 是 truth 祖先 → `predicted_ancestor`（附 is_a 最短路跳数）；
⑤ pred 是 truth 后代 → `predicted_descendant`（附跳数）；⑥ 否则 `incompatible_branch`。

### 1.1 三处旧词表 → 原子六分类（对账）

| 出处 | 旧词 | 新词 | 备注 |
|---|---|---|---|
| A4 五类 | `same_cl`→`exact`；`subsumed`→`predicted_ancestor`/`predicted_descendant`；`mismatch`→`incompatible_branch`；`abstain`→`abstain`；`unmappable`→`unmappable`（真值或预测缺 CL） | 与原表逐格一致（复算 0 不符：`02_A4_ATOMIC_PER_CLUSTER.tsv` 18簇×4臂、`02_A4_CELL_ATOMIC_DECOMP.tsv` 22,042 细胞） |
| 28 卷 `relate()` | `same_cl`→`exact`；`subsumed`→`anc/descendant`；`mismatch`→`incompatible_branch`；**`abstain`（其实=预测 CL 缺）→ `unmappable(side=pred)`**；`unmappable`→`unmappable(side=truth)` | **这里是一个命名混用**：28 卷脚本把「有预测但无 CL」叫成了 abstain。改成 `unmappable(side=pred)` 后，`abstain` 只留给「根本没预测」。wide/strict 数值不受影响（两种都不算对） |
| 8 卷 kind | `same`→`exact`；`pred_ancestor`→`predicted_ancestor`；`pred_descendant`→`predicted_descendant`；`off_branch`→`incompatible_branch`；**`no_answer`（叶无 CL）→ `unmappable(side=pred)`**；`unmappable_truth`→`unmappable(side=truth)` | 与 `hist_kind` 逐行一致（150 簇×3 臂，0 不符）；同样，`no_answer` ≠ `abstain` |

> 这一节就是「统一三处不一致」的实做：**不但统一了「严」的词，还统一了「有预测但无 CL」的命名**
> （旧三处里它分别叫 abstain / no_answer / unmappable）。

## 2. 三处「严」的逐处对照（`tables/02_HISTORICAL_STRICT_TRANSLATION.tsv`）

| 出处 | 材料写法 | 代码实现 | 原子成分 | 机器可读名 | 实测例 |
|---|---|---|---|---|---|
| 8 卷 150 簇 tree 臂 | 「严 = same+anc」 | `04_score_reg8.py` L14 / `score_all.py`：`strict = same \| pred_ancestor` | `exact + predicted_ancestor` | **`strict_same_plus_pred_ancestor_v1`** | CN-v2 47/150 = 31.33% |
| A4 冻结主表 | 「严（same）」 | `EVAL_PROTOCOL_M1` §3.2：`strict = same_cl / N`；`FIVE_CATEGORY.tsv strict_n` | `exact` | **`strict_exact_only_v1`** | CN-v2 11/18 = 61.11%；kb 7/18 = 38.89% |
| 28 卷 1,511,831 细胞 | 材料未给完整定义 | `06_score_reg28.py` L94：`strict = (v == 'same_cl')` | `exact` | **`strict_exact_only_v1`** | CN-v2 297,321 = 19.67% |

**同一条数据上两种「严」差多少（举例）**：A4 tree_cnv2 簇级 `strict_exact_only_v1` = 11/18 (61.11%)，
`strict_same_plus_pred_ancestor_v1` = 13/18 (72.22%) —— **差 2 簇，11.11 个百分点**。
8 卷 CN-v2：`strict_same_plus_pred_ancestor_v1` 47/150 (31.33%) vs `strict_exact_only_v1` 37/150 (24.67%) —— 差 10 簇。所以混着写会直接改变结论。

## 3. 指标目录（机器可读名，`tables/02_METRIC_CATALOG.tsv`）

| 机器可读名 | 原子成分 | 地位 | 历史别名 |
|---|---|---|---|
| `wide_v1` | `exact + predicted_ancestor + predicted_descendant` | **承重（主轨）** | 三处的「宽」全部是它（名字可保留「宽口径」，但定义必须用这一行） |
| `strict_exact_only_v1` | `exact` | 并列（不得承重/不得判阴性） | A4「严（same）」、28 卷「严」 |
| `strict_same_plus_pred_ancestor_v1` | `exact + predicted_ancestor` | 并列（不得承重/不得判阴性） | 8 卷「严」 |
| `coverage_v1` | `exact + anc + desc + incompatible_branch = N − abstain − unmappable` | 必报伴随量 | EVAL_PROTOCOL §3.2 Coverage |
| `conditional_concordance_v1` | `wide_v1 / coverage_v1` | 可并报（必须与原始六类 + 全分母同段） | 条件一致率 |

**禁写**：无修饰的 `strict accuracy`、`accuracy`（必须指出是哪一个 machine-readable name）。

## 4. 复算与自证（`tables/02_ATOMIC_RECONCILIATION.tsv`）

从同一套原子关系记录重算了 **38 个主数字**，覆盖 4 个语料（A4 冻结 cluster+cell 4 臂 / A4 EVAL_MAPPING_v1 post-hoc 4 臂 / A4 CN-v4 R1·R2 / 8 卷 3 臂 / 28 卷 3 臂）
→ **0 个非匹配**。逐语料的原子分解见：
- `tables/02_A4_ATOMIC_DECOMP.tsv`（簇级）、`02_A4_CELL_ATOMIC_DECOMP.tsv`（细胞级）
- `tables/02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv`（EVAL_MAPPING_v1 post-hoc）
- `tables/02_REG8_ATOMIC_DECOMP.tsv`
- `tables/03_REG28_ATOMIC_PER_VOL.tsv` + `work/reg28_atomic_totals.json`
- `tables/02_A4_ATOMIC_PER_CLUSTER.tsv` / `02_REG8_ATOMIC_PER_CLUSTER.tsv`（逐条原子关系记录，可下钻到逐簇）

A4 各臂原子分解（簇级，N=18）：

| arm | exact | pred_anc | pred_desc | off_branch | abstain | unmappable | wide_v1 | strict_exact_only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| kb | 7 | 0 | 0 | 4 | 3 | 4 | 7 (38.89%) | 7 (38.89%) |
| tree_cnv2 | 11 | 2 | 1 | 2 | 0 | 2 | 14 (77.78%) | 11 (61.11%) |
| baseline | 5 | 0 | 0 | 4 | 2 | 7 | 5 (27.78%) | 5 (27.78%) |
| tree_cnv3 | 12 | 0 | 1 | 3 | 0 | 2 | 13 (72.22%) | 12 (66.67%) |

8 卷 150 簇（tree 臂）：

| arm | exact | pred_anc | pred_desc | off_branch | unmappable | wide_v1 | strict_same+anc | strict_exact_only |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CN-v2 | 37 | 10 | 7 | 96 | 0 | 54 (36.00%) | 47 (31.33%) | 37 (24.67%) |
| CN-v4 R1 | 37 | 10 | 7 | 91 | 5 | 54 (36.00%) | 47 (31.33%) | 37 (24.67%) |
| CN-v4 R2 | 38 | 10 | 7 | 95 | 0 | 55 (36.67%) | 48 (32.00%) | 38 (25.33%) |

28 卷 1,511,831 细胞：

| arm | exact | pred_anc | pred_desc | off_branch | unmappable | wide_v1 | strict_exact_only |
|---|---:|---:|---:|---:|---:|---:|---:|
| CN-v2 | 297,321 | 111,215 | 50,346 | 1,052,597 | 352 | 458,882 (30.35%) | 297,321 (19.67%) |
| CN-v4 R1 | 295,273 | 96,795 | 50,688 | 1,006,773 | 62,302 | 442,756 (29.29%) | 295,273 (19.53%) |
| CN-v4 R2 | 312,007 | 96,795 | 58,191 | 1,044,486 | 352 | 466,993 (30.89%) | 312,007 (20.64%) |

（CN-v4 R1 的 unmappable 62,302 = 预测侧 61,950 + 真值侧 311 + both 41；CN-v2 / R2 的 352 全是真值侧。）

## 5. 边界与未做

- 不改冻结主表、不改 kb/、不重跑模型：本件全部从盘上既有预测/打分件重算（只读）。
- `strict_same_plus_pred_ancestor_v1` 只作为 8 卷历史「严」的登记，不用它替代 A4/28 卷的「严」。
- 「宽」的定义三处一致，但**单位 / 分母 / 映射版本**仍可能不同——具体 8-元组见 01 号文档 registry；
  跨语料比较前先对 8-元组。
