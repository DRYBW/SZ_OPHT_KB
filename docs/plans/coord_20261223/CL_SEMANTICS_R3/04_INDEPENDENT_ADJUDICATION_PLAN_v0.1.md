口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 04 · R3 独立审定方案 v0.1（CN-v4 22 叶语义投影的盲评审定）

- 卡：`t_10e03e68`；日期 2026-12-23
- **性质：方案设计。本卡不执行审定、不生成 v1.0 映射件、不给任何卷打分。** 执行另开卡（PI 批准后）。
- 依据：REVIEWER_LLM 12-23 §2.4 规则 5（审定者尽可能不接触各卷得分；无法审定者 fail-closed）+ §2.5；
  做法照 `plans/coord_20261222/cl_eval_mapping/03_ADJUDICATION_PLAN_v0.1.md`（91 行盲评那一套）
- 字段与规则：`01_R3_SEMANTIC_PROJECTION_CONTRACT_v1.md` + `01b_R3_CONTRACT_SCHEMA_v1.json`

---

## 0. 一句话

两个人**各自独立、盲评** CN-v4 的**全部 22 个叶**（不是只审 3 个新叶、也不是只审 L12），逐叶给出
`(cl_anchor, mapping_relation, qualifiers, basis)`；**2/2 一致**即定稿，不一致交**第三人裁定**，
仍不一致 → `unresolved`（fail-closed，`cl_anchor=null`）。审定者**看不到**任何卷的得分、簇命中、
R1/R2 读法。不设 κ 通过线（κ/一致率只作描述）。

---

## 1. 审定对象与范围

| 项 | 值 |
|---|---|
| 审定行数 | **22**（CN-v4 全部叶；`CNV4:L01..L22`） |
| 盲评工作底册 | `tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv`（列：local_leaf_id / display_name / majorclass / is_new_leaf_in_cn_v4 / n_cells_ref / n_donors / n_studies / authors_labels_top / studies / leaf_definition_short —— **无任何得分、簇号、正确性、R1/R2 读法**） |
| 允许取证 | 冻结 OBO `cl-base.obo`（3,540 Term, sha `c6274fb6…`）与 `cl.obo`（18,914 Term, sha `7e19b4ae…`）；作者标签原文（`source_author_labels`）；本卡三件设计文档；`03_EPITHELIAL…` 的组成表（**不含**任何打分） |
| **禁止取证** | A4 簇级/细胞级读数、28 卷/8 卷配对表、`T04..T10` 任何表、`OUT_CNV4_RULING` 的比分数段落、**R1/R2 两件映射**（防锚定；见 §4.3 事后对照） |
| 不在本方案范围 | 真值侧映射（每卷各自的 truth map）；粒度/严宽定义统一、is_a 跳数、逐卷归因（另案 `EVALCALIB`）；树的再设计（REVIEWER_LLM §5.5：本月不改树） |

**为什么全 22 叶而不是 3 个新叶**：REVIEWER_LLM R3-4「不要特许三个新叶」、R3-5「一致映射政策」；只审 3 叶等于
给它们开特例。全部 22 叶同样对待，19 个继承叶大多是快核（名字解析已明确），真正要判的是 3 新叶 + L12
（名实不符的 Limbus 余集）+ 少数兜底/混合叶（如 L07 conjunctival epithelial cell 含 3 个
`Conj_*` 作者亚层、L13 fibroblast 含 4 个来源层）。

---

## 2. 盲法与独立性（硬要求）

1. **不得担任审定者**：建树者（CN-v4 的 `01_build_cn_v4.py` 作者）、看过 A4 / 28 卷 / 8 卷任何得分的
   人、本卡作者（AGENT_ROLE）、`OUT_CNV4_RULING` 的送审者。
2. **评审包按哈希交付**：把工作底册 + 冻结 OBO 只读副本路径 + 契约九字段 + 本方案 + 两张空白票表打成
   一个目录/tar，**先记 sha256 再分发**；两位审定者各自领取同一哈希的包；收票后再核哈希未变。
3. 两位审定者在**提交前互不通信、互不看对方票表**；提交后统一收票再比对。
4. 票表只写：`local_leaf_id`、`cl_anchor`（CL 号或空）、`mapping_relation`、`qualifiers`、`basis`、
   `derivation_rule`、`adjudication_note_id`、`reviewer_id`。**不得**写任何得分/簇号/卷名；写了该行作废重审。
5. 裁定者（第三人）收到的分歧行**匿名化**为 option A / option B，**不看两位审定者身份**。

---

## 3. 单票判法（每叶怎么定）

对每一叶，审定者独立回答三问（顺序不能反，照 R3-1）：
1. 这一叶**实际是什么**（作者标签 + 来源 + 层次/状态：只能从底册与作者标签推，不看模型预测）；
2. 冻结 CL 里**最具体、且有充分依据支持**的规范类型是什么（没有就写空）；
3. 若只能支持到共同父类型 → `mapping_relation=local_subtype_projects_to_canonical` 并写锚点；
   若证据不足/相互矛盾 → `mapping_relation=unresolved`、`cl_anchor` 留空。

`derivation_rule` 受控词表：

| 值 | 何时用 |
|---|---|
| `name_exact` | 叶名（去 `tissue::` 前缀）逐字等于冻结 OBO 首选名 |
| `synonym_exact` | 叶名逐字等于冻结 OBO 某条 EXACT 同义名 |
| `definition_support` | 依据 CL 条目的定义文本 + 作者标签/来源语义相符（不是名字相似） |
| `parent_projection` | 无更具体条目，只能支撑到共同父类型（须写 `is_a_path`） |
| `none` | 冻结版本下无证据充分的规范类型（`unresolved`） |

**禁用依据**：CL 数字前缀、名称/字符串相似度、同义词命中当层级、`part_of` 等非 `is_a` 边、共享祖先
（特别是拿"都是上皮 → CL:0000066"倒推；实测 CL:4033093 的 `is_a` 链不经 CL:0000066）、任一臂的得分或
簇命中、R1/R2 的既有读法。

---

## 4. 票数、一致与分歧裁定（写死）

### 4.1 票型

| 情形 | 判定 | `reviewer_status` |
|---|---|---|
| 两票 `(cl_anchor, mapping_relation)` 逐字相同（含都为空 + unresolved） | 一致 | `confirmed_2of2` |
| 两票不一（一空一有 / 号不同 / relation 不同） | 交第三人 | `sent_to_tiebreak` |
| 第三人裁出单一结论（=A / =B / 第三号带证据 / =unresolved） | 定稿 | `confirmed_tiebreak` |
| 第三人也裁不出（两号都缺证据，或需要升 CL 版本） | 未决 | `unresolved` → **fail-closed**：`cl_anchor=null`、`mapping_relation=unresolved` |

- 「一致」只看 `(cl_anchor, mapping_relation)` 二元组相同；`basis` 写法不同不影响判定（在 note 里记两条路径）。
- 第三人的选项**固定四个**：`=A` / `=B` / `第三号（须给 CL 号 + 证据）` / `=unresolved`；不能选"再讨论"。
- **fail-closed**：未决行在评分里落 `unmappable(side=pred)`，**不得为了让数字好看任选一个号**。
- **不设 κ 通过线**（口径令）：raw agreement 与 Cohen's κ（三分类：exact / projection / unresolved）
  只作描述性汇报，未决单列。

### 4.2 记录件

- `adjudication_votes_R1.tsv` / `adjudication_votes_R2.tsv`（22 行各一）
- `adjudication_tiebreak.tsv`（分歧行：`local_leaf_id`、option A、option B、裁定、依据、日期、记录号）
- `adjudication_note` 编号体系：`RV-<审定者代号>-<行号>`、`TB-<裁定者代号>-<行号>`
- 产出：`CN-v4__semantic_projection_v1.0.json` + `.meta.json` + `MANIFEST.sha256`

### 4.3 R1/R2 的定位（事后对照，不是输入）

R1（名称解析）/ R2（三新叶 → CL:0000575 的 post-hoc 回退，见
`../CN_V4_CANDIDATE_ARCHIVE_20261223/R1_R2_MAPS_20261223/`）**不进盲评包**（防锚定）。收票定稿后，
**事后**逐叶并排对照（描述性，不改结论）：记下"审定的 cl_anchor/mapping_relation 与 R1、R2 各差几叶"，
作为方法学读数。若审定后三新叶都投影到 CL:0000575，REVIEWER_LLM 明说「完全可以接受」——那是可推广的语义
政策，不是给分数开的后门。

---

## 5. 步骤（落地卡照此顺序）

1. **冻结输入快照**：`cn_ref_v4.h5ad`（sha `5545ae1c…`）、`T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv`、
   两套 OBO（`c6274fb6…` / `7e19b4ae…`）、契约两件、本方案 → `PRECHECK.sha256`（开工前重算一次）。
2. **建盲评包**：`T01` + 契约 §2 字段模板 + 本方案 §3/§4 + 两张空白票表；算包 sha；记录后分发。
3. **派两位独立审定者**（满足 §2.1；建议不同 profile 且未接触 A4/28 卷读数），各自交 22 行票表。
4. **对票（机械脚本）**：断言两票表 22 行、无重复、无得分字样 → 一致行定稿；分歧行匿名化交第三人。
5. **第三人裁定**（仅分歧行）→ 定稿 22 行。
6. **生成 `CN-v4__semantic_projection_v1.0.json` + `.meta.json`**（meta 按契约 §8 字段；含
   `sha256_of_mapping_file`、`adjudicator_count`、`agreement_counts`、`unresolved_count`、`locked=true`）
   + `MANIFEST.sha256`（**最后写、排除自身**；两空格格式；`sha256sum -c` 在目录内跑）。
7. **收尾对账**：开工/收尾 sha 快照一致（归档已冻 117 件与 `ARCHIVE_FREEZE.sha256` 零改动）；
   与 R1/R2 事后对照表；报告按契约 §6 三栏出。
8. **报告**：一致率/κ（描述性）、第三人条数、未决条数、覆盖 22/22；措辞照契约 §3/§6（投影一致不得写
   精确一致）；不设任何通过线。

---

## 6. 验收线（方案自身的）

| 项 | 线 |
|---|---|
| 盲法 | 盲评包不含得分/簇号/R1/R2；包 sha 先记后开；两位审定者提交前无通信记录 |
| 覆盖 | 22/22 行有票，无重复 `local_leaf_id` |
| 终态 | 0 行 `pending`；`unresolved` 逐条列限制段（为 0 也要写「0」） |
| 票型记录 | `confirmed_2of2` + `confirmed_tiebreak` + `unresolved` = 22 |
| 一致率 | 报行级一致率与 κ（**描述性，不设通过线**） |
| 分歧处理 | 每条分歧行有第三人记录；未决行 `cl_anchor=null` + 评分按 `unmappable(side=pred)` |
| 证据 | 每条非空 `cl_anchor` 在冻结 OBO 可解析且非 obsolete；`basis` 非空含版本+sha+匹配类型 |
| 冻结件零改写 | 开工/收尾 sha 快照一致（含归档 117 件） |
| 三栏报告 | 栏 A（规范 CL 一致）/ 栏 B（局部叶一致，若真值无该粒度写 `not_evaluable`）/ 栏 C（覆盖·投影·未解决率，叶级 + 细胞加权分开） |

---

## 7. 工作量与待决点（留给 PI 拍板的）

- 工作量：22 叶里 19 个继承叶多为快核（名字解析已明确，审定者复核 OBO 可解析 + 语义相符即可），
  需实判约 4 叶（3 新叶 + L12，另 L07/L13 复核混合组成）；两位审定者各约 1–3 小时。
- **待决点**（本卡不拍）：
  1. 审定者人选（须满足 §2.1 独立性）；是否两人都用 agent，还是至少一位由人工担任；
  2. 何时执行（REVIEWER_LLM §5.5：剩余三周不改树；本方案不改树，按理可随时做，但**在宣称「CN-v4 经审定」之前必须先做完**）；
  3. 真值侧映射（各卷 truth map）是否并入同一批审定（建议分开、另案，口径与 `EVAL_MAPPING_v1` 对齐）；
  4. `CN-v4__semantic_projection_v1.0` 落地后，是否需要按新映射重算三臂（这会把 CN-v4 的 post-hoc
     敏感性与主表再次绑在一起——**必须先想清楚谁是被验证臂**：REVIEWER_LLM T6 已说 CN-v4 属开发/敏感性证据）。
