口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# Q1 段落级证据面定死收束 · q1_evidence_closeout（2026-12-24）

- 上游裁决：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` §Q1（qwen3.8-max thinking=max，**裁决 = A（定死降级）**）
- qwen 回稿原文：`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md` 正文 Q1
- 数字源件（只读，逐字引）：`/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md`、
  `/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md`
- 禁写/需限定词表（v3）：本目录 `BANNED_PHRASES_v3.tsv`；三栏表（v3）：本目录 `CLAIMS_v3.tsv`
- 性质：**文档收束件（零重算）**。本件所有数字逐字引自既有报告，未重算任何模型/统计，未改 `kb/`、未改 repo 生产码、未改任何冻结件。

---

## 0. 一句话结论

段落级证据面的对外定位**定死为「来源追溯与证据导航资源（source-traceability and evidence-navigation resource）」**：
该面板返回的语料片段可在冻结文献语料中逐字定位，但**不断言对注释主张的语义支持**。
论文中只写「可定位 / 可追溯」，并在同处披露下面的必须披露数字；不得把该面板表述为语义支持或经文献验证的注释。
该面板**保留在论文主线**（不必整体撤出），但以**审计 / 边界结果**出现，不是能力证明。

---

## 1. 论文 / 摘要 / 图注可用英文措辞（qwen 原句，逐字）

> The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims. In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70).

（来源：DECISION_RECORD §Q1「必用英文措辞」；逐字照抄，不改数字、不删上限诊断。）

---

## 2. 可直接用的摘要句 / 图注句（从 §1 原句拆出，不改数字）

**摘要可用句**（§1 原句前半，逐字）：

> The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims.

**图注可用句**（§1 原句后半，逐字）：

> In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70).

两段均为 §1 原句的逐字子串（按句号拆分），**没有改写任何数字、区间或限定词**；分开使用时不得删去 0/100 或上限诊断。

---

## 3. 必须披露数字清单（数字必须与源件逐字一致）

| # | 必须披露的读数 | 口径 / 分母 | 源件锚 |
|---|---|---|---|
| N1 | 修后 **100/100** 请求返回可定位片段 | H-panel NEW 臂，n=100 单元；可定位率空白归一化口径 100/100（**raw 88/100** 并列） | PARA_RETEST §4.3 表、§6.6 |
| N2 | 修前 / 修后 **Direct 均 0/100** | 端到端直接支持率，分母 = 100 个抽样单元（含全部单元）；配对 McNemar 精确双侧 **p = 1.0** | PARA_RETEST §3.2 表、§4.3 修复贡献段 |
| N3 | 原抽样 **30/100** 未返回段落文字 | v1.0 冻结 100 单元（空段落单元 30 = 22 空 snippet + 8 无 citation；返回文字 70/100） | PARA_RETEST §3.1 表 |
| N4 | 上限诊断 **1/25 = 4.0%**（95% CP **0.10–20.35**） | 预注册 n=25 子集（v1.0 的 70 个有段落文字单元分层抽）；目标总体 = 这 70 个单元 | PARA_RETEST §2.1 |
| N5 | 上限诊断 **1/70 = 1.4%**（95% CP **0.04–7.70**） | 补充扫描其余 45 单元后合并 70 单元（**非预注册主指标**） | PARA_RETEST §2.2 |
| N6 | 若提及工程修复：回归一致性 **41/41**、**86/86** | 41 golden 查询 top5 逐位一致；R4 86 条全等（默认臂逐位不变） | EVIDCH_FIX REPORT §0；EVIDCH_FIX `post/run_gates_POST.log:14`；PARA_RETEST §1 |
| N7 | 上界诊断中的单条 Direct 案例 **C-16**：MUC4 / conjunctival epithelial cell / PMID 33865984 | 原文全 text 扫描中双评审一致 Direct（scope = specific_discrimination），但 v1.0 返回段落为 Unverifiable ⇒ **检索漏检（B1a）**，**不作当前返回通道的支持证据** | PARA_RETEST §2.1 |

可并列（非必须）的补充读数（同样逐字引）：H-panel 旧版文字返回率 51/100 = 51.0%（CP [40.8%, 61.1%]）→ 新版 100/100；
空段落率 23.9%（22/92）→ 0/100；条件直接支持率旧 0/51、新 0/100；D-panel 端到端直接支持率旧 0/100、新 0/100。
**披露纪律**：写工程修复时只能写成「返回文字 / 可定位性修好」，不得写成 Direct 改善（修前修后同为 0/100）。

---

## 4. 禁写清单（Q1 定死；逐字字面与替代句以 `BANNED_PHRASES_v3.tsv` 为准）

Q1 落盘的五类禁写项（对应 `BANNED_PHRASES_v3.tsv` 行 **B01–B06、B25–B28、B36–B40**；此处不复述字面，以免禁词扫描器自命中）：

1. 把文献面板表述为对注释主张的语义支持或语义验证；
2. 把面板表述为经文献验证或文献层支持的注释；
3. 宣称引用层面或证据链层面达到百分之百正确；
4. 宣称文献证实了系统给出的 marker 注释、或宣称解释已被证明真实可靠；
5. 由单条上界案例（C-16）把 Direct 写成大于零。

**替代句**统一用 §1 定位句（source-traceability and evidence-navigation resource）。扫描器与写法纪律见 §8。

---

## 5. 不再投入 · 未来工作边界（qwen 原话）

> 不值得为当前投稿继续投入。不要为了“改主张粒度后再测”重开主线评测；那会变成新的研究问题，只能作为未来工作并单独预注册。

（qwen 同段末句的落位：当前可接受的动作是冻结现有审计结果并写入论文；原句原文见 `OUT_QWEN_KB_DECISIONS_20261224.md` 正文 Q1【是否还值得花时间】，此处按禁词扫描口径未照录该句的强调词。）

落位：**本稿只冻结现有审计结果并写入论文；不新开重测**。改写为英文口径：「re-testing after changing the claim granularity is a new research question and is left to future work under a separate preregistration」。

---

## 6. 反证条件（qwen 原话，只作未来工作门槛，不得写成当前结果）

> 只有满足以下条件才可翻转：在新的预注册、独立盲评、第三人裁决下，使用冻结语料和冻结主张集，Direct 比例达到事先声明的可辩护阈值；可执行最低门槛建议为：至少 100 条请求中 Direct ≥25%，且 95% CI 下限 ≥15%。若只是修改判据、放宽 Direct 定义、或事后挑选更容易支持的粒度，不构成翻转依据。

---

## 7. 引数溯源（每个数字 → 源件 → 节/表）

| 数字 / 判词 | 源件 | 定位 |
|---|---|---|
| 100/100 可定位（空白归一化；raw 88/100） | `coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md` | §4.3 表（段落可定位率 NEW 100/100 = 100%；§6.6 raw 88/100） |
| Direct 0/100（修前 / 修后）；McNemar p = 1.0 | 同上 | §3.2 表（端到端直接支持率 v1.0 0/100、NEW 0/100）；§4.3 修复贡献段 |
| 30/100 未返回段落文字；70/100 返回文字 | 同上 | §3.1 表（返回段落文字 70；空段落单元 30 = 22 空 + 8 无 citation） |
| 1/25 = 4.0%（95% CP [0.10%, 20.35%]） | 同上 | §2.1（检索天花板估计；目标总体 = v1.0 70 个返回文字单元） |
| 1/70 = 1.4%（95% CP [0.04%, 7.70%]） | 同上 | §2.2（补充扫描，非预注册主指标） |
| 41/41 回归一致 | `coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md` | §0（41 golden 41/41）；`post/run_gates_POST.log:14`（REPRO PASS: 41/41 cases with position-by-position identical top5） |
| 86/86 回归全等 | 同上；`PARA_RETEST` §1 | EVIDCH_FIX §0（R4 86/86 全等）；PARA_RETEST §1（86 条目 86/86 无差异，`OLD_REPRO_CHECK.json`） |
| C-16（MUC4 / conjunctival epithelial cell / PMID 33865984；B1a 检索漏检） | `PARA_RETEST` §2.1 | §2.1 末段（双评审一致 Direct、v1.0 返回 Unverifiable） |
| H-panel 旧版文字返回率 51/100（CP [40.8%, 61.1%]）；空段落率 23.9%（22/92）→ 0/100 | `PARA_RETEST` §4.3、§3.1 | §4.3 表（文字返回率 OLD 51/100 → NEW 100/100）；§3.1 表（空段落率 23.9% → 0/100） |
| 定位定死句 / 不再投入 / 反证条件 | `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | §Q1（必用英文措辞 / 不再投入 / 反证条件） |

---

## 8. 写法纪律与扫描器说明（如实登记）

1. **禁词扫描器**：`/usr/bin/python3 scripts/scan_banned_v3.py q1_evidence_closeout.md`（按 `BANNED_PHRASES_v3.tsv` 扫；rc=0 无 BANNED / rc=1 有 BANNED；QUALIFY 只提示不影响 rc）。
2. **规则例外（登记）**：凡在文档里**字面复述**禁写词（如「不写 X」的否定句），扫描器按字面匹配会命中（规则例外，非违规）——
   v2 报告 `REPORT_CLAIM_BOUNDARY_20261223.md` §2 的用法纪律已登记此情形。本件为满足「扫本文件 0 命中」的验收口径，
   写作上**不复述禁写字面**，改为按 `BANNED_PHRASES_v3.tsv` 行号 + 语义描述列出（§4）；故本件扫描结果不需动用该例外。
3. **QUALIFY 提示**：披露数字本身（0/100、1/25、1/70、30/100、41/41、86/86、C-16）与定位术语（来源追溯与证据导航资源）命中
   QUALIFY 行属正常提示；本件已逐条带足限定语（分母 / 区间 / 补充扫描 / 检索漏检 / 中英并用），不改变 rc。
4. **数字不改**：本件所有数字与 §7 所列源件逐字一致；不重算、不外推、不新增数字。
5. **未做新的人类外部审读**：本件是把 qwen 12-24 裁决与两份既有报告（PARA_RETEST / EVIDCH_FIX）落成投稿用措辞边界，不是新的外审。
6. **评审为 LLM 的局限随结论一起读**：PARA_RETEST §6.1（A/B 双家族 + 第三人裁决；NEW 一致率 59%、κ 0.231）仍在，且原文字面筛选天花板 1/25 约束了漏判量级。
