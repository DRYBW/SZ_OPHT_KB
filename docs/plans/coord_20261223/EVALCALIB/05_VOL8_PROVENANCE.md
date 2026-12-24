口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 05 · 8 卷 7/7 逐字节重放对账 + 第 8 卷（CX17）来源与可比性

卡 `t_711dffd2`（KB-EVALCALIB，2026-12-23）｜对应 BRIEF 第 ⑤ 条（edits：REVIEWER_LLM T5 ① 的「第八卷」要求）
机器可读件：`tables/05_REG8_REPLAY_AUDIT.tsv`、`tables/05_REG8_SURFACE_8VOL.tsv`

## 0. 一句话

「8 卷 150 簇」这个说法里，**实际被 CN-v2 评过的只有 7 个人卷 150 簇**；**第 8 卷 = CX17_mouse_retina_all（小鼠视网膜，35 簇）**，
按冻结评分脚本的**物种规则**（只给同物种的树评分）CN-v2 从未在它上面评过，所以它不在 7/7 里、也不在 150 簇里。
7/7 的「逐字节」是指**评分载荷列**（cluster / n_cells / leaf / vote_frac / engine_cells / result_hash / status / detail）
逐行逐列相同；文件里唯一不同的是 `seconds`（墙钟耗时，非判分内容）。

## 1. 7/7 重放对账（`tables/05_REG8_REPLAY_AUDIT.tsv`）

对账对象：`coord_20261222/cn_v4_dev/06_reg8/runs_cnv2_replay/CN-v2__<vol>.tsv`（2026-12-22 重放，n_processors=4）
vs 冻结 `all_trees_all_volumes_20261208/runs_all/CN-v2__<vol>.tsv`（2026-12-08 冻结原跑）。

| 卷 | 行数 | header 相同 | 有差异列 | 差异行数 | result_hash 相同 |
|---|---:|---|---|---:|---|
| CX01_retina_snRNA | 30 | 是 | `seconds`（30/30 行） | 30 | 是 |
| CX08_RPE_choroid_scRNA | 23 | 是 | `seconds`（23/23 行） | 23 | 是 |
| CX09_voigt_RPE_choroid | 16 | 是 | `seconds`（16/16 行） | 16 | 是 |
| CX13_central_cornea | 12 | 是 | `seconds`（12/12 行） | 12 | 是 |
| CX13_ciliary_body | 19 | 是 | `seconds`（19/19 行） | 19 | 是 |
| CX13_iris | 15 | 是 | `seconds`（15/15 行） | 15 | 是 |
| CX15_optic_nerve_all | 35 | 是 | `seconds`（35/35 行） | 35 | 是 |

- 7/7 卷、150 簇，**除 `seconds` 外所有列逐值相等**；每卷 `result_hash` 7/7 相同。
- **措辞纠正建议**：写成「7/7 卷**逐簇判分载荷**逐字节一致（唯一差异是墙钟列 `seconds`）」，不要写成整个文件
  sha256 相同——文件级 sha256 确实不同（`seconds` 在变）。本对账即按列比，把这一点钉死，避免下次被当成
  「文件 sha 对不上 ⇒ 重放坏了」。
- 与冻结读数一致性：`all_trees_all_volumes_20261208/TREE_ACC_BY_TREE.tsv` 里 CN-v2 的 7 卷 ok_wide 合计 = 54、
  ok_strict 合计 = 47，与重放/评分表 `02_REG8_ATOMIC_DECOMP.tsv` 的 CN-v2 wide 54 / strict_same+anc 47 一致。

## 2. 第 8 卷是哪一卷、为什么不在 7/7 内

`tables/05_REG8_SURFACE_8VOL.tsv`（8 卷共 185 簇 / 31,101 细胞）：

| 卷 | 组织 | 物种 | 簇数 | CN-v2 被评分（ok） | 该卷在冻结核里被哪些树评过 |
|---|---|---:|---:|---:|---|
| CX15_optic_nerve_all | optic nerve | human | 35 | 1 | 29 棵树（含 CN-v2） |
| CX17_mouse_retina_all | retina | **mouse** | 35 | **0** | **只有 M3-v1、M-RET-v1** |
| CX01_retina_snRNA | retina | human | 30 | 1 | 29 棵树 |
| CX08_RPE_choroid_scRNA | RPE/choroid | human | 23 | 1 | 29 棵树 |
| CX13_ciliary_body | ciliary body | human | 19 | 1 | 29 棵树 |
| CX09_voigt_RPE_choroid | RPE/choroid | human | 16 | 1 | 29 棵树 |
| CX13_iris | iris | human | 15 | 1 | 29 棵树 |
| CX13_central_cornea | cornea | human | 12 | 1 | 29 棵树 |
| 合计 | | | **185** | **7 卷 150 簇** | |

**物种规则（可机核）**：`all_trees_all_volumes_20261208/score_all.py` 的评分循环里
`sp = reg[tid]["species"]; if sp != species: continue` —— 一棵树只评与它**同物种**的卷。
CN-v2 注册物种 = human；`TREE_MATRIX_STATUS.tsv` 里 CN-v2 只有 7 行（全 human 7 卷），
CX17 两行只有 `M3-v1` 与 `M-RET-v1`。所以 **CN-v2 的 8 卷评估面本来就是 7 卷 150 簇**，不是漏跑。
`cn_v4_dev` 的 `04_score_reg8.py` 也是同样只拼这 7 卷（`vols = sorted({k[0] for k in truth})` 里有 8 卷，
但 `runs_cnv2_replay/` 下缺 CX17 文件 → `[skip]`）。**「8 卷 150 簇」的正确写法是「7 个人卷 150 簇（8 卷面里的 7 卷）」**。

## 3. 第 8 卷的来源与可比性

- **来源**：CX17_mouse_retina_all（小鼠视网膜，35 簇 / 5,906 细胞），是 8 卷面（185 簇 / 31,101 细胞）的一员；
  同时也在 28 卷语料里（`oss_check_20261019/dl/workdir/CX17_mouse_retina_all/input.h5ad`）。
  8 卷面的真值来自 `W7_BEFORE_AFTER_PER_CLUSTER.tsv` 的 `truth_ct` / `truth_cl`，35 簇 truth_cl 100% 非空。
- **可比性（为什么不能直接跟 CN-v2 的 150 簇并在一起说）**：
  1. **物种不同**：CX17 是小鼠；CN-v2 是**人眼**参考树（参考基质是人数据），而且参考里根本没有小鼠叶 → 无同物种可比。
     在 8 卷面上 CX17 只能由小鼠树（M3-v1、M-RET-v1）评；其中 M-RET-v1 的源件就是 CX17 自己（`s0_common.py` 注：
     「同数据的自评，必须与 M3-v1 并排报、不得单报」）。
  2. **真值标签语言**：CX17 的 `truth_ct` 含小鼠专属名（例如 `type 6 cone bipolar cell (sensu Mus)` → `CL:0000758`）
     仍可映 CL，但「sensu Mus」这类限定词在 CL 里是鼠限定条目 → 跟人视网膜的 CL 条目不是同一批语义。
  3. **同一个数据集（不是独立证据）**：CX17 同时是 28 卷语料的一员；7 个人卷也都在 28 卷里。所以
     「8 卷 185 簇」与「28 卷 1,511,831 细胞」在**数据集**上完全重叠（不是独立的两份证据），
     而且两边的**细胞构成不同**：8 卷面是重建的簇（每卷只用了一部分细胞：如 CX01 5,966 vs 28 卷 97,319；
     8 卷面合计 31,101 细胞），28 卷是逐细胞全量。⇒ **不能把 8 卷 / 28 卷 / A4 的数字相加当独立证据量**
     （见报告 §6 的「不做」）。
  4. **可比的用法**：CX17 只作「跨物种/域外」的补充看板（例如 M3-v1 / M-RET-v1 的跨物种边界），
     不得把它的 35 簇算进 CN-v2 或 CN-v4 的宽/严分母；`05_REG8_SURFACE_8VOL.tsv` 里 `cnv2_scored_ok=0` 即此意。

## 4. 建议的对外措辞（给论文/报告直接抄）

> 在 8 卷·185 簇的评估面上，CN-v2 只在其同物种（人）的 7 卷 150 簇上被评分；小鼠视网膜卷 CX17（35 簇）按
> 物种规则只由小鼠树（M3-v1、M-RET-v1）评，其中 M-RET-v1 为该卷自评。CN-v2 重放与冻结重跑在 7/7 卷上
> 逐簇判分载荷逐字节一致（唯一差异是墙钟列 seconds；result_hash 7/7 相同）。本文的「8 卷 150 簇」均指
> 7 个人卷 150 簇，不含 CX17 的 35 簇，也不与 28 卷相加作为独立证据量。
