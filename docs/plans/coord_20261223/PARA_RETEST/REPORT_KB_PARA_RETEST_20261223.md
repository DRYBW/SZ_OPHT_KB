口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-PARA-RETEST】段落证据：来源支持性上限诊断 + D-panel 回归 + H-panel 独立复测 — 报告（2026-12-23，卡 t_7bbff3d6）

BRIEF：`plans/coord_20261223/BRIEF_KB_PARA_RETEST_20261223.md`（REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` §4.2–4.5，T3 第二件 / 第 3 周复测；PI 12-23「okokok」放行）
冻结协议：`PROTOCOL_PARA_RETEST_v1.0.md`（评审前冻结，`FREEZE_PRE_REVIEW.sha256`）
本报告目录：`/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/`（`work/` 脚本，`part1_ceiling/`、`part2_dpanel/`、`part3_hpanel/` 读数）

## 0. 一句话结论

**P-3/P-1 的工程修复在段落返回通道上验证通过：「文字返回」修好了（H-panel 文字返回率 51% → 100%；H-panel 返回 citation 中段落为空 19/70 = 27.1% → 0/100；D-panel 空段落率 23.9% → 0）；P-2 只在检索过程指标上有描述性读数（不进主指标，见 §3.3）。
但「段落直接支持注释主张」在独立复测里仍然是 0/100（端到端直接支持率 0%，双侧 95% CP 上端 3.6%），
与修复前同一样本的 0/100 完全相同（修复前后配对，McNemar p=1）。**
上限诊断解释了为什么：在预注册的 25 单元原文全 text 检查里，**只有 1/25（4.0%，CP 95% [0.10%, 20.35%]）
的论文原文存在满足 Direct 判据的段落**（全 70 单元补充扫描 1/70 = 1.4%，CP [0.04%, 7.70%]）；
多数来源只有 expression-only / 主题相关 / 或在已入库 chunk 的词边界字面口径下不提该基因（39/70 = 55.7%）。
⇒ **主要瓶颈在来源支持性上限（主张粒度 / 证据链接关系），而非检索**（检索遗漏仍有 1/25 例：C-16）；按 REVIEWER_LLM §4.5，
当前可写的表述不变（见 §5），**仍不能**写 evidence-backed annotation / 已验证的文献支持注释。
按 BRIEF 边界：Direct≈0 ⇒ 照实落卡；**按 REVIEWER_LLM §4.5 / T4 的 No-Go 语义，建议把该证据面的对外定位降级为
「来源追溯与证据导航资源」**（定位拍板属协调者 / PI；本卡只给读数与判据）。

---

## 1. 版本身份、冻结与复算锚（§0 的 OLD/NEW 两臂）

| 组件 | OLD（冻结旧版 = v1.0 审计所测） | NEW（P-3/P-1/P-2 上线后 = repo `edd9582` / 线上） |
|---|---|---|
| `eyekb_core.py` | `21418c65…`（= v1.0 协议身份） | `35213e4b…` |
| `LINK_REGISTRY` | `v1.jsonl` `184f2dee…`（线上 v1，2026-10-21） | `v2.jsonl` `d6b25bad…` |
| `GENE_PAPER_INDEX_v1.tsv` | 换前件 `e5b04b94…` | 重建件 `c83bb06d…` |
| DB pointer | `d904099c…`（default = `v3.1_2026-12`，256,495 chunks） | 同左（逐字节相同） |

- **OLD 臂 = `PARA_RETEST/frozen_old/` 独立树**（旧 core + 旧 gene index + 线上 v1 注册表；其余 kb 资源只读软链）。
  **冻结验证**：用 frozen_old 树对 v1.0 的 86 个取样框条目重跑 `explain_annotation`，与 v1.0 冻结件
  `evidence_explain_annotation.json` 逐条比对 **86/86 无差异**（found / 返回 citation 数 / pmid 序列 / snippet 长度；
  `OLD_REPRO_CHECK.json`）。
- NEW 臂 = 线上 `/mnt/D/EyeKB`（与 repo `edd9582` 逐字节同）。主指标全部走**默认路径**
  （`explain_annotation`、`search_literature(gene=None)`）；P-2 的 `gene` 参数只作描述性单列（§3.5）。
- 未改 v1.0 冻结件、未改 `kb/` 与服务面。

## 2. Part 1 — 来源支持性上限诊断（REVIEWER_LLM §4.2）

**设计**：从 v1.0 的 70 个「有段落文字」单元按 tissue 分层抽 n=25（每非空层 1 + 余按最大余额，
seed 20261223；9 层：retina 9、其余 8 层各 2）。**不看当前返回段落**：取该 citation 的 PMID 在
`v3.1_2026-12` 的**全部 chunk**，机械筛出含该主张基因（词边界）的 chunk 作为候选（Direct 判据要求基因被点名；
不做同义词扩展 → 局限见 §6），用新冻结 `PROMPT_CEILING_v1.0.txt`（同 v1.0 五级 rubric + scope）双模型盲评 +
第三方裁决。

### 2.1 终判与三瓶颈（n=25）

| 终判 | n |
|---|---:|
| Direct | **1** |
| Partial | 8 |
| Context only | 4 |
| Contradictory | 1 |
| Unverifiable | 11（全部 = 该 PMID 已入库 chunk 的词边界字面命中数 = 0，结构性 B3） |

| 瓶颈类 | 定义 | n |
|---|---|---:|
| B1a 原文有 Direct、检索没检出 | 终判 Direct 且 v1.0 终判 ≠ Direct | **1** |
| B1b 原文有 Direct 且已检出 | 终判 Direct 且 v1.0 终判 = Direct | 0 |
| B2 原文只有 expression-only / 部分支持 | Partial | 8（其中 scope=expression_only 5） |
| B2c 原文只有 context | Context only | 4 |
| B3 主张与文献缺乏对应 | Unverifiable / Contradictory（含 11 个结构性：已入库 chunk 词边界字面不含该基因） | 12 |

**检索天花板估计**：`P(原文存在满足 Direct 的段落)` = **1/25 = 4.0%**（双侧 95% CP [0.10%, 20.35%]）。
目标总体 = **v1.0 抽样中 70 个「返回了段落文字」的单元**（条件于 v1.0 返回了文字，不是全部请求的端到端上限）。
加权仅示意：沿用 v1 单元设计权重 3.9%；把子集在 tissue 层内的二次抽样概率乘进去的两阶段权重 3.2%
（n=25 下两者都非设计型估计，主估计用未加权的 1/25）。唯一一条：**C-16（MUC4 / conjunctival epithelial cell / PMID 33865984）**，
双评审一致 Direct（scope = specific_discrimination），但**v1.0 返回段落是 Unverifiable** ⇒ 属 B1a「原文有、检索没检出」。
⇒ 即使检索完美，端到端直接支持率的上限也只有这量级（4%，区间很宽）。

### 2.2 补充扫描（**非预注册主指标**，仅校准/灵敏度）：其余 45 个「有段落文字」单元
同一规则扫完 70 个单元里剩下的 45 个（其中 28 个原文不提该基因 → 结构性 B3；17 个送评审）：
**0 Direct**、16 Partial、1 Context only、28 Unverifiable。合并 70：**Direct 1/70 = 1.4%**
（双侧 95% CP [0.04%, 7.70%]，加权 1.25%）⇒ 主指标 4.0% 的读法被拉低到 ~1.4%，天花板仍然极低。

## 3. Part 2 — D-panel（v1.0 的 100 个单元在新版上逐位重放）

**口径说明（请求级 vs 段落单元级）**：本节 BRIEF 所说的「100 个请求」= v1.0 冻结抽样清单的 100 个单元
（单元 = (主张, 返回段落位次)；v1.0 协议定义的抽样单元）。**返回预算固定 top_k=5**（v1.0 冻结，同口径），
**逐段落判定**（每个单元只看它在位次 r 的那一段），不做「同主张多段落取至少一个 Direct」的 OR 聚合；
本报告所有「/100」分母都是这 100 个抽样单元（同一清单、同一权重族）。

### 3.1 机械读数（逐项对照，分子/分母写清）

| 项 | v1.0 冻结读数 | NEW（P-3/P-1/P-2） |
|---|---|---|
| `explain_annotation` found（/100 单元） | 92 | **100**（+8，P-3 补条目） |
| 返回 citation（/100） | 92 | **100** |
| 返回段落文字（非空 snippet）（/100） | 70 | **100** |
| **空段落率**（空 snippet / 返回 citation） | **22/92 = 23.9%**（加权 29.96%：按 v1 权重对 r≥1 的 92 个 citation 单元比值估计，分母 = Σw 这 92 个） | **0/100 = 0%** |
| 空段落单元（/100） | 30（22 空 + 8 无 citation） | 0 |
| 同位次 pmid 与 v1.0 相同 / 变了（r≥1 的 92 个） | — | 49 / **43**（注册表扩了，同一位次的引文换人） |
| 可定位率（返回文字逐字定位回 v3.1 同 PMID） | 70/70 = 100% | 100/100 = 100%（空白归一化口径；raw 87/100，见 §6） |

### 3.2 判读与端到端直接支持率（同一冻结 prompt，双评审 + 裁决）

| 指标 | v1.0（冻结读数） | NEW | 说明 |
|---|---|---|---|
| **端到端直接支持率** = Direct / 全部 100 | **0/100 = 0%**（CP 上端 3.6%） | **0/100 = 0%**（CP 上端 3.6%） | 分母 100（含无文字） |
| 条件直接支持率 = Direct / 有段落文字 | 0/70 = 0%（上端 5.1%） | 0/100 = 0% | 分母 100（新版全有文字） |
| 矛盾证据率 | 0/100 | 0/100 | — |
| 终判分布（Direct/Partial/Context/Contradictory/Unverifiable） | 0 / 5 / 21 / 0 / 74 | **0 / 3 / 45 / 0 / 52** | 37 个单元终判变了 |
| 双评审原始一致 / κ / 裁决率 | 82% / 0.468 / 19% | 69% / 0.394 / 33% | 新版更多单元落在 Context↔Unverifiable 边界 |

**37 个终判变化的构成**（v1.0 → NEW）：Unverifiable→Context only 27、Context only→Unverifiable 6、
Unverifiable→Partial 1、Partial→Context only 3、Unverifiable→Unverifiable 46、Context only→Context only 15、Partial→Partial 2。
- 原来 22 个空段落单元：NEW 判为 Unverifiable 20、Context only 1、Partial 1 ⇒ **回填了文字 ≠ 直接支持**（照 REVIEWER_LLM 红线）。
- 原来 8 个无 citation（r=0）单元（P-3 补回注册表条目）：NEW 首条判为 Context only 6、Unverifiable 2（r0→r1 规则见 §6）。
- 原来 43 个「同一位次 pmid 换人」单元：Context only 24 / Unverifiable 19。

### 3.3 P-2 的描述性读数（不進主指标；§4.1：P-2 = 检索干预）
对 D-panel 的 89 条不同主张（100 单元）跑 `search_literature(cell_type, tissue, top_k=5, dev_stage, gene=G)`：
见 `part2_dpanel/P2_GENE_ARM_D_PANEL_SUMMARY.json`：默认臂（v1.0 冻结 `n_mention`）任一返回片段提到该基因的
主张 **5/89**（adequate 1，mean n_mention 0.067）→ gene 臂 **14/89**（adequate 5，mean 0.236）；
89/89 回显 query、89/89 带 `gene` 键、retrieval_mode 全为 `dense_bge`。
**P-2 不改变 `explain_annotation` 通道**（它只读注册表），因此对本复测的主指标贡献 = 0；只看检索过程指标有提升。

## 4. Part 3 — H-panel 独立复测（REVIEWER_LLM §4.3 四条要求）

### 4.1 抽样总体（重新定义，不继承 v1.0 的 29 层权重）
- 新版框按 v1.0 冻结帧规则重建：86 个组织可映射条目、406 条主张、**2,025 单元**（v1.0 1,617）；
  `rank=0` 102→**0**，空 snippet 505→**0**（P-3/P-1）。
- 分层变量一律按**新版总体**取值：`tissue × availability × stage × rarity`（availability 由新版返回 citation 的
  `genes_in_text` 按 F-5 机械定义；OLD 臂不重分层、不重算权重）。
- **防主张×来源泄漏**（预注册两条）：
  (a) 排除 v1.0 样本 100 单元里出现过的**主张**（89 条 → 剔除 444 单元，21.9%）；
  (b) PMID 分组隔离：排除在 v1.0 有段落单元中出现 **≥3 次**的 6 个 PMID（39117640, 39952952, 34445064,
      41595581, 36645183, 36277849）→ 再剔 243 单元（占余下 15.4%）。
  ⇒ **合格池 1,338 单元 / 317 条主张 / 28 个非空层**；每非空层 1 + 余 72 按最大余额比例，seed **20261223**，
  n=100；权重 `w=N_h/n_h`（N_h 为合格池层大小）。
- 两臂配对：同一批 100 单元，NEW = 新版返回列表第 r 位；OLD = frozen_old 同入参第 r 位。
  两臂段落完全相同的单元 21/100，同一 PMID 40/100（其余因 P-3/P-1 变了引文或补了文字）。

### 4.2 盲评
200 条（100 单元 × 2 臂）合成一个清单，匿名 id `H-0001…H-0200`，seed 20261223 打乱一次，prompt 不含臂标签/版本；
冻结 `PROMPT_REVIEW_v1.0.txt`；A=`deepseek-v4.1-flash`、B=`qwen3.8-flash`，分歧由 `gpt-6.1-sol` 按
`PROMPT_ADJUDICATE_v1.0.txt` 裁决（NEW 臂裁决 41/100、OLD 臂 19/100）。

### 4.3 主指标（每臂各一套；分母按 REVIEWER_LLM §4.4）

| 指标 | 分母 | OLD（冻结旧版） | NEW（修订版） |
|---|---|---:|---:|
| 文字返回率 | 100 单元 | **51/100 = 51.0%** CP [40.8%, 61.1%]（加权 49.5%） | **100/100 = 100%** CP [96.4%, 100%]（加权 100%） |
| 段落可定位率 | 返回文字的单元 | 51/51 = 100% | 100/100 = 100%（空白归一化；raw 88/100） |
| 条件直接支持率 | 返回文字的单元 | 0/51 = 0% CP [0, 6.98%] | **0/100 = 0%** CP [0, 3.62%] |
| **端到端直接支持率** | **100 单元（全部）** | **0/100 = 0%** CP [0, 3.62%] | **0/100 = 0%** CP [0, 3.62%]（单侧上端 2.95%） |
| 矛盾证据率 | 100 单元 / 有文字 | 0/100；0/51 | 0/100；0/100 |
| 终判分布（D/P/CO/Contra/U） | 100 | 0 / 2 / 28 / 0 / 70 | 0 / 3 / 58 / 0 / 39 |
| 双评审一致 / κ / 裁决率 | 100 | 81% / 0.485 / 19% | 59% / 0.231 / 41% |
| 返回 citation 中段落为空 | — | 19/70（27.1%） | 0/100 |

设计权重加权：NEW 端到端 0（0/100）；OLD 文字返回率加权 0.4948 [分层 bootstrap 0.4417, 0.5528]；
区间口径见 §4.4。

**修复贡献（同一样本配对，单位 = 单元）**：
- Direct：NEW 有 Direct 而 OLD 无 = 0；OLD 有而 NEW 无 = 0；两臂均 0/100。**McNemar 精确双侧 p = 1.0**。
- 至少 Partial：NEW+OLD− 2、NEW−OLD+ 1、两臂都+ 1、都− 96 ⇒ McNemar p = 1.0。
- 转移（OLD→NEW）：Unverifiable→Context only 40、Unverifiable→Unverifiable 28、Context only→Context only 18、
  Context only→Unverifiable 10、Unverifiable→Partial 2、Partial→Unverifiable 1、Partial→Partial 1。
- 分单元看：旧臂无文字（49 个）→ NEW 判 Context only 26 / Unverifiable 22 / Partial 1；
  旧臂有文字（51 个）→ NEW 判 Context only 32 / Unverifiable 17 / Partial 2。

### 4.4 区间口径（照 REVIEWER_LLM §4.4 的勘误）
- 未加权比例：**双侧 95% Clopper–Pearson 精确区间**（表内已注明是双侧，零事件给上端；另给单侧上端 2.95% 供对照）。
- 设计权重加权估计：点估计 + **分层 bootstrap（层内重抽，B=2,000，seed 20261223）** 区间，
  重抽单位 = **单元**（每层内把该层抽中的 n_h 个单元有放回重抽 n_h 次），单样本层（n_h=1）在每次重抽里
  恒定贡献自身（bootstrap 对这类层的方差贡献为 0，区间偏窄）；**未做同 PMID / 同主张的聚类调整**。
  并明确标注**不是设计型（design-based）置信区间**——材料不足以给设计型区间，不冒充。

### 4.5 人类专家校准包（留给 PI）
`part3_hpanel/CALIBRATION_PACK/`：`vote_sheet.tsv`（26 条）+ `CALIBRATION_README.md`（判据原文 + 填法）。
- **A 阳性 Direct 校准样本 1 条**：全 70 单元原文扫描里唯一被双评审一致判 Direct 的原文段落
  （MUC4/conjunctival epithelial/PMID 33865984，含出处）——只有 1 条本身就与天花板 1.4% 一致；
- **B expression-only 边界样本 15 条**：来自 Part 1 + 补充扫描的 Partial/expression_only、以及 H NEW 臂 scope=expression_only；
- **C 随机盲审 10 条**：H-panel NEW 臂随机 10 条（seed 20261223），无答案键。
票表格式照 v1.0：`vote_verdict`（5 值）/`vote_scope`（4 值）/`vote_reason`（≤30 词），空白待填。

## 5. 综合判读与措辞（照 REVIEWER_LLM §4.5）

1. **可以写**（在预注册分层抽样审计中）：70 个返回段落文字的请求均可逐字定位至冻结语料中相应 PMID 文本片段
   （v1.0 读数）；**修订版 100/100 个抽样请求均返回段落文字并可定位**（H-panel），但
   **按预定义直接支持判据，未观察到直接支持完整注释主张的返回段落**（NEW 0/100，与旧版 0/100 相同）。
2. **可以写（新）**：修订版把「返回段落文字」从 51% 提到 100%（H-panel 返回 citation 的段落为空 27.1%→0；
   D-panel 空段落率 23.9%→0），但**这不改变「直接支持」读数**；
   原文全 text 扫描的天花板只有 1/25（4.0%）[0.10%, 20.35%]（全 70 单元 1.4% [0.04%, 7.70%]）——
   多数来源只有 expression-only / 主题相关或根本不提该基因。
3. **不能写**：evidence-backed annotation / 已验证的文献支持注释 / 引用正确率 100% / 证据链正确率 100% /
   文献证明了系统给出的 marker 注释。
4. 若要写「可靠支持」等定性词，须先定可接受水平（REVIEWER_LLM §4.5）——本次读数不支持任何升级。
5. **No-Go 处置（照 BRIEF / REVIEWER_LLM T4）**：Direct≈0 仍成立；两项工程修复（P-3/P-1）交付了「可定位的文字」，
   但证据面的对外定位按 REVIEWER_LLM §4.5 的 No-Go 语义应**降级为「来源追溯与证据导航资源」**（该定位由协调者/PI 拍板落卡）。

## 6. 局限（必须与结论一起读）

1. **评审是 LLM 不是人工**：A/B 双家族 + 第三方裁决；一致率 NEW 59%（κ 0.23）、OLD 81%（κ 0.49）、
   D-panel 69%（κ 0.39）。新版更多单元落在 Context↔Unverifiable 边界，一致率下降。**双模型一致判 0
   不能排除共同漏判**——这正是人类校准包（§4.5）要补的；但在原文字面筛选的天花板只有 1/25 的前提下，
   即使有漏判，量级也受该上限约束（并列读 §2.1）。
2. **Part 1 的候选机械筛**：只取「含基因词边界命中」的 chunk（Direct 要求基因被点名），不做同义词/蛋白名扩展；
   原文若只以全名/别名提到该基因，会被误判成结构性 B3。另外 chunk 只覆盖已入库全文，补充材料/表格图注可能缺。
3. **Part 1 样本 n=25**（预注册），区间很宽；补充 70 单元扫描只作灵敏度/校准，不当主指标。
4. **availability 是新版总体属性**：H-panel 分层/权重按新版框，OLD 臂不重新分层；所以 OLD 臂比例是
   「同一批抽中单元在旧版上的读数」，加权只对该合格池成立（且池已排除 89 条 v1 主张 + 6 个高频 PMID）。
5. **D-panel 同位次重放**：v2 注册表扩了（2,106→4,690 citation），43/92 的「同一位次」换了引文；
   r=0 的 8 个单元以「新版第 1 条」为返回段落（r0→r1，单独标注，不与同位次混报）。
6. **可定位率口径**：P-1 回填时把空白折叠为单空格（`EVIDCH_FIX` §3.1），因此 v3.1 逐字匹配要用空白归一化；
   NEW 臂 raw 88/100、归一化 100/100（D 臂 raw 87/100、归一化 100/100）。两个数都报。
7. **v1.0 的 100 单元与新 H-panel 100 单元不是同一批人**（设计如此）；D-panel 是回归，不是独立验证。
8. 抽样框 86 条目/406 主张与 v1.0 相同（marker 库面板未变；P-3 扩的是**注册表行**不是 marker 条目），
   所以「主张×来源泄漏」靠排除 v1.0 用过的 89 条主张 + 6 个高频 PMID；排除后合格池 1,338/2,025 单元（66%）。
9. 语料 v3.1 与 P-1 重建所用 v2.4.2 的 chunk 边界/空白不同（§6.6），可定位性以空白归一化后判。
10. D-panel 的加权用 v1.0 的旧权重（原抽样框），只是对照参考；H-panel 的加权用合格池新权重。

## 7. 偏差记录（DEVIATIONS，逐条如实）

1. 评审 A（deepseek-v4.1-flash）在少数条目用 `max_tokens=600` 时返回空 content（把预算花在 reasoning 上）：
   D-panel D-0063、H-panel H-0106 / H-0156、ceiling C-14 / C-15、supp CS-10/15/21/23/28/35 → 同模型同 prompt
   提 `max_tokens`（1200–3000）重问后取回（原始重试行保留在 jsonl；统计取「每单元最后一条 parsed」）。
   属运行工程修复，不改 rubric。
2. **ceiling 的修复脚本对被判「结构性 B3」的 11 个单元（原文无基因命中）错误地多发了一次空 passage 评审**
   （11 条 A 记录）：汇总脚本按结构规则先判 B3、不使用这些记录（`ceiling_scored.tsv` 里这些单元 verdict_A 为空）。
   多花的调用无结论影响，如实登记。
3. **可定位率的空白归一化**是在汇总阶段看到 raw 88/100 后加的：按 P-1 已声明的「空白折叠为单空格」重建判据；
   raw 与归一化两个读数同时报告（§6.6）。
4. 补充 ceiling 扫描（其余 45 单元）是**主指标之后**为校准包/灵敏度补的，全文标注 SUPPLEMENTARY，不改主估计。
5. `server.py` 在 v1.0 协议冻结快照（sha 6a12f7ac）与 e50c0e3（1618b98e）之间被 KB-SERVER-SWAP-B 改过；
   本复测只调 `eyekb_core.explain_annotation` 不经 server；OLD core sha 与 v1.0 协议一致且 86 条目逐位复现（§1）。
6. P-2 的 gene 臂在 D-panel 上只作描述（§3.3）；未进主指标（照 REVIEWER_LLM §4.1/§4.4）。
7. 收尾前做过一次**外部一致性检查**（gpt-6.1-sol，advisory，一次性；`work/EXTERNAL_CHECK_sol.md`），
   它提了 11 点；其中涉及措辞/口径的 9 点已改（§0 P-2 表述、请求/单元分母说明、返回预算与逐段落判定、
   原文筛选用词、天花板目标总体与加权说明、加权空段落率分母、bootstrap 重抽单位、Direct 结论谨慎化、
   No-Go 定位），另 2 点（未做同 PMID 聚类调整、两阶段权重只作示意）已在 §4.4/§6 登记为局限。
   该检查不改任何数字。

## 8. 复算入口

```bash
cd /mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/work
PY=/home/ubuntu/training-venv/bin/python
$PY 00_freeze_old_repro.py          # OLD/NEW 版本身份 + frozen_old 对 v1.0 的 86 条目复现（0 mismatch）
$PY 01_frame_v2.py                  # 新版框（86 条目/406 主张/2,025 单元）
$PY 02_hpanel_sample.py             # H-panel 抽样（池 1,338；seed 20261223）
$PY 03_ceiling_prep.py              # Part1 子集 25 + 原文候选
$PY 04_dpanel_build.py; $PY 04b_dpanel_items.py   # D-panel 重放 + 匿名清单
$PY 05_hpanel_paired_build.py       # H-panel 配对两臂 + 盲审清单（200 条）
$PY 06_review_main.py d             # D 双评审+裁决
$PY 06_review_main.py h             # H 双评审+裁决
$PY 07_review_ceiling.py            # Part1 盲评+裁决
$PY 09_metrics_d.py; $PY 14_locatability_d.py; $PY 19_p2_dpanel.py   # D 指标/可定位/P-2 描述
$PY 10_metrics_h.py                 # H 指标（未加权 CP 双侧 + 加权分层 bootstrap）
$PY 11_ceiling_score.py             # Part1 终判/瓶颈/天花板
$PY 15_supp_ceiling_prep.py; $PY 16_review_ceiling_supp.py; $PY 17_supp_ceiling_score.py  # 补充 45 单元
$PY 12_calibration_pack.py          # PI 人类校准包
$PY 13_repair_missing.py <items.jsonl> <reviewer_x.jsonl> <A|B> <model> review|ceiling  # 缺解析修复
```
复算锚：`FREEZE_IDENTITIES.json`、`OLD_REPRO_CHECK.json`、`FREEZE_PRE_REVIEW.sha256`、`MANIFEST.sha256`。

## 9. 交付物（本目录）

- `PROTOCOL_PARA_RETEST_v1.0.md`、`PROMPT_CEILING_v1.0.txt`、`PROMPT_CEILING_ADJUDICATE_v1.0.txt`、
  `FREEZE_PRE_REVIEW.sha256`、`FREEZE_IDENTITIES.json`、`OLD_REPRO_CHECK.json`
- `part1_ceiling/`：`diag_subset_25.tsv`、`diag_subset_admin.tsv`、`ceiling_candidates.json`、
  `reviewer_{A,B}_ceiling.jsonl`、`adjudication_ceiling.jsonl`、`ceiling_scored.tsv`、`CEILING_SUMMARY.json`、
  `ceiling_structural.json`
- `part1_ceiling_supp/`（SUPPLEMENTARY）：`diag_subset_rest45.tsv`、`ceiling_candidates_rest45.json`、
  `reviewer_{A,B}_ceil_supp.jsonl`、`adjudication_ceil_supp.jsonl`、`ceiling_supp_scored.tsv`、
  `CEILING_SUPP_SUMMARY.json`
- `part2_dpanel/`：`dpanel_units_new.tsv`、`D_PRE_MECH.json`、`review_items_d.jsonl`、`id_map_d.json`、
  `reviewer_{A,B}_d.jsonl`、`adjudication_d.jsonl`、`scored_d.tsv`、`DPANEL_METRICS.json`、`locatability_d.json`、
  `P2_GENE_ARM_D_PANEL.tsv`、`P2_GENE_ARM_D_PANEL_SUMMARY.json`
- `part3_hpanel/`：`frame_claims_v2.tsv`、`units_frame_v2.tsv`、`evidence_explain_new.json`、
  `sample_100_units_h.tsv`、`sample_100_allocation_h.json`、`old_arm_keys.json`、`old_arm_citations.json`、
  `paired_units.tsv`、`review_items_h.jsonl`、`id_map_h.json`、`reviewer_{A,B}_h.jsonl`、`adjudication_h.jsonl`、
  `scored_h.tsv`、`HPANEL_METRICS.json`、`locatability_h.json`、`H_PRE_MECH.json`、`CALIBRATION_PACK/`
- `work/` 脚本（§8）；`MANIFEST.sha256`；本报告
