口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF · KB-B1-BOUNDARY-AMEND · B1 边界报告按 qwen4-max 复裁补披露（2026-12-24）

卡：`t_待填`（assignee=AGENT_ROLE，board=pi-briefing）｜协调者：AGENT_ROLE
上游（必读）：
- `/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md` §3
- `/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md` §Q2
- 前卡产物（**只读，不得改**）：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY/`（REPORT、b1_boundary_protocol.md、BOUNDARY_PARAGRAPH_DRAFT.md、tables/）
- 预注册：`/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`
- B1 预筛：`/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/REPORT_B1_PRESCREEN_20261223.md`

## 任务（增量补遗；新产物落 `B1_BOUNDARY_AMEND/`，不动前卡文件）

前卡已判定 **OUT_OF_DOMAIN**（DEV-RET-v1 主臂：C1 0.960 PASS / C2 0.449 FAIL）。按 qwen4-max 复裁需在报告层面补齐下列披露（逐条落 `REPORT_KB_B1_BOUNDARY_AMEND_20261224.md` 并给 `BOUNDARY_PARAGRAPH_DRAFT_v2.md`）：

1. **n=1 案例研究**声明：不构成对胎视网膜的一般性结论。
2. **不可归因**：B1 同时变了发育期（9–15 pcw）+ 核悬液两个轴 → 域外判决不可归因到某一轴；并写明既有 3′ 视网膜主表臂均为 whole-cell（前卡已实测，附出处）。
3. **核心主张不可测**：B1 无 PMID/DOI ⇒ kb/lit 覆盖 = 0 ⇒ 本卷**未检验**「可审计连接」主张。
4. **化学同族**：10x 3′ v3（同族）→ OUT_OF_DOMAIN **不能**归因于平台化学。
5. **OUT_OF_DOMAIN 报告六要素齐**（qwen4 原列）：(a) 闸输入值与阈值；(b) 拒判率 / 覆盖率 / reason codes；(c) n=1；(d) 两轴共变；(e) 化学同族；(f) kb/lit 覆盖 0。缺哪项补哪项（对照前卡 REPORT 与草稿逐项打勾）。
6. **反证/升级条件登记**（本卷已 OUT_OF_DOMAIN，写「若将来条件」）：闸判 IN_DOMAIN 且运行前冻结 strict crosswalk ≥8/10 类 exact/broader 且 ≥5 类各有 ≥20 供者 → 可提升为**次要**准确率臂（仍非 headline），宽严双政策并列。
7. **时间盒与单次运行**：≤2 工程日 + ≤1 算力日；不调参、不改阈值、不事后补政策；超盒即降级为元数据级边界描述。
8. **N/T 语义**：把 N/T = nasal / temporal 的出处（B1_PRESCREEN）写进报告，附一句「若为 tumor 则 disease 门与独立性重算、本裁定作废重审」的已核实结论。
9. `MANIFEST.sha256`（新目录内）。

## 纪律
- 零重算（不重跑闸、不评分、不改任何读数）；不改前卡产物、不改树、不改 `kb/`、不改冻结主表；不改写前卡 REPORT（只在本目录另落补遗件）。
- 产物目录：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY_AMEND/`。
- 完成或遇阻必须 `kanban_complete` / `kanban_block`。
