# qwen4-max 送审回稿 (2026-12-24)

- 模型: qwen4-max provider=LLM_CHANNEL(LLM_CHANNEL) enable_thinking=true thinking_budget=65536
- 送审件: PKG_KB_DECISIONS_20261224_v2.md
- usage: {"prompt_tokens": 3144, "total_tokens": 15334, "completion_tokens": 12190, "prompt_tokens_details": {"cached_tokens": 0, "text_tokens": 3144}, "completion_tokens_details": {"reasoning_tokens": 6739}}

## 正文

# Q1. 段落级证据面的对外定位

**【裁定】选 A，但必须修正 A 的写法（记作 A′）。B、C 均不成立。**

- **B 不成立**：Direct = 0/100，来源侧上限 4.0%（CP 上界 20.35%）。一个实测发生率为零的能力，加任何限定词都不能"保留较高定位"。限定句在正文，读者带走的是摘要里的定位——这是结构性的过度主张，不是措辞问题。
- **C 不成立**：把证据面整体撤到补充材料，等于把本文最硬、最不可争辩的一项原创读数（主张粒度与来源文本的系统性错配）埋掉。论文主张是"可审计连接"，而"审计出来连不上"恰恰是这条主张最有信息量的执行结果。撤出主线是自毁卖点。
- **A 原文"只写可定位/可追溯"仍然不够**：它把一个**发现**写成了一个**降级说明**。正确定位是：*这是一次预注册的证据支持性审计，结论是当前"基因→细胞类型"粒度的注释主张在原始文献中普遍不存在直接支持段落*。这是方法学发现，进主线、进摘要。

**【依据】**
1. 工程修复与支持性正交已被实测证明：空段落 2429→0、面板返回 100%，而 Direct 前后同为 0，McNemar p=1。修复改变的是 Context only（21→45）与 Unverifiable（74→52）的分布，不是支持性。这条"修复≠支持"的因果分离本身就是可发表的方法学读数。
2. 上限诊断把归因钉死在来源侧：11/25 是结构性（PMID 已入库 chunk 词边界不含该基因），39/70 = 55.7% 原文根本不提该基因。检索改进的天花板是 1/25。
3. 唯一 1 例 Direct（C-16）是漏检——这说明检索**有**缺陷，但缺陷量级不足以解释 0/100。必须同时披露，否则"瓶颈不在检索"这句话会被审稿人用 C-16 反打。

**【必须披露的数字（一个都不能省）】**
0/100（修复前）与 0/100（修复后）、McNemar p=1；五分类分布 0/5/21/0/74 → 0/3/45/0/52；70/70 逐字可定位；**30/100 未返回段落文字**；1/25 = 4.0%（95% CP 0.10–20.35%）；1/70 = 1.4%（CP 0.04–7.70%）；11/25 结构性缺失；39/70 = 55.7% 词边界不含基因；1 例 Direct 系检索漏检；注册表 189 行 / 4,690 citation、空 chunk 2,429→0；41/41 与 86/86 回归全等。

**【可直接使用的英文措辞】**

> EyeKB links every annotation to verbatim-locatable passages in a frozen corpus: in a pre-registered stratified audit, all 70 returned passages were traceable to the cited PMID, yet none satisfied our pre-specified criterion for direct support of the full annotation claim (0/100 requests; 30/100 returned no passage text). An upper-bound audit of the cited sources themselves recovered direct-support passages for only 1/25 sampled claims (4.0%, 95% CP 0.10–20.35%), locating the bottleneck in claim–evidence granularity rather than in retrieval; we therefore report this component as source traceability and literature navigation, and report the absence of direct support as an audit result.

图注固定尾句：`Locatability is not semantic support. Direct support: 0/100 (pre) and 0/100 (post); source-side ceiling 1/25 (4.0%).`

**【一个必须先解决的内部矛盾】**
面板级已复测到 100% 文字返回、线上 108 条目空段落 0，但主抽样仍有 30/100 无段落文字。这两个口径现在互相打脸。投稿前必须给出**分母定义表 + 30 例的失败原因码**（无 citation / 有 citation 无 chunk / 面板与主抽样调用路径不同 / 其他），否则审稿人第一轮就会质疑全部读数。这是本项唯一的硬阻塞。

**【代价】**
- 失去"证据支持"这一最有卖相的叙事；系统贡献退回到"连接 + 审计 + 域闸"。
- 主线多一项负性结果，需要额外篇幅解释判据与上限诊断设计（约 0.5–1 页 + 1 图）。
- MCP 接口必须改：返回 `support_status`（Direct/Partial/Context-only/Contradictory/Unverifiable）而非裸段落，默认不得暗示支持。这是工程债，但不改则论文定位与产品行为不一致。

**【还值不值得再花时间】停。** 理由：来源侧上限 4% 决定了任何检索/粒度改造在主稿窗口内都不可能翻盘；把主张拆小（"基因 X 在组织 Z 表达"）确实会提高 Direct 率，但那测的是**另一个主张**，需要新的预注册、新的双盲+仲裁、n≥100，成本 ≥1 周，且结论不能回填到现有系统。列为 future work，写清设计与预估成本即可。C-16 的漏检可以作为工程 issue 记录，**但禁止修完后重跑并替换主表数字**——那是 post-hoc 挑数。

**【反证条件】**
① 新的预注册审计，对**拆解后的表达级子主张**，n≥100、同盲评+仲裁流程，Direct 的 95% CP 下界 >10%，且来源侧上限 ≥50% → 可升级为"支持拆解后的子主张"，仍不得写 full-claim 的 evidence-backed。
② 30/100 无文字被证明是可修复工程缺陷且显著改变分母 → 允许**一次**预注册重跑；但因 4% 上限，预期不改变定位。
③ 上限诊断本身被复核推翻（判据执行错误/仲裁偏倚）→ 本项全部读数作废，Q1 重裁。

---

# Q2. B1 胎视网膜卷是否现在进主评估

**【裁定】选 B。A 不成立，C 不成立。** 但 B 必须从"边界研究"升级为**预注册、单次、定量的适用域闸压力测试**，且明确 n=1 数据集的案例研究，不作泛化主张。

**【依据】**
1. **决定性理由：B1 无法检验本文的核心主张。** 无 PMID/DOI ⇒ lit_db 0、kb/ 0。可审计连接这条链在 B1 上**构造性地不存在**。把它放进主准确率表，是用一个测不到核心贡献的数据集去撑主表。
2. **标签空间不兼容主表。** 10 个粗类 vs 现有 22 叶，任何准确率都是映射政策的函数。本文的方法学发现恰恰是"映射政策可反转排名"；在主表里对不同臂用不同粒度，是自己踩自己的论点。
3. **A 的收益为零、风险为正。** 若判域外，主表拿不到数；若判域内，得到的是粗粒度易赢数（10 类），既不可比也会诱导"KB 更准"的叙事回潮——而这条已被 12-23 裁定禁写。两种结局都不该进主表。
4. **C 不成立**：六门 5 PASS + 1 CONDITIONAL，CONDITIONAL 是可在数小时内关闭的输入门（取 `raw/X`）。缺的信息（exon/intron 定义、QC、预处理记录）因无 PMID/DOI 而**不可能等到**。暂缓 = 纯浪费三周窗口。
5. B1 真正能测的东西只有一件，而且是系统论文该测的：**输入超出声明适用域时，系统是否按冻结阈值正确拒判/降级**。这是校准弃权行为，不需要赢。

**【材料不足，不能预判判决】** C1/C2/C3 的**具体定义未给出**，我无法预测 B1 会 IN_DOMAIN 还是 OUT_OF_DOMAIN，也不接受任何"大概率会过闸"的口头判断。计划书必须逐字引用冻结 v1.0 中的定义式。另：既有两条视网膜臂的 cell vs nucleus 未列明 ⇒ **B1 同时变了发育期与悬液类型两个轴，域外判决不可归因**。这一条必须在正文写死，不能含糊成"胎期不适用"。

**【若运行，必须写死的硬约束】**

*输入门（运行前关闭）*
- 计数取 `raw/X`（float32 整数值）；断言：非负、逐元素整数、shape/nnz/sum/library-size 分布落盘 + 文件 checksum。`X`（float64 ≈ log1p(CP10k)）**禁止进入任何计数路径**，并在日志中显式记录"未使用"。
- 披露三缺：无 QC 列、无预处理记录、D2 exon/intron = unknown（不能排除内含子计入）。
- **N/T 语义必须先查清**：`disease = normal` 与"6 供者各 2 样本 N/T 侧"并存。若 N/T = nasal/temporal，无碍；若 = normal/tumor，则 disease 门读数错误、独立性与域判定全部要重算。这是运行前的一票否决检查。

*统计口径*
- 统计单位 = **30 供者**；36 样本嵌套其内，不得当独立单位；402,993 核**不是** n。所有区间用供者级 bootstrap 或 cluster-robust，`n_eff = 30` 写在表头。
- 逐类供者支撑表必发。lens epithelial（286 核、≥10 细胞的仅 3 供者）标为**供者级不可估**，只作描述性计数，禁止给区间、禁止进任何汇总均值。
- 43 个匿名簇"纯度 1.0"是对作者标签的自洽，不是独立验证证据，禁止当作准确率佐证。

*标签映射*
- 10 粗类 → 22 叶的 crosswalk **运行前落盘冻结**，每条标 relation（exact / broader / narrower / unmappable）+  unmappable 的处置规则。
- 任何描述性准确率必须**宽严双政策并列**，禁止单一数字；主读数是闸判决与弃权行为，准确率是次要描述。

*运行纪律*
- 阈值 C1≥0.90 / C2≤0.25 冻结，C3 只记录。**跑一次，不调参，不改阈值，不事后补政策。**
- 算力上限：如需子采样，按供者×类分层、固定种子、保留全部 30 供者与全部 10 类（含 lens），采样规则运行前写死。
- 时间盒：≤2 工程日 + ≤1 算力日。超盒即降级为**元数据级边界描述**（六门表 + 组成实测），不跑。

**【判 OUT_OF_DOMAIN / UNASSESSABLE 时怎么写】**
写成**系统的正向行为**，不是方法的失败：
> On a fetal, single-nucleus retinal volume that falls outside the declared applicability domain, the system withheld annotation rather than emitting a label, according to thresholds frozen before download (C1≥0.90, C2≤0.25).

必须同时写：(a) 闸的输入值与阈值；(b) 拒判率/覆盖率/reason codes；(c) **n=1 数据集案例研究，不构成对胎视网膜的一般性结论**；(d) 发育期与悬液类型两轴共变、判决不可归因，且既有臂的悬液类型未知；(e) 化学同族（10x 3′ v3），故域外**不能**归因于平台化学；(f) 本卷 kb/lit 覆盖 = 0，未检验连接主张。禁止写"泛化到胎期"，也禁止写"方法在胎视网膜上失效"。

**【代价】**
- 主表仍是单研究 3 供者 18 簇（顺便：A4 主表的 `n_eff` 是 **3 供者 / 1 研究**，不是 18，这一点现在必须在主表口径里写死）。外部覆盖度叙事仍然薄。
- 花掉 ≤3 人日 + 一次算力，换一个可能为"域外"的判决。
- 放弃一个可能好看的粗粒度准确率数字。

**【反证条件】**
① 闸判 IN_DOMAIN，**且**运行前冻结的 strict crosswalk 有 ≥8/10 类以 exact/broader 命中参考叶，**且** ≥5 个类各有 ≥20 供者支撑 → 可提升为**次要**（仍非 headline）准确率臂，宽严双政策并列。
② N/T 被证实为 tumor → disease 门与独立性重算，本项裁定作废重审。
③ 拿到 exon/intron 定义与 QC → 只减轻披露负担，不改变分支。
④ 时间盒超支 → 自动降级为元数据描述，不得追加预算。

---

# Q3. 扩搜截止与 C08

**【裁定】选 A。B 作为验证臂不成立；C 不成立。**

**【依据】**
1. 五通道重扫、13 候选、合格 0。约束是**供给侧**：公开库里同时满足"成人眼表 + 目标粒度标签（角膜缘/亚型）+ 足够独立供者 + 单一化学 + 与基线池/DEV 集不重叠"的数据集基本不存在。换词表、加通道不改变供给。
2. **C08 不是弱候选，是不合格候选**：4 个眼供者（低于任何供者级推断门槛）、混合平台（10x 3′ + Smart-seq2）、**无角膜缘专属类**（目标标签粒度根本不存在）。亚集化只会让 n 更小。它自 10-12 就已登记为"备选（须亚集）"，两周来没有任何新证据改善它——现在重开它是在为沉没成本找理由。
3. 本文主张**不需要**第二份正向验证。用不匹配数据凑一份，直接违反已定红线，并重演映射政策的老毛病。
4. No-Go 是 12-23 预承诺的。12-24 就无新证据推翻它，正是预注册要防的行为。
5. 三周窗口的瓶颈已转移到**写作、口径对账、可复算性**，不在数据。

**【本周时间/算力分配（12-24 → 12-30）】**
- **段落证据收尾：优先级 1，约 40% 人力，算力 ≈ 0。** 它是最强卖点且有一个硬阻塞（30/100 vs 面板 100% 的口径矛盾）。
- **B1：优先级 2，约 40% 人力，算力全部给它但设硬上限。** 今天关输入门 → 明天冻结计划 → 单次运行 → 超盒即降级。
- **扩搜/收束：优先级 3，约 20% 人力，算力 0，且新搜索工时 = 0。** 只做 paperwork：13 候选处置表 + C08 正式 CLOSED（理由码：供者 n=4 / 缺目标类 / 平台混合），然后立刻转主稿骨架。

**【今天最该先落地的两个动作】**
1. **锁 Q1 的主张与数字单一真源**（含 30/100 口径对账的启动）。
2. **关 B1 输入门 + 在任何预测之前冻结 B1 分析计划**。第二件事的时序是不可逆的：一旦先跑了预测再写计划，B1 的全部读数就失去预注册资格。

**【代价】**
- 外部验证永远只有 A4 单研究 3 供者；外部效度是本文公开的、无法在窗口内修复的短板，必须在 Limitations 里明写而不是绕开。
- 放弃 C08 可能提供的**化学跨模式**闸案例（B1 与既有臂同为 3′，恰恰测不到化学位移）。这是真实缺口，记为 future work，不在本周补。

**【反证条件】**
① 12-30 前出现候选，元数据层面即可验证：≥8 独立供者、含目标粒度标签、单一化学、与基线池/DEV-RET/DEV-EYE 零重叠 → 允许进表并按预注册流程评估。
② Q1 的上限诊断被复核推翻，导致论文形态改变 → 重裁数据需求。
③ 除此之外，**不延期**。

---

# 落地动作（按先后顺序）

角色：**E**=证据面负责人，**D**=数据/管线，**S**=评测/统计，**W**=写作/通讯，**R**=独立复核（第二人，不参与产出）。

1. **【12-24，E+R，2h】建立 claims 单一真源。** `claims.json` + `numbers.csv`：0/100 前后、p=1、五分类前后分布、70/70、30/100、1/25(4.0%, CP)、1/70(1.4%, CP)、11/25、39/70、C-16 漏检、189/4690、2429→0、41/41、86/86，每个数字带 artifact 路径 + 计算脚本。
   **完成判据**：`make verify-claims` 一键从冻结产物复算全部数字并全等；Q1 英文措辞写入 claims 文件；禁写词表 lint（`evidence-backed`/`verified literature-supported`/`first`/`gap`/`more accurate`）通过。

2. **【12-24，D，2h】关 B1 输入门 + N/T 语义核查。** 提取 `raw/X`，整数性/非负/shape/nnz/sum/库大小断言，落 checksum；显式记录 `X` 未使用；查清 N/T = nasal/temporal 还是 normal/tumor。
   **完成判据**：六门表输入门 CONDITIONAL → PASS-with-disclosure（三缺披露入表）；`counts_provenance.json` 落盘；N/T 语义有元数据出处截图/字段路径；若为 tumor → 立即停 B1 并上报重裁。

3. **【12-25，S+D，半天】B1 分析计划预注册冻结（必须早于任何预测）。** 逐字引用 v1.0 的 C1/C2/C3 定义；10→22 crosswalk（含 relation 与 unmappable 规则）；供者=统计单位、n_eff=30、供者级区间方法；lens 不可估处置；分层子采样规则+种子；宽严双政策模板；OUT_OF_DOMAIN 报告模板；时间盒 ≤2 工程日 + ≤1 算力日。
   **完成判据**：计划文件 hash + 时间戳落盘，且时间戳早于首次预测运行日志；R 签字。

4. **【12-25，D，1h】补齐既有两条视网膜臂的 cell/nucleus 元数据。**
   **完成判据**：两臂悬液类型有字段级出处，或明确记为 unknown 并写入 B1 的"不可归因"披露段。

5. **【12-25→12-26，E，1天】解决 30/100 口径矛盾。** 分母定义表（请求级/条目级/面板级）+ 30 例逐条失败原因码 + 面板 100% 与主抽样 70% 的路径差异说明。
   **完成判据**：30 例 100% 有原因码，无 "unknown" 残留；对账说明经 R 复核签字；此段直接进正文 Methods，不进补充。

6. **【12-26→12-28，D，硬时间盒】B1 单次闸运行。** 不调参、不改阈值、不补政策。
   **完成判据**：产出 `gate_verdict.json`（C1/C2/C3 实测值 + 阈值 + 判决 + reason codes）、弃权率/覆盖率、逐类供者支撑表；描述性准确率宽严并列且带供者级区间（lens 除外）。超时间盒 → 落 `B1_downgraded.md`，只保留元数据边界描述，停止追加。

7. **【12-27，W，1h】正式关闭扩搜。** 13 候选处置表（每个带不合格理由码）；C08 状态 备选 → CLOSED（n=4 / 无角膜缘类 / 平台混合）；registry 落盘。
   **完成判据**：搜索工时记录自 12-27 起为 0；registry 中无 status=候选 的悬空条目。

8. **【12-28→12-30，W+S】主稿骨架 + A4 主表口径修订。** 主表写死 `n_eff = 3 供者 / 1 研究 / 18 簇`，簇级数字不得当独立样本；EVAL_MAPPING_v1 单列不进主表；映射反转写成**政策敏感性的存在性证明**（+11.11→−5.56pp 簇级；+20.48→−7.46pp 细胞级），并明写"两个方向都未被确立"。
   **完成判据**：主表脚注含 n_eff 与"不得作优势结论"声明；反转段落无排名主张；R 复核通过。

9. **【12-30，R】No-Go 检查点签署。**
   **完成判据**：`nogo_2026-12-30.md` 记录"合格候选 = 0，停止扩搜"，签字落盘；此后任何新增数据集需书面重裁。

10. **【12-31→01-05，D+E】MCP 接口对齐论文定位。** `explain_annotation` 返回 `support_status` 五态 + 段落 + PMID/chunk 定位；默认输出不得暗示语义支持；文档同步改写为 source traceability / literature navigation。
    **完成判据**：41/41 与 86/86 回归仍全等；新增 support_status 字段的一致性测试通过；线上抽查 108 条目无"支持"暗示性文案。

11. **【01-06→01-10，R】投稿包冻结。** 全稿禁写词 lint、全数字一键复算、三项反证条件登记进 `flip_conditions.md`、Limitations 明写外部效度（单研究 3 供者）、B1 不可归因、证据面 0 支持。
    **完成判据**：`make reproduce` 从冻结产物重建全部表图且数值全等；lint 零命中；R 出具独立复核意见并签字。

## 思考过程

Let me think carefully as an independent adjudicator.

Key facts:
- A4 external volume: KB 38.89% vs CN-v2 77.78% vs marker baseline 27.78%. KB loses to CN-v2 badly. Mapping policy reversal. Paper positioning: system/methods paper, auditable linkage + methodological finding that eval mapping policy can reverse rankings.
- Evidence channel: engineering fixed (0 empty), but Direct support 0/100 both before and after. Source ceiling 1/25 = 4%, 1/70 = 1.4%. So the evidence channel cannot support claim-level semantic support. Structural: 55.7% of PMIDs don't even mention the gene at word boundary.
- B1: fetal retina, 402,993 nuclei, 30 donors, 10 coarse author labels, single-nucleus, 3' v3, no PMID/DOI, no QC columns, counts available in raw/X float32 integer, D2 exon/intron unknown. Domain adaptation gate C1≥0.90/C2≤0.25 preregistered frozen. Existing retina arms are 3' but cell vs nucleus unknown. Developmental stage differs (fetal 9-15 pcw).
- Expansion: 0 qualified candidates; C08 Tabula Sapiens Eye weak (4 eye donors, mixed platform, no limbal class). No-Go deadline 12-30. Today 12-24, ~3 weeks to mid-Jan.

Q1: Choose A vs B vs C.

My independent judgment: A is essentially right but I should not just agree. Let me think about whether C is better or whether A needs modification.

The core issue: the paper's strongest claim is "auditable linkage" system. The evidence channel is a component of that auditable linkage. If you remove it entirely from the main line (C), you gut the system's differentiator — the auditable connection to literature sources is precisely part of the claimed contribution. But you must not claim semantic support. So C is wrong: it removes the very artifact whose audit is the paper's honest contribution. Actually wait — the audit result (0/100 Direct, ceiling 4%) is a *negative result about the field's evidence-linking practice*, which is a genuine methodological finding worth main-line space. Removing it to supplement buries the most defensible novel finding. So C is out.

B (keep higher positioning with per-item qualifiers) is not viable: with Direct = 0/100 and source ceiling 4%, no amount of hedging licenses a "high positioning." Hedged overclaim is still overclaim; reviewers will read the abstract, not the caveat. Also "evidence-backed" is already banned. B is out. Also B creates an internal inconsistency: you cannot claim a capability whose measured rate is zero.

So A. But I should sharpen A: A as written says "只写可定位/可追溯". That's fine but incomplete — the honest framing is not merely "downgrade to navigation resource" but "report a measured negative result about claim–evidence granularity mismatch". That's a stronger, publishable contribution than a meek downgrade. So I'd rule A with a mandatory amendment: the 0/100 and 1/25 must be presented as a *finding* (structural granularity mismatch between annotation claims and source text), not as a limitation footnote. And the "resource" naming must not imply support.

Also important: the locatability claim itself. "70/70 requests verbatim locatable" — but 30/100 returned no paragraph text. So the locatability denominator is 70, not 100. Must disclose 30/100 no-text. And "来源可定位性 ≠ 语义支持性". Also the 0 empty after fix vs 30 no-text: need to clarify what "no paragraph text" means post-fix — is it a different failure mode (no citation at all vs empty chunk)? Material says D-panel empty 0/100 and H-panel 100% text return, yet 100 requests → 70 with text. There's an inconsistency risk: the panels were fixed to 100% but the main sampling still has 30% without text. This needs reconciliation before publication — a reviewer will catch it. I should flag this as a required action: define denominators precisely and explain why 30/100 have no text despite panel-level 100% return. That's a real independent catch. Good.

Also: is it worth more time? The ceiling diagnosis says 1/25 Direct exists in source; 11/25 structurally absent gene mention. So shrinking claim granularity (e.g., from "gene X supports cell type Y" to "gene X expressed in tissue Z") could raise Direct rate — but that changes the claim, not the system, and would be a *new* preregistered experiment requiring new adjudication (double-blind + third arbiter), n≥100, ~ days-weeks. With 3 weeks left and B1 + closure pending, that's not affordable. Ruling: stop measuring for the main paper; optionally one cheap, bounded diagnostic (not a new headline number): the single Direct case C-16 is a retrieval miss → fix retrieval recall for that case is a legitimate engineering fix but must NOT be used to re-run and re-report a new Direct rate without full preregistration. Actually — careful. If they fix the retrieval miss and re-run, they'd get 1/100 maybe. That's still ~0. Not worth it. So: stop. Record as future work with a concrete design (claim decomposition into gene-expression-level subclaims + relation typing), cost estimate.

One more: should they even keep the "evidence navigation" feature live in MCP? Yes, but the API must return a support-status field (Direct/Partial/Context/unverifiable) rather than implying support; and default should surface "context only". That's an actionable engineering requirement that makes the downgrade honest at the interface level, not just in prose. Good addition.

English wording, 1–2 sentences, plus mandatory numbers.

Draft:
"EyeKB links each annotation to verbatim-locatable source passages in a frozen corpus; in a pre-registered stratified audit, all 70 returned passages were traceable to the cited PMID, but none met our pre-specified criterion for direct support of the full annotation claim (0/100 requests; 30/100 returned no passage text). An upper-bound audit of the cited sources themselves found direct-support passages for only 1/25 sampled claims (4.0%, 95% CP 0.10–20.35%), indicating a claim–evidence granularity mismatch rather than a retrieval failure; we therefore position this component as source traceability and evidence navigation, not as evidence-backed annotation."

That's 2 sentences-ish (long). Fine. Must-disclose numbers: 0/100 Direct pre and post, McNemar p=1, 70/70 locatable, 30/100 no text, 1/25 (4.0%, CP), 1/70 (1.4%, CP), 39/70 (55.7%) no gene mention, 11/25 structural, distribution shift 0/5/21/0/74 → 0/3/45/0/52, registry 189 rows/4690 citations, empty 2429→0, 41/41 & 86/86 regression equality. Also the 1 Direct = retrieval miss (C-16).

Note: must not say "verified". Also careful: "none met criterion for direct support" — good.

Q2: B1 into main evaluation?

Consider. The paper is a systems/methods paper. Its main accuracy table already shows KB losing (38.89% vs 77.78%). Adding B1 to the main table: what does it buy? A second positive validation? But B1 has 10 coarse author labels vs the 22-leaf reference tree; mapping 10 coarse → 22 leaves is exactly the mapping-policy problem that the paper's methodological finding is about. Adding B1 to the main accuracy table would introduce a *second, different* mapping policy, confounding cross-arm comparability, and would invite the reviewer question "why is your headline number computed under different label granularity across arms?" Also B1 is fetal + single-nucleus, likely OUT_OF_DOMAIN under the frozen gate (C1≥0.90 label coverage of reference? C2 ≤0.25 something). Actually C1/C2/C3 definitions aren't given precisely — material says "域适配闸 C1≥0.90 / C2≤0.25 / C3≥0.60（C3 只记录）". I don't know exactly what C1, C2, C3 are. That's a gap — I should note that the semantics of C1/C2 must be stated; but I can still rule on the branch.

Key argument for B (boundary study, not main accuracy table): 
1. The paper's claim is about auditable linkage + mapping-policy sensitivity, not about accuracy superiority. A second accuracy number adds nothing to the claim and adds attack surface.
2. B1's value is precisely as a *stress test of the applicability-domain gate*: does the system correctly refuse/flag when input is out of domain? That is a systems contribution (calibrated abstention / domain gating), which is defensible and doesn't require winning.
3. Preregistration is frozen — running the gate is mandatory regardless (you already downloaded under conditional approval and froze thresholds). So "not main evaluation" ≠ "don't run". Run it, report gate verdict, report abstention behavior.
4. Label granularity mismatch (10 coarse vs 22 leaves) means any accuracy number is mapping-policy-dependent; putting it in the main table would repeat the exact sin the paper criticizes.
5. n_eff = 30 donors, not 402,993 nuclei; and lens epithelial 286 nuclei / 3 donors → cannot support donor-level CI. Any per-class accuracy would be unstable.
6. No PMID/DOI → the auditable-linkage chain (the paper's core) is *broken by construction* for B1: kb/ 0, lit_db 0. So B1 cannot exercise the paper's main contribution at all. This is decisive: B1 can't test the linkage claim; it can only test the domain gate. Strong independent argument. 

So B. But B must be upgraded from "只作边界研究" to a *preregistered, quantified domain-gate stress test with a defined outcome taxonomy*, and it must be run once, no tuning, no post-hoc threshold changes. And it must be labeled as a single-dataset case study (n=1 dataset), not a generalization claim.

Also: is C (暂缓) defensible? No — you already have conditional download approval, six gates passed, counts identified. Waiting for "more information" (e.g., exon/intron definition, QC) will not arrive (no PMID/DOI, no contact route). Deferring wastes the 3 weeks. C out. Unless... the input-gate CONDITIONAL is unresolved: must take raw/X. That's resolvable today in hours. So C is not justified.

A is not crazy but wrong for this paper: it spends compute to produce a number that is either out-of-domain (unusable) or in-domain but granularity-mismatched (confounded), and it risks re-opening the "KB accuracy" narrative that has already been ruled out. Also if B1 comes back IN_DOMAIN with high accuracy on 10 coarse classes, that's a *coarse-granularity easy win* which would be misleading to headline — and would tempt scope creep. Explicitly forbid that.

Hard constraints if run (B):
- counts = raw/X float32 integer-valued; assert integrality, non-negativity, max, library-size distribution; never X. Log checksum, shape, nnz, sum. Record that X ≈ log1p(CP10k) float64 and was not used.
- Disclose: no QC columns, no preprocessing record, D2 exon/intron unknown → cannot rule out intronic inclusion; single-nucleus suspension; this affects marker-based methods differently (nuclear transcriptome depletes cytoplasmic markers) → must be stated as a confound for KB/marker baselines, not just "domain".
- Statistical unit = 30 donors; 36 samples nested; report donor-level bootstrap CI (or cluster-robust), n_eff=30; per-class donor support table; lens epithelial (286 nuclei, 3 donors) flagged as non-estimable at donor level, report only descriptively or exclude from any interval.
- Label mapping: 10 author coarse classes vs 22-leaf tree — must be declared *before* running, as an explicit crosswalk file with relation type (exact/broader/narrower/unmappable), and both wide and strict policies reported side by side, never a single number. Actually for B (not main table), the primary readout is the gate + abstention, and accuracy is secondary/descriptive under both policies. Good.
- No PMID/DOI ⇒ evidence channel not exercisable; must state kb/lit coverage = 0 and that no linkage claim is tested here.
- Gate frozen: C1≥0.90, C2≤0.25, C3 recorded only. No re-thresholding. Run once. If OUT_OF_DOMAIN → do not compute/emit a headline accuracy; report refusal rate, coverage, and the reason codes.
- Compute cap: subsample if needed — but careful, subsampling nuclei is fine for compute since unit is donor; use stratified subsample preserving all 30 donors and all 10 classes, fixed seed, declared. Actually 403k nuclei is manageable but if pipeline is heavy, cap e.g. ≤2,000 nuclei/donor stratified by class, seed frozen, disclose. Must not drop rare classes.
- Time box: e.g. 2 working days of engineering + ≤1 day compute. If exceeded → downgrade to metadata-only boundary description (six-gate table + composition), no run.

If OUT_OF_DOMAIN / UNASSESSABLE positioning: this is a *positive systems result about calibrated scope*, phrased as "the system declines to emit annotations outside its declared applicability domain", with the gate inputs and thresholds shown; explicitly NOT "the method fails on fetal retina" and NOT "generalizes". Report as case study n=1 dataset; no claim about fetal retina in general. And record that existing retina arms' cell-vs-nucleus status is unknown → cannot attribute the domain verdict to nucleus vs developmental stage; confounded, must say so. That's an important honest point: B1 differs on ≥2 axes (stage + suspension) so a domain-out verdict is not attributable. Also could add a cheap ablation to disentangle? Not in 3 weeks. Just disclose.

Also note: the two existing retina arms are 3' same chemistry, so chemistry is not the differentiator; the gate tripping (if it does) is about stage/nucleus/label space. Should state.

Q3: expansion cutoff and C08.

A vs B vs C. Independent judgment: A (stop at 12-30) is right on the search, but I should scrutinize whether C08 subset trial is worth it. C08: Tabula Sapiens Eye, 4 eye donors, mixed 10x 3' + Smart-seq2, no limbal-specific class, multi-organ volume. As a second positive validation for adult ocular surface: 4 donors is below any reasonable donor-level inference threshold; subsetting to 10x 3' reduces further; no limbal class means the target annotation granularity isn't even present → the same label-space mismatch as B1, plus tiny n. It cannot serve as an independent positive validation. And it's already registered as "备选（须亚集）" since 10-12 — i.e., it's been known weak for two weeks; re-litigating it is scope creep. So B out as a *validation arm*. 

But: is there a legitimate cheap use of C08? As a second domain-gate case (mixed-platform, Smart-seq2 = cross-chemistry) it could complement B1's boundary study — Smart-seq2 is genuinely cross-modality vs the 3'-only arms, which B1 is NOT (B1 is same chemistry). Hmm, that's actually a real gap: B1 tests stage+nucleus but not chemistry. A Smart-seq2 subset of C08 would test chemistry shift. That's a legitimate, small, bounded use. But with 3 weeks and B1 + evidence closure + writing, adding a second dataset run is risky. And 4 donors → no inference. As a *gate behavior* case study, n=4 donors is acceptable because the claim is about the gate's decision, not accuracy.

I need to make a decision, not waffle. Let me weigh: the paper's core deliverables are (i) auditable linkage system, (ii) mapping-policy reversal finding, (iii) evidence-support ceiling audit. B1 adds a domain-gate case. C08 adds a second domain-gate case on a different axis. Marginal value is real but small; cost is dataset engineering (multi-organ subsetting, platform split, label crosswalk) which is nontrivial for Tabula Sapiens (huge volume, ~500k cells across organs; eye subset small though). Actually eye subset is small so extraction is cheap if the h5ad is per-organ or has organ metadata. But download of the full TS volume could be large.

Ruling: A, with a strictly conditional, time-boxed exception that is *not* a validation attempt: C08 may be used only if B1 finishes early AND the gate-case slot is cheap (metadata-only or ≤0.5 day), and only as a second applicability-domain case, never in the main table, never as "second positive validation". Hmm — but the user asked me to pick one and be decisive, and a conditional exception is a form of B. Let me be cleaner: rule A (stop expansion at 12-30, no new search channels, no C08 validation attempt). Explicitly state C08 is not a validation candidate and should be formally closed in the registry with reason codes (donor n=4 < min, label space lacks target class, platform mixture). If they want a chemistry-shift gate case, that's future work. This is cleaner and respects the 3-week budget and the already-issued No-Go. I'll say: B is not viable as written (it's framed as a subset trial for validation); a narrowly-scoped gate-only use is *permissible only as slack-time optional*, but I should not make it a plan item. Actually I'll mention it as an explicit "do not do this week" to prevent drift. Let me just be decisive: A. And note the one thing that would flip it.

Reasons for A:
- 0/13 qualified across 5 channels; the binding constraint is that adult ocular-surface datasets with limbal-level labels + enough donors + 3' chemistry + independent donors essentially don't exist in public repos at the required granularity. More searching won't change the supply. Evidence: the search already covered 5 channels; C08 known since 10-12 and still weak.
- The paper's claim doesn't need a second positive validation. Adding a mismatched dataset to manufacture one would directly violate the positioning and repeat the mapping sin.
- 3 weeks: writing + reproducibility + audit closure is the bottleneck now, not data.
- Sunk-cost / deadline discipline: the No-Go was pre-committed on 12-23; overriding it one day later without new evidence is exactly the behavior preregistration is meant to prevent.

C (extend search) — out, no new evidence of supply.

Time allocation 12-24 → 12-30, three tasks. Priority order: 
1. Evidence-face closure (Q1) — it's the paper's most defensible novel finding and it has an internal inconsistency (30/100 no-text vs panel 100%) that must be resolved; it's also mostly writing/analysis, cheap compute. Highest value/risk ratio.
2. B1 input-gate resolution + single frozen gate run — bounded, needs compute, do it in parallel background but with hard time box.
3. Expansion: zero new search. Only registry closure paperwork (C08 → CLOSED with reasons; 13 candidates → disposition table). ~1 hour. Then pivot to manuscript skeleton.

Actually the ordering question: "今天最该先落地的 1–2 个动作". I'd say:
(1) Freeze the evidence-face claim + denominator reconciliation memo (the 0/100, 70/70, 30/100, 1/25, 1/70 numbers into one locked table with definitions and a single source-of-truth JSON/CSV, plus the wording). Completion: numbers recomputable from frozen artifacts by a script; the 30-no-text failure mode classified with reason codes; wording locked in a claims file with banned-phrase lint passing.
(2) B1 input-gate: extract raw/X, verify integer counts, write the counts-provenance record + checksums, and freeze the B1 analysis plan (crosswalk 10→22, donor unit, gate thresholds, subsample seed, time box, OUT_OF_DOMAIN reporting template) *before* any prediction. Completion: six-gate table updated input gate CONDITIONAL→PASS-with-disclosure, plan file hashed/timestamped prior to run.

These two are the right first moves: one locks the strongest claim, the other prevents post-hoc flexibility on the only remaining run.

Compute allocation: evidence closure needs ~0 GPU (adjudication already done); B1 needs the prediction pipeline on ≤ subsample. Give B1 the compute but cap it.

Let me also flag things the material doesn't settle (材料不足 items):
- C1/C2/C3 exact definitions not given → cannot predict gate outcome; I can rule on branch but not on the verdict. Say so.
- Existing two retina arms' cell vs nucleus unknown → must be resolved from source metadata (cheap, do it) because it determines whether B1's confound is attributable. If unresolved, disclose.
- The 30/100 no-text vs 100% panel return: reconcile.
- Whether "22 leaves" is the KB reference tree leaf count and how the 10 coarse classes map — need explicit crosswalk; material insufficient to judge mapping quality.
- A4 N=18 clusters / 3 donors from one study: the main table's n_eff is 3 donors, 1 study. That's a serious limitation for the headline table — must be disclosed and no CI at cluster level treated as independent. I should flag this even though not asked, because it affects Q2's "main table" framing: the main table is already n=1 study; adding B1 as a second study in the *boundary* section actually improves external coverage narrative without accuracy claims. Good point to include.

Also for Q1: the mapping reversal finding (+11.11 → −5.56 pp cluster; +20.48 → −7.46 pp cell) with N=18 and 3 donors — the reversal is a *demonstration of policy sensitivity*, not a statistically robust ranking claim. Must be framed as existence proof / sensitivity, with the caveat that neither direction is established. I'll note it in Q3 or落地 since it's the paper's second pillar. Actually it belongs in the closure plan. Mention briefly.

Let me also give the "反证条件" (falsification/flip conditions) concretely and testably.

Q1 flip: if a new preregistered audit with decomposed claims (gene-expression-level subclaims) yields Direct ≥ some threshold (say ≥30% with lower CP bound >10%) on n≥100 with the same blind双评+仲裁, AND the source-side ceiling for those decomposed claims is ≥50%, then upgrade wording to "supports decomposed expression-level subclaims" — still not full-claim evidence-backed. Also if the 30/100 no-text turns out to be a fixable engineering defect that changes the denominator materially, re-run the audit once (pre-registered) — but note Direct ceiling 4% caps any gain, so don't expect upgrade.

Q2 flip: if gate returns IN_DOMAIN (C1≥0.90, C2≤0.25) AND a pre-declared strict crosswalk maps ≥8/10 coarse classes to reference leaves with exact/broader relations AND ≥20 donors support ≥5 classes, then B1 may be promoted to a *secondary* (still not headline) accuracy arm with both policies reported. If OUT_OF_DOMAIN, wouldn't flip to main. Also if exon/intron definition becomes known and QC recoverable, disclosure burden reduces but branch unchanged.

Q3 flip: only if a candidate appears with ≥8 independent donors, target-granularity labels (limbal/corneal subtypes), single chemistry, and non-overlap with baseline pool/DEV sets — verified by metadata before 12-30. Or if the manuscript's core claims collapse (e.g., the 0/100 audit is found to be an adjudication artifact) requiring a different paper shape. Otherwise no extension.

Now the落地动作 list with owners and completion criteria. Owners: I don't know names; use roles: 证据面负责人(E)、数据/管线负责人(D)、评测/统计负责人(S)、写作/通讯作者(W)、独立复核(R, 第二人). Assign roles.

Order:
1. (今天 12-24, E+R, 2h) 锁 claims 文件 + 数字单一真源。
2. (今天 12-24, D, 2h) B1 raw/X counts 门 + 校验和 + 六门表更新。
3. (12-25, S+D, 半天) B1 分析计划预注册冻结（crosswalk、供者单位、子采样种子、时间盒、OUT模板），哈希时间戳先于任何预测。
4. (12-25–12-26, E, 1天) 30/100 无文字原因归类 + 分母定义表；面板100%与主抽样70%的口径对账。
5. (12-26–12-28, D, ≤2工程日+≤1算力日) B1 单次闸运行，无调参；产出 gate verdict + reason codes + abstention/coverage；超时间盒即降级为元数据边界描述。
6. (12-27, W, 1h) 扩搜正式关闭：13候选处置表 + C08 CLOSED 理由码；registry 落盘。
7. (12-28–12-30, W+S) 主稿骨架 + A4 主表口径修订（n_eff=3供者/1研究；宽严双政策并列；反转写成敏感性存在证明）。
8. (12-30, R) No-Go 检查点：无合格候选 → 签署停止扩搜；进入收束。
9. (12-31–01-05) MCP 接口改造：返回 support_status 字段，默认不暗示支持；回归 41/41、86/86 全等保持。
10. (01-06–01-10, R) 全稿红线 lint（禁写词表）+ 数字复算 + 反证条件登记；投稿包冻结。

Also: resolve existing retina arms cell/nucleus metadata (cheap, D, 12-25, 1h) — needed for B1 confound disclosure.

I should keep it tight but complete. Format as requested: Q1/Q2/Q3 with 【裁定】【依据】【代价】【反证条件】, then落地动作.

Length: substantial but not bloated. Use headers, some bullets. Chinese. Include English wording for Q1.

Let me write it.

One more independent check on Q1 option A vs a fourth option I should name: the strongest honest framing is "negative result / ceiling audit as a first-class finding". I'll rule A-with-amendment and explicitly say A as literally written ("只写可定位/可追溯") under-sells and is itself a mild misframing risk if it implies the resource is useful for verification. Name it A′.

Also must caution: "来源追溯与证据导航资源" — "证据导航" still contains "证据"; in English avoid "evidence-backed"/"verified". Use "source traceability and literature navigation". Fine.

Also the ban list includes `evidence-backed annotation` and `verified literature-supported annotation`. My English wording avoids those. Also avoid "more accurate", "first", "gap".

Write now.

For Q2 hard constraints, note C1/C2 semantics unknown → 材料不足 for predicting verdict; require the plan to restate definitions verbatim from frozen v1.0.

Also: B1 has 43 anonymous clusters with purity 1.0 — that's trivially pure w.r.t. author labels, not independent evidence; don't use as validation. Worth a line.

Also lens epithelial 286 nuclei ≥10 cells only 3 donors → per-class donor-level intervals non-estimable; and lens is not retina — interesting: a fetal retina volume containing lens epithelial suggests dissection includes lens; fine.

Also: 6 donors with 2 samples N/T sides — "N/T" in a disease=normal dataset is odd (normal/tumor?). Material says disease=normal but samples labeled N/T sides. That's a potential metadata inconsistency worth flagging: if T = tumor, disease=normal may be wrong at sample level, which would break the "normal" assumption and the independence/domain claims. Good independent catch — require checking sample-level disease metadata before running. I'll include as a pre-run check. Actually "N/T 侧" could mean nasal/temporal (视网膜鼻侧/颞侧) — in fetal retina dissection, nasal/temporal is plausible. So it's ambiguous: N/T = nasal/temporal vs normal/tumor. Must disambiguate; if tumor, disease gate flips. That's a genuinely important pre-run check. Include it.

Good. Write.
