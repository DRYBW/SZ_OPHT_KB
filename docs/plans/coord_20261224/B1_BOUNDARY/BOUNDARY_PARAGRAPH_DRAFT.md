口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BOUNDARY_PARAGRAPH_DRAFT · B1 胎期单核适用边界研究（英文句 + 中文对照）

- 卡：`t_b2f40c4a`｜判定：**OUT_OF_DOMAIN**（主臂 DEV-RET-v1：C1 = 0.960 过 / C2 = 0.449 不过）
- 用途：论文 Limitations / Methods 段的边界声明；**不得**改写为「注释器在胎期失效已证实」
- 数字溯源：`tables/B1_DOMAIN_GATE.json`（`arms[].C1_spearman / C2_ribo_diff / C3_ref_ribo_median`）、`tables/B1_GATE_GENE_DETECTION_*.tsv`、`tables/B1_GATE_INPUTS_SHA256.tsv`

---

## 1. 主句（英文，一句）

> The B1 human fetal retina dataset (30 donors, 402,993 nuclei; 10x 3′ v3, nuclear suspension, 9–15 post-conception weeks) is reported solely as an applicability-boundary study and is excluded from the main accuracy table: its sequencing chemistry is the same 10x 3′ v3 family as the 3′ retinal arms that carry the main table, but its developmental stage and nuclear-suspension input differ, and it does not meet the preregistered count-profile comparability rule (gene-detection Spearman correlation C1 = 0.960 against the developmental retina reference DEV-RET-v1, ribosomal-protein detection difference C2 = 0.449 above the prespecified bound of 0.25; whole-eye secondary arm DEV-EYE-v1: C1 = 0.753, C2 = 0.825), so no accuracy estimate is reported for it.

## 2. 中文对照（一句）

> B1 人胎视网膜数据集（30 供者、402,993 核；10x 3′ v3，核悬液，胎期 9–15 周）只作「适用边界研究」报告，不进主准确率表：其测序化学与承担主表的 3′ 视网膜臂同属 10x 3′ v3 家族，但发育期与核悬液输入不同，且未满足预注册的计数谱可比性规则（对发育视网膜参考 DEV-RET-v1：基因检出率 Spearman 相关 C1 = 0.960、核糖体蛋白检出率差 C2 = 0.449，超出预设界 0.25；全眼副臂 DEV-EYE-v1：C1 = 0.753、C2 = 0.825），故不为其报告任何准确率估计。

---

## 3. 展开版（英文，3 句；Methods + Limitations 用）

> **Boundary case — fetal retina with nuclear-suspension input.** B1 (human fetal retina, 30 donors, 402,993 nuclei, one donor-level unit per donor; 36 samples nested within 30 donors; fetal 9–15 post-conception weeks; 10x 3′ v3; nuclear suspension) shares its 10x 3′ v3 chemistry family with the 3′ retinal arms but differs in developmental stage and input entity (nucleus vs whole cell), and its per-cell QC columns, preprocessing records and exon/intron counting definition are not documented (`unknown`). To restrict the interpretability of cross-count-profile comparisons, the system prespecified a technical comparability rule based on gene-detection profiles and ribosomal-protein detection: under it the primary developmental retina arm gave C1 = 0.960 (threshold ≥ 0.90) and C2 = 0.449 (threshold ≤ 0.25), and the whole-eye secondary arm gave C1 = 0.753 and C2 = 0.825 (reference-side ribosomal detection median C3 = 0.584 and 0.962, recorded only). B1 is therefore classified OUT_OF_DOMAIN and reported only as an applicability-boundary case — no accuracy estimate is given, and this rule is a predefined count-profile comparability screen rather than a validated predictor of applicability, so non-passage does not by itself establish that annotation fails in fetal or nuclear-suspension data.

## 4. 展开版（中文对照）

> **边界案例 —— 胎期视网膜 + 核悬液输入。** B1（人胎视网膜，30 供者、402,993 核，统计单位为供者；36 样本嵌套在 30 供者内；胎期 9–15 周；10x 3′ v3；核悬液）与 3′ 视网膜臂测序化学同族（10x 3′ v3），但发育期不同、输入实体不同（核 vs 整细胞），且每细胞 QC 列、预处理记录与 exon/intron 计数定义均无记录（`unknown`）。为限制跨计数谱比较的解释范围，系统预先规定了基于基因检出谱与核糖体蛋白检出差异的技术可比性规则：按该规则，发育视网膜主臂 C1 = 0.960（阈 ≥ 0.90）、C2 = 0.449（阈 ≤ 0.25），全眼副臂 C1 = 0.753、C2 = 0.825（参考侧核糖体检出中位 C3 = 0.584 与 0.962，仅记录）。因此 B1 判为 `OUT_OF_DOMAIN`，只作适用边界案例报告 —— 不给准确率估计；该规则是预定义的计数谱可比性筛查规则，不是已验证的适用域预测器，未过闸本身不足以证明注释在胎期或核悬液数据上失效。

---

## 5. 必带数字（不得改数，不得省 C1 或 C2 任一）

| 项 | 值 | 出处 |
|---|---|---|
| 供者 / 核 | 30 / 402,993 | `tables/B1_GATE_INPUTS_SHA256.tsv`（B1 件） + `obs` 实测 |
| 主臂 DEV-RET-v1 C1 / C2 | **0.960 / 0.449** | `B1_DOMAIN_GATE.json` → `arms[0]` |
| 主臂 C3（只记录） | 0.584（< 0.60，仅记录） | 同上 |
| 副臂 DEV-EYE-v1 C1 / C2 / C3 | **0.753 / 0.825 / 0.962** | `arms[1]` |
| 阈值 | C1 ≥ 0.90；C2 ≤ 0.25；C3 ≥ 0.60 只记录 | 预注册 §3.2 |
| 判定 | `OUT_OF_DOMAIN`（主臂决定） | `B1_DOMAIN_GATE.json` → `overall_decision` |
| 共享基因 / 核糖体基因数 | 主臂 35,443 / 109；副臂 17,582 / 99（参考）、103（查询） | `arms[]` |

## 6. 禁用表述（写了即退回）

- ❌「B1 是 snRNA 臂 / 跨化学 / 跨端 / snRNA 对照」
- ❌「已证实计数差异超过该阈值会导致注释失效」
- ❌ 任何 B1 的准确率 / macro-F1 数字，或「B1 显示系统在胎期失效」
- ❌「完整独立外部验证」
- ❌「22 叶→10 粗类」（上游文本差异 D3；实际 61 叶 / 33 叶）
