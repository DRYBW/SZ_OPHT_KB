口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-B1-BOUNDARY-AMEND】B1 边界报告按 qwen4-max 复裁补强制披露 · 补遗报告

卡 `t_43af2760`（assignee AGENT_ROLE，board=pi-briefing，2026-12-24）｜协调者：AGENT_ROLE
任务书全文：`/mnt/D/EyeKB/plans/coord_20261224/BRIEF_KB_B1_BOUNDARY_AMEND_20261224.md`
上游（必读，已全文读）：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` §3
　　　　　　　　　　　　`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` §Q2
前卡（**只读，不得改**）：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY/`
预注册（FROZEN v1.0）：`/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`
B1 预筛：`/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/REPORT_B1_PRESCREEN_20261223.md`
产出目录：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY_AMEND/`

---

## 0. 一页结论（先给）

**本卡是补遗卡，不改判决、不改读数。** 前卡 `t_b2f40c4a` 判定 **`OUT_OF_DOMAIN`**（主臂 DEV-RET-v1：C1 0.960 PASS / C2 0.449 FAIL）维持不变；B1 **不进主准确率表**，只作边界研究。

按 qwen4-max 12-24 复裁 §Q2，本卡在**报告层面**补齐八项强制披露（逐条见 §1），并把前卡 REPORT / 草稿对照 qwen4「OUT_OF_DOMAIN 六要素」逐项打勾（§2）：**1 项已齐、2 项部分、3 项缺** → 缺项在本卡补齐。

**本卡只做了两件事**：
1. 写报告层补遗件：`REPORT_KB_B1_BOUNDARY_AMEND_20261224.md`（本件）+ `BOUNDARY_PARAGRAPH_DRAFT_v2.md`（论文段 v2，含八项必带披露）；
2. 一次**只读 obs 元数据核实**（N/T 语义，见 §1.9）：`scripts/01_nt_semantics_check.py` → `tables/B1_AMEND_NT_SEMANTICS_*`（不读 X / raw/X 矩阵）。

**本卡未做（纪律）**：未重跑域适配闸、未评分、未改任何读数；未改前卡任何文件；未改树、未改 `kb/`、未改冻结主表；未下载；未写出任何 B1 准确率数字。

---

## 1. 八项强制披露（逐条：披露内容 / 出处 / 落点）

### 1.1 n=1 案例研究（不构成对胎视网膜的一般性结论）

**披露句**：B1 是**单个数据集（n=1）的案例研究**；其对域适配闸/拒判行为的读数不构成对「胎期视网膜」或「胎期单核数据」的一般性结论。

- 出处：本卷为单一人胎视网膜数据集（CXG `97fc8fab…`，1 卷主卷进 N；另两卷 `72d789d6` / `02c49c0f` 未下、未读、未并表，且同 collection 同 30 供者，**不是**三个独立队列）。前卡 `B1_BOUNDARY/REPORT…` §0 与预筛 §1（未下另两卷）、预注册 §1.2 / ST-B1-3。
- 禁写：不得写「泛化到胎期」，不得写「方法在胎视网膜上失效」。
- 落点：本件 §1.1；`BOUNDARY_PARAGRAPH_DRAFT_v2.md` §1 主句 + §6 #1 + §7 (c)。

### 1.2 不可归因：两轴共变 + 既有 3′ 主表臂均为 whole-cell

**披露句**：B1 相对既有过闸的 3′ 视网膜臂**同时**改变了两个轴 —— ①发育期（胎期 9–15 pcw；Carnegie 18–22；12 个发育阶段标签）与 ②输入实体（`suspension_type = nucleus`，402,993/402,993）；两轴共变 ⇒ **`OUT_OF_DOMAIN` 判决不可归因到其中任一轴**（不得写成「域外判决说明核悬液不行」或「说明胎期不行」）。

**既有 3′ 视网膜臂为 whole-cell（前卡已实测，三条出处；本卡只引不改）**：

| # | 证据 | 实测 | 出处（盘上件） |
|---|---|---|---|
| 1 | 既有过闸 3′ 视网膜参考（RET3P-v1，源自 GSE137400） | obs `suspension_type` = `cell` 15,990 / 15,990 | `/mnt/D/EyeKB/plans/ret3p_trial_20261209/ref_RET3P_raw.h5ad` obs 列（前卡协议 `b1_boundary_protocol.md` §0.3 第 1 条） |
| 2 | 该臂查询集 GSE155288 计数谱登记 | `GSE155288 = whole_cell + 3prime / exonic` | `/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md` §5.1 末（第 262 行） |
| 3 | 建臂时的排除记录 | GSE196235「不可用：`suspension_type=nucleus`，是核，不是 3′ 细胞」 | `/mnt/D/EyeKB/plans/ret3p_trial_20261209/TRIAL_REPORT.md` 第 63 行 |

**并列披露（不得省略，同前卡）**：盘上另有同核计数谱族的 `COMPATIBLE` 臂 `RET-v1 × GSE226108`（只覆盖 10 类中 5 个易类；`EVAL_PROTOCOL` §4.6 行 245）⇒「核悬液输入」只相对**主表 3′ 细胞臂**成立。

- 落点：本件 §1.2；`BOUNDARY_PARAGRAPH_DRAFT_v2.md` §1/§3/§6 #2 + §7 (d)。
- 禁写：不得写「域外判决归因于发育期」或「域外判决归因于核悬液」；不得写「B1 是首个核输入臂 / 系统从未处理过核数据」。

### 1.3 核心主张不可测：B1 无 PMID/DOI ⇒ kb/lit 覆盖 = 0 ⇒ 本卷**未检验**「可审计连接」主张

**披露句**：B1 无 PMID / DOI（未发表 HCA collection，`collection_doi = None`）⇒ `literature_db v3.1` 检索 **0 命中**、`kb/` 下 **0 命中**（G4 预筛实测）；「可审计连接（annotation → 文献原文段落）」这条链在 B1 上**构造性地不存在**，故**本卷未检验**该主张，不得把本卷读数读成对该主张的支持或否证。

- 出处：`B1_PRESCREEN/REPORT_B1_PRESCREEN_20261223.md` 六门 G4（「无 PMID/DOI（未发表，collection_doi=None）→ literature_db v3.1 检索 0 命中（chedotal/c8cba7d2/4fdc4108），kb/ 下 c8cba7d2|97fc8fab 0 命中」）；同报告 §2（`uns` 无 PMID/DOI、`is_pre_analysis=False`）。
- 落点：本件 §1.3；`BOUNDARY_PARAGRAPH_DRAFT_v2.md` §1/§3/§6 #3 + §7 (f)。

### 1.4 化学同族（10x 3′ 家族）⇒ `OUT_OF_DOMAIN` **不能**归因于平台化学

**披露句**：B1 `assay = 10x 3' v3`（EFO:0009922，402,993/402,993）；既有过闸 3′ 视网膜臂同属 10x 3′ 家族（参考 `ref_RET3P_raw.h5ad` obs `assay = 10x 3' v2`，15,990/15,990，前卡协议 §0.2）⇒ 测序化学**同族**；因此 `OUT_OF_DOMAIN` **不能**归因于平台化学/跨化学位移，也不得写成跨化学、跨端（3′ vs 5′/全长）依据或「snRNA 对照」。

- 出处：前卡协议 `b1_boundary_protocol.md` §0.2；`B1_PRESCREEN` §2（`assay_ontology_term_id EFO:0009922` 402,993/402,993）；本卡只读核实同：`tables/B1_AMEND_NT_SEMANTICS_CHECK.json` → `assay_values = {"10x 3' v3": 402993}`。
- 落点：本件 §1.4；`BOUNDARY_PARAGRAPH_DRAFT_v2.md` §1/§3/§6 #4 + §7 (e)。
- 关联（如实披露缺口）：因化学同族，B1 **测不到**化学位移；跨化学闸案例属 future work（qwen4 Q2/Q3 意见）。

### 1.5 `OUT_OF_DOMAIN` 六要素逐项打勾（对照前卡 REPORT 与草稿）

前卡两件：`B1_BOUNDARY/REPORT_KB_B1_BOUNDARY_20261224.md`（下称 REPORT）、`B1_BOUNDARY/BOUNDARY_PARAGRAPH_DRAFT.md`（下称 草稿 v1）。
机读表：`tables/B1_AMEND_SIX_ELEMENTS_CHECKLIST.tsv`。

| 要素 | qwen4 §Q2 要求 | 前卡状态（REPORT / 草稿 v1） | 本补遗落点 |
|---|---|---|---|
| (a) | 闸输入值与阈值 | **已齐**：REPORT §1 逐闸读数（实测/阈值/判）+ 草稿 §5 必带数字表（C1 0.960 / C2 0.449 / C3 0.584 主臂；副臂 0.753 / 0.825 / 0.962；阈值 C1≥0.90 / C2≤0.25 / C3≥0.60 只记录；shared genes 35,443 / 17,582） | §1.6 复述（不改数） |
| (b) | 拒判率 / 覆盖率 / reason codes | **缺**：前卡停在 `OUT_OF_DOMAIN` 未跑注释，两件均未写拒判/覆盖口径，`B1_DOMAIN_GATE.json` 的 `reason_code` 字段为空（按 EVAL_PROTOCOL §4 行 334，`reason_code` 仅 `UNASSESSABLE` 必填） | §1.5.1（本卡按既有读数补写；零重算） |
| (c) | **n=1** 数据集案例研究、不构成对胎视网膜的一般性结论 | **缺**：前卡未显式写 n=1 案例研究声明 | §1.1 |
| (d) | 两轴共变、判决不可归因，且既有臂的悬液类型未知→已核实为 whole-cell | **部分**：前卡写了「发育期与核悬液输入不同」（REPORT §0 / 草稿 §1）且 protocol §0.3 有 whole-cell 三条实测，但**未写死「判决不可归因」**（且上游语境写「未知」，盘上已核实为 whole-cell） | §1.2 |
| (e) | 化学同族（10x 3′ v3）⇒ 域外不能归因于平台化学 | **部分**：前卡写了「测序化学同族 / 10x 3′ v3 家族」（REPORT §0、草稿 §1），但未显式写「故域外不能归因于平台化学」 | §1.4 |
| (f) | 本卷 kb/lit 覆盖 = 0 ⇒ 未检验连接主张 | **缺**：前卡披露 #9 只写「无 DOI/PMID ⇒ 有限独立 + 披露」，未写「kb/lit 覆盖 0 ⇒ 未检验可审计连接主张」 | §1.3 |

**计分：1 已齐（a）+ 2 部分（d,e）+ 3 缺（b,c,f）。** 三项缺项与两项部分项全部在本卡补齐，落点如上表。

#### 1.5.1 (b) 拒判率 / 覆盖率 / reason codes（补写口径：零重算，只用既有读数）

- 闸是**卷级（volume-level）三状态闸**，不是逐请求/逐核拒判器（EVAL_PROTOCOL §4.1–4.3；预注册 §3.2–3.3）。本卷未进入注释（按 §3.5「闸不过 → 记 OUT_OF_DOMAIN 并停」），因此**没有逐请求/逐簇预测输出**，逐请求拒判率**按冻结协议未定义**（如实登记为 `NOT_DEFINED_BY_PROTOCOL`，不造数）。
- 可定义且如实报告的卷级量（全部由前卡既有读数 `tables/B1_DOMAIN_GATE.json` 直接读，不重算）：
  - **拒判（withheld at gate）**：1/1 数据集（100%）；402,993/402,993 核（100%）未进入注释。
  - **覆盖率（annotated nuclei / total）**：0/402,993 = **0%**（0 个核得到注释输出）。
  - **两臂判决**：主臂 DEV-RET-v1 `OUT_OF_DOMAIN`；副臂 DEV-EYE-v1 `OUT_OF_DOMAIN`（副臂不替代主臂；两臂同判）。
  - **reason codes（本卡按既有点读数给显式码，不改 `B1_DOMAIN_GATE.json`）**：
    - 主臂：`C2_FAIL` —— `C2_ribo_diff = 0.448842 > 0.25`（同时 `C1_spearman = 0.960080 ≥ 0.90` PASS；`C3_ref_ribo_median = 0.583582` 仅记录、< 0.60）
    - 副臂：`C1_FAIL ∧ C2_FAIL` —— `C1 = 0.753141 < 0.90`；`C2 = 0.824948 > 0.25`（`C3 = 0.961819` 仅记录）
    - 状态词按 EVAL_PROTOCOL §4.3：`OUT_OF_DOMAIN`（C1/C2 可算且 C1<0.90 ∨ C2>0.25）；非 `UNASSESSABLE`，故 EVAL_PROTOCOL 行 334 的 UNASSESSABLE 原因码枚举不适用。**登记缺口**：`B1_DOMAIN_GATE.json` 的 `reason_code` 为空串（前卡如实留空，本卡不改前卡文件，故以本表补记）。
  - **KB 通道**：`gate_applicable = NOT_APPLICABLE_MARKER_ONLY`（KB 只吃簇 marker、无查询矩阵；EVAL_PROTOCOL §4.4）——本卡未跑 KB 通道，不得把 KB 臂写成 `COMPATIBLE`。

### 1.6 闸输入值与阈值（(a) 复述；不改数、不重算）

主臂 DEV-RET-v1（PRIMARY）：C1 = **0.960080**（阈 ≥ 0.90，PASS）；C2 = **0.448842**（阈 ≤ 0.25，FAIL；ref 0.583582 / query 0.134739；n_ref 109 / n_q 109）；C3 = **0.583582**（阈 ≥ 0.60，仅记录，BELOW）；shared_genes = 35,443（`feature_name` 对齐；`gene_symbols` 对齐敏感性 C1 0.960446 / C2 0.446711 ⇒ 结论不变）。
副臂 DEV-EYE-v1（SECONDARY）：C1 = **0.753141**（FAIL）；C2 = **0.824948**（FAIL）；C3 = **0.961819**（仅记录，PASS）；shared_genes = 17,582（`gene_symbols` 对齐）。
判决式 C1 ∧ C2；`gate_state = OUT_OF_DOMAIN`（由主臂决定）。出处：`B1_BOUNDARY/tables/B1_DOMAIN_GATE.json` 与 `B1_DOMAIN_GATE_READINGS.tsv`（本卡未改、未重算；输入件 sha256 见 `B1_BOUNDARY/tables/B1_GATE_INPUTS_SHA256.tsv`）。

### 1.7 升级条件登记（本卷已 OUT_OF_DOMAIN，只写「若将来条件」）

**未来条件（全部满足才可升级，缺一不可）**：
1. 闸判 IN_DOMAIN —— 按预注册规范词即 `COMPATIBLE`（C1 ≥ 0.90 ∧ C2 ≤ 0.25）；
2. **运行前冻结**的 strict crosswalk 有 **≥ 8 / 10 类**以 `exact` 或 `broader` 命中参考叶；
3. **≥ 5 个类各有 ≥ 20 供者支撑**（统计单位 = 30 供者，不是核、不是 36 样本）。

满足以上 ⇒ 可提升为**次要（secondary）准确率臂**，**仍非 headline、仍不进主表主口径**；描述性准确率**宽严双政策并列**（不得单报一个数字）；须先有**预注册修正案（新 sha）+ 停车报协调者**（前卡协议 §0.4）。
**本卷现状**：`OUT_OF_DOMAIN` ⇒ 上述条件未触发、不升级、不补跑、不换参考树、不调 top-k、不改阈值。
机读：`tables/B1_AMEND_UPGRADE_CONDITIONS.tsv`。

### 1.8 时间盒与单次运行

- **时间盒**：≤ 2 工程日 + ≤ 1 算力日（qwen4 §Q2 硬约束）。**超盒 ⇒ 自动降级为元数据级边界描述**（六门表 + 组成实测），不跑、不追加预算。
- **单次运行纪律**：跑一次；**不调参、不改阈值、不事后补政策**。
- **前卡执行情况（如实登记）**：前卡域适配闸 `scripts/01_run_domain_gate.py` 单次配置（rc=0，~110 s，见 REPORT §7），并以**同一冻结脚本重跑一次**做逐字节复跑一致性校验（`logs/01_run_domain_gate_run1.log` / `run2.log`，输出去掉 `generated_at`/`elapsed_s`，读数逐项一致）——属复算一致性校验，**非**多次调参运行；无阈值改动、无事后政策补充。算力消耗远在 ≤1 算力日内。
- 机读：本件 §1.8（不另立表）。

### 1.9 N/T 语义（出处 + 已核实结论）

**出处（上游）**：`B1_PRESCREEN/REPORT_B1_PRESCREEN_20261223.md` §2 ——「6 个供者各有 2 个样本（EH4251/EH4252/EH4333/EH4452/EH4469/EH4477，**N/T = 鼻侧/颞侧视网膜**），0 个样本跨供者」。

**本卡只读核实（obs 元数据层，`scripts/01_nt_semantics_check.py`，约 1 s）**：
- `sample × retina_region` 交叉表（`tables/B1_AMEND_NT_SEMANTICS_SAMPLE_X_REGION.tsv`）：
  - N 后缀样本 6 个 → **只**出现在 `nasal retina` 列（合计 **55,287** 核），`temporal retina` / `whole retina` 均为 0；
  - T 后缀样本 6 个 → **只**出现在 `temporal retina` 列（合计 **79,360** 核），`nasal retina` / `whole retina` 均为 0；
  - 两后缀同时存在的供者 = 6（EH4251 / EH4252 / EH4333 / EH4452 / EH4469 / EH4477）；其余 24 供者样本无后缀、区域 = whole retina（268,346 核）。
  - 结论：`N/T = nasal / temporal`（NAMED_SIDES），**已由 obs 交叉表证实**（非仅引用上游文字）。
- **disease 门核实**：`disease = normal` 402,993/402,993（`disease_ontology_term_id = PATO:0000461` 402,993/402,993）；`suspension_type = nucleus` 402,993/402,993；`assay = 10x 3' v3` 402,993/402,993。
- **已核实结论（写进报告的一句）**：N/T = 鼻侧/颞侧视网膜（nasal/temporal）**已核实**，`disease = normal` 成立 ⇒ disease 门与独立性读数无需重算、本裁定不作废；**若**N/T 实为 normal/tumor（tumor），则 disease 门与独立性须重算、**本裁定作废重审**——本卡核实结果**未触发**该反证条件（`disease_gate_affected = false`）。
- **登记（不改上游文件）**：qwen4 原句把两轴写成「发育期 + 悬液类型两轴」（"悬液类型"= 输入实体 nucleus vs cell）；本件按盘上实测口径写「发育期 + 核悬液输入」，词面差异登记于此，本体相同。

---

## 2. 六要素打勾（机读表指引）

`tables/B1_AMEND_SIX_ELEMENTS_CHECKLIST.tsv`（列：element / requirement / prior_report_state / prior_draft_state / status / amend_section）。**1 已齐 / 2 部分 / 3 缺**；缺与部分五项本卡已补齐。

---

## 3. 前卡读数引用（不改、不重算）

| 项 | 值 | 出处 |
|---|---|---|
| 判定 | `OUT_OF_DOMAIN`（主臂决定） | `B1_BOUNDARY/tables/B1_DOMAIN_GATE.json` → `overall_decision` |
| 主臂 C1 / C2 / C3 | 0.960080 / 0.448842 / 0.583582 | 同上 `arms[0]` |
| 副臂 C1 / C2 / C3 | 0.753141 / 0.824948 / 0.961819 | 同上 `arms[1]` |
| 阈值 | C1 ≥ 0.90；C2 ≤ 0.25；C3 ≥ 0.60（只记录） | 同上 `thresholds` |
| shared_genes | 35,443（主）/ 17,582（副） | 同上 `arms[].shared_genes` |
| 检出层等价 | max\|Δ\| = 0.0（X vs raw/X） | 同上 `detection_layer_equivalence` |
| QC 近似子集 | keep 402,993 / 402,993（空操作） | 同上 `qc_approx` |
| 对齐敏感性 | C1 0.960446 / C2 0.446711（仍 OUT_OF_DOMAIN） | `tables/B1_GATE_ALIGNMENT_SENSITIVITY.json`（前卡） |
| 规模 | 402,993 核 × 35,458 基因；30 供者 / 36 样本 | `B1_BOUNDARY/tables/B1_GATE_INPUTS_SHA256.tsv` + 前卡 REPORT §1 |

---

## 4. 写入足迹与自审

| # | 检查 | 结果 |
|---|---|---|
| 1 | 只写本目录 `B1_BOUNDARY_AMEND/` | ✅（本卡全部落盘件均在此目录） |
| 2 | 未改前卡 `B1_BOUNDARY/` 任何文件 | ✅（只读；本卡实测前卡 `cd B1_BOUNDARY && sha256sum -c MANIFEST.sha256` → 16/16 OK，rc=0） |
| 3 | 零重算：未重跑域适配闸、未评分 | ✅（未 import/未调用前卡闸脚本；只读 h5ad 的 `obs` 元数据列，脚本跑 2 次复跑校验，未读 X / raw/X 矩阵） |
| 4 | 未改树 / `kb/` / 冻结主表 | ✅（无写入） |
| 5 | 未下载 | ✅（无网络调用） |
| 6 | 未写出任何 B1 准确率数字 | ✅（本件无任何 B1 准确率/macro-F1 数字） |
| 7 | N/T 语义核实可复算 | ✅ `scripts/01_nt_semantics_check.py`（~1 s，只读 obs；输出 `tables/B1_AMEND_NT_SEMANTICS_*`） |
| 8 | 输出文件逐字节可复跑（不写时间戳/耗时） | ✅ 脚本不向表与 JSON 写 `generated_at`/`elapsed_s`（耗时只打印到 stdout 日志）；两次重跑 `CHECK.json` 与交叉表 sha256 逐字节相同（`b76dd19d…` / `aab3926d…`） |

---

## 5. 产物清单与复算入口

```
REPORT_KB_B1_BOUNDARY_AMEND_20261224.md          # 本件
BOUNDARY_PARAGRAPH_DRAFT_v2.md                   # 论文边界段 v2（英文句 + 中文对照 + 展开版 + 八项必带披露 + 禁用表述）
MANIFEST.sha256                                  # 本目录交付件哈希（sha256sum -c MANIFEST.sha256）
tables/B1_AMEND_NT_SEMANTICS_SAMPLE_X_REGION.tsv # sample × retina_region 交叉表（36 样）
tables/B1_AMEND_NT_SEMANTICS_CHECK.json          # N/T 语义机读结论（含 disease / assay / suspension 取值）
tables/B1_AMEND_SIX_ELEMENTS_CHECKLIST.tsv       # OUT_OF_DOMAIN 六要素对照前卡 REPORT/草稿逐项打勾
tables/B1_AMEND_UPGRADE_CONDITIONS.tsv           # 「若将来条件」升级为次要准确率臂的条件登记
scripts/01_nt_semantics_check.py                 # N/T 语义只读核实脚本
logs/01_nt_semantics_check.log                   # 运行输出
```

复算入口：`python3 scripts/01_nt_semantics_check.py`（只读 obs；不触矩阵、不重跑闸）。
前卡只读校验：`cd /mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY && sha256sum -c MANIFEST.sha256`。
