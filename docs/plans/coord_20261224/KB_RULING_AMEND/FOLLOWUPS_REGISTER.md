口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 后续事项登记册 — FOLLOWUPS_REGISTER（2026-12-24）

- 依据：`coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` 落地动作 1–11（qwen4-max 复裁建议）
  + `DECISION_RECORD_20261224_qwen_kb_decisions.md` §3。
- 性质：**只登记、不执行**（本卡 t_b01eea86 不做下列任何一项）。未改 `kb/`、未改 repo 生产码、未改冻结件。
- 说明：状态列只记本卡（12-24）能核到的（已知卡号或「未开始」）；本卡不替别的卡/别的时窗填状态。

---

## 1. 登记表

| # | qwen4 落地动作（原编号） | 时窗（qwen4 给） | 负责人角色 | 本卡处置 | 关联件 / 指针 |
|---|---|---|---|---|---|
| 1 | 建立 claims 单一真源（`claims.json` + `numbers.csv`；0/100 前后、p=1、五分类前后、70/70、30/100、1/25、1/70、11/25、39/70、C-16、189/4690、2429→0、41/41、86/86，每数带 artifact + 脚本；`make verify-claims` 一键复算） | 12-24（2h） | E+R | **登记**（本卡未做 `claims.json`；本卡落的是 `Q1_V2_NUMBERS_REGISTER.tsv`，仅 Q1 必需披露数字的溯源表，不等于单一真源工程） | 本目录 `Q1_V2_NUMBERS_REGISTER.tsv`；缺的工程化部分留待后续卡 |
| 2 | 关 B1 输入门 + N/T 语义核查（`raw/X` 整数性/非负/shape/nnz/sum/checksum；记录 `X` 未使用；N/T = nasal/temporal 或 normal/tumor 一票否决） | 12-24（2h） | D | **登记**（B1 卡事项，不在本卡） | `BRIEF_KB_B1_BOUNDARY_AMEND_20261224.md` |
| 3 | B1 分析计划预注册冻结（逐字引用 v1.0 的 C1/C2/C3 定义；10→22 crosswalk；供者=统计单位 n_eff=30；lens 不可估；分层子采样规则+种子；宽严双政策；OUT_OF_DOMAIN 模板；时间盒 ≤2 工程日 + ≤1 算力日） | 12-25（半天） | S+D | **登记**（B1 卡事项） | 同上 |
| 4 | 补齐既有两条视网膜臂的 cell/nucleus 元数据 | 12-25（1h） | D | **登记**（B1 卡事项） | 同上 |
| 5 | 解决 30/100 口径矛盾（分母定义表 + 30 例原因码 + 面板 100% 与主抽样 70% 路径差异；须进正文 Methods） | 12-25→12-26（1 天） | E | **本卡已落**（提前完成）：`DENOMINATOR_RECONCILIATION.md` + `30_ROWS_REASONCODES.tsv`（30/30 有原因码、0 unknown） | 本目录 |
| 6 | B1 单次闸运行（不调参/不改阈值/不补政策；`gate_verdict.json` + 弃权率/覆盖率 + 逐类供者支撑表；超时盒落 `B1_downgraded.md`） | 12-26→12-28 | D（硬时间盒） | **登记**（B1 卡事项） | B1 卡 |
| 7 | 正式关闭扩搜（13 候选处置表；C08 → CLOSED；registry 落盘；搜索工时自 12-27 起为 0） | 12-27（1h） | W | **本卡已落**（提前完成）：`EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv`（13/13 有理由码，C08=CLOSED）+ `SEARCH_HOURS_ZERO_FROM_20261227.md` + `STOP_EXPANSION_RULE_AMEND.md` | 本目录 |
| 8 | 主稿骨架 + A4 主表口径修订（`n_eff = 3 供者 / 1 研究 / 18 簇`；簇级不得当独立样本；EVAL_MAPPING_v1 单列不进主表；映射反转 = 政策敏感性存在性证明 + 「两方向均未确立」） | 12-28→12-30 | W+S | **口径件本卡已落**：`A4_MAIN_TABLE_NOTE_v1.md`；**主稿骨架本卡未做**（登记） | 本目录 + `MAIN_RESULT_TABLE.md`（只读） |
| 9 | No-Go 检查点签署（`nogo_2026-12-30.md`：合格候选 = 0，停止扩搜；签字落盘） | 12-30 | R | **登记**（未到日） | `SEARCH_HOURS_ZERO_FROM_20261227.md` §2 台账行 |
| 10 | **MCP 接口对齐论文定位**：`explain_annotation` 返回 **`support_status` 五态**（Direct / Partial / Context-only / Contradictory / Unverifiable）+ 段落 + PMID/chunk 定位；默认输出不得暗示语义支持；文档同步改写为 source traceability / literature navigation | **12-31→01-05** | D+E | **登记（不执行）**；完成判据：41/41 与 86/86 回归仍全等；新增 `support_status` 一致性测试通过；线上抽查 108 条目无「支持」暗示性文案 | 本目录 `q1_evidence_closeout_v2.md` §7 |
| 11 | **投稿包冻结**：全稿禁写词 lint、全数字一键复算、三项反证条件登记 `flip_conditions.md`、Limitations 明写（外部效度单研究 3 供者、B1 不可归因、证据面 0 支持） | **01-06→01-10** | R | **登记（不执行）** | 反证条件三条：`q1_evidence_closeout_v2.md` §6 |

---

## 2. 三段时窗（qwen4 给的本周人力/算力分配，原样登记）

| 优先级 | 项目 | 人力 | 算力 | 备注 |
|---|---|---:|---:|---|
| 1 | 段落证据收尾（Q1） | ≈40% | ≈0 | 有 1 个硬阻塞（30/100 vs 面板 100% 口径矛盾）——**本卡已落** |
| 2 | B1 | ≈40% | 全部给它但设硬上限 | 今天关输入门 → 明天冻结计划 → 单次运行 → 超盒即降级 |
| 3 | 扩搜/收束 | ≈20% | 0（新搜索工时 = 0） | 只做 paperwork：13 候选处置表 + C08 正式 CLOSED → 转主稿骨架（**本卡已落**） |

---

## 3. 本卡未做 / 明确不在本卡范围

1. MCP 改码（`explain_annotation` 加 `support_status`）——**不改 repo 生产码**；登记待 12-31 后。
2. 投稿包冻结、主稿骨架撰写、`flip_conditions.md`、全稿 lint。
3. B1 输入门 / N/T 语义 / B1 计划预注册 / B1 单次闸运行。
4. claims 单一真源工程（`claims.json` / `numbers.csv` / `make verify-claims`）——本卡只落 Q1 数字溯源表。
5. 12-30 No-Go 签署件（未到日，禁预填）。
