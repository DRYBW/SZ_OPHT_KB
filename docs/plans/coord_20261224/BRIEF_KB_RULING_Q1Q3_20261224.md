口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF · KB-RULING-Q1Q3 · 段落证据面定位收束 + 扩搜 No-Go 冻结（2026-12-24）

卡：`t_待填`（assignee=AGENT_ROLE，board=pi-briefing）｜协调者：AGENT_ROLE
上游裁决：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md`（qwen3.8-max 12-24 回稿：Q1=A、Q3=A）
回稿全文：`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md`
前件（只读）：
- `/mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY/CLAIMS_v2.tsv`、`BANNED_PHRASES.tsv`、`REPORT_CLAIM_BOUNDARY_20261223.md`
- `/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md`
- `/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md`、`EXTCOHORT_CANDIDATES_20261223.tsv`
- `/mnt/D/EyeKB/plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` §4.5、§6.4

## 任务（文档收束件，零重算）

1. **`q1_evidence_closeout.md`**（落 `KB_RULING_Q1Q3/`）：
   - 定死对外定位 = 「来源追溯与证据导航资源（source-traceability and evidence-navigation resource）」；不得写 evidence-backed annotation / 已验证的文献支持注释 / 引用正确率 100% / 证据链正确率 100% / 文献证明了 marker 注释。
   - 收录 qwen 给的英文措辞（原句，见 DECISION_RECORD §Q1）与必须披露数字清单：修后 100/100 可定位；修前/修后 Direct 均 0/100；原抽样 30/100 未返回段落文字；上限诊断 1/25=4.0%（95% CP 0.10–20.35）、1/70=1.4%（95% CP 0.04–7.70）；若提工程修复须给 41/41、86/86；唯一 Direct 上界案例 C-16（MUC4 / conjunctival epithelial cell / PMID 33865984）须注明是检索漏检、不作当前通道支持证据。
   - 图注/摘要可用句（从 qwen 原句拆，不改数字）。
   - 明确「不再为当前投稿投入；改主张粒度后再测 = 新研究问题，只能未来工作+单独预注册」。
2. **声明边界表升版（不改 v2 原件）**：在 `KB_RULING_Q1Q3/` 落 `CLAIMS_v3.tsv` + `BANNED_PHRASES_v3.tsv`（v2 原文一字不动、sha 登记）：新增/修订行体现 Q1 定死口径（含上列数字与替代表述），并标注来源=DECISION_RECORD_20261224。附 `REVISION_MAP_v2_to_v3.md`（逐行：改哪条、依据哪句、自审勾）。
3. **扩搜 No-Go 冻结（Q3）**：落 `STOP_EXPANSION_RULE_20261224.md`：合格候选=0（引 EXTCOHORT_SCOUT 数字）；期限 2026-12-30 23:59；到期无合格候选 → 落 `STOP_EXPANSION` 标记件并转收束版；**截止前不得启动 C08 Tabula Sapiens Eye 亚集**；任何新任务需项目负责人书面豁免。附冻结副本 `EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv`（原样复制+sha）。
4. **报告** `REPORT_KB_RULING_Q1Q3_20261224.md`：一页结论 + 文件清单 + sha256 + 自检（v2 未动 / 数字与源件逐字一致 / 禁词扫描器扫 q1_evidence_closeout.md 应 0 命中——若扫描器把措辞里的「不写 evidence-backed…」自身当命中，记录为规则例外并说明）。
5. `MANIFEST.sha256`（sha256sum -c 可验）。

## 纪律（红线）
- 全程只读数据；**不改** `kb/`、**不改** repo 生产码、**不改**任何冻结主表/归档件（CN_V4_CANDIDATE_ARCHIVE 等）、**不重算**任何模型/统计（所有数字逐字引自既有报告）。
- 产物目录：`/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/`（中间件全保留）。
- 不改口径；发现冲突或找不到源数字 → 停车落卡，不得自造或改数。
- 完成或遇阻必须 `kanban_complete` / `kanban_block` 落卡。
