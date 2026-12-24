口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# Q1 段落级证据面定位 · A′ 升版（qwen4-max 12-24 复裁增量）— q1_evidence_closeout_v2（2026-12-24）

- 本件是 `KB_RULING_Q1Q3/q1_evidence_closeout.md`（qwen3.8-max 的 Q1=A「降级说明」版）的**升版**；
  前件只读留档、一字未改，仅作历史依据。
- 裁决来源：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` **§3**
  （PI 12-24 更正模型口径 → 用 **qwen4-max** 重裁；本节取代 §0–§2 的 qwen3.8-max 依据）。
- 回稿正文：`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` 正文 Q1
  （model=qwen4-max, provider=LLM_CHANNEL, thinking_budget=65536, 墙钟 160.1 s）。
- 数字源件（只读，逐字引）：`/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md`（下称 PARA_RETEST）、
  `/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md`（下称 EVIDCH_FIX）。
- 硬阻塞件：本目录 `DENOMINATOR_RECONCILIATION.md`（30/100 与 100/100 口径对账；本卡已落盘）。
- 性质：**文档升版件（零重算）**。未改 `kb/`、未改 repo 生产码、未改任何冻结件；未重算任何模型/统计；
  所有数字逐字引自既有报告与 qwen4-max 回稿。

---

## 0. 一句话结论

Q1 的对外定位从「**降级说明**」升为「**方法学发现**」（qwen4-max 裁定记作 **A′**）：
**这是一次预注册的证据支持性审计（Direct 0/100；来源侧上限 1/25 = 4.0%）**，结论是当前
「基因→细胞类型」粒度的注释主张在原始文献中普遍不存在直接支持段落。
该发现**进主线、进摘要**；该面板的对外表述仍为 **source traceability and literature navigation**
（来源追溯 / 文献导航），不得表述为对注释主张的语义支持或文献验证。

---

## 1. 定位改写（A′ 与 A 的差别，qwen4-max 原话要点）

| 项 | A（qwen3.8-max，前卡落地） | **A′（qwen4-max，本件落地）** |
|---|---|---|
| 定位性质 | 降级为「来源追溯与证据导航资源」的**说明/边界** | 把「**预注册的证据支持性审计（Direct 0/100；来源侧上限 1/25 = 4.0%）**」作为**方法学发现**写进主线与摘要 |
| 在论文中的位置 | 主线里以审计/边界结果出现 | **主线 + 摘要**（不仅是补充材料、也不只是限制脚注） |
| 面板命名 | source-traceability and evidence-navigation resource | 同左（仍**不得**称语义支持） |
| 新增强制项 | — | ① 新英文措辞（§2）；② 图注固定尾句（§2）；③ 必须披露数字清单（§3，M1–M12 落表）；④ **硬阻塞：30/100 与 100/100 分母对账**（§4）；⑤ 停止投入 + 禁 post-hoc 挑数红线（§5）；⑥ 反证条件三条（§6）；⑦ 接口须返回 `support_status` 五态（§7） |

qwen4-max 原判：「【裁定】选 A，但必须修正 A 的写法（记作 A′）。B、C 均不成立。」
其依据三条（逐条来源见 §8）：① 工程修复与支持性正交（空段落 2429→0、面板返回 100%，而 Direct 前后同为 0，
McNemar p=1）——「修复≠支持」本身就是可发表的方法学读数；② 上限诊断把归因钉死在来源侧
（11/25 结构性、39/70 = 55.7% 原文不提该基因）；③ 1 例 Direct（C-16）是**检索漏检**，必须同时披露，
否则「瓶颈不在检索」会被审稿人用 C-16 反打。

---

## 2. 可直接使用的英文措辞（qwen4-max 原句，逐字）

> EyeKB links every annotation to verbatim-locatable passages in a frozen corpus: in a pre-registered stratified audit, all 70 returned passages were traceable to the cited PMID, yet none satisfied our pre-specified criterion for direct support of the full annotation claim (0/100 requests; 30/100 returned no passage text). An upper-bound audit of the cited sources themselves recovered direct-support passages for only 1/25 sampled claims (4.0%, 95% CP 0.10–20.35%), locating the bottleneck in claim–evidence granularity rather than in retrieval; we therefore report this component as source traceability and literature navigation, and report the absence of direct support as an audit result.

**图注固定尾句（逐字，必须原样附在图注末尾）**：

> Locatability is not semantic support. Direct support: 0/100 (pre) and 0/100 (post); source-side ceiling 1/25 (4.0%).

用法纪律：原句**逐字使用**、不得改数字/区间/限定词；若期刊要求缩短，必须保留 0/100 与上限诊断
（1/25 = 4.0%），不得只留可定位性的数字。

---

## 3. 必须披露的数字（qwen4-max 清单，逐条落表 M1–M12，一个都不能省）

> qwen4-max 原话（逐字）：「**0/100（修复前）与 0/100（修复后）、McNemar p=1；五分类分布 0/5/21/0/74 → 0/3/45/0/52；70/70 逐字可定位；30/100 未返回段落文字；1/25 = 4.0%（95% CP 0.10–20.35%）；1/70 = 1.4%（CP 0.04–7.70%）；11/25 结构性缺失；39/70 = 55.7% 词边界不含基因；1 例 Direct 系检索漏检；注册表 189 行 / 4,690 citation、空 chunk 2,429→0；41/41 与 86/86 回归全等。**」

| # | 必须披露数字 | 口径 / 分母 | 源件锚（逐字） |
|---|---|---|---|
| M1 | Direct **0/100（修复前）** 与 **0/100（修复后）** | 端到端直接支持率，分母 = 100 个抽样单元（含无文字单元）；D-panel = v1.0 冻结 100 单元在 NEW 上逐位重放 | PARA_RETEST §3.2 表（v1.0 0/100；NEW 0/100）；`part2_dpanel/DPANEL_METRICS.json`（end_to_end_direct_support_rate 0/100 两臂） |
| M2 | **McNemar p=1** | 同一样本配对（H-panel 100 单元 × OLD/NEW 两臂），Direct 两臂均 0/100、both_not_direct=100 | PARA_RETEST §4.3「修复贡献」；`part3_hpanel/HPANEL_METRICS.json` `paired_direct_mcnemar_exact_p=1.0` |
| M3 | 五分类分布 **0/5/21/0/74 → 0/3/45/0/52** | Direct/Partial/Context only/Contradictory/Unverifiable；分母 100 单元（D-panel 同一批 100 单元，v1.0 → NEW） | PARA_RETEST §3.2 表「终判分布」；`DPANEL_METRICS.json` `verdict_distribution_v1/_new` |
| M4 | **70/70 逐字可定位** | v1.0 冻结读数：返回了段落文字的 70 个单元，全部可逐字定位回 `v3.1_2026-12` 同一 PMID | PARA_RETEST §3.1 表「可定位率」 |
| M5 | **30/100 未返回段落文字** | v1.0 冻结 100 单元；30 = 22 空 snippet + 8 无 citation（r=0）；逐条原因码见本目录 `30_ROWS_REASONCODES.tsv` + `DENOMINATOR_RECONCILIATION.md` | PARA_RETEST §3.1 表「空段落单元（/100）= 30（22 空 + 8 无 citation）」 |
| M6 | 上限诊断 **1/25 = 4.0%（95% CP 0.10–20.35）** | 预注册 n=25 子集（v1.0 的 70 个有段落文字单元分层抽）；目标总体 = 这 70 个单元 | PARA_RETEST §2.1 |
| M7 | 上限诊断 **1/70 = 1.4%（CP 0.04–7.70）** | 补充扫描其余 45 单元后合并 70 单元（**非预注册主指标**，灵敏度） | PARA_RETEST §2.2 |
| M8 | **11/25 结构性缺失** | Part 1 的 25 单元中 Unverifiable 11 例，全部 = 该 PMID 已入库 chunk 词边界字面命中数 = 0（结构性 B3） | PARA_RETEST §2.1 终判表 + 瓶颈表 |
| M9 | **39/70 = 55.7%** 词边界不含基因 | 70 单元里 11（Part 1）+ 28（补充扫描 45 单元里「原文不提该基因 → 结构性 B3」）= 39 | PARA_RETEST §0；PARA_RETEST §2.2（「其中 28 个原文不提该基因 → 结构性 B3」） |
| M10 | **1 例 Direct 系检索漏检** | C-16 = MUC4 / conjunctival epithelial cell / PMID 33865984：原文双评审一致 Direct，但 v1.0 返回段落为 Unverifiable（B1a）→ **检索漏检**，**不作当前返回通道的支持证据** | PARA_RETEST §2.1 末段 |
| M11 | 注册表 **189 行 / 4,690 citation**；**空 chunk 2,429 → 0** | v2 注册表（108 marker + 81 textbook）；空 chunk 计数另见 `DENOMINATOR_RECONCILIATION.md` §6 | EVIDCH_FIX §0 |
| M12 | 若提工程修复：回归 **41/41** 与 **86/86** | 41 golden 查询 top5 逐位一致；R4 86 条全等（默认臂逐位不变） | EVIDCH_FIX §0；`post/run_gates_POST.log:14`；PARA_RETEST §1（`OLD_REPRO_CHECK.json`） |

**并列为可披露的补充读数（非 qwen4 强制清单，引用时同样逐字、不得替代上表）**：

- 修后 H-panel 文字返回率 **100/100 = 100%**（CP [96.4%, 100%]）、H-panel 旧臂 **51/100 = 51.0%**
  （CP [40.8%, 61.1%]）；H-panel 修后段落可定位 100/100（空白归一化口径；raw 88/100）（PARA_RETEST §4.3、§6.6）。
- 面板（`explain_annotation` 108 条目逐个调）：换前 live v1 found 85 / citations 790 / **空 snippet 328** →
  换后 live v2 found **108** / citations **920** / **空 snippet 0**（EVIDCH_FIX §6 表）。
- D-panel 重放（同一 100 单元）：返回段落文字 **70 → 100**；空段落单元 30 → 0；空段落率 23.9%（22/92）→ 0（PARA_RETEST §3.1）。
- 修复回填逐字核验：基因索引分支 2,688 条回填 chunk 逐字等于语料原文 2,688/2,688（EVIDCH_FIX §3.3）。
- 披露纪律：写工程修复时只能写成「返回文字 / 可定位性修好」，**不得**写成 Direct 改善（修前修后同为 0/100）。

---

## 4. 硬阻塞：30/100 与 100/100 的分母对账（本卡已落盘）

qwen4-max 原话：「面板级已复测到 100% 文字返回、线上 108 条目空段落 0，但主抽样仍有 30/100 无段落文字。
这两个口径现在互相打脸。投稿前必须给出**分母定义表 + 30 例的失败原因码**……否则审稿人第一轮就会质疑全部读数。
这是本项必须先解决的硬阻塞（原句此处有强调词，按禁词扫描口径未照录；原文见 OUT_QWEN4MAX 正文 Q1）。

落盘件：本目录 `DENOMINATOR_RECONCILIATION.md`（三套分母定义表 + 30 例逐条原因码 30/30、0 unknown +
修前 70/100 → 修后 100/100 与面板 100% 的路径差异 + 一句可直接进 Methods 的话）；
逐条表：`30_ROWS_REASONCODES.tsv`（22 空 snippet + 8 无 citation）、`30_ROWS_EVIDENCE.tsv`、
核对读数：`DENOM_CHECK.json`。

---

## 5. 停止投入 · 红线 · future work

1. **停止**（qwen4-max 原话「还值不值得再花时间：停」）：来源侧上限 4% 决定了任何检索/粒度改造在主稿窗口内
   都不可能翻盘；当前可接受的动作是冻结现有审计结果并写入论文。
2. **红线（禁 post-hoc 挑数）**：C-16 的漏检可作为工程 issue 记录，
   **但禁止修完后重跑并替换主表数字**——那是 post-hoc 挑数。
3. **改小粒度然后再测 = future work**（新研究问题，单独预注册）：写清设计与预估成本即可——
   拆解后的表达级子主张、n≥100、同盲评 + 仲裁流程、预计 ≥1 周成本（qwen4-max 原话：「成本 ≥1 周」）。
   不得据此回填现有系统的定位。

---

## 6. 反证条件（qwen4-max 版，三条；只作未来工作门槛，不得写成当前结果）

1. **①** 新的预注册审计，对**拆解后的表达级子主张**，n≥100、同盲评 + 仲裁流程，Direct 的
   95% CP 下界 >10%，且来源侧上限 ≥50% → 可升级为「支持拆解后的子主张」，
   仍不得写 full-claim 级措辞（B01/B36/B37/B40 行）。
2. **②** 30/100 无文字被证明是**可修复工程缺陷且显著改变分母** → 允许**一次**预注册重跑；
   但因 4% 上限，预期不改变定位。
3. **③** 上限诊断本身被复核推翻（判据执行错误 / 仲裁偏倚）→ 本项全部读数作废，Q1 重裁。

---

## 7. 代价与接口后果（本卡不改码，只登记）

- 失去「语义支持」这一叙事卖点；系统贡献退回到「连接 + 审计 + 域闸」；主线多一项负性结果，
  需约 0.5–1 页 + 1 图解释判据与上限诊断设计（qwen4-max「代价」段）。
- **MCP 接口必须改**：`explain_annotation` 返回 **`support_status` 五态**
  （Direct / Partial / Context-only / Contradictory / Unverifiable）而非裸段落，默认不得暗示支持。
  → 已登记本目录 `FOLLOWUPS_REGISTER.md`（**本卡不执行**）。

---

## 8. 引数溯源（数字 / 判词 → 源件 → 节/表）

| 数字 / 判词 | 源件 | 定位 |
|---|---|---|
| A′ 裁定、英文原句、图注尾句、M1–M12 必须披露数字、停止投入、红线、反证条件、interface 五态 | `coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` | 正文 Q1 各段 |
| qwen4-max 复裁取代 qwen3.8-max；墙钟 160.1 s；Q1=A′ | `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | §3 表 Q1 行 |
| M1 Direct 0/100（修前/修后）；M3 五分类分布 0/5/21/0/74 → 0/3/45/0/52 | PARA_RETEST | §3.2 表；`part2_dpanel/DPANEL_METRICS.json` |
| M2 McNemar p=1 | PARA_RETEST | §4.3「修复贡献」；`part3_hpanel/HPANEL_METRICS.json` |
| M4 70/70 逐字可定位；M5 30/100 无段落文字（22 空 + 8 无 citation） | PARA_RETEST | §3.1 表 |
| M6 1/25 = 4.0%（CP 0.10–20.35）；M8 11/25 结构性；M10 C-16 | PARA_RETEST | §2.1 |
| M7 1/70 = 1.4%（CP 0.04–7.70）；M9 39/70 = 55.7% | PARA_RETEST | §2.2；§0 |
| M11 注册表 189 行 / 4,690 citation、空 chunk 2,429→0；M12 41/41、86/86 | EVIDCH_FIX | §0 |
| 面板 108 条目 空 snippet 328→0（found 85→108、citations 790→920） | EVIDCH_FIX | §6 真服务探针表 |
| H-panel 51/100→100/100、raw 88/100、CP [96.4%, 100%] | PARA_RETEST | §4.3、§6.6 |
| 30 例逐条原因码（22 R1_EMPTY_SNIPPET + 8 R2_NO_CITATION） | 本目录 | `30_ROWS_REASONCODES.tsv`、`DENOM_CHECK.json` |

---

## 9. 局限与如实登记

1. **文档升版件，零重算**：本卡只落 qwen4-max 的增量与数字对账（只读计数 + 逐条落表），未重跑任何评审/模型。
2. **qwen 是外部裁决意见**：A′ 由 qwen4-max 依送审材料（`PKG_KB_DECISIONS_20261224_v2.md`）判，不替代新的外审。
3. **前卡 A 版仍留档**：`KB_RULING_Q1Q3/q1_evidence_closeout.md` 未改；两版并列时以本件为准（DECISION_RECORD §3）。
4. **禁止字面复述禁写词**：本件按 `KB_RULING_Q1Q3/BANNED_PHRASES_v3.tsv` 行号 + 语义描述禁写项，
   逐字查禁用句请直接开该表。禁词扫描实测见本卡 `REPORT_KB_RULING_AMEND_20261224.md` §2。
5. **30/100 对账的证据边界**：原因码由 PARA_RETEST 冻结读数（`dpanel_units_new.tsv` / `scored_d.tsv`）与
   盘上 v1/v2 注册表只读计数得出；`v1_snippet` 为 NaN 的 22 例与 v1 注册表 chunk 长度 0 的 22 例一一对应，
   8 例 r=0 与 v1 注册表缺行一一对应（详见 `DENOMINATOR_RECONCILIATION.md` §2）。
6. **评审为 LLM 的局限随结论一起读**：PARA_RETEST §6.1 仍在（双评审一致率 NEW 59% / κ 0.231；双模型一致
   判 0 不能排除共同漏判；原文字面筛选天花板 1/25 约束漏判量级）。
