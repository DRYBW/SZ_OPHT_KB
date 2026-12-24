口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# B1 胎期单核适用边界研究 · 协议（boundary-only，2026-12-24 冻结）

- 卡：`t_b2f40c4a`（AGENT_ROLE，board=pi-briefing）
- 上游裁决：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md`（qwen3.8-max Q2=B；复裁维持 B、依据重写）
- 上层任务书：`/mnt/D/EyeKB/plans/coord_20261224/BRIEF_KB_B1_BOUNDARY_20261224.md`
- 预注册（FROZEN v1.0，2026-12-22，**口径以本件为准**）：`/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`
- 上级协议（口径继承）：`/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md` v1.0
- 预筛实测（六门，2026-12-23）：`/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/REPORT_B1_PRESCREEN_20261223.md`
- 数据（只读）：`/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad`
  （2,472,259,098 B；sha256 `2adadce0a8e8737ff4e53943be9b7cd3628a87380db8357dfa6d036000af512b`，本卡现算一致）
- 产出目录：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY/`
- 本卡性质：**只读 + 写本目录**。不下载、不并卷、不改树（RET-v1 / ON-v3 / CN-v2 / CN-v4 全不碰）、不改 `kb/`、不改任何冻结主表/归档件、**不写出任何主表准确率数字**。

---

## 0. 定位：boundary-only（写死）

### 0.1 名称（唯一允许的写法）

| 项 | 写法 |
|---|---|
| 短名 | **B1 胎期单核适用边界研究** |
| 全称（中） | **B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入** |
| 全称（英） | **B1 fetal nucleus 10x 3′ v3 boundary study: developmental stage (9–15 pcw) + nuclear-suspension input** |

### 0.2 测序化学：同族，**不得**写成跨化学/跨端/snRNA 对照

- B1 `assay` = `10x 3' v3`（EFO:0009922），402,993/402,993；`suspension_type` = `nucleus`，402,993/402,993（本卡实测）。
- 既有过闸的 3′ 视网膜外部臂同为 10x 3′ 家族（RET3P-v1 参考 `ref_RET3P_raw.h5ad` obs `assay` = `10x 3' v2`，15,990/15,990）⇒ 测序化学**同族**。
- **禁止**写：「B1 是 snRNA 臂」「跨化学」「跨端（3′ vs 5′/全长）」「snRNA 对照」。
- 可用：测序化学同族（10x 3′ 家族），不作为跨化学/跨端的依据（依据：`DECISION_RECORD_20261224_qwen_kb_decisions.md` §0 Q2 复裁后条目）。

### 0.3 悬液类型核实结论：**保留**「核悬液输入」措辞（按上游条件，核实已做）

上游条件：「若既有过闸视网膜臂同为 nucleus，则删去『跨悬液类型』措辞（请核实并写明）」。**核实结论 = 不删（保留）**，三条盘上证据：

| # | 证据 | 实测 | 出处（盘上件） |
|---|---|---|---|
| 1 | 既有过闸 3′ 视网膜参考（RET3P-v1，源自 GSE137400） | `suspension_type` = `cell` **15,990 / 15,990** | `/mnt/D/EyeKB/plans/ret3p_trial_20261209/ref_RET3P_raw.h5ad` obs 列（本卡实测） |
| 2 | 该臂查询集 GSE155288 的计数谱登记 | `GSE155288 = whole_cell + 3prime / exonic` | `EVAL_PROTOCOL_M1_20261221.md` §5.1 末条 |
| 3 | 建臂时的排除记录 | GSE196235「不可用：`suspension_type=nucleus`，是核，不是 3′ 细胞」 | `/mnt/D/EyeKB/plans/ret3p_trial_20261209/TRIAL_REPORT.md` 第 63 行 |

⇒ 既有过闸 3′ 视网膜臂（正向 RET3P-v1 × GSE155288、反向 D12 GSE155288 → GSE137400、留一供者三折）**均为 whole-cell**；
B1 = nucleus ⇒ 「核悬液输入」是**真实输入实体差异**，措辞保留。

**并列披露（不得省略）**：盘上另有同计数谱族（`nucleus` + `intron_included`）的 `COMPATIBLE` 臂 `RET-v1 × GSE226108`（只覆盖 10 大类中的 5 个易类：Rod / Cone / BC / AC / HC；`EVAL_PROTOCOL` §4.6 行 245 — 该臂读数不得读成树跨研究可用）。
⇒ 「核悬液输入」只相对**主表 3′ 细胞臂**成立，不得写成「B1 是首个核输入臂 / 系统从未处理过核数据」。

### 0.4 结果用途（写死）

- **不进主准确率表**：B1 **不得**参与主表汇总、加权、模型选择、任何放行阈值；不得把它并进任何主口径均值。
- 唯一用途：判定本系统在**胎期（9–15 pcw）+ 核悬液输入**场景是否失效（域外压力测试 / 拒判与失效模式分析）。
- **判 PASS 也不自动进主表**：本协议下 `COMPATIBLE` 亦只作边界研究读数并停车落卡报协调者 —— 升级须先有**预注册修正案**（新 sha）。
- `OUT_OF_DOMAIN` ⟹ 如实记录并**停在此卷**：只出降级披露；**不得**据此写对 KB / 对任一棵树的否定结论，**不得**换参考树、调 top-k、改阈值、换候选卷硬凑（预注册 §3.5 / A4 §3.5 同款）。
- `UNASSESSABLE` ⟹ 记原因码与数量，不伪装成通过。

---

## 1. 六条硬约束（若未来任何一步要进准确率表，逐条必守）

| # | 硬约束（写死） | 盘上实测证据（本卡 2026-12-24 现算） |
|---|---|---|
| **H1** | **统计单位 = 30 供者**。36 样本嵌套在 30 供者内（6 供者各 2 样本：鼻侧/颞侧）；**不按核、不按样本独立**。任何区间必须**供者级**（donor bootstrap，只作描述）；表 D 逐供者表必报 30 行 | `donor_id` 30；`sample` 36；跨 >1 供者的样本 = **0**；有 >1 样本的供者 = 6；每供者核数 1,199–48,204（中位 11,990） |
| **H2** | **只用 `author_cell_type` 10 粗类**作评价终点。43 个匿名簇（`cluster`）**不得**作评价终点，只可作失效 / 拒判分析 | `author_cell_type` 10 值（见 §4.2）；`cluster` 43 值；43/43 簇单类纯度 1.0（预筛 `B1_97fc8fab_cluster_majority.tsv`） |
| **H3** | **叶 → 粗类映射运行前冻结且可查**；查不到映射的叶标 `UNMAPPABLE`（留在 N，不猜同义词、不手改 id）；宽口径（祖先/后代）**只作敏感性** | 所用两棵树叶→CL 件已冻结：`DEV-RET-v1__leaf_to_cl.json`（61 叶）、`DEV-EYE-v1__leaf_to_cl.json`（33 叶）。**上游文本「22 叶」与盘上不符，见 §6 差异 D3** |
| **H4** | **输入层口径写清**：`raw/X` = 整数 counts（float32）；`X` = 归一化（float64，≈log1p(CP10k)）——**不得**把 `X` 当 counts 喂冻结 pipeline | 实测：`X` float64 / `raw/X` float32；显式零 = 0；检出率两遍 `max|Δ| = 0`（检出=非零，与归一化无关） |
| **H5** | **必须披露**：obs 无 QC 列、`uns` 无预处理记录、`D2` 计数定义（exon/intron）= `unknown` | `obs` 23 列无 n_counts/n_genes；`uns` 仅 citation/cluster_colors/default_embedding/is_pre_analysis/organism/organism_ontology_term_id/schema_reference/schema_version/title |
| **H6** | **低支撑类单列**并给**剔除 / 保留双敏感性**：`Lens` 286 核（≥10 核仅 3 供者、≥100 核仅 1 供者） | `author_cell_type == 'Lens'`：286 核 / 11 供者 / ≥10 核 3 供者 / ≥100 核 1 供者（本卡实测） |

> H1–H6 的次序与上游裁决记录 §0 Q2 的「硬约束（若未来进入任何准确率表）」表一致；H1 内含「供者级区间」，H6 内含「低支撑类单列」。
> 任何一条做不到 ⟹ 该读数不得进准确率表（改走披露 / 敏感性）。

---

## 2. 域适配闸（预注册 §3，逐字沿用 `gate_comparability.py`，本轮不改脚本）

| 判据 | 算法 | 阈值 | 判决作用 |
|---|---|---|---|
| **C1** | 共用基因上「基因检出率」的 Spearman 相关 | **≥ 0.90** | 进判决式 |
| **C2** | `\|ribo_ref − ribo_query\|`；核糖体基因 = `^RP[LS]\d` / `^RPLP\d` / `^RPSA$`，需 ≥10 个 | **≤ 0.25** | 进判决式 |
| **C3** | 参考侧核糖体基因检出率中位数 | **≥ 0.60** | **只记录**，不进判决、不进 rc |

- **判决式 = C1 ∧ C2**（预注册 §3.2；EVAL_PROTOCOL §4.2）。三态：`COMPATIBLE` / `OUT_OF_DOMAIN`（C1/C2 可算且 C1<0.90 ∨ C2>0.25）/ `UNASSESSABLE`（无矩阵、共用基因 <100、C1 为 NaN、缺必需元数据）。
- **臂**：主臂 **DEV-RET-v1**（`ref_dev_ret_v1_lab.h5ad`，tissue=retina+fetal 路由命中）；副臂 **DEV-EYE-v1**（`ref_DEV-EYE-v1_raw.h5ad`，显式 `--tree-id`）。
  副臂**不替代**主臂；**不得**用 DEV-EYE-v1 去「救」主臂读数（预注册 §3.3）。
- **闸的科学地位（冻结措辞）**：闸是**预定义的计数谱可比性筛查规则**，不是已验证的适用域预测器；**不得**写「已证实计数差异超过该阈值会导致注释失效」；**可写**「为限制跨计数谱比较的解释范围，系统预先规定了基于基因检出谱与核糖体蛋白检出差异的技术可比性规则。」
- **KB 通道**：`gate_applicable = NOT_APPLICABLE_MARKER_ONLY`（只吃簇 marker，无查询矩阵）——`gate_state` 不得写 `COMPATIBLE`（EVAL_PROTOCOL §4.4）。本卡不跑 KB 通道。
- **实现差异（照登）**：`gate_comparability.py` docstring 写「三条判据任一不过即阻断」，实现 verdict 只由 C1∧C2 定（C3 仅打印）——与 EVAL_PROTOCOL 一致，差异只在文案。`script_rc` 与 `gate_state` 分列。
- **本卡对齐步骤（唯一相对原脚本的增补，已在读数表逐行登记）**：B1 `var_names` 是 **Ensembl**（`ENSG…`），两棵参考树 `var_names` 是**符号名** ⇒ 必须显式基因空间对齐：按「与参考共用基因更多者」在 B1 的 `feature_name` 与 `gene_symbols` 中选一（主臂选 feature_name 35,443 / 副臂选 gene_symbols 17,582），重复名折叠取 max 检出率（主臂 7 个）。**不做对齐** merge 后共用基因 ≈0 ⇒ 会产出**假 UNASSESSABLE**。

### STOP 规则（预注册 §7，ST-B1-1..3 写死）

| # | 触发 | 处置 | 本卡实测 |
|---|---|---|---|
| ST-B1-1 | 主卷 `n_obs` ≠ 402,993（> ±0.5%） | 记「元数据与文件不符」，停在 QC 前报 PI | `n_obs` = 402,993（dev 0.0000%）→ **未触发** |
| ST-B1-2 | 全卷内存不可承受（Stage A 跑不动） | 记缺口报 PI，**本版不降采样** | 本卡检出率分块算完全卷 → **未触发**（Stage A 本卡未跑） |
| ST-B1-3 | 三卷被当三个独立队列 / 另两卷并表 | **停**：同 collection 同 30 供者 | B1 下载目录 h5ad 件数 = 1 → **未触发** |

---

## 3. 名字与措辞：白名单 / 黑名单

**可用**
- 「B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入」
- 「测序化学同族（10x 3′ v3 / EFO:0009922），不作跨化学依据」
- 「域适配闸：C1 = 0.960（阈 0.90，过）；C2 = 0.449（阈 0.25，不过）；C3 = 0.584（只记录）→ `OUT_OF_DOMAIN`」
- 「为限制跨计数谱比较的解释范围，系统预先规定了基于基因检出谱与核糖体蛋白检出差异的技术可比性规则。」（EVAL_PROTOCOL §5.2 原句）

**禁止**
- 「snRNA 臂 / snRNA 对照 / 跨化学 / 跨端」
- 「已证实计数差异超过阈值会导致注释失效」
- 任何 B1 的「准确率」数字；把 `OUT_OF_DOMAIN` 读成「注释器在胎期已证实失效」
- 「完整独立外部验证」（预注册 §2 总判：有限独立 + 披露）
- 把 B1 并进主表均值 / 模型选择 / 放行阈值

---

## 4. 数据与输入口径（本卡实测，可复算）

### 4.1 结构
`n_obs` 402,993 × `n_vars` 35,458；`X` = CSR float64 归一化值（≈log1p(CP10k)）；`raw/X` = CSR float32 整数 counts（同 shape）；`layers` 空；`obsm` = X_umap；无 `varm/varp/obsp`。
`var_names` = Ensembl（`ENSG…`）；另有两套符号名列 **`feature_name`**（CXG 规范名，无符号时回落 Ensembl）与 **`gene_symbols`**（作者符号，含 AL*/AC* 新 lncRNA 名）——**两者不等价**（12,254 / 35,458 行不同），对齐时须显式选一。

### 4.2 标签（`author_cell_type`，10 粗类，与 CXG `cell_type` 1:1）

| 类 | 核数 |
|---|---:|
| Retinal Ganglion Cells | 173,346 |
| Retinal Progenitor Cells | 125,475 |
| Amacrine & Horizontal Cells | 44,800 |
| Photoreceptors | 26,192 |
| Mesenchymal Cells | 15,888 |
| Retinal Pigment Epithelium | 7,318 |
| Glial Cells | 4,987 |
| Bipolar Cells | 3,371 |
| Vascular Endothelial Cells | 1,330 |
| **Lens**（低支撑） | **286** |

`cluster` = 43 个作者匿名簇；`development_stage` 12 标签（9–15 pcw + Carnegie 18–22）；`is_primary_data` = True。

### 4.3 计数层与 QC（实测）
- 检出率（= 非零比例）在 `X` 与 `raw/X` 上**逐基因完全相同**（`max|Δ| = 0`），两遍显式零点数均 0。
- 由 `raw/X` 复算：`n_genes` 250–9,911（中位 1,031，**<200 的核 = 0**）；每核 counts 492–63,855（中位 1,393）；13 个 `MT-` 基因，MT% 中位 0、**最大 5.00%**（>20% 的核 = 0）。
  ⇒ 冻结 pipeline 的 `--min-genes 200` / `--max-pct-mt 20.0` 在本卷是**空操作**（上游作者已过滤）。
  **仍按 H5 披露**：obs 内无 QC 列、`uns` 无预处理记录；上列 QC 是**本卡从 raw counts 复算**的描述量，非作者交付的 QC。

---

## 5. 披露清单（boundary 报告与论文段必带）

1. 测序化学同族（10x 3′ v3），跨化学/跨端**不成立**。
2. 输入实体 = nucleus（相对主表 3′ **细胞**臂成立；对 `RET-v1 × GSE226108` 同族核臂不成立）。
3. 发育期 = 胎儿 9–15 pcw（+ Carnegie 18–22）：与成人 3′ 视网膜臂不同域。
4. 无 QC 列 / 无预处理记录 / `D2` 计数定义（exon/intron）= `unknown`。
5. 标签仅 10 粗类；43 匿名簇不入评价终点；`Lens` 低支撑（286 核 / 11 供者 / ≥10 核 3 供者）。
6. 供者 30（非 36 样本、非 402,993 核）；6 供者各 2 样本（N/T）。
7. `var_names` 为 Ensembl，须经 `feature_name`/`gene_symbols` 对齐后才能与两棵发育树比较。
8. 三卷同 collection 同 30 供者（另两卷未下、未读、未并表）。
9. 无 DOI/PMID（未发表 HCA collection）⇒ 独立性限于「有限独立 + 披露」。
10. 上游文本差异（§6）3 条。

---

## 6. 上游文本 vs 盘上实测：差异登记（3 条）

| # | 上游字面 | 盘上实测 | 本卡处置 |
|---|---|---|---|
| **D1** | 「若既有过闸视网膜臂同为 nucleus，则删去『跨悬液类型』措辞」 | 既有过闸 3′ 视网膜臂 = whole_cell（三条证据，见 §0.3） | **不删**，保留「核悬液输入」；并附同族核臂并列披露 |
| **D2** | 首发送审包写「B1 是胎期 snRNA」 | `D1 = nucleus`、`D2 = 3prime`（10x 3′ v3） | 已由上游复裁更正（`DECISION_RECORD` §2）；本协议按实测写，禁用「snRNA 臂」措辞 |
| **D3** | 硬约束写「**22 叶**→10 粗类映射运行前冻结」 | 盘上无 22 叶的发育视网膜树：DEV-RET-v1 = **61 叶** / 8 粗类；DEV-EYE-v1 = **33 叶** / 19 粗类；「22 叶」是 **CN-v4（角膜，`CN_V4_CANDIDATE_ARCHIVE_20261223`）**，与 B1 无关 | 按「预注册为准」执行：叶数按盘上实录（61 / 33）；约束本体（叶→CL→粗类映射运行前冻结、不可映射标 UNMAPPABLE、宽口径只作敏感性）不变；不得写入「22 叶」 |

---

## 7. 复算入口

```
python3 scripts/01_run_domain_gate.py          # 域适配闸两臂 + QC 敏感性 + ST-B1 检查 → tables/
python3 scripts/02_gate_alignment_sensitivity.py   # C1/C2 对基因名对齐列（feature_name vs gene_symbols）的敏感性
```
读数：`tables/B1_DOMAIN_GATE.json`、`tables/B1_DOMAIN_GATE_READINGS.tsv`、`tables/B1_GATE_GENE_DETECTION_*.tsv`、`tables/B1_STOP_RULES_CHECK.tsv`、`tables/B1_GATE_INPUTS_SHA256.tsv`。
输入 sha256 与时点：`tables/B1_GATE_INPUTS_SHA256.tsv`、`MANIFEST.sha256`。

## 8. 冻结声明

- 本协议于 2026-12-24 落盘冻结（在任何 B1 评分 / 盲件 / 映射 / 注释调用之前；本卡未做任何评分）。
- 要改本协议任一判据/阈值/口径 → 出新版本文件 + 新 sha，不覆盖本件。
