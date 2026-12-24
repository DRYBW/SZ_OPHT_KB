口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 扩搜 No-Go 冻结规则 · qwen4-max 增量（追加段）— STOP_EXPANSION_RULE_AMEND（2026-12-24）

- 本件是 `KB_RULING_Q1Q3/STOP_EXPANSION_RULE_20261224.md`（下称 **STOP v1**）的**追加段**；
  **STOP v1 原件一字未改**（sha 见本卡 `REPORT_KB_RULING_AMEND_20261224.md` §2）。
- 依据：`coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` **§3 Q3 行**（qwen4-max 复裁，取代 §0–§2 的 qwen3.8-max 依据）；
  `OUT_QWEN4MAX_KB_DECISIONS_20261224.md` 正文 Q3 + 落地动作 7。
- 性质：**增量条款（零重算、零下载、零搜索）**。

---

## 1. 与 STOP v1 的关系

| 项 | STOP v1（qwen3.8-max 版） | **qwen4-max 增量（本件）** |
|---|---|---|
| Q3 裁定 | A（照 No-Go 执行） | **A（同向）**，另有增量强制项 |
| 合格候选 | 0 | 0（不变） |
| 截止 | 2026-12-30 23:59 | 不变 |
| C08 状态 | CONDITIONAL_WEAK / BORDERLINE（「弱候选」，须亚集） | **正式 CLOSED**（**不是「弱候选」**） |
| 13 候选 | 冻结候选表（verdict 列） | **13 候选逐条处置表 + 理由码** → 本目录 `EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv` |
| 扩搜工时 | 不投入新算力 | **本周扩搜工时 = 0**；**12-27 起搜索工时 = 0** → 本目录 `SEARCH_HOURS_ZERO_FROM_20261227.md` |
| 反证条件 | STOP v1 §3 六条 | 不变；qwen4 版三情景（① 候选出现 ② Q1 上限诊断被推翻 ③ 否则不延期）见 §3 |

---

## 2. 增量条款（A1–A5，落在 STOP v1 之上，不改 STOP v1 任何条款）

| 编号 | 条款 |
|---|---|
| **A1** | **C08 = CLOSED**（终态，不再是「备选/弱候选」）：理由码 = **供者 n=4 / 无角膜缘专属类 / 平台混合（10x 3′ v3 + Smart-seq2）**。记录位置：`EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv` C08 行（`disposition=CLOSED`、`reason_code=RC06_CLOSED_CONDITIONAL_WEAK`、`c08_closure` 列）。 |
| **A2** | **13 候选逐条给理由码**：9 类理由码、13/13 有码、0 悬空（候选表 `qualifies` 列 12 NO + 1 BORDERLINE，处置后 12 NOT_QUALIFIED_NO_GO + 1 CLOSED）。任何后续引用须带理由码，不得只写「不合格」。 |
| **A3** | **搜索工时 = 0**：本周扩搜新工时 = 0；**自 2026-12-27 起搜索工时记为 0**（台账与规则见 `SEARCH_HOURS_ZERO_FROM_20261227.md`）。扩搜侧只允许 paperwork（13 候选处置表 + 12-30 终审签署 + 主稿收束）。 |
| **A4** | **算力 = 0**：扩搜/收束侧不占 GPU/CPU 重算（qwen4 原话「算力 0」）。 |
| **A5** | **范围**：本件只覆盖扩搜侧；**不涉及** B1 输入门 / N/T 语义核查等 B1 卡事项。窗口内为 B1 单次闸运行留出的算力不属扩搜算力。 |

---

## 3. qwen4-max 版反证条件（三情景；与 STOP v1 §3 六条并存、不替代）

1. **①** 12-30 前出现候选，元数据层面即可验证：**≥8 独立供者、含目标粒度标签、单一化学、与基线池 / DEV-RET / DEV-EYE 零重叠** → 允许进表并按预注册流程评估。
   （STOP v1 §3 的六条同时满足版见 STOP v1 原文；本件只列 qwen4 摘要句。）
2. **②** Q1 的**上限诊断被复核推翻**，导致论文形态改变 → 重裁数据需求。
3. **③** 除此之外，**不延期**。

---

## 4. 引数溯源

| 判词 / 数字 | 源件 | 定位 |
|---|---|---|
| C08 正式 CLOSED、理由码；13 候选处置表；12-27 起搜索工时 = 0；本周扩搜工时 = 0 | `coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` | §3 Q3 行 |
| 落地动作 7：13 候选处置表 / C08 备选→CLOSED（n=4 / 无角膜缘类 / 平台混合）/ 完成判据（工时 0 + 无悬空候选） | `coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` | 落地动作 7；正文 Q3「本周时间/算力分配」 |
| 合格候选 = 0；13 候选；C08 原始 verdict | `coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md`；`KB_RULING_Q1Q3/EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv` | §0、§3 表、§4 |
| 13 候选处置 + 理由码（本卡产出） | 本目录 | `EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv` |

---

## 5. 局限

1. 本件只追加口径与处置，**不改** STOP v1 原件、**不改**候选冻结表（sha `ed68d28b…`）、不改 `kb/`。
2. 「合格候选 = 0」仍是**元数据层**读数（未下载任何数据文件），措辞为「元数据层未见公开标签件」。
3. 13 个候选之外未开新通道（qwen4：「不投入新算力」）。
