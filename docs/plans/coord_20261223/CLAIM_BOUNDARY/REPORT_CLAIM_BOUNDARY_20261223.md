口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-CLAIM-BOUNDARY】论文 claim 三栏表 v2 + 禁写词表 + 主表/图目录落位建议

卡 `t_0df9c6ee`（assignee AGENT_ROLE，2026-12-23）｜交付目录 `/mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY/`
上游（只读）：`coord_20261221/review_20261221/OUT_KB_STATUS_GUIDANCE_20261221.md`（gpt-6.3-REVIEWER_LLM 12-21 回稿，T5 三栏表）。
`coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md`（gpt-6.3-REVIEWER_LLM 12-23 回稿，§4.5 / §5.3 / §6.1 / 最终裁决清单）。
性质：**文档件，只读汇总；不改任何冻结件、不改数据、不发新数字。** 本文件出现的所有数字都能在下列「引数溯源」表里找到盘上出处，且与源件逐字一致。

---

## 0. 一句话结论

1. **三栏表 = `CLAIMS_v2.tsv`**：54 条（可写 12 / 需限定 27 / 不能写 15），每条带证据锚（哪份报告/哪张表/哪一节）、可引用英文措辞、以及「为什么只能这么写」的边界注。
2. **禁写词表 = `BANNED_PHRASES.tsv`**：51 条（BANNED 33 / QUALIFY 18；英文 29 / 中文 22），每条可 grep（literal 或 regex），配「允许的替代表述」；配扫描器 `scripts/02_scan_banned.py`（实测：含禁写词的草稿 rc=1 并逐条给替代，干净草稿 rc=0）。
3. **主表/图目录落位**（照 REVIEWER_LLM §5.1 原表）：主结果表 = A4 原冻结三臂；主文敏感性分析 = `EVAL_MAPPING_v1` 导致的比较反转；主文探索性结果/讨论 = CN-v4 映射依赖与跨域副作用；补充材料 = CN-v4 全部逐卷逐簇逐细胞配对结果与 R1/R2 并列表；数据与代码可用性 = CN-v4 不可变候选件及其真实版本身份（sha256 `5545ae1c…`）。**不要把 CN-v4 作为冻结主表第四个同等地位的正式验证臂。**
4. **最能经受审稿的主张（两份回稿原文，见 §4）**：不是某个准确率，而是「能把知识资源、预测输出、规范本体、评价关系和文献来源做可审计连接的单细胞注释系统」 + 一条方法学贡献（评价映射政策可以改变方法相对排名；参考粒度变化可以改变本体评分而不等同于相应粒度的生物学识别能力提高）。
5. **承重红线**：默认 KB 的比较优势、文献对注释主张的直接支持能力、CN-v4 的普遍性能提升 —— 三者目前**都没有得到充分证明**（REVIEWER_LLM 12-23 末段原句）。不得写成主要结论。

---

## 1. 三栏表（摘要；全量在 `CLAIMS_v2.tsv`）

列：`claim_id · topic · verdict · claim_zh · evidence_anchor · english_wording · boundary_note`

### 1.1 可写（12 条，摘要）

| id | 主张 | 证据锚 |
|---|---|---|
| C01 | A4 冻结三臂簇级宽口径：KB 38.89%（7/18）/ CN-v2 77.78%（14/18）/ 基线 27.78%（5/18），N=18 簇 | `coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md` §1 |
| C09 | A4 原冻结三臂保留原独立外部评价身份 | `OUT_CNV4_RULING_20261223.md` §6.1 |
| C10 | A4 外部身份未消失，但对后续版本的独立检验资格已被消耗 | 同上 §6.1 + 最终裁决清单 |
| C13 | `EVAL_MAPPING_v1` = 评测体系修订，post-hoc、单列 | `evalmap_land/REPORT_EVALMAP_LAND_20261222.md` §5 |
| C16 | 方法学发现：映射政策足以反转 KB 与简单基线的相对排名（簇级 +11.11 pp → −5.56 pp；细胞级 +20.48 → −7.46） | `OUT_CNV4_RULING` §T3 第一件；`REPORT_EVALMAP_LAND` §4 |
| C21 | 94.44% 是外审判定的算术错，不复述 | `REPORT_EVALMAP_LAND` §4 末 |
| C22 | CN-v4 定位 = 探索性参考粒度与评价敏感性实验 | `OUT_CNV4_RULING` §T5 |
| C23 | REVIEWER_LLM §5.3 结果段可直接采用（英文措辞见 TSV；必留 R1/R2 并列与 11/28 下降） | `OUT_CNV4_RULING` §5.3 |
| C28 | 映射敏感性大于净收益：Δ=24,237 细胞 ≈1.60 pp ≈ 3× R2 净收益 | `OUT_CNV4_RULING` §2.1 |
| C35 | 段落证据可写句：70/70 逐字可定位；按预定义判据未观察到直接支持（Direct 0/70） | `OUT_CNV4_RULING` §4.5；`PARA_EVIDENCE_AUDIT_M1_20261221/metrics.json` |
| C36 | 另 30/100 请求未返回段落文字；可定位性 ≠ 语义支持性 | 同上 §4.5 |

### 1.2 需限定（27 条，按其限定语归类）

| 限定语（必须出现） | 涉及条目 |
|---|---|
| 细胞级是附注、细胞不是独立重复；最小报告单位是簇 | C02、C46、C27 |
| 严格口径必须带机器可读定义名（`strict_exact_only_v1` / `strict_same_plus_pred_ancestor_v1`）；三处历史「严」定义不同 | C03、C43 |
| abstain/unmappable 留分母，不做排除法 | C04、C17 |
| C1/C2 是预定义可比性规则，不是已验证适用域预测器；KB/基线臂 NOT_APPLICABLE（不是「通过闸」） | C05 |
| A4 = 1 研究 3 供者 | C11 |
| post-hoc 单列、`is_main_track=NO`、不构成修订版的独立外部验证 | C13、C17、C25 |
| 仅限该研究（CN-v2 点估计最高） | C18 |
| `EVAL_MAPPING_v1`（评测侧）与 CN-v4 R1/R2（预测侧）是两次不同干预；二者组合未算过 | C19 |
| CN-v4 不是「只改粒度的干净实验」：分支参考细胞 1,500→5,671、占比 6.56%→20.97% | C24 |
| R1/R2 必须并列；A4 上 CN-v4 是开发性事后读数 | C25、C32 |
| 「8 卷 150 簇」实为 **7 个人卷 150 簇**（第 8 卷 CX17 小鼠未被 tree 臂评分）；7/7 重放是「逐簇判分载荷一致（唯一差异是墙钟列 seconds）」 | C26、C45 |
| 28 卷细胞级方向依赖映射读法；11/28 卷宽降、3/28 卷严降 | C27、C29 |
| 非眼表暴露 45,257 细胞须拆开（37,743 原已 off-branch；7,514 原判宽对） | C29 |
| 161/161 PASS 只限已注册项；25/105 注册缺失；617/617 可反查 ≠ Direct 改善；P-2 提基因率是检索过程指标 | C39、C40、C41 |
| 5.1% 是双侧 Clopper–Pearson 上端（单侧 4.19%）且分层加权抽样下非设计型区间 | C38 |
| `is_a` ≤2 跳须披露 + 并列 0/1/2 跳敏感性表 | C44 |
| 8 卷 / 28 卷 / A4 重叠，不得相加成独立证据量 | C48 |
| 跨研究转移 92.86%/89.59% 限七叶粗粒度空间与同一对研究 | C51、C52 |
| 940 条 findings=0 参照物是新基线；onfibro 4 簇 top-1 改变 | C53 |
| 留一供者三折 91.19/92.98/93.21%，极差 **2.02 pp**（不是 ≤1.67 pp） | C54 |
| 17 marker 库/默认 10；256,495 块/3,931 篇须区分口径 | C49 |

### 1.3 不能写（15 条，摘要）

| id | 不能写 | 依据 |
|---|---|---|
| C06 | 把 CN-v3 诊断臂（72.22%）当准确率或第四臂写进主表 | A4 表 §4b；R21 §5.3 |
| C07 | 「EyeKB 外部准确率为 70%」（GSE142449） | R21 §5.3 |
| C08 | 「默认 KB 注释器稳健优于简单 marker 重叠基线」作主要结论 | R23 §T3 Go/No-Go；EVALCALIB §6 |
| C12 | 把 A4 的 3 供者当 3 个独立外部研究 / 「多中心外部验证」 | R23 §6.1 |
| C14 | 把 `EVAL_MAPPING_v1` 称作 errata / bug fix / 「修复」 | EV §5；R23 §2.1 |
| C15 | 「修复后 KB 准确率提高至 50%」「泛化性能提高 11.11 pp」「重新对齐 CL 后模型识别了更多细胞」 | EV §5 |
| C20 | 「没有训练模型所以不存在调参或数据泄漏」 | CN-v4 §7；EV §5 |
| C30 | CN-v4 普遍增益 / 跨域无退化 / 三个亚型已独立验证 | R23 §T1 限定句 |
| C31 | 把 CN-v4 登记正式 ALT 或作第四个同等地位验证臂 | R23 §T1(a)、§5.1 |
| C33 | 「C1/C2/C3 通过证明角膜亚型生物学正确或域外安全」 | R23 §T1(3) |
| C34 | 把「宽口径上限 15/18（或 16/18）」写成已成立的数学上限/独立预注册预测 | R23 §5.2 |
| C37 | evidence-backed annotation / 已验证的文献支持注释 / 引用正确率 100% / 证据链正确率 100% / 文献证明了系统给出的 marker 注释 | R23 §4.5；R21 §1.1 |
| C50 | 「首个」「唯一」「SOTA」「全面优于现有方法」「已验证跨组织泛化/临床有效性」 | R21 §5.1 |
| C47 | 用「0 损 1 益」推出非劣效 / 总体无退化 | R23 §5.4 ① |
| C42/C52 | 「真实生物学准确率」；「两次独立研究复现均成功」 | R23 §6.1；R21 §5.1 |

---

## 2. 禁写词表与机器可扫（`BANNED_PHRASES.tsv`）

列：`phrase_id · verdict · lang · pattern · match(literal|regex) · reason · allowed_alternative · anchor`

- **BANNED 33 条**：命中即必须改。英文例：`evidence-backed annotation`、`citation accuracy of 100%`、`100% evidence-chain accuracy`、`true biological accuracy`、`errata`、`bug fix`、`universally improved`、`no degradation across domains`、`independently validated subtypes`、`state-of-the-art`、`first and only`、`CN-v4 is registered as an alternative reference tree`。中文例：`修复后准确率提高`、`泛化性能提高`、`重新对齐 CL 后模型识别了更多细胞`、`28 卷回归不降证明普适`、`没有训练模型所以不存在调参`、`已证明解释真实可靠`、`引用正确率 100%`、`证据链正确率 100%`、`已证明跨研究`、`首个`/`唯一`、`非劣效`、`独立外部验证达到`、`跨组织泛化已验证`。
- **QUALIFY 18 条**：允许出现，但**必须**同时带限定语（如 `strict accuracy` 必须写明 `strict_exact_only_v1` 或 `strict_same_plus_pred_ancestor_v1`；`8 volumes, 150 clusters` 必须写 7 个人卷；`83.33%` 必须标 R2 事后读数；`5.1%` 必须标双侧与抽样设计）。
- **扫描器**：`/usr/bin/python3 scripts/02_scan_banned.py <file-or-dir> [--exclude RE] [--json]`
  - rc=0 = 无 BANNED；rc=1 = 有 BANNED（逐条打印 `→ 替代`）；QUALIFY 只提示、不影响 rc。
  - **用法纪律**：只扫**待投稿稿/草稿**；凡「复述禁写词」的文档（本报告、REVIEWER_LLM 回稿）必然命中 —— 实测 `OUT_CNV4_RULING_20261223.md` 命中 BANNED 8 / QUALIFY 21，是引用而非违规，扫这类文件时加 `--exclude`。表格 `.tsv` 与脚本自身永远跳过。
  - 实测留痕：含 `evidence-backed annotation` + `100% citation accuracy` 的草稿 → `BANNED_hits=2  QUALIFY_hits=2  rc=1`；干净草稿 → `BANNED_hits=0  rc=0`。

---

## 3. 主表 / 图目录落位建议（照 REVIEWER_LLM §5.1 原表）

| 位置 | 内容 | 对应产物 / 锚 |
|---|---|---|
| **主结果表** | A4 原冻结三臂结果（KB 38.89% / CN-v2 77.78% / 基线 27.78%，簇级宽口径；细胞级作附注） | `P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.{md,tsv}`；`lineage.{svg,png,pdf}` |
| **主文敏感性分析** | `EVAL_MAPPING_v1` 导致的比较结果变化（簇级 +11.11 pp → −5.56 pp；细胞级 +20.48 → −7.46 pp） | `evalmap_land/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv`（`is_main_track=NO`）；`06_GUARD_HOP_CHECK_V1.tsv` |
| **主文探索性结果 / 讨论** | CN-v4 的映射依赖性及跨域副作用（R1/R2 并列、24,237 细胞敏感性、11/28 卷净降、45,257 非眼表暴露） | `CN_V4_CANDIDATE_ARCHIVE_20261223/tables/T04–T10` |
| **补充材料** | CN-v4 全部逐卷、逐簇、逐细胞配对结果及 R1/R2 并列表 | 同上 `T05/T06/T07/T08/T10`；`EVALCALIB/tables/04`,`05` |
| **数据与代码可用性** | CN-v4 不可变候选件及其真实版本身份（`cn_ref_v4.h5ad` sha256 `5545ae1c9660cb7ccd10e41fbf78ee32bbc971e6c5c980fd13916f0e299faea3`；`MANIFEST.sha256` + `ARCHIVE_FREEZE.sha256`） | `CN_V4_CANDIDATE_ARCHIVE_20261223/` |
| （不进主表） | CN-v3 诊断臂、GSE142449 域外 70.0% 只能进补充材料/域外分析表 | R21 §5.3、§3.3 |

**图目录建议**（按上面 5 个位置排）：
- 主图——Fig1 决策数据流图（输入→输入构建→路由→实际决策模块→是否用树/证据→输出字段→评分单位→release identity，R21 §1.2 要求）；Fig2 冻结三臂主结果（簇级，五类分解 stacked）；Fig3 闸状态与域外落位（COMPATIBLE / OUT_OF_DOMAIN / UNASSESSABLE 三状态，含 GSE142449 域外单列）。
- 主文敏感性图——Fig4 映射敏感性：同一批预测在两套评测映射下的排名反转（A4 簇级/细胞级 dumbbell）+ EVAL_MAPPING_v1 前后对比。
- 主文探索性图——Fig5 CN-v4：R1/R2 双读法并列 + 28 卷逐卷 Δ 分布（标出 11/28 净降）+ 叶跃迁暴露量。
- 补充材料图——逐卷逐簇配对、0/1/2 跳敏感性、非眼表暴露拆分（37,743 旧错 vs 7,514 原对）。
- 数据可得性——候选件归档身份框图（版本 sha 链）。

---

## 4. 两份回稿的「最能经受审稿的主张」原文引用（定标题/摘要用）

**REVIEWER_LLM 12-23 末段（原文）**：

> **最后的论文定位判断：** EyeKB 目前最能经受审稿的主张，仍然是一个能够将知识资源、预测输出、规范本体、评价关系和文献来源进行可审计连接的单细胞注释系统。现在又多了一项值得认真发展的方法学贡献：你们已经用实际数据展示，评价映射政策可以改变方法的相对排名，参考粒度变化可以改变本体评分而不等同于相应粒度的生物学识别能力提高。
>
> 相反，默认 KB 的比较优势、文献对注释主张的直接支持能力，以及 CN-v4 的普遍性能提升，三者目前都没有得到充分证明。下一阶段应该优先解决这三个主张的证据边界，而不是继续增加系统容量。

**REVIEWER_LLM 12-21 §1.1（原文）**：

> 如果只能保留一项资产，我会保留：**具有稳定知识身份、明确证据出处、确定性决策路径和逐条回放能力的注释系统。**

> 最硬的资产是可追溯、可回放、可进行逐簇变更归因的知识驱动注释系统，而不是某个超过 90% 的准确率。

**REVIEWER_LLM 12-21 末段（中心科学问题，原文）**：

> **如何使眼科单细胞注释不仅返回一个细胞类型候选，而且明确其知识依据、支持证据、适用范围、未决原因及可复现的版本身份？**

（其四项相互独立的贡献：①注释有效性=与作者级标签的一致性；②证据有效性=返回段落对具体主张的支持程度；③决策边界=适用性筛查与弃权协议的行为；④版本可靠性=知识更新前后的身份管理、回放与影响归因。REVIEWER_LLM 判：第四项目前最成熟，第一项有有限但不完整的证据，第二项最缺实验，第三项有设计基础但尚未证明风险收益。）

**REVIEWER_LLM 12-21 §5.2（可直接引用的主结果句，补清分母后）**：

> 在满足预先规定的计数谱可比性条件的两项人视网膜研究之间，系统完成了双向跨研究标签转移。正向转移在规定的七叶粗粒度标签空间中获得 92.86%（780/840）的一致率，反向转移获得 89.59%（809/903）的一致率。上述结果限于对应参考、可评估标签空间及研究组合，不代表全部生产参考树或全部眼部组织的性能。

**REVIEWER_LLM 12-21 §1.1 四条区分（摘要段的「不要混淆」清单，原文）**：

> 可重放，不代表预测正确；有 PMID，不代表文献支持该主张；回归不下降，不代表独立泛化能力提高；相对于新基线 findings=0，不代表相对于旧生产版本完全没有语义变化。

---

## 5. 送审前必须改掉的数字（REVIEWER_LLM 12-21 §1.3 点名，本表已登记为边界注）

| 现写 | REVIEWER_LLM 核查意见 | 本表落位 |
|---|---|---|
| 留一供者摆动 ≤1.67 pp | 若指极差 = 93.21−91.19 = **2.02 pp**；若指偏离中心值需给定义 | C54 |
| 发育轴排除 19.69% | 50,411/256,495 = **19.65%**；807/3,931 = 20.53%；换分母须注明 | 引数规则：必须写分母 |
| 三大生产树跨研究臂全被闸拦 | 失败的是 RET-v1 两臂 + ON-v3 一臂；RPE-v7 是历史暴露 | C05（两种失败原因不得合并） |
| 940 条 findings=0 | 参照物是新基线 | C53 |
| onfibro 激活后 0 判定翻面 | 同时 4 簇 top-1 改变 | C53 |

---

## 6. 引数溯源（每个数字/判词 → 源件 → 节/表）

| 数字 / 判词 | 源件 | 定位 |
|---|---|---|
| 38.89 / 77.78 / 27.78；34.55 / 85.64 / 14.07；61.11 / 88.89 / 50.0 覆盖；abstain 3 / unmappable 4 | `coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md` | §1 表 + 同目录 `MAIN_RESULT_TABLE.tsv` |
| C1 0.924 / C2 0.038 / C3 0.828；CN-v3 OUT_OF_DOMAIN 0.837 / 0.712 / 0.155 | 同上 | §2 闸状态表 |
| 18 簇 / 22,042 细胞 / 3 供者 | 同上 | §0 N 与分母、§3 盲件 3/3 供者 |
| 50.00 / 55.56 / 69.98 / 77.44；CN-v2 不变 77.78 / 85.64；+11.11→−5.56、+20.48→−7.46 | `coord_20261222/evalmap_land/REPORT_EVALMAP_LAND_20261222.md` + `05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv` | §4 表；R23 §T3 第一件表 |
| 91 候选行 / 79-7-5 / 88 一致 / κ 0.8607 / unresolved 0 | 同上 | §1–§2 |
| CN-v4 22 叶 / 27,040 细胞 / 45 供者；19→22 叶；1,500→5,671；6.56%→20.97% | `CN_V4_CANDIDATE_ARCHIVE_20261223/REPORT_CN_V4_DEV_20261222.md` §0/§1；R23 §T1(2) | — |
| A4 上 CN-v4 12/18（R1）、15/18（R2）；CN-v2 14/18 | CN-v4 报告 §4 表；R23 §2.1 固定呈现表 | — |
| 8 卷/7 个人卷 150 簇：54→55（R2）、54（R1）；0 损 1 益 | CN-v4 报告 §5；`EVALCALIB/REPORT_EVALCALIB_20261223.md` §5 | — |
| 28 卷 1,511,831 细胞：R1 29.29（−16,126）、R2 30.89（+8,111）；11/28 宽降、3/28 严降 | CN-v4 报告 §6 表；EVALCALIB §4 | — |
| Δ 24,237 细胞 ≈1.60 pp ≈ 3× | R23 §2.1 | — |
| 非眼表 16/19 卷、45,257 细胞；37,743 / 7,514 / 1,923 / 5,684 | CN-v4 报告 §6 末 + `T10` + `work/reg28_newcorneal_breakdown.json` | — |
| CN-v4 归档 sha `5545ae1c…`（`cn_ref_v4.h5ad`） | 本目录 `sha256sum` 实测；`CN_V4_CANDIDATE_ARCHIVE_20261223/MANIFEST.sha256` | 见 §7 实测命令 |
| Direct 0/70；70/70 可定位；30/100 无文字 | `coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221/metrics.json`；R23 §4.5 | — |
| 5.1%（双侧）/ 4.19%（单侧）；617/617；25/105；107/406；161/161；提基因率 3.2→17.0 | R23 §4.1/§4.4；`evidence_channel_gap_20261221/REPORT_EVIDENCE_CHANNEL_GAP_20261221.md` G-1/G-2/G-3 | — |
| 17 库 / 10 默认；256,495 块 / 3,931 篇；92.86%(780/840) / 89.59%(809/903)；留一供者 91.19/92.98/93.21；GATE153 143/142/139/138；GATE82 59/82×4 | `coord_20261221/review_20261221/OUT_KB_STATUS_GUIDANCE_20261221.md` §5.1/§5.2/§1.3 | — |
| 三处「严」定义；原子六分类；8-元组矩阵；`EVAL_MAPPING_v1` × CN-v4 组合缺口；7 / 25 / 5 / 5 行分布 | `coord_20261223/EVALCALIB/REPORT_EVALCALIB_20261223.md` §1–§2；`02_ATOMIC_RELATION_TAXONOMY_v1.md` | — |
| 「8 卷面 185 簇 = 7 人卷 150 簇 + CX17 35 簇」对外措辞 | `coord_20261223/EVALCALIB/05_VOL8_PROVENANCE.md` §4 | — |

---

## 7. 交付文件清单与复算入口

| 文件 | 内容 |
|---|---|
| `CLAIMS_v2.tsv` | 三栏表 54 条（7 列：claim_id / topic / verdict / claim_zh / evidence_anchor / english_wording / boundary_note） |
| `BANNED_PHRASES.tsv` | 禁写词表 51 条（8 列：phrase_id / verdict / lang / pattern / match / reason / allowed_alternative / anchor） |
| `REPORT_CLAIM_BOUNDARY_20261223.md` | 本报告 |
| `scripts/01_build_tables.py` | 生成两张 TSV 的唯一入口（内容即源头；幂等；断言 id 唯一、无 tab/换行） |
| `scripts/02_scan_banned.py` | 机器可扫器（literal/regex，英文不区分大小写；rc=0/1） |
| `scripts/03_make_manifest.py` | 生成 `MANIFEST.sha256`（排除自身与运行期件） |
| `MANIFEST.sha256` | 本目录全量产物的 sha256 |

复算入口（全部幂等、只读上游）：

```bash
cd /mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY
/usr/bin/python3 scripts/01_build_tables.py            # 重建两张 TSV（打印行数与三栏分布）
/usr/bin/python3 scripts/02_scan_banned.py <草稿.md>    # 扫草稿；rc=0 干净 / rc=1 有 BANNED
/usr/bin/python3 scripts/03_make_manifest.py           # 最后生成 MANIFEST
sha256sum -c MANIFEST.sha256                           # cwd 必须在本目录
```

上游只读性核验（本次实测）：`sha256sum /mnt/D/EyeKB/plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/cn_ref_v4.h5ad`
→ `5545ae1c9660cb7ccd10e41fbf78ee32bbc971e6c5c980fd13916f0e299faea3`（与归档 MANIFEST 一致）。

---

## 8. 边界与限制（如实登记）

1. **只读汇总件**：本卡未改任何冻结件、未改数据、未发新数字；所有数字逐字来自上游文档。若上游改版，本表须随之重生成（改 `01_build_tables.py` 的文案行，再跑 01→03）。
2. **证据锚是文档级定位（文件 + 节/表），不是行号级**：上游 `.md` 的节标题与表名稳定，行号会随修订漂移，故未写行号；TSV/表格类锚已给文件名（可直接打开核对）。
3. **禁写词扫描是字面/正则匹配，不做语义判断**：①命中 = 需复核，不等于稿件一定错；②复述禁写词的文档（本报告、REVIEWER_LLM 回稿）必然命中，需 `--exclude`；③同义改写（如 "literature-supported annotation"）需要补 pattern 才能命中 —— 发现漏网请往 `BANNED_PHRASES.tsv` 加行（改 `01_build_tables.py` 的 `bad(...)` 再重生成）。
4. **`QUALIFY` 的限定语检查是提示性**：扫描器只报「出现了需限定的词」，**不自动判定限定语是否已同句出现**；最终判定仍由人/终审模型做。
5. **未做人类外部审读**：本表是把两份 REVIEWER_LLM 回稿汇总成可执行清单，不是新的外审；两份回稿本身也声明「依据送审材料，不视为已独立查验仓库、数据文件及所列 PMID」。
6. **两处「材料不足，不判」的上游判断原样保留**：3 个新叶是否均无更精确的规范 CL 对应物（R23 §2.2）；七维独立性检查的具体内容未展示（R23 §6.1）。本表不替它们做判断。
7. **CN-v4 归档身份**：归档已存在（sha 已核），`R1/R2 独立映射件` 盘上原本不存在、已登记为缺口（`DECISION_RECORD_20261223_REVIEWER_LLM.md` §三）；本表不补造。
