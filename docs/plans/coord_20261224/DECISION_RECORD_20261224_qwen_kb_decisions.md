口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 裁决记录 · 2026-12-24 · KB 三项待裁事项（委托 qwen3.8-max thinking=max 代选）

- 用户令（2026-12-24）：「都可以，你qwen4 thinking=max帮我选一下」——授权以 qwen 大模型（本机实为 `qwen3.8-max`，LLM_CHANNEL provider，`thinking_budget=65536`）裁三项待决事项；PI 对三项均未表倾向（"都可以"）。
- 送审包：`PKG_KB_DECISIONS_20261224.md`（sha256 见 MANIFEST）
- 回稿：`OUT_QWEN_KB_DECISIONS_20261224.md`（usage: prompt 2,989 / completion 15,438 / reasoning 12,419；墙钟 351.6 s）
- 复裁包（事实更正 Q2 一处）：`PKG_FACT_CORRECTION_Q2_20261224.md` → `OUT_QWEN_Q2_CORRECTION_20261224.md`（墙钟 194.2 s）
- 性质：外部裁决意见，用于本线自主推进；不改任何冻结件、不改数据、不改生产码。

## 0. 三项裁决（qwen3.8-max 原判摘要）

| 事项 | 裁决 | 一句话 |
|---|---|---|
| Q1 段落级证据面定位 | **A（定死降级）** | 只能定为「来源追溯 / 证据导航资源」；不得写语义支持或文献验证；B 不成立（加限定仍暗示支持）；C 不必全撤（留主线，但以审计/边界结果出现） |
| Q2 B1 胎视网膜卷 | **B（不进主表）** | B1 不进主准确率表；只作适用边界研究（并列域适配闸、输入门缺陷、拒判行为） |
| Q3 扩搜截止 / C08 | **A（照 No-Go 执行）** | 12-30 到期无合格即停扩搜；不启动 C08 亚集；本周起转收束版 |

### Q1 必用英文措辞（qwen 原句，可直接用）

> The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims. In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70).

必须披露数字：修后 100/100 可定位；修前/修后 Direct 均 0/100；原抽样 30/100 未返回段落文字；1/25=4.0%（95% CP 0.10–20.35）；1/70=1.4%（95% CP 0.04–7.70）；若提工程修复须给 41/41、86/86；唯一 Direct 上界案例（C-16）须说明是检索漏检、不作当前通道支持证据。
不再投入：不为当前投稿继续投入；"改主张粒度后再测"= 新研究问题，只能未来工作+单独预注册。
反证条件（qwen 原话）：新预注册 + 独立盲评 + 第三人裁决 + 冻结语料/主张集，Direct ≥25% 且 95% CI 下限 ≥15%（另：只改判据/宽松 Direct/事后挑粒度不算）。

### Q2 复裁后仍为 B，但依据已重写（**事实勘误见 §2**）

- B1 **不进主准确率表**（不参与汇总、加权、模型选择、放行阈值）。
- 名称/口径（qwen 更正版）：**「B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入」**（短：B1 胎期单核适用边界研究）。测序化学 = 同族（10x 3′ v3），不得作为跨化学/跨端依据；发育期为主要边界维度；若既有臂亦 nucleus 则不再称「跨悬液类型」。
- 主阻断项：①发育期不同（9–15 pcw / Carnegie 18–22）；②D1=nucleus 输入实体差异；③`exon/intron` 计数定义 unknown；④标签仅 10 粗类（43 匿名簇不可作主表终点）；⑤QC/预处理/method 元数据缺；⑥G2 输入门 = CONDITIONAL。
- 硬约束（若未来进入任何准确率表）：统计单位=30 供者；只 10 粗类；22 叶→10 粗类映射运行前冻结；输入必须写清非 raw；低支撑类单列；供者级区间；域适配闸 C1≥0.90、C2≤0.25（C3 只记录）；任一硬阈值不过即 `OUT_OF_DOMAIN`；`PASS` 也不自动进主表，必须先预注册修正案并停车。

### Q3 与本周顺序（qwen 给）

顺序：①Q1 证据面收束（≈40% 时间，先冻结）；②B1 边界分析（≈35%）；③扩搜终审/收束整合（≈15%）+ 缓冲 10%。
- 12-30 23:59 前不启动 C08 亚集；到期无合格 → 落 `STOP_EXPANSION`。
- 扩搜仅保留最低限度候选表更新与 12-30 终审，不投入新算力。

## 1. 落地卡

见 `CARDS_DISPATCHED_20261224.md`（两张卡：KB-RULING-Q1Q3 收束件 + KB-B1-BOUNDARY 边界研究协议与域适配闸）。

## 2. 送审包事实勘误（诚实记录）

首发送审包 Q2 背景写「B1 是胎期 snRNA」——错。实测（B1_PRESCREEN 元数据节）：B1 `D1 = nucleus`、`D2 = 3prime`（10x 3′ v3，EFO:0009922）。已在复裁包中更正并请 qwen 复裁：Q2 维持 B，但依据重写（删去"snRNA 跨化学"论据，保留发育期 / 核悬液 / 输入门 / 粒度四类依据）。

---

## 3. 【追加 · 12-24 下午】PI 更正模型口径 → 用 qwen4-max 重裁（本节取代 §0–§2 的裁决依据）

PI 12-24 原话：「LLM_CHANNEL 那个是 qwen4max 啊，本机的是 qwen3.8 27b 这个不行的，重新来」。
⇒ §0–§2 用的是 AGENT_ROLE LLM_CHANNEL 的 `qwen3.8-max`，**不是 PI 指定的模型**，其裁决仅作历史留档。

**重裁**：model=`qwen4-max`，provider=`LLM_CHANNEL`（AGENT_ROLE config；三 provider 12-24 实测均通），thinking_budget=65536，墙钟 160.1 s。
- 送审包（已改 B1 实测事实）：`PKG_KB_DECISIONS_20261224_v2.md`
- 回稿：`OUT_QWEN4MAX_KB_DECISIONS_20261224.md`（正文 9,322 字，reasoning 25,443 字）

### 12-24 qwen4-max 三裁决

| 事项 | 裁决 | 与 qwen3.8-max 的差别 |
|---|---|---|
| Q1 | **A′**：不只是「降级为来源追溯/导航资源」，而是把「预注册证据支持性审计（Direct 0/100；来源侧上限 4.0%）」作为**方法学发现**写进主线与摘要；B、C 不成立 | 同向（A）；但新增：A′ 框架 + 新英文措辞 + 图注尾句 + 5 项必须披露数字（McNemar p=1、五分类分布、11/25、39/70=55.7% 等）+ **硬阻塞：30/100 与 100/100 的口径对账（分母定义表 + 30 例失败原因码）** + MCP 应返回 `support_status` 五态 + 禁止修 C-16 后重跑替换主表数字 |
| Q2 | **B**：不进主表；升级为「预注册、单次、定量的适用域闸压力测试」，n=1 案例研究，不作泛化 | 同向（B）；新增阻断理由=无 PMID/DOI ⇒ kb/lit 覆盖 0，构造性测不到连接主张；新增强制：N/T 语义核查（nasal/temporal vs normal/tumor，一票否决）、`raw/X` 整数断言、`X` 禁止进计数路径、供者=30、lens 不可估、crosswalk 冻结+宽严双政策、时间盒 ≤2 工程日+≤1 算力日、OUT_OF_DOMAIN 写成系统正向行为、IN_DOMAIN 时升级「次要臂」的条件 |
| Q3 | **A**：按 No-Go 执行；C08 正式 **CLOSED**（不是「弱候选」）；13 候选处置表 + 理由码；本周扩搜工时 = 0 | 同向（A）；新增：C08 状态改 CLOSED、13 候选逐条理由码、12-27 起搜索工时为 0、A4 主表须写死 `n_eff = 3 供者 / 1 研究 / 18 簇`、映射反转写成「政策敏感性的存在性证明」且「两个方向都未被确立」、MCP 接口对齐（12-31→01-05） |

### 派单（amend）
- `BRIEF_KB_RULING_AMEND_20261224.md`（Q1′/Q3′/A4 主表口径）
- `BRIEF_KB_B1_BOUNDARY_AMEND_20261224.md`（B1 报告补披露）
