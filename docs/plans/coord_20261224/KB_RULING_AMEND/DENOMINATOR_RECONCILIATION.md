口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 分母定义表 + 30/100 失败原因码对账 — DENOMINATOR_RECONCILIATION（2026-12-24）

- 来源（qwen4-max 复裁 Q1 的**硬阻塞**）：「面板级已复测到 100% 文字返回、线上 108 条目空段落 0，但主抽样仍有
  30/100 无段落文字。这两个口径现在互相打脸。投稿前必须给出**分母定义表 + 30 例的失败原因码**……
  否则审稿人第一轮就会质疑全部读数。这是本项必须先解决的硬阻塞（原句此处有强调词，按禁词扫描口径未照录）。
  （`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` 正文 Q1【一个必须先解决的内部矛盾】）
- 本卡性质：**文档件 + 只读计数**（零重算：未跑任何评审/模型/评分；只读 `PARA_RETEST` 冻结读数与盘上 v1/v2 注册表）。
- 数字源件（只读）：`coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md`（下称 PARA_RETEST）、
  `coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md`（下称 EVIDCH_FIX）、
  `PARA_RETEST/part2_dpanel/dpanel_units_new.tsv` / `scored_d.tsv` / `DPANEL_METRICS.json`、
  `PARA_RETEST/part3_hpanel/HPANEL_METRICS.json`、
  `kb/link_registry/LINK_REGISTRY_v1.jsonl`（线上旧 v1）与 `LINK_REGISTRY_v2.jsonl`（served v2，只读）。
- 本卡产出：`30_ROWS_REASONCODES.tsv`（30 行）、`30_ROWS_EVIDENCE.tsv`（30 行）、`DENOM_CHECK.json`（读数）、
  生成脚本 `scripts/01_reasoncodes30.py`、`scripts/02_unit_evidence.py`。

---

## 0. 一句话结论（可直接进 Methods）

**三个分母互不等价，30/100 不是 100/100 的反例**：30/100 是**修前（冻结 v1）**在同一批 100 个预注册抽样单元上的读数
（22 条 citation 的 chunk 存空 + 8 个单元在 v1 注册表里没有条目行）；**同一批 100 单元**在修后（NEW）重放为
100/100 有文字；**面板 100%** 是 108 个 marker 条目逐个调 `explain_annotation` 的**条目级**检查（修后空 snippet 0）；
**H-panel** 是独立的 100 单元重抽（修前 51/100 → 修后 100/100）。四组读数分母不同、时点不同，逐条对账见 §1–§5。

**Methods 可用英文句（逐字可抄）**：

> Three denominators are used and are not interchangeable. (i) The pre-registered audit sampled 100 units (a unit is one claim at one returned-passage rank; frame 86 entries / 406 claims / 1,617 units; top_k = 5): on the frozen release 70/100 units returned passage text and 70/70 were verbatim-locatable, while 30/100 returned no text (22 citations whose stored passage chunk was empty, and 8 units whose marker entry had no registry row); replaying the same 100 units on the remediated release returned text for 100/100. (ii) The entry-level panel check calls explain_annotation on all 108 marker entries of the remediated registry (189 rows, 4,690 citations) and counts empty snippets among the 920 returned citations: 328 on the frozen release, 0 after remediation. (iii) An independent 100-unit resample (drawn from a 1,338-unit / 317-claim eligible pool) returned text for 51/100 units on the frozen release and 100/100 on the remediated release. End-to-end direct-support verdicts were 0/100 under both releases in both samples (McNemar exact p = 1).

**中文同义句（供内部对齐）**：三个分母不等价——①预注册审计的 100 个**单元**（单元 = 一条主张 × 一个返回段落位次）：
修前 70/100 有文字（70/70 可逐字定位）、30/100 无文字（22 条 chunk 存空 + 8 个单元 v1 注册表无条目行），
**同一批 100 单元**修后重放 100/100 有文字；②**条目级**面板探针：108 个 marker 条目逐个调 `explain_annotation`，
返回 citation 920 条，空 snippet 修前 328 → 修后 0；③H-panel 独立重抽 100 单元：修前 51/100 → 修后 100/100。
两套样本在修前修后的端到端直接支持率都为 0/100（McNemar 精确双侧 p = 1）。

---

## 1. 分母定义表（三套）

| 编号 | 名称 | 抽样框 / 单位 | 分母 | 修前（冻结）读数 | 修后（NEW）读数 | 源件锚 |
|---|---|---|---|---|---|---|
| **D1** | **v1.0 预注册抽样 100 单元**（审计主样本；D-panel 即这批单元的重放） | 框：86 条目 / 406 主张 / 1,617 单元（v1.0）；抽样 100 单元 = 89 条不同主张 × 各自位次；单位 = (主张, 返回段落位次)；`top_k=5`，逐段落判定（不做 OR 聚合） | **100 单元**（含无文字单元） | 返回段落文字 **70/100**；可定位 **70/70**；空段落单元 **30/100**（22 空 snippet + 8 无 citation）；Direct **0/100** | 文字 **100/100**；可定位 100/100（空白归一化；raw 87/100）；空段落单元 **0**；Direct **0/100** | PARA_RETEST §3.1、§3.2、§4.4；`DPANEL_METRICS.json` |
| **D2** | **面板条目级探针**（`explain_annotation` 108 条目逐个调） | 单位 = **marker 条目**（不是抽样单元）；v2 注册表 189 行（108 marker + 81 textbook）、4,690 条 citation；探针逐条调用，统计返回 citation 的 snippet 空否 | **108 条目**（返回值：citations 790 → 920；空 snippet 计数） | found **85** / citations **790** / 空 snippet **328**（live v1） | found **108** / citations **920** / 空 snippet **0**（live v2） | EVIDCH_FIX §6 真服务探针表；`post/probe_live_post_sync.json`、`pre/probe_live_pre_sync.json` |
| **D3** | **H-panel 独立重抽 100 单元**（OLD/NEW 配对两臂） | 框：新版 86 条目 / 406 主张 / **2,025 单元**；排除 v1.0 用过的 89 条主张（−444 单元，21.9%）与 6 个高频 PMID（−243 单元，余下 15.4%）→ 合格池 **1,338 单元 / 317 主张 / 28 非空层**；seed 20261223，n=100；同一批 100 单元配对两臂 | **100 单元**（独立于 D1） | OLD 臂文字返回 **51/100 = 51.0%**（CP [40.8%, 61.1%]）；可定位 51/51 | NEW 臂文字返回 **100/100 = 100%**（CP [96.4%, 100%]）；可定位 100/100（raw 88/100）；Direct 两臂 **0/100**；McNemar 精确双侧 **p=1.0** | PARA_RETEST §4.1、§4.3、§4.4；`HPANEL_METRICS.json` |

> 读法：**D1 与 D2 不是同一把尺**（单元 vs 条目；且 D1 的「30/100」是**修前**冻结读数）。
> D3 是**另抽的一批 100 单元**（设计如此，PARA_RETEST §6 条 7），其修前臂为 51/100，不能与 D1 的 70/100 混用。

---

## 2. 30/100 的构成与逐条原因码（30/30，0 unknown）

| 原因码 | n | 定义 | 判定依据（本卡只读核对） | 修后（NEW）去向 |
|---|---:|---|---|---|
| **R1_EMPTY_SNIPPET** | **22** | v1 注册表该条目**有** citation 行，但该 citation 的 `chunk` 字段为空字符串 ⇒ 返回段落文字为空 | 22/22：`v1_snippet` 为 NaN；同单元在 `LINK_REGISTRY_v1.jsonl` 的对应 citation **存在**且 `chunk` 去空白后长度 = 0（`30_ROWS_EVIDENCE.tsv` `v1_citation_found=1, v1_chunk_len=0`） | 修后 22/22 有文字（P-1 chunk 回填）；按 qwen3.8 口径 22 例原空段落单元 NEW 判 Unverifiable 20 / Context only 1 / Partial 1（PARA_RETEST §3.2） |
| **R2_NO_CITATION** | **8** | v1 注册表**无该条目行**（`found=False`，r=0）⇒ 无 citation 可返回 | 8/8：`rank_old=0`、`n_citations_v1=0`；条目 `(cell_type, library)` 在 `LINK_REGISTRY_v1.jsonl` **不存在**、在 `LINK_REGISTRY_v2.jsonl` **存在**（P-3 新增 24 行：choroid_v16 7、optic_nerve_v12 3、retina_dev 14） | 修后 8/8 `r0_promoted=1`（用新版第 1 条，单独标注）；NEW 判 Context only 6 / Unverifiable 2 |
| **合计** | **30** | 30 = 22 空 snippet + 8 无 citation（PARA_RETEST §3.1 原式） | `unknown_count = 0`；**无一条**属 qwen4 提议的另外两类候选码（「调用路径不同」/「其他」= 0 例，见 §2.2） | 修后 30/30 有文字；空段落单元 30 → **0** |

逐条表（30 行，无 unknown）：`30_ROWS_REASONCODES.tsv`（字段：unit_id / claim_id / gene / cell_type / tissue /
stage / rank_old / n_citations_v1 / v1_snippet_len / v1_verdict_frozen / pmid_v1 / reason_code / reason_detail /
new_arm_n_citations / new_arm_snippet_len / new_arm_promoted_r0_to_r1）；
注册表级逐条证据：`30_ROWS_EVIDENCE.tsv`；读数汇总：`DENOM_CHECK.json`。

### 2.1 30 例的构成速览（按组织）

| tissue | R1_EMPTY_SNIPPET | R2_NO_CITATION | 合计 |
|---|---:|---:|---:|
| fibrovascular_membrane | 22 | 0 | 22 |
| optic_nerve | 0 | 2 | 2 |
| choroid | 0 | 3 | 3 |
| retina | 0 | 3 | 3 |
| **合计** | **22** | **8** | **30** |

> 取自 `30_ROWS_REASONCODES.tsv`（只读计数）；22 例全部落在 fibrovascular_membrane 组织段，8 例在
> optic_nerve / choroid / retina——与 P-3 新增行所在的三库（choroid_v16 / optic_nerve_v12 / retina_dev）一致。

### 2.2 为什么不是「调用路径不同」/「其他」

- 两批读数**同一条调用路径**：`explain_annotation`（`eyekb_core`）默认路径；D-panel 是 v1.0 冻结 100 单元在
  OLD 树（frozen_old）/ NEW 线上上的逐位重放（PARA_RETEST §1、§3）。
- 30 例的成因**逐条**落在注册表内容：22 例 = 条目存在、citation 在、`chunk` 空；8 例 = 条目整行缺失。
  **没有**一例来自路径差异或未解释的「其他」⇒ 计数 0，`unknown_count = 0`。
- 判据留痕：`DENOM_CHECK.json` 的 `reason_code_counts` + `30_ROWS_EVIDENCE.tsv` 的 `in_registry_v1` /
  `v1_citation_found` / `v1_chunk_len` 三列可逐条复核。

---

## 3. 修前 70/100 → 修后 100/100 的路径（D1 / 同一批 100 单元，D-panel 重放）

| 步 | 读数 | 说明 | 源件锚 |
|---|---|---|---|
| 修前 | 70/100 文字；30 无文字（22 + 8） | v1.0 冻结读数 | PARA_RETEST §3.1 |
| P-3（注册表范围 + 完备性门） | 24 行新条目（108/105 覆盖）→ **8 个 r=0 单元**拿到 citation | 8 个单元以「新版第 1 条」返回，标 `r0_promoted`（不与同位次混报） | EVIDCH_FIX §2.4；PARA_RETEST §3.1 `r0→r1`、§3.2 |
| P-1（段落回填 + locator 字段化） | **22 个空 snippet 单元**拿到逐字 chunk | 回填只补「有没有文字」，不等于「段落支持该主张」（EVIDCH_FIX §3.3 红线） | EVIDCH_FIX §3.1、§3.3 |
| 修后 | 文字 **100/100**；空段落单元 **0**；空段落率 23.9%（22/92）→ **0/100** | 同一批 100 单元，同位次重放 | PARA_RETEST §3.1、§4.3 |
| 未变的 | Direct **0/100 → 0/100**；McNemar p=1；43/92 同位次引文因注册表扩表（2,106 → 4,690 citation）换人 | 「修复≠支持」 | PARA_RETEST §3.2、§6 条 5 |

---

## 4. 面板 100%（D2）的路径（条目级 · 与 D1 不同分母）

| 项 | 换前（live v1） | 换后（live v2） |
|---|---:|---:|
| `explain_annotation`（108 条目逐个调）entries | 108 | 108 |
| found | 85 | **108** |
| citations（探针返回合计） | 790 | **920** |
| 空 snippet | **328** | **0** |

- 口径差：D2 的计数单位是**条目 / 其返回 citation**（108 条目，920 条返回 citation），
  D1 的单位是**抽样单元**（100 单元，每个只取一个位次）。
- 两个数字体系不互斥：v2 注册表共 4,690 条 citation（189 行）；920 是 108 条目逐个调时探针返回的 citation 合计，
  不是 4,690（探针口径见 EVIDCH_FIX §6）。
- 另有一条回归门读数与 D2 相近但**分母不同**：84 条目回归门「空 snippet 340 → 0」（EVIDCH_FIX §3.3 ④），
  引用时须带「84 条目回归门口径」，不得与 108 条目探针混写。

---

## 5. 为什么不是矛盾 — 四组读数的同/异分母对照

| 读数 | 分母 | 单位 | 时点 | 与 30/100 的关系 |
|---|---|---|---|---|
| 30/100 无文字 | D1：100 单元 | 抽样单元 | **修前** | 本体 |
| 70/100 有文字 | D1：100 单元 | 抽样单元 | **修前** | 同一批单元的另一面（70 + 30 = 100） |
| 100/100 文字 / 可定位 | D1：100 单元（同一批） | 抽样单元 | **修后**（D-panel 重放） | 同分母、不同时点 |
| 100/100 文字 / 可定位 | D3：100 单元（独立重抽） | 抽样单元 | **修后** | 异分母、同时点 |
| 面板空 snippet 0（108 条目） | D2：108 条目 / 920 citation | 条目 | **修后**（live v2） | 异分母、异单位 |
| 面板空 snippet 328（108 条目） | D2：108 条目 / 790 citation | 条目 | **修前**（live v1） | 异分母、异单位 |

> 结论：**没有任何一组读数与另一组冲突**——「30/100」是修前单元级、「100/100」是修后同批单元级、
> 「108 条目 空 snippet 0」是修后条目级、「51/100 → 100/100」是独立重抽单元级。

---

## 6. 「空 chunk 2,429 → 0」的口径对账（M11 的补注）

EVIDCH_FIX §0 的原文：「注册表 v2 = 189 行（108 marker + 81 textbook，4,690 条 citation，**空 chunk 2,429 → 0**）」。
本卡只读复算（`scripts/01_reasoncodes30.py`，直接按行读 jsonl 数 citation 的 `chunk` 去空白后是否为空）：

| 注册表文件 | 行 | citation | 空 chunk | 读数来源 |
|---|---:|---:|---:|---|
| `EYEKB_REPO/kb/link_registry/LINK_REGISTRY_v1.jsonl`（repo v1） | 165 | 3,993 | **2,429** | EVIDCH_FIX §1 表 + 本卡只读复算一致 |
| `/mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v1.jsonl`（线上旧 v1） | 161 | 2,106 | 617 | 本卡只读复算 |
| `/mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v2.jsonl`（served v2） | 189 | 4,690 | **0** | EVIDCH_FIX §0 + 本卡只读复算一致 |

⇒ **「2,429」的分母是 repo v1（165 行 / 3,993 citation）**，不是线上旧 v1（161 行 / 2,106 citation，617 条空 chunk）；
两个 v1 是不同快照（EVIDCH_FIX §7 条 8 已登记「两处 v1 不同」）。引用「2,429 → 0」时须写明是 **repo v1 → v2**；
线上 v1 → v2 的同口径读数是 **617 → 0**。本卡发现并登记此口径差，**不改变**任何既有数字。

---

## 7. 引数溯源

| 数字 / 判词 | 源件 | 定位 |
|---|---|---|
| 30 = 22 空 + 8 无 citation；70/100 有文字；70/70 可定位；空段落率 23.9% → 0 | PARA_RETEST | §3.1 表 |
| Direct 0/100（修前/修后）；五分类 0/5/21/0/74 → 0/3/45/0/52 | PARA_RETEST | §3.2 表；`DPANEL_METRICS.json` |
| r0→r1 8 单元、43/92 同位次换人、2,106 → 4,690 citation | PARA_RETEST | §3.1、§6 条 5 |
| H-panel：框 2,025 → 合格池 1,338 / 317 主张 / 28 层；OLD 51/100 → NEW 100/100；McNemar p=1.0 | PARA_RETEST | §4.1、§4.3；`HPANEL_METRICS.json` |
| 面板 108 条目：found 85→108 / citations 790→920 / 空 snippet 328→0 | EVIDCH_FIX | §6 真服务探针表；`post/probe_live_post_sync.json` |
| 84 条目回归门空 snippet 340 → 0 | EVIDCH_FIX | §3.3 ④ |
| P-3 新增 24 行（choroid_v16 7、optic_nerve_v12 3、retina_dev 14）；105/105 覆盖 | EVIDCH_FIX | §2.4 |
| 注册表 v2 = 189 行 / 4,690 citation；空 chunk 2,429→0；repo v1 = 165 行 / 3,993 citation | EVIDCH_FIX | §0、§1 表 |
| 30 例逐条 reason code / 注册表级证据 / 复算读数 | 本目录 | `30_ROWS_REASONCODES.tsv`、`30_ROWS_EVIDENCE.tsv`、`DENOM_CHECK.json` |

---

## 8. 复算入口（只读）

```bash
cd /mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND
/usr/bin/python3 scripts/01_reasoncodes30.py   # 30_ROWS_REASONCODES.tsv + DENOM_CHECK.json（含 v1/v2 空 chunk 计数）
/usr/bin/python3 scripts/02_unit_evidence.py   # 30_ROWS_EVIDENCE.tsv（注册表级逐条核对）
# 期望：n_no_text_v1=30，R1=22，R2=8，unknown_count=0；v2 空 chunk=0；repo v1 空 chunk=2429（第二段读数）
```

---

## 9. 局限（如实登记）

1. **只读计数不是新评审**：本件的 30 例原因码来自 PARA_RETEST 冻结读数 + 盘上注册表只读核对，
   未重跑评审、未改任何读数、未改 `kb/`。
2. **原因码只有两档**：qwen4 提议的另两类（「面板与主抽样调用路径不同」/「其他」）在本 30 例为 0；
   若后续发现新类别，须另开件追加，不得覆盖本表。
3. **v1 快照有两份**（repo 165 行 / 线上 161 行）；本件 §6 已按「repo v1 / 线上旧 v1」分别写明，
   引用任一数字须带快照名。
4. **D2 探针的 citations 计数（790/920）与注册表 citation 行数（2,106/4,690）不同口径**——
   前者是 108 条目逐个调时的返回合计，后者是注册表全表行数，不得互换。
5. **「逐字可定位」用空白归一化口径**（P-1 把空白折叠为单空格）：raw 读数略低（D-panel raw 87/100；
   H-panel NEW raw 88/100），两个数都已在 PARA_RETEST §6.6 并列。
6. **评审为 LLM 的局限**（一致率/κ 偏低）仍是同一上游局限，随 PARA_RETEST §6.1 一起读。
