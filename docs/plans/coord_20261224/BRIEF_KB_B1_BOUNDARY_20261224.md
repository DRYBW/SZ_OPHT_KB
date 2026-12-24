口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF · KB-B1-BOUNDARY · B1 胎视网膜卷「适用边界研究」协议 + 域适配闸（2026-12-24）

卡：`t_待填`（assignee=AGENT_ROLE，board=pi-briefing）｜协调者：AGENT_ROLE
上游裁决：`/mnt/D/EyeKB/plans/coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md`（qwen3.8-max 12-24 Q2=B + 复裁：维持 B、依据重写）
回稿：`/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md`、`OUT_QWEN_Q2_CORRECTION_20261224.md`
上游件（只读）：
- `/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/REPORT_B1_PRESCREEN_20261223.md`（六门、元数据实测）
- `/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`（预注册 v1.0，已冻结）
- `/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md`
- `/mnt/D/EyeKB/plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` §6.2
数据：`/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad`（2,472,259,098 B；sha256 `2adadce0…af512b`）

## 任务

1. **`b1_boundary_protocol.md`**（落 `B1_BOUNDARY/`）：写死「boundary-only」定位与口径——
   - 名称：「B1 胎期单核适用边界研究」（全称「B1 胎期单核 10x 3′ v3 适用边界研究：跨发育期（胎期 9–15 pcw）+ 核悬液输入」）。测序化学 = 同族 10x 3′ v3，**不得**写成跨化学/跨端/snRNA 对照；若既有过闸视网膜臂同为 nucleus，则删去「跨悬液类型」措辞（请核实并写明）。
   - 六条硬约束：统计单位 = 30 供者（36 样本嵌套 30 供者，不按核/样本独立）；只用 `author_cell_type` 10 粗类（43 匿名簇不得作评价终点，仅可作失效/拒判分析）；22 叶→10 粗类映射运行前冻结且可查（查不到映射的叶标 `UNMAPPABLE`；宽口径仅敏感性）；输入写清 `raw/X` = 整数 counts 而 `X` = 归一化（≈log1p(CP10k)）不得当 counts；无 QC 列/无预处理记录/exon-intron 计数定义 unknown = 必须披露；低支撑类（lens 286 核等）单列并给剔除/保留双敏感性；区间必须供者级。
   - **不进主准确率表**（不得参与主表汇总、加权、模型选择、放行阈值）。结果用途 = 判是否在胎期/核悬液场景失效。
2. **跑域适配闸**（按预注册 v1.0 的定义与阈值 C1≥0.90 / C2≤0.25；C3≥0.60 只记录；ST-B1-1..3 写死）：产 `tables/B1_DOMAIN_GATE_READINGS.tsv`（逐闸：定义、实测、阈值、判）。
   - 任一硬阈值不满足 → `OUT_OF_DOMAIN`；输入门不闭合到无法计算 → `UNASSESSABLE`；两者都照实落，并起草论文边界段（`BOUNDARY_PARAGRAPH_DRAFT.md`，英文一句 + 中文对照）。
   - 若 `PASS`：**仍不进主表**；只作边界研究读数并停车落卡报协调者（需预注册修正案才可谈任何升级）。
3. **报告** `REPORT_KB_B1_BOUNDARY_20261224.md`：一页结论 + 读数表 + 硬约束清单 + 披露清单 + sha256 + 自审；`MANIFEST.sha256`。
4. 中间产物全保留；每步落盘。

## 纪律（红线）
- 不下载（另两卷 72d789d6 / 02c49c0f 不碰）；不并卷；不改树（RET-v1 / ON-v3 / CN-v2 / CN-v4 全不碰）；不改 `kb/`；不改任何冻结主表/归档件；不写出主表准确率数字。
- 若预注册与上文口径有冲突 → 以预注册为准并在报告列差异；若某项材料不够判 → 写「材料不足」照实落，不自造。
- 产物目录：`/mnt/D/EyeKB/plans/coord_20261224/B1_BOUNDARY/`。
- 完成或遇阻必须 `kanban_complete` / `kanban_block` 落卡。
