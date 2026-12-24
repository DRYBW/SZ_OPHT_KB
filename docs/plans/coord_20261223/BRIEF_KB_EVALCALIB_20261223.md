口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF【KB-EVALCALIB】评测语义与统计口径缺口闭合（REVIEWER_LLM 12-23 T3 第一件）

来源：`/mnt/D/EyeKB/plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md`（T3 第一件 / T5 限制条）
PI 2026-12-23 已批（「okokok」= 三件全放行）。

## 做（全部只读+新增分析件；不改冻结主表、不改 kb/、不重跑模型）

1. **评价版本矩阵（spec 文档）**：每个结果必须绑定 — 预测器版本 × 参考树版本 × 预测标签映射版本 × 真值映射版本 × CL 版本 × 关系判据 × 评价单位 × 分母策略。明确 `EVAL_MAPPING_v1`（评测映射修订）与 CN-v4 的 R1/R2（参考叶映射）是**两个不同的评价干预**，不得混为一项。
2. **原子关系分类**：统一现有三处「严」定义不一致（8 卷「严」= same+anc；A4「严」= same；28 卷「严」未给全定义）。在新契约里拆出原子关系 `exact / predicted_ancestor / predicted_descendant / incompatible_branch / abstain / unmappable`，再组合成各预定义指标（保留历史口径并给机器可读名，不得无修饰统称 strict accuracy）。
3. **`is_a ≤2` 跳数边界敏感性**：只做固定 0 / 1 / 2 跳的描述性敏感性表（不用找最优跳数）；4 个 subsumed 对全在 2 跳边界，须逐对说明。
4. **28 卷逐卷逐方向配对归因**：对 11/28 卷宽口径下降与 3/28 卷严口径下降逐卷出表，五类逐类计数 — `exact→subsumed` / `ancestor-compatible→off-branch` / `correct→unmappable` / `error→different_error` / `error→correct`（CN-v2 → CN-v4,R2；并给 R1 版）。回答：11 卷宽掉各自的主因是什么（「语义搬家」只能解释严掉，解释不了宽掉）。
5. **8 卷 7/7 逐字节重放 vs 第 8 卷**：交代第 8 卷（及哪一卷）为何不在 7/7 内、其来源与可比性。
6. **不做**：不把 8 卷 / 28 卷 / A4 相加当独立证据量；不改冻结主表；不改任何判据/阈值；不重跑模型（从已有预测/打分件重算）。

## 产物
`/mnt/D/EyeKB/plans/coord_20261223/EVALCALIB/`：报告 + 机器可读 TSV/JSON + 复算脚本 + MANIFEST.sha256。
收口 kanban_complete，附「Go/No-Go 自查」：主要数字能否从同一套原子关系记录重构；排名是否仍随未解决映射选择反转。

## 边界
跑完落卡；不改 repo/kb/服务面（若发现必须改，写进报告「需 PI 批」节）。
