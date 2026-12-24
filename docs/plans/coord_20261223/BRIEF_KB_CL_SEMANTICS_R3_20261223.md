口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF【KB-CL-SEMANTICS-R3】R3 独立审定语义投影契约（设计）+ R1/R2 映射件补落盘 + `epithelial cell` 语义改名提案

来源：REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` T2 §2.4（R3 字段与 6 条规则）、T2 §2.5（叶名裁决）、T1 §3（登记前置三门）；`DECISION_RECORD_20261223_REVIEWER_LLM.md`。
性质：**只出设计与只读件；不改生产、不改冻结件、不登记 ALT、不改树。**

## 三件

1. **R3 语义投影契约设计**（版本化映射文件，字段照 REVIEWER_LLM §2.4 九列）：
   `local_leaf_id` / `display_name` / `source_author_labels` / `leaf_definition` / `cl_version` / `cl_anchor` / `mapping_relation`（exact | local_subtype_projects_to_canonical | unresolved）/ `qualifiers`（层次/状态/解剖）/ `mapping_evidence`。
   规则（照抄 REVIEWER_LLM 六条）：先按作者标签定义与细胞来源定局部概念（**不看预测能否得分**）；找冻结 CL 中最具体且有依据的规范类型；只有共同父类型可得支持时允许投影但**写明投影关系**，不伪装等价；**对所有臂（KB/tree/基线/真值）用一致映射政策**（不特许三个新叶）；审定者尽可能不接触各卷得分；新外部研究开卷前锁定映射文件与评分代码。
   - 至少分开报三栏：规范 CL 类型一致性 / 局部叶（细分状态）一致性（仅当真值有该粒度）/ 映射覆盖率、投影率、unresolved 率。
2. **R1 / R2 两套映射件补落盘**（REVIEWER_LLM 归档清单点名、盘上目前不存在→已登记缺口）：按既有规则生成机器可读文件（R1 = 沿用 `CN-v2__leaf_to_cl.json` 程序对 CN-v4 22 叶的名字解析；R2 = 三新叶 → CL:0000575 dev 概念回退），带生成脚本 + sha，写进归档目录 `CN_V4_CANDIDATE_ARCHIVE_20261223/`（补件说明另附，不改原 MANIFEST 已冻的 117 件）。
3. **`epithelial cell` 剩余叶语义改名提案**（下一语义版本才实施）：给建议显示名（REVIEWER_LLM 例：`Limbal epithelial reference group`）与判断依据（实际组成 = Limbus_* 余集），并说明是否可以规范映射到某个 limbal CL 类型——**须看实际组成，不能只凭前缀**。

## 独立审定方案（照 `cl_eval_mapping/03_ADJUDICATION_PLAN_v0.1.md` 的做法）
盲评全 22 叶（含 3 新叶 + 3 个大叶），2 名不知得分的独立审定者 + 分歧第三人；2/2 一致定稿，不一致 fail-closed（`unresolved`）；不设 κ 通过线（描述性）。

## 边界与产物
- 只出设计/映射件/提案，**不落地生产、不改 `TREE_REGISTRY.*`、不改 kb/**；产物落 `/mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3/`；收口 kanban_complete。
