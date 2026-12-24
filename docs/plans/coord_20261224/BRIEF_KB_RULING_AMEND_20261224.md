口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF · KB-RULING-AMEND · qwen4-max 12-24 复裁增量落地（2026-12-24）

卡：`t_待填`（assignee=AGENT_ROLE，board=pi-briefing）｜协调者：AGENT_ROLE
上游（必读）：
- `/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` §3（qwen4-max 复裁；取代 §0–§2 的 qwen3.8-max 依据）
- `/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md`（正文逐条）
- 前卡产物（**只读，不得改**）：`/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/`（q1_evidence_closeout.md、CLAIMS_v3.tsv、BANNED_PHRASES_v3.tsv、STOP_EXPANSION_RULE_20261224.md、EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv）
- 读数源（只读）：`/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md`、`EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md`、`EXTCOHORT_SCOUT/`（含 EXCLUSIONS/INDEPENDENCE 表）、`EVALCALIB/REPORT_EVALCALIB_20261223.md`、`coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md`

## 任务（增量，零重算；新产物落 `KB_RULING_AMEND/`，不动前卡文件）

1. **Q1 按 qwen4-max「A′」升版** → `KB_RULING_AMEND/q1_evidence_closeout_v2.md`：
   - 定位改写：不是单纯「降级说明」，而是把「**预注册的证据支持性审计（Direct 0/100；来源侧上限 1/25 = 4.0%）**」作为**方法学发现**写进主线与摘要。
   - 收 qwen4 的英文措辞原句 + 图注固定尾句（逐字，见 OUT_QWEN4MAX §Q1）。
   - 必须披露数字补全（与源件逐字对账后再写）：0/100 前后、McNemar p=1、五分类分布 0/5/21/0/74 → 0/3/45/0/52、70/70 逐字可定位、30/100 未返回文字、1/25=4.0%（CP 0.10–20.35）、1/70=1.4%（CP 0.04–7.70）、11/25 结构性缺失、39/70=55.7%、1 例 Direct（C-16）系检索漏检、注册表 189 行/4,690 citation、空 chunk 2,429→0、41/41 与 86/86。
   - 反证条件改 qwen4 版（①拆解后表达级子主张新预注册审计 n≥100 + 双盲仲裁 + Direct 95% CP 下界 >10% 且来源侧上限 ≥50% → 可升级「支持拆解后的子主张」，仍不得写 full-claim evidence-backed；②30/100 证明是可修复工程缺陷且显著改变分母 → 允许一次预注册重跑；③上限诊断被复核推翻 → 本项读数作废）。
   - 红线登记：**禁止修完 C-16 漏检后重跑并替换主表数字**（post-hoc 挑数）；「改小粒度后再测」= future work（写设计与预估成本）。
2. **硬阻塞件：30/100 口径对账** → `DENOMINATOR_RECONCILIATION.md`：
   - 分母定义表（三套：v1.0 抽样 100 单元 / 面板 108 条目 / H-panel 100 单元；各自分母、分子、口径）。
   - 30/100 的构成（22 空 snippet + 8 无 citation）逐条落原因码表（从 PARA_RETEST 冻结件取，**30 条 0 unknown**）；说明修前 70/100 → 修后 100/100 与面板 100% 的路径差异（同/异分母），结论写成一句可进 Methods 的话。
   - 若源件不足以给全部 30 例原因码 → 明写缺哪几例（禁编）。
3. **Q3 收尾**：
   - `EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv`：13 候选逐条给不合格理由码；**C08 状态 = CLOSED**（理由码：n=4 供者 / 无角膜缘专属类 / 平台混合）；
   - `SEARCH_HOURS_ZERO_FROM_20261227.md`（记录 12-27 起搜索工时=0）;
   - `STOP_EXPANSION_RULE` 的 qwen4 增量：写成追加段（`STOP_EXPANSION_RULE_AMEND.md`，不改原 STOP_EXPANSION_RULE_20261224.md）。
4. **A4 主表脚注口径件** → `A4_MAIN_TABLE_NOTE_v1.md`（只写口径，不改主表数字）：
   - `n_eff = 3 供者 / 1 研究 / 18 簇`（簇级数字不得当独立样本）；
   - `EVAL_MAPPING_v1` 单列不进主表；
   - 映射反转写成「政策敏感性的存在性证明」（簇级 +11.11→−5.56pp；细胞级 +20.48→−7.46pp），并明写「两个方向都未被确立」。
5. **登记不执行**：`FOLLOWUPS_REGISTER.md` 记 qwen4 建议的 MCP 对齐（`explain_annotation` 返回 `support_status` 五态）、投稿包冻结、主稿骨架等（本卡不做）。
6. `REPORT_KB_RULING_AMEND_20261224.md`（一页结论 + 改后差异表 + 数字对账表 + sha）+ `MANIFEST.sha256`。

## 纪律
- 零重算；**不改**前卡产物、不改 `kb/`、不改 repo 生产码、不改任何冻结件；所有数字逐字与源件一致；找不到源数字 → 停车落卡，禁自造。
- 产物目录：`/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND/`。
- 完成或遇阻必须 `kanban_complete` / `kanban_block`。
