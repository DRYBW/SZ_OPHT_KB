口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BOUNDARY_PARAGRAPH_DRAFT_v2 · B1 胎期单核适用边界研究（英文句 + 中文对照 + 八项必带披露）

- 卡：`t_43af2760`（补遗；前卡 `t_b2f40c4a`）｜判定：**OUT_OF_DOMAIN**（主臂 DEV-RET-v1：C1 = 0.960 过 / C2 = 0.449 不过；副臂 DEV-EYE-v1：C1 = 0.753 / C2 = 0.825 双不过）
- 版本说明：**v2 = v1**（`B1_BOUNDARY/BOUNDARY_PARAGRAPH_DRAFT.md`，只读）**+ qwen4-max 12-24 复裁 §Q2 要求的八项强制披露**；判决与全部数字均未改。
- 用途：论文 Limitations / Methods 段的边界声明；**不得**改写为「注释器在胎期失效已证实」或「域外判决归因于某一轴」
- 数字溯源：`B1_BOUNDARY/tables/B1_DOMAIN_GATE.json`（`arms[].C1_spearman / C2_ribo_diff / C3_ref_ribo_median`）、`B1_BOUNDARY/tables/B1_GATE_GENE_DETECTION_*.tsv`、`B1_BOUNDARY/tables/B1_GATE_INPUTS_SHA256.tsv`、本补遗 `tables/B1_AMEND_NT_SEMANTICS_CHECK.json`

---

## 1. 主句（英文，3 句）

> The B1 human fetal retina dataset (a single-dataset, n = 1 case study; 30 donors, 36 samples nested within donors, 402,993 nuclei; 10x 3′ v3, nuclear suspension, fetal 9–15 post-conception weeks) is reported solely as an applicability-boundary study and is excluded from the main accuracy table. Its sequencing chemistry is the same 10x 3′ family as the 3′ retinal arms that carry the main table (which are whole-cell; suspension_type = cell), whereas it differs on two axes at once — developmental stage and nuclear-suspension input — so the OUT_OF_DOMAIN verdict is not attributable to either axis and cannot be attributed to platform chemistry. Under the comparability rule frozen before download (C1 ≥ 0.90, C2 ≤ 0.25; C3 ≥ 0.60 recorded only), the primary developmental retina arm gave C1 = 0.960 and C2 = 0.449 (whole-eye secondary arm: C1 = 0.753, C2 = 0.825); the volume was therefore withheld at the gate (0/402,993 nuclei annotated; 402,993/402,993 nuclei withheld, reason code C2_FAIL for the primary arm), and no accuracy estimate is reported; the dataset has no PMID/DOI, so literature-database and knowledge-base coverage are both zero and the auditable-linkage claim is not tested here.

## 2. 中文对照

> B1 人胎视网膜数据集（**单数据集 n = 1 案例研究**；30 供者、36 样本嵌套于供者内、402,993 核；10x 3′ v3，核悬液，胎期 9–15 孕周）只作「适用边界研究」报告，不进主准确率表。其测序化学与承担主表的 3′ 视网膜臂同属 10x 3′ 家族（后者均为 whole-cell，`suspension_type = cell`），而 B1 **同时**改变了两个轴 —— 发育期与核悬液输入 —— 因此 `OUT_OF_DOMAIN` 判决**不可归因于其中任一轴**，也**不能归因于平台化学**。按下载前冻结的可比性规则（C1 ≥ 0.90、C2 ≤ 0.25；C3 ≥ 0.60 只记录），发育视网膜主臂 C1 = 0.960、C2 = 0.449（全眼副臂 C1 = 0.753、C2 = 0.825）；该卷因此在闸处被拒注（0/402,993 核获注释；402,993/402,993 核被拒注，主臂原因码 C2_FAIL），不为其报告任何准确率估计；该数据集无 PMID/DOI，文献库与知识库覆盖均为 0，**未检验**「可审计连接」主张。

---

## 3. 展开版（英文，Methods + Limitations 用）

> **Boundary case — fetal retina with nuclear-suspension input (n = 1 case study).** B1 (human fetal retina, 30 donors, 402,993 nuclei; statistical unit = donor; 36 samples nested within 30 donors; 9–15 post-conception weeks; 10x 3′ v3, EFO:0009922; nuclear suspension) shares its 10x 3′ family chemistry with the 3′ retinal arms that carry the main table (those arms are whole-cell), but differs in developmental stage and input entity (nucleus vs whole cell) — two axes changed at once. Its OUT_OF_DOMAIN verdict is therefore not attributable to either axis, and, because the chemistry is the same family, cannot be attributed to platform chemistry. Per-cell QC columns, preprocessing records and the exon/intron counting definition are undocumented (`unknown`). To restrict the interpretability of cross-count-profile comparisons, the system prespecified a technical comparability rule based on gene-detection profiles and ribosomal-protein detection: under it the primary developmental retina arm gave C1 = 0.960 (threshold ≥ 0.90) and C2 = 0.449 (threshold ≤ 0.25), and the whole-eye secondary arm gave C1 = 0.753 and C2 = 0.825 (reference-side ribosomal detection median C3 = 0.584 and 0.962, recorded only). The volume was therefore withheld at the gate rather than annotated: 0/402,993 nuclei received an annotation (coverage 0%), 402,993/402,993 nuclei (100%) were withheld, reason code C2_FAIL for the primary arm (C1_FAIL ∧ C2_FAIL for the secondary arm), and no accuracy estimate is reported. The dataset has no PMID/DOI (literature-database search 0 hits; knowledge-base 0 hits), so the auditable-linkage claim — linking annotations to verbatim passages in a frozen literature corpus — is not tested in this volume. The analysis was run once under the frozen thresholds, with no tuning, no threshold change and no post-hoc policy; it stayed within its time box (≤ 2 engineering days + ≤ 1 compute day). This is a single-dataset case study and does not support general statements about fetal retina; the verdict is not evidence that the annotator fails on fetal or nuclear-suspension data. Upgrade to a secondary (never headline) accuracy arm would require, in advance, a gate verdict of COMPATIBLE (C1 ≥ 0.90 ∧ C2 ≤ 0.25), a pre-frozen strict crosswalk mapping ≥ 8/10 coarse classes as exact or broader, and ≥ 5 classes with ≥ 20 supporting donors each, with both lenient and strict policies reported side by side — none of which is met here (verdict OUT_OF_DOMAIN).

## 4. 展开版（中文对照）

> **边界案例 —— 胎期视网膜 + 核悬液输入（n = 1 案例研究）。** B1（人胎视网膜，30 供者、402,993 核；统计单位为供者；36 样本嵌套在 30 供者内；胎期 9–15 孕周；10x 3′ v3，EFO:0009922；核悬液）与承担主表的 3′ 视网膜臂测序化学同族（10x 3′ 家族；后者均为 whole-cell），但**同时**改变了发育期与输入实体（核 vs 整细胞）两个轴。因此其 `OUT_OF_DOMAIN` 判决不可归因于其中任一轴，且因化学同族也不能归因于平台化学。每细胞 QC 列、预处理记录与 exon/intron 计数定义均无记录（`unknown`）。为限制跨计数谱比较的解释范围，系统预先规定了基于基因检出谱与核糖体蛋白检出差异的技术可比性规则：按该规则，发育视网膜主臂 C1 = 0.960（阈 ≥ 0.90）、C2 = 0.449（阈 ≤ 0.25），全眼副臂 C1 = 0.753、C2 = 0.825（参考侧核糖体检出中位 C3 = 0.584 与 0.962，仅记录）。该卷因此在闸处被拒注而不做注释：0/402,993 核获注释（覆盖率 0%），402,993/402,993 核（100%）被拒注，主臂原因码 C2_FAIL（副臂 C1_FAIL ∧ C2_FAIL），不报告任何准确率估计。该数据集无 PMID/DOI（文献库检索 0 命中、知识库 0 命中），故「可审计连接」主张（注释↔冻结语料原文段落的连接）在本卷未被检验。本次分析按冻结阈值**运行一次**：不调参、不改阈值、不事后补政策，且在时间盒（≤ 2 工程日 + ≤ 1 算力日）内完成。这是**单数据集案例研究**，不构成对胎视网膜的一般性结论；判决不足以证明注释器在胎期或核悬液数据上失效。升级为次要（永不 headline）准确率臂须事先同时满足：闸判 `COMPATIBLE`（C1 ≥ 0.90 ∧ C2 ≤ 0.25）、运行前冻结的 strict crosswalk ≥ 8/10 类为 exact 或 broader、且 ≥ 5 类各有 ≥ 20 供者支撑，并宽严双政策并列——本卷均不成立（判决 `OUT_OF_DOMAIN`）。

---

## 5. 必带数字（不得改数；不得省 C1 / C2 任一；新增数见下）

| 项 | 值 | 出处 |
|---|---|---|
| 供者 / 样本 / 核 | 30 / 36 / 402,993 | `B1_BOUNDARY/tables/B1_GATE_INPUTS_SHA256.tsv` + obs 实测（本补遗 `B1_AMEND_NT_SEMANTICS_CHECK.json`） |
| 主臂 DEV-RET-v1 C1 / C2 | **0.960 / 0.449** | `B1_DOMAIN_GATE.json` → `arms[0]` |
| 主臂 C3（只记录） | 0.584（< 0.60，仅记录） | 同上 |
| 副臂 DEV-EYE-v1 C1 / C2 / C3 | **0.753 / 0.825 / 0.962** | `arms[1]` |
| 阈值 | C1 ≥ 0.90；C2 ≤ 0.25；C3 ≥ 0.60 只记录 | 预注册 §3.2 |
| 判定 | `OUT_OF_DOMAIN`（主臂决定） | `B1_DOMAIN_GATE.json` → `overall_decision` |
| 共享基因 / 核糖体基因数 | 主臂 35,443 / 109；副臂 17,582 / 99（参考）、103（查询） | `arms[]` |
| **拒注 / 覆盖率（本补遗新增）** | 拒注 402,993/402,993 核（100%，1/1 卷）；获注释 0/402,993（**0%**） | 由 `B1_DOMAIN_GATE.json` 的 `overall_decision` 直接读（未跑注释，预注册 §3.5） |
| **原因码（本补遗新增）** | 主臂 `C2_FAIL`（C2 0.448842 > 0.25；C1 PASS）；副臂 `C1_FAIL ∧ C2_FAIL` | 同上 `arms[].C2_ribo_diff / C1_spearman`；原 JSON `reason_code` 为空（本卡不改前卡） |
| **N/T 语义（本补遗核实）** | N = nasal（55,287 核 / 6 样本）、T = temporal（79,360 核 / 6 样本）、whole retina 268,346；`disease = normal` 402,993/402,993 | `tables/B1_AMEND_NT_SEMANTICS_SAMPLE_X_REGION.tsv` / `CHECK.json` |
| **kb/lit 覆盖（本补遗新增）** | literature_db v3.1 检索 0 命中；`kb/` 0 命中；无 PMID/DOI | `B1_PRESCREEN` 六门 G4 |

---

## 6. 八项必带披露（对照任务书；每条给出至少一句可直接抄进正文的句子）

| # | 披露 | 可抄句 |
|---|---|---|
| 1 | **n = 1 案例研究** | "This is a single-dataset (n = 1) case study and does not support general statements about fetal retina." |
| 2 | **两轴共变、不可归因 + 既有 3′ 臂 whole-cell** | "It differs in developmental stage and nuclear-suspension input at once (existing 3′ retinal arms are whole-cell, suspension_type = cell), so the OUT_OF_DOMAIN verdict is not attributable to either axis." |
| 3 | **kb/lit = 0 ⇒ 未检验连接主张** | "The dataset has no PMID/DOI (literature-database 0 hits; knowledge-base 0 hits), so the auditable-linkage claim is not tested in this volume." |
| 4 | **化学同族（10x 3′ v3）⇒ 不能归因于平台化学** | "Its 10x 3′ chemistry is the same family as the 3′ arms; the verdict cannot be attributed to platform chemistry." |
| 5 | **六要素齐** | 见 §7 打勾表（(a) 闸输入值与阈值；(b) 拒判率/覆盖率/reason codes；(c) n=1；(d) 两轴共变；(e) 化学同族；(f) kb/lit=0） |
| 6 | **升级条件登记（若将来）** | "Upgrade to a secondary (never headline) accuracy arm would require, in advance: gate COMPATIBLE (C1 ≥ 0.90 ∧ C2 ≤ 0.25), a pre-frozen strict crosswalk with ≥ 8/10 classes exact or broader, and ≥ 5 classes with ≥ 20 donors each, both policies reported side by side." |
| 7 | **时间盒与单次运行** | "Run once under frozen thresholds: no tuning, no threshold change, no post-hoc policy; time box ≤ 2 engineering days + ≤ 1 compute day; if exceeded, downgrade to a metadata-level boundary description." |
| 8 | **N/T 语义** | "Sample suffixes N/T denote nasal/temporal retina (verified against the retina_region field); disease = normal. Had N/T meant normal/tumour, the disease gate and independence would be recomputed and this ruling voided." |

---

## 7. `OUT_OF_DOMAIN` 六要素打勾（本件 v2 已全部含）

| 要素 | 状态（前卡 → v2） | v2 位置 |
|---|---|---|
| (a) 闸输入值与阈值 | 前卡已齐 → 保留 | §1、§3、§5 |
| (b) 拒判率 / 覆盖率 / reason codes | 前卡缺 → **本卡补** | §1（0/402,993；100% withheld；C2_FAIL）、§3、§5 |
| (c) n = 1 | 前卡缺 → **本卡补** | §1、§3、§6 #1 |
| (d) 两轴共变 / 不可归因 + 既有臂 whole-cell | 前卡部分 → **本卡补死** | §1、§3、§6 #2 |
| (e) 化学同族 ⇒ 不能归因于化学 | 前卡部分 → **本卡补死** | §1、§3、§6 #4 |
| (f) kb/lit 覆盖 = 0 / 未检验连接主张 | 前卡缺 → **本卡补** | §1、§3、§6 #3 |

---

## 8. 禁用表述（写了即退回）

- ❌「B1 是 snRNA 臂 / 跨化学 / 跨端 / snRNA 对照」
- ❌「已证实计数差异超过该阈值会导致注释失效」「方法在胎视网膜上失效」「泛化到胎期」
- ❌「域外判决归因于发育期」或「域外判决归因于核悬液」（两轴共变，不可归因）
- ❌「域外判决归因于平台化学」（化学同族）
- ❌「B1 是首个核输入臂 / 系统从未处理过核数据」（并列披露 `RET-v1 × GSE226108` 同核族臂）
- ❌ 任何 B1 的准确率 / macro-F1 数字
- ❌「完整独立外部验证」
- ❌「22 叶→10 粗类」（上游文本差异 D3；实际 61 叶 / 33 叶）
