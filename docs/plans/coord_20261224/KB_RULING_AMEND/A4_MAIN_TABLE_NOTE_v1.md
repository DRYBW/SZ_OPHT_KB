口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# A4 主表脚注口径件 v1 — A4_MAIN_TABLE_NOTE_v1（2026-12-24）

- 依据：`coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` §3 Q3 行 +
  `OUT_QWEN4MAX_KB_DECISIONS_20261224.md` 落地动作 8（12-28→12-30，主稿骨架 + A4 主表口径修订）：
  「主表写死 **`n_eff = 3 供者 / 1 研究 / 18 簇`**，簇级数字不得当独立样本；**EVAL_MAPPING_v1 单列不进主表**；
  映射反转写成**政策敏感性的存在性证明**（+11.11→−5.56pp 簇级；+20.48→−7.46pp 细胞级），并明写**『两个方向都未被确立』**。」
- 主表（只读，本卡**不改**其任何数字）：`/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md`
  （sha256 见本卡 `REPORT_KB_RULING_AMEND_20261224.md` §2）。
- 性质：**只写口径（脚注），不改主表数字**；零重算。

---

## 1. 主表脚注必含三条（照 qwen4-max）

### 1.1 `n_eff = 3 供者 / 1 研究 / 18 簇`（写死在表头 / 脚注）

- **统计单位**：A4 = GSE299152 = **1 项研究、3 个供者**；**18 个冻结 Leiden 簇**是**报告单位**，**不是 18 个独立样本**。
  簇级百分比不得当独立重复、不得据此做显著性检验（主表原文明写「不做显著性检验」，见 `MAIN_RESULT_TABLE.md` §0）。
- 细胞级（N = 22,042 个有作者逐细胞标签的 QC 后细胞）是**附注**，同样不是 22,042 个独立重复。
- 锚：CLAIMS_v3 C11「A4 = 1 项研究、3 个供者（18 簇 / 22,042 有作者逐细胞标签的细胞）」；
  `MAIN_RESULT_TABLE.md` §0「N 与分母 / 单位」；`ERROR_LIMITATION_ANALYSIS.md` 第 115/119 行（「单一研究（3 供者）」）。

### 1.2 `EVAL_MAPPING_v1` 单列、不进主表

- 主表（6 行 = 3 臂 × 2 权重）**只放冻结主轨**读数；`EVAL_MAPPING_v1`（评测映射修订，post-hoc）一律**单列**，
  不进主表、不参与汇总/加权/模型选择/放行阈值。
- 锚：CLAIMS_v3 C13/C14/C15/C17；`MAIN_RESULT_TABLE.md` §5（并排敏感性单列，主轨 7/18 = 38.89% 不变）。

### 1.3 映射反转 = 政策敏感性的存在性证明（并写「两个方向都未被确立」）

- 写法（照 qwen4-max）：**评测映射政策足以反转 KB 与公平 marker 基线的相对方向**——
  簇级 **+11.11 pp → −5.56 pp**（38.89 vs 27.78 → 50.00 vs 55.56）；
  细胞级 **+20.48 pp → −7.46 pp**（34.55 vs 14.07 → 69.98 vs 77.44）。
- **必须明写：这是政策敏感性的存在性证明（existence proof of policy sensitivity），两个方向都未被确立（neither direction is established）**；
  不得写成排名主张、不得写「修复后提高」类措辞（CLAIMS_v3 C15 禁写；C16 原为「可写」，本件按 qwen4-max 收紧为
  「政策敏感性的存在性证明 + 两方向均未确立」）。
- 锚：`coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` §291–294 表；
  `coord_20261222/evalmap_land/REPORT_EVALMAP_LAND_20261222.md` §4；
  `coord_20261222/evalmap_land/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv`（`is_main_track=NO`）。

---

## 2. 可直接用的英文脚注（主表下方，逐条对照 §1）

> **n_eff = 3 donors / 1 study / 18 clusters.** The 18 frozen Leiden clusters are the reporting unit, not 18 independent
> samples: they are nested within three donors of a single study (GSE299152, A4). Cell-level percentages
> (N = 22,042 author-labelled cells) are an annotation and are not independent replicates. No significance test is
> reported. Readings under the revised evaluation mapping (EVAL_MAPPING_v1) are reported separately and are not part
> of this table. Under that mapping the direction of the KB-versus-baseline difference reverses (cluster level
> +11.11 pp → −5.56 pp; cell level +20.48 pp → −7.46 pp); this is an existence proof of policy sensitivity, and
> neither direction is established.

中文对照（内部对齐用）：

> **n_eff = 3 供者 / 1 研究 / 18 簇。** 18 个冻结 Leiden 簇是报告单位、不是 18 个独立样本（镶嵌于单一研究的 3 个供者内）；
> 细胞级（N = 22,042）为附注，亦非独立重复；不做显著性检验。EVAL_MAPPING_v1 下的读数单列，不进本表；
> 该映射下 KB 与基线的差向反转（簇级 +11.11 pp → −5.56 pp；细胞级 +20.48 pp → −7.46 pp）——
> 这是政策敏感性的存在性证明，**两个方向都未被确立**。

---

## 3. 引用 / 复述时的红线（与 CLAIMS_v3 对齐）

| 不得写 | 依据 |
|---|---|
| 把 18 簇当 18 个独立样本／把 3 个供者说成 3 个独立外部研究 | C11、C12；qwen4-max「簇级数字不得当独立样本」 |
| 把 EVAL_MAPPING_v1 读数并入主表或写成主表读数 | qwen4-max「EVAL_MAPPING_v1 单列不进主表」；C17 |
| 拿映射反转写成排名主张（「KB 优于/劣于基线」）或「修复后提高」 | C15 禁写清单；qwen4-max「两个方向都未被确立」 |
| 把簇级/细胞级读数写成研究间泛化结论 | C10、C42；`ERROR_LIMITATION_ANALYSIS.md` 第 115 行 |

---

## 4. 引数溯源

| 项 | 源件 | 定位 |
|---|---|---|
| `n_eff = 3 供者 / 1 研究 / 18 簇`；簇级不得当独立样本；EVAL_MAPPING_v1 单列；反转写法与「两方向均未确立」 | `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | §3 Q3 行；`OUT_QWEN4MAX_KB_DECISIONS_20261224.md` 落地动作 8 + 正文 Q2【代价】 |
| 主表 6 行读数（38.89 / 77.78 / 27.78 等）；N=18 簇；N=22,042 细胞；不做显著性检验 | `coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md` | §0、§1、§5 |
| 3 供者 / 单一研究 | `.../ERROR_LIMITATION_ANALYSIS.md` | 第 115、119 行 |
| 反转四组数（+11.11→−5.56；+20.48→−7.46） | `coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` | §T3 第一件表（291–294 行） |
| A4 身份与 EVAL_MAPPING_v1 措辞边界（C10–C20） | `coord_20261224/KB_RULING_Q1Q3/CLAIMS_v3.tsv` | 行 C10–C20（只读引用） |

---

## 5. 局限

1. 本件**只写口径**：不改 `MAIN_RESULT_TABLE.md` / `.tsv` 的任何数字，不改 `FIVE_CATEGORY.tsv`，不改冻结件。
2. 脚注英文为**本件新拟**（qwen4-max 只给中文口径要求，未给英文句）；逐条对照 §1 可复核，若送审后需改措辞不改数字。
3. 主表原 §5 已有的 `conjunctival epithelial cell` 并排敏感性读数属**另一项**（映射对齐件的 kept_separate），
   与 EVAL_MAPPING_v1 不是同一件事，不得混写（CLAIMS_v3 C19 同类纪律）。
