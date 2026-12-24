# qwen3.8-max 送审回稿 (2026-12-24)

- 模型: qwen3.8-max provider=LLM_CHANNEL(AGENT_ROLE) enable_thinking=true thinking_budget=65536
- 送审件: PKG_FACT_CORRECTION_Q2_20261224.md
- usage: {"prompt_tokens": 932, "total_tokens": 8815, "completion_tokens": 7883, "prompt_tokens_details": {"cached_tokens": 0, "text_tokens": 932}, "completion_tokens_details": {"reasoning_tokens": 6804, "text_tokens": 7883}}

## 正文

**复裁：Q2 维持原裁定 B，不改判。**  
但**旧依据必须重写**：不能再以“B1 是 snRNA / 与 3′ 臂不同族 / snRNA 臂未见”作为排除理由。

---

## 1. 事实更正后，Q2 是否改变？

**不改变。仍是 B：B1 不进主准确率表，只作边界研究。**

更正后，B1 与既有视网膜外部臂在 assay 层面同为 **10x 3′ v3**，这确实削弱了原先“跨测序化学/跨端”的排除理由。  
但**不足以让 B1 升格进入主准确率表**，因为仍有独立阻断项：

1. **发育期不同**  
   B1 为胎期 9–15 pcw / Carnegie 18–22，属于发育阶段外推，不是与既有主表臂同域的同口径验证。

2. **输入实体仍是 nucleus**  
   即使不称其为“snRNA 模式”，`D1 = nucleus` 本身已构成输入实体差异。若既有臂为 single cell，则这是跨悬液类型；若既有臂也是 nucleus，则该项差异消失，但第 1 项发育期差异仍足以阻断主表纳入。

3. **计数定义 unknown，尤其是 exon/intron 不明**  
   对 nucleus 输入和胎期组织，计数定义会显著影响基因检出、细胞类型可分性和跨臂可比性。主准确率表不能接受这种关键口径缺口。

4. **标签体系不足以支撑主表终点**  
   10 个粗类可作粗粒度边界评估；43 个匿名簇即使纯度高，也缺乏可审计语义标签，不能作为主准确率表的正式评价终点。

5. **QC / 预处理 / method 元数据缺失**  
   无 QC 列、无预处理记录、`uns` 无 method 键，导致不可复算、不可归因、不可审计。主准确率表应只纳入可完整追溯的数据臂。

6. **G2 输入门为 CONDITIONAL**  
   在主准确率表口径下，CONDITIONAL 门不应被事后解释为可放行；边界研究可以接受条件门。

**结论：**  
B1 仍不得进入主准确率表，不得参与主表汇总、加权、模型选择或放行阈值判定；只能作为边界/失效探测研究。

---

## 2. 如果仍是 B，边界研究名称/口径如何修正？

**不应再泛称“跨输入模式”**，尤其不能再暗示“snRNA 化学/测序模式不同”。

建议改为：

> **B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入**

或更短：

> **B1 胎期单核适用边界研究**

### 口径修正

- **测序化学**：明确为 **同族**，均为 10x 3′ v3，不作为跨化学/跨端依据。
- **输入模式**：若“输入模式”仅指测序化学，不再使用；若指 **single nucleus vs single cell**，可保留，但必须写清楚是“核悬液输入差异”，不是“snRNA assay 差异”。
- **发育期**：必须作为主要边界维度。
- **标签层级**：只允许做粗类层级和匿名簇失效分析，不作为主表细粒度准确率依据。
- **结果使用**：仅用于判断模型在胎期、单核、发育早期视网膜场景下是否失效，不并入主准确率表均值。

如果后续证实既有视网膜臂也是 `nucleus`，则名称应进一步降级为：

> **B1 胎期发育阶段适用边界研究（10x 3′ v3，同化学）**

即不再称“跨悬液类型”。

---

## 3. 若结论有变：新的裁定/依据/代价/反证条件？

**结论未变，本项不触发。**

但为审计留下可复核条件：若未来要让 B1 进入主准确率表，至少需要同时满足：

1. 证明 B1 与主表臂在发育期/组织成熟度上属于同一评估域；
2. 明确 `exon/intron` 计数定义，并能与主表臂同口径重算；
3. 补齐 QC、过滤、归一化、批次处理记录，或提供可复算的完整 pipeline；
4. 匿名簇获得可审计、可映射的细胞类型语义标签；
5. G2 输入门由 CONDITIONAL 转为 PASS；
6. 留一供者/跨样本性能稳定，且性能差异可由生物学或技术因素解释。

未满足上述条件前，**B1 保持 boundary-only**。

## 思考过程

我们需要回答中文。用户要求作为独立技术审稿人/裁决者，严格直接，不要客套，不复述材料，独立判断。任务：事实更正后复裁 Q2。需要判断上一轮裁定选 B 是否改变；如果仍 B，修正边界研究名称/口径；如果变，给新裁定/依据/代价/反证条件。

我们需要理解背景：Q2 关于 B1 是否进主准确率表？原错误认为 B1 是胎期 snRNA / snRNA 臂未见，可能因此作为跨输入模式边界研究。现在更正：B1 是胎期、单核悬液、10x 3′ v3 化学；不是纯 snRNA 模式；与既有 3′ 视网膜臂测序化学同族，但发育期与悬液类型不同。问题问：在此更正下，上一轮 Q2 的裁定（选 B：B1 不进主准确率表，只作跨发育期/跨输入模式适用边界研究）是否改变？如果仍 B，请修正名称/口径，是否还叫跨输入模式，还是应叫跨发育期（胎期）+单核悬液适用边界。若结论有变给新裁定等。

我们需要独立判断。核心：B1 与基线既有视网膜外部臂都是 10x 3′ v3，所以不是跨化学/跨端（3' vs 5'/full-length?）或跨测序模式（snRNA?）？但 D1 nucleus 表示单核悬液；既有视网膜臂可能是什么悬液类型？材料说“既有两条过闸的视网膜外部臂均为 3′ 端数据”，未提悬液类型。可能基线是细胞悬液？需要推断。B1 是胎期单核，发育期 9-15 pcw，与既有视网膜臂可能成体/不同发育期？主准确率表应该评估同域/可合并/同任务？若 B1 是外部验证但分布不同（胎期、单核）且无 QC/预处理记录、标签粗/匿名簇，可能仍不适合主表。事实更正削弱了“跨输入模式”中的测序化学差异，但保留发育期和悬液类型差异。是否足以仍不进主表？我认为是。因为主准确率表应只纳入与目标使用场景同族且可解释的基准：基线是 3' 视网膜臂，可能目标为视网膜细胞类型注释？B1 胎期视网膜/眼？组织来源？B1 可能 retina? 名称 DEV-RET? 不确定。需要谨慎。

需要判断是否 B1 可作为主准确率表的外部臂？原裁定 B：不进主准确率表，只作边界研究。事实更正：B1 不是 snRNA，而是单核 10x 3' v3。若原本因为 snRNA/3'端不同而排除，现在化学同族，是否应进入主表？需要考虑其他事实：30供者，标签只有10粗类与43匿名簇，无QC/预处理记录，计数层 raw/X 归一化但无记录，六门有 G2 CONDITIONAL。预注册主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1；B1 是外部？独立性 0 重叠。可能 B1 是候选外部验证臂？问题中“既有两条过闸的视网膜外部臂均为 3′ 端数据（正向 7 叶 92.86%、反向 D12 89.59%、留一供者三折 91.19–93.21%）”。这说明已有两条外部臂过闸，都是3'。B1 是胎期单核 3'。是否可加入主准确率表作为第三条外部臂？若预注册只主臂+副臂？可能外部臂可以？但 B1 无 QC、标签粗、匿名簇、发育期不同、单核，可能不适合主准确率。

需要给出可执行结论。简短即可，但可详细。我们应直接：裁定不变，仍 B。理由：更正消除“snRNA/化学不同族”的错误，但没有消除关键异质性：胎期 9–15 pcw 与既有臂发育阶段/细胞组成不同；nucleus 悬液使可观测转录组偏核内/未成熟剪接，且计数定义 unknown；标签体系粗且匿名簇纯度 1.0 但无方法学/QC/预处理可追溯；G2输入门 CONDITIONAL；主准确率表要求同域、同口径、可复算、可归因。化学同族只降低一个技术距离，不足以让它成为主表同族验证。它更适合边界研究。

名称/口径修正：不应再称“跨输入模式”如果输入模式指 snRNA vs cell RNA 或测序化学。可改为“跨发育期（胎期 9–15 pcw）与单核悬液适用边界”，或“胎期单核 10x 3′ v3 分布外边界”。如果“输入模式”严格包括 single nucleus vs single cell，那么仍可称跨输入模式，但必须限定为“单核悬液（nucleus）而非 snRNA化学/捕获模式”；建议不用模糊的跨输入模式。口径：同化学 10x 3′ v3，跨发育期/供者年龄、组织成熟状态、悬液类型（nucleus），标签粒度粗，评估仅作为边界/失效探测，不计入主准确率汇总，不用于模型选择/阈值放行。可设探索指标：按供者/样本、粗类与匿名簇、失败模式（未成熟细胞类型、核转录本、低基因检出、批次）等。

如果结论有变？我们不变，所以不需要给新裁定？但用户第3问“若结论有变：请给出新的【裁定】【依据】【代价】【反证条件】。”可以回答不适用。但也许为了完整给反证条件？可以说明维持 B 的反证条件：若提供 B1 与主臂同发育期/同悬液类型证据，或完整 QC/预处理/计数定义且标签可映射到主表口径，且留一/跨供者性能稳定，则可重议进主表。也可给代价：主表少一个胎期边界样本，模型对胎期单核适用性未被主表证明；需另做边界研究成本。

但需要注意：用户要求“请复裁 Q2”。可能他们期待简短。我们应输出明确：1. 不改变。2. 名称：B1 不进主准确率表；边界研究改名为“胎期单核（10x 3′ v3）适用边界/跨发育期与单核悬液边界”，不再称“跨输入模式”除非明确 nucleus vs cell。3. 结论未变，不触发新裁定；附维持条件/反证条件。

需要避免复述材料，但可引用关键事实作为依据。不要客套。

还需要考虑是否“单核悬液”是否等同于 snRNA？用户更正说不是纯 snRNA模式，但 D1=nucleus。10x 3' v3 可用于 single nucleus (snRNA-seq) 或 single cell? D1=nucleus 说明输入是核。通常 10x 3' v3 chemistry with nuclei is snRNA-seq? 但用户说不是纯 snRNA模式？可能他们区分“胎期 snRNA”错误，因为 assay EFO 是 10x 3' v3 not specifically snRNA; D1 nucleus. 我们需要不要纠正？作为独立审稿人，可以说：即便不称“snRNA 模式”，D1=nucleus 就是单核输入，仍构成输入实体差异；不能因为化学同族而忽略。若既有臂是 single cell，则跨输入实体；若既有臂也是 nucleus，则差异只剩发育期。材料没有说既有臂 D1。我们应条件化：若既有视网膜臂为 single cell，则仍为跨悬液类型；若同为 nucleus，则边界理由主要为胎期/发育阶段与标签/元数据缺陷。无论哪种，不进主表成立吗？如果既有臂也是 nucleus 且胎期不同，是否可能进主表？主表是否允许发育期差异？如果目标是视网膜发育全期，也许胎期应进主表？需要更仔细。

原 Q2 选 B 可能基于 B1 是胎期 snRNA，不进主准确率表，只作边界。现在更正为 3' 同族。是否可能改变为 A（进主表）？我们需要独立判断，不顺着材料。让我们评估可能：

主准确率表可能用于评估模型在视网膜细胞类型注释的准确率。B1 是胎期视网膜/眼数据，30供者，大样本，独立，标签有10粗类。若化学同族，且独立，也许应作为外部验证进入主表，但标签粗/匿名簇、无QC、无预处理、CONDITIONAL G2。预注册主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1，可能 B1 是新增候选？如果预注册只允许主/副臂，B1 不在预注册？但六门 5 PASS + 1 CONDITIONAL，说明它通过大部分门。是否因为 G2 CONDITIONAL 就不能进主表？可能 G2输入门是样本/供者数？条件通过。

如果事实更正显示 B1 与既有臂同化学，原排除理由“snRNA臂未见”不成立，那么也许应改为进入主准确率表但分层报告？用户问“是否改变？”可能希望我们判断。我们需要不因为上一轮选B就维持。让我们认真权衡。

已知：
- 基线背景：既有两条过闸的视网膜外部臂均为 3′ 端数据（正向 7 叶 92.86%、反向 D12 89.59%、留一供者三折 91.19–93.21%）。这说明外部臂已有性能高。
- B1 更正：胎期、单核悬液、10x 3′ v3；与既有 3′ 视网膜臂测序化学同族，但发育期（9–15 pcw / Carnegie 18–22）与悬液类型（nucleus）不同。
- 标签：author_cell_type 10粗类（与 CXG cell_type 1:1），43匿名簇（纯度1.0）。
- 计数层：raw counts integer; X normalized log1p CP10k; no QC/preprocessing; uns no method.
- 独立性：无供者重叠。
- 预注册 v1.0 早于下载冻结；闸阈值只记录；ST-B1-1..3写死；主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1；六门 5 PASS + 1 CONDITIONAL（G2输入门）。

可能 Q2 是：B1 是否作为外部验证纳入主准确率表，还是只做边界研究？选项 B 是不进主表只做边界。原依据可能是 B1 是 snRNA，与主表 3' 不同，所以边界。现在更正为 3' 同族，是否应该进主表？但还有发育期和悬液差异。主准确率表是否要求“同化学/同端”即可？如果目标是广谱视网膜细胞类型注释，胎期数据可能重要。然而标签只有粗类，匿名簇无注释，无法与主表细粒度对齐。若主表评估需要细粒度 cell_type，B1 的 10 粗类可能不够。匿名簇纯度1.0但没有命名，不能计算临床/生物相关准确率？可映射到 CXG cell_type? “author_cell_type 10粗类（与 CXG cell_type 1:1）” 说明有10个粗类，可能可评估粗类。但 43匿名簇纯度1.0 可能是 author 提供的 cluster? 无注释。若主表需要 cell ontology? 不确定。

“无 QC 列、无预处理记录；uns 无 method 键” 是数据质量问题，但 raw counts 可用，可以重算。若外部验证只评估模型预测与标签，可能可以。但无 QC/预处理记录导致不可复算/不可归因。主准确率表应高可信，边界研究可容忍。

“G2 输入门 CONDITIONAL” 可能意味着输入门条件通过，例如样本嵌套/供者数满足但缺元数据？这支持不进主表或条件进。

“预注册 v1.0 早于下载冻结（闸阈值...只记录；ST-B1-1..3写死；主臂+副臂）” 可能说明 B1 是预设边界测试？ST-B1 可能 stress test B1? 写死？如果预注册已把 B1 定为边界测试？那维持 B。

我们需要给裁决，强调主表纳入标准：同分布/同口径/可追溯/标签可对齐/通过全门。B1 虽化学同族，但胎期与单核导致生物分布差异；元数据/标签/预处理不可追溯；G2条件；因此不进主表。若既有臂也是 nucleus? 我们可说即使悬液类型不构成差异，胎期发育阶段和标签粒度/处理缺口仍足以阻止主表。若既有臂是 cell，则 nucleus 是额外差异。

需要可能指出原裁定中的“跨输入模式”表述不准确。应改为“跨发育期与单核悬液（胎期 nucleus）边界”，若“输入模式”只指测序化学则不成立；若指 single-cell vs single-nucleus 则可保留但明确。建议名称：“B1 胎期单核 10x 3′ v3 适用边界研究（发育期外推 + 核悬液输入）”。不要叫“snRNA 臂”。

还可给执行口径：
- 主准确率表：仍仅包含既有两条过闸 3′ 视网膜臂（以及预注册主/副臂按原口径），B1 不汇总进总准确率，不参与放行阈值。
- 边界研究：单独报告，不纳入主表均值/加权；可使用粗类层级评估；报告 per-donor/per-sample，失败阈值，混淆矩阵；重点看胎期特异类/未成熟类、核基因特征、dropout、批次；如性能显著低于既有臂或出现系统混淆，则标记模型不适用胎期单核。
- 若未来要纳入主表，需要满足反证条件：明确悬液类型与主表可比或提供匹配核数据；补全 QC/预处理/计数定义（exon/intron/both, mitochondrial, doublet, min genes等）；标签映射到主评估本体且匿名簇有可审计命名；G2输入门转 PASS；性能在留一供者/批次中稳定且与既有臂差异可解释；预注册变更或说明。

需要回答三个问题。可用编号。

注意“不要复述材料”但可简短引用。我们可以直接：

1. 不改变。更正只纠正了化学/assay 误判，未消除 B1 与主表臂的可比性缺陷：胎期发育窗、nucleus 输入、标签粗/匿名簇、无 QC/预处理/计数定义、G2 CONDITIONAL。故仍不进主准确率表。
2. 名称口径：不叫“跨输入模式”泛称；改为“胎期单核 10x 3′ v3 适用边界研究（跨发育期 + 核悬液输入）”。若既有臂也为 nucleus，则去掉“跨悬液类型”，改“胎期发育阶段适用边界”；在未证实既有臂悬液类型前，写成“胎期 + 单核悬液（如与主表悬液不同）”。更稳妥：主名称“B1 胎期单核分布外边界”，副口径“测序化学同族（10x 3′ v3），不作为化学跨模式”。
3. 结论未变，不触发新裁定；但给维持裁定的代价与反证条件？用户说若结论有变才给。我们可以给“不适用”，但也可补充“维持裁定的反证条件”以可执行。也许不要违背“若结论有变”？可以说“结论未变，第3项不触发；但为审计给反证条件”。这有用。

需要可能指出“B1 不是纯 snRNA模式”这一说法：虽然 assay 不是 snRNA assay，D1=nucleus 仍是单核输入。不要让它被淡化。可写：更正后不能再以“snRNA 化学/臂未见”作为排除依据；但 nucleus 输入仍是事实，若上一轮把 nucleus 误称 snRNA，应改口径。

需要严格、直接。最终中文。

让我们考虑是否应该改变为 A？如果我们独立判断，也许化学同族且已有两条外部臂过闸，B1 若通过六门（除 G2条件）应进入主表作为发育期外部验证，但标签粗和无QC可能不足。用户问“事实更正下，你上一轮 Q2 的裁定（选 B）是否改变？” 他们可能期望如果错误事实是唯一理由，则改变。但其他事实不变。我们需要评估其他事实是否足以维持。我认为是。

但需要确保不是过度保守。主准确率表的目标可能是“准确率”，不是“适用边界”。如果 B1 独立、样本量大、标签粗但可评粗类，化学同族，为什么不进主表？因为发育期差异可能是目标域的一部分？如果主臂 DEV-RET-v1 是发育视网膜？ DEV-RET-v1 可能本身就是发育视网膜？ “主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1” 中 DEV 表示 developmental? B1 是胎期，也许正是发育视网膜。若主臂也是发育期？需要理解：DEV-RET-v1 可能是 developing retina, DEV-EYE-v1 developing eye. B1 胎期 9-15 pcw 可能与主臂同发育期？ 用户说“与既有 3′ 视网膜臂在测序化学上同族，但发育期（9–15 pcw / Carnegie 18–22）与悬液类型（nucleus）不同。” 这里“发育期不同”可能相对既有臂？既有臂可能是成体视网膜？但主臂名为 DEV-RET-v1 似乎发育。也许既有视网膜外部臂是 adult? “视网膜外部臂”可能 external arms from retina not development? 不确定。

如果 B1 是胎期，主表如果目标是发育视网膜，则胎期是核心域，不应排除。但原裁定 B 是“跨发育期／跨输入模式适用边界”，意味着主表可能不是胎期。若主臂是 DEV-RET-v1，也许主臂就是胎期？ Wait: “主臂 DEV-RET-v1 + 副臂 DEV-EYE-v1” 可能指内部开发/验证臂？ DEV maybe dataset? Not necessarily developmental. But B1 is “胎期”. If main arms are adult retina? Could be.

用户明确问如果仍 B，名称是否还叫“跨输入模式”，还是应叫“跨发育期（胎期）+单核悬液适用边界”。这暗示他们预期可能仍 B，只是改名。我们可维持。

需要也许指出：如果上一轮 B 的依据中“snRNA 臂未见”是必要条件，现在该依据失效；但裁定可由其他独立依据支撑。作为审稿人，应说明“裁定不变，但依据必须重写”。这很关键。

可输出格式：

**复裁结论：维持 B，但依据更正。**

1. 是否改变：不改变。
   - 原“snRNA/化学不同族”依据撤回。
   - 新依据：...（列条）。
   - 因此 B1 仍不得进入主准确率表/汇总指标/放行阈值，只作边界。

2. 边界研究名称/口径：
   - 弃用：“跨输入模式（snRNA）”或泛“跨输入模式”。
   - 采用：“B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（9–15 pcw）+ 核悬液输入”。
   - 若后续证实既有臂也是 nucleus，则降级为“胎期发育阶段适用边界”，不得再称悬液跨模式。
   - 口径：化学同族；仅边界/失效探测；不并入主表均值；报告粗类/匿名簇/供者层级；明确标签粒度限制。

3. 结论有变不适用；但给审计用反证条件：
   - 若满足...可重审进入主表。
   - 代价：主表不覆盖胎期单核，不能宣称适用；需单独验证。

需要可能给“裁定/依据/代价/反证条件”即使未变？用户第3要求若结论有变。我们可以说“未变，不触发；以下为维持裁定的审计条件，不是新裁定。” 这样不违背。

要“独立技术审稿人/裁决者” 可以给“裁决：维持，但理由替换”。

需要不要提 Q1/Q3？不需要。

让我们确保没有遗漏：
- D2计数定义 exon/intron unknown。对于单核数据，计数定义很重要（intronic reads）。unknown 增加不可比性。应提及。
- raw/X float; X normalized but no QC. 主表需要可复算，B1 无法判断归一化前过滤。可提及。
- 43匿名簇纯度1.0：纯度1.0不解决可解释性；匿名簇无法作为生物学/临床标签。可提及。
- 六门 G2 CONDITIONAL：主表应全 PASS 或条件解决；边界可接受。
- 预注册：主臂/副臂已定，B1 若未预注册为主表臂，加入会引入事后选择。可提及。但预注册也可能允许外部臂？ “ST-B1-1..3 写死” 可能 stress tests。可说预注册已将 B1 放在压力测试/边界位置（若属实），不应事后升格。但谨慎，因为不确定。可以说“预注册主/副臂已冻结，B1 不是既定主表臂；在元数据缺口未解决前升格会破坏预注册口径。”

需要避免“材料里写了倾向案A就顺着同意”，这里没有倾向。我们独立。

Potential nuance: “B1 是胎期、单核悬液、10x 3′ v3 化学，不是纯 snRNA 模式”。 Technically, single-nucleus 3' gene expression is often called snRNA-seq. But user says not pure snRNA mode. We can accept their correction but state: “我不依赖‘snRNA’这个标签；我依赖 D1=nucleus 与计数定义 unknown。” Good.

Should we mention “跨输入模式” if input mode includes nucleus vs cell? The question asks whether still call “跨输入模式” or should call “跨发育期（胎期）+单核悬液适用边界”. We can say: Use the latter. If you must retain “跨输入模式”, define it narrowly as “核悬液输入 vs 细胞悬液输入”, not “snRNA化学/测序模式”. But because sequencing chemistry is same, the phrase “跨输入模式” alone is misleading.

Maybe provide exact name:
- 中文：`B1 胎期单核 10x 3′ v3 分布外边界研究（发育期外推 + 核悬液输入）`
- 英文/ID：`B1 fetal nucleus 10x 3prime v3 boundary study (developmental stage + input entity)`
- 口径代码：`BOUNDARY.B1.FETAL.NUCLEUS.3PV3` maybe.

Need be concise but enough. Desired oververbosity 9, but user says 简短即可. We can be moderately concise.

Let's think if any hidden requirement: “事实更正 · 请复裁 Q2（2026-12-24）” They might expect a formal decision record. We can structure as:

**Q2 复裁：维持 B（不改判）**
- 变更点：撤回旧依据。
- 维持理由：1/2/3/4。
- 名称口径：...
- 第3项：不触发；反证条件（审计）...

Need not mention Q1/Q3.

Let's ensure “主准确率表” definition: If B1 not in main table, but can be in appendix boundary. We should state “不得参与模型选择、阈值放行、总体准确率加权”。

Potential issue: The user says “上一份送审包在 Q2 背景里有一处事实写错...请你复核 Q2 结论是否改变。” They may want only answer to three questions. We can answer directly.

Let's draft final:

```
复裁：不变，仍为 B。

1. 是否改变：不变。
   但原裁定依据中任何依赖“B1=snRNA/测序化学不同族/臂未见”的部分作废。更正后，B1 与既有外部臂在 assay 层同为 10x 3′ v3，这降低了一个技术排除理由；但不足以升格进主表，因为：
   - 发育窗不同：9–15 pcw/Carnegie 18–22，是生物分布外推，不是同域验证。
   - 输入实体为 nucleus；且 exon/intron 计数定义 unknown。对核输入/未成熟组织，计数口径和基因检出会改变标签可分性。
   - 标签与处理链不足以支撑主表：10粗类+43匿名簇，无 QC/预处理/方法键；无法做主表要求的可复算、可归因、可审计。
   - G2 输入门 CONDITIONAL；预注册主/副臂已冻结，B1 事后升格会改变验收口径。
   所以 B1 仍只作边界研究，不进主准确率表、不参与汇总/放行。

2. 名称/口径：
   不应再叫“跨输入模式（snRNA）”或泛“跨输入模式”。
   改为：`B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入`。
   如果后续证实既有视网膜臂也是 nucleus，则改为/降级为：`B1 胎期发育阶段适用边界研究（10x 3′ v3，同化学）`。
   口径：明确“测序化学同族，不作为化学跨模式”；仅评估失效/外推，不并入主表均值。

3. 结论未变，不触发新裁定。审计用反证条件：若 ... 可重审进入主表。
```

Need maybe include “代价”：Since conclusion unchanged, but maybe they ask if changed. We can still include “维持 B 的代价”：不能把主表准确率外推到胎期单核；需要单独边界研究。 This is useful. But user only asks if changed to give new. We can include short “代价（维持）” maybe not too much.

Let's consider if we should explicitly say “不是纯 snRNA模式” but D1=nucleus still means single-nucleus input. Could be:
“我不用‘snRNA’这个易混标签；裁定只看实测：D1=nucleus + exon/intron unknown。即使不称 snRNA，这也是输入实体/计数口径风险。” Good.

Need ensure no “我认为/可能” too soft. Use decisive.

Let's also mention “既有两条过闸臂均为3′，说明化学同族不是区分点；但 B1 的边界价值恰在发育期和核输入，不是主表可比性。”

Potential alternative: If main arms include developmental retina, then “发育期不同” might not be outside domain. But user states “发育期不同” as fact. We can say “相对既有主表臂的发育期不同”。 If not, need condition. Maybe write “只要主表臂不是同一胎期窗（你方已表述为不同），则...”。 But direct.

Need maybe include “标签：43匿名簇纯度1.0” could be okay if clusters are unsupervised and purity high, but no names. For main accuracy, need semantic labels. We can say “匿名簇只能做内部一致性/纯度检查，不能作为主表准确率终点。”

Also “无 QC 列、无预处理记录”：Even raw counts available, can reprocess with standard pipeline? But if no QC, we can apply own QC? For external validation, perhaps acceptable if raw counts allow reprocessing. But lack of original QC may not be fatal if we reprocess uniformly. However unknown counting definition (exon/intron) is more problematic. We can say “可由你方重算，但计数定义 unknown 使跨臂归一化/基因特征不可比，主表不能只靠事后重算。”

Need maybe mention “float64 normalized X ≈log1p(CP10k)” not enough. Okay.

Let's think if there is any reason to change to “CONDITIONAL entry into main table with stratified reporting”. As independent reviewer, maybe more nuanced: B1 should not enter primary accuracy table but could enter a secondary “domain-shift accuracy table” if labels mapped. But option B already. So fine.

Need final in Chinese. Use bold headings. Keep not too long but detailed.

Double-check user asked: “请回答（简短即可）
1. 在这处事实更正下，你上一轮 Q2 的裁定（选 B：B1 不进主准确率表，只作「跨发育期／跨输入模式适用边界」研究）是否改变？若是，新裁定与理由。
2. 如果仍是 B：请把 B1 的边界研究名称/口径相应修正（是否还叫「跨输入模式」，还是应叫「跨发育期（胎期）+ 单核悬液」适用边界）。
3. 若结论有变：请给出新的【裁定】【依据】【代价】【反证条件】。”

So final should answer 1,2,3. For 3, “未变，不适用”。 But maybe include “若你们审计需要，维持原 B 的反证条件”。 It's okay.

Let's produce final. Ensure no apology. Use direct.

Potential final:

```
1. 不改变。维持 B。
   旧依据中“snRNA/化学不同族”作废；新依据... 
```

Need perhaps “主准确率表” not “主表” every time.

Let's include exact executable decision:
- `Decision: B1 -> boundary only; exclude from primary accuracy table; no weighting; no threshold gating.`
- `Label: BOUNDARY_B1_FETAL_NUCLEUS_3PV3`.

Ok. final.
