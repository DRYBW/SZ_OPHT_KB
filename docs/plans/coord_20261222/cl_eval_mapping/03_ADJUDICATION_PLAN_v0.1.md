口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 03 · 独立审定方案 v0.1（评测映射件 `markers_cl_eval_mapping_v1.0`）

卡：R11 `t_c863f298`（KB-CL-EVALMAP，2026-12-22）｜性质：**方案设计，本卡不执行审定、不落盘映射件**
依据：`OUT_REVIEW_FIX_A4_20261222.md` §2.3（「映射审定应覆盖完整候选集合及相关真值类别，而不是仅修簇 4/9 命中的两个条目；
最好由不知道各条目对 A4 得分影响的独立审定者完成」）+ `PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md` §2（P1 卡 R11）

---

## 0. 一句话

两个人**各自独立、盲评**全候选集 91 行的「生产标签 → 评测用 CL 术语」；一致即定稿（2/2）；不一致交**第三名裁定者**；
仍不一致 → 记 `unresolved_disagreement`，评分按 `unmappable`（fail-closed），**绝不静默算命中**。
审定者看不到 A4 的任何簇命中、得分、敏感性读数。

---

## 1. 审定对象与范围（全候选集，不是只补簇 4/9）

| 对象 | 行数 | 来源 |
|---|---:|---|
| 候选集候选行 | **91** | `p0_4_external_run/08_score/CANDIDATE_SET.tsv`（79 mapped / 2 no_match / 1 kept_separate / 9 不在 unified 对齐件）→ 工作底册 `04_CANDIDATE_UNIVERSE_WORKLIST.tsv` |
| 生产对齐件 labels | **79**（其中 55 个 plain key 出现在 91 候选里） | `kb/markers/markers_cl_alignment_v2_unified.json`（`labels`） |
| A4 真值侧标签 | **10**（8 mapped / 2 unmappable） | `p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv`（真值侧配套件，**本次不改号**；仍须两人核一遍） |

- **覆盖规则**：91 行候选全部要有审定票（含 9 个不在 unified 对齐件里的：v16 choroid 8 个 + v12 optic nerve 1 个）；
  **不得只审 kept_separate 的 1 行、也不得只审 A4 命中的 2~5 个簇对应的行**。任何「跳过没命中的行」的做法都算审定不完整。
- 评审包里**不出现**：A4 的 `PER_CLUSTER.tsv`、`FIVE_CATEGORY.tsv`、`SENSITIVITY_*.tsv`、簇号/细胞数/得分差、
  以及「哪些行在 A4 上被预测过」。工作底册（`04_CANDIDATE_UNIVERSE_WORKLIST.tsv`）已设计为盲评安全版（无 A4 列）。
- 允许审的输入：`production_label_key`、来源库文件名、该行在统一对齐件里的原始记录（`status` / `reason` / `cl_id_observed`）、
  冻结 `cl-base.obo`（可查 name / synonym / `is_a` 父链）、本卡两份文件（`02_EVAL_MAPPING_SPEC_v0.1.md` §4、
  `02b_EVAL_MAPPING_SCHEMA_v0.1.json`）、裁定规则（§3）。

---

## 2. 盲法与独立性（硬要求）

1. **不得是**：本卡作者（AGENT_ROLE）、看过 A4 得分/错误分析的人、设计 K1 消融的人、看过 `REPORT_P0_4_A4_20261222.md` §10 读数的人。
2. **评审包按哈希交付**：把盲评包做成一个目录 / tar，记录 `sha256`，两位审定者各自领取同一哈希的包（先记哈希再开看），
   提交票表后再比对哈希未变（防中途掺入 A4 信息）。
3. 两位审定者**在各自提交前互不通信、互不看对方票表**；提交后统一收票，再开比对。
4. 票表只写：`production_label_key`、`evaluation_cl_id`（可空）、`derivation_rule`、`mapping_evidence`、`adjudication_note_id`、
   `reviewer_id`。**不得**写任何 A4 相关字样（若写了，该行票作废并重审）。
5. 裁定者（R3）在收到不一致行清单后工作；R3 **不看审定者身份**（票表匿名化为 option A / option B）。

---

## 3. 单票的判法（每个候选行怎么定 evaluation_cl_id）

对每一行，审定者独立回答：「在当前冻结的 CL 版本（`cl/releases/2026-06-08`，`cl-base.obo` sha256 `c6274fb6…`）
和本 spec §4 的规则下，这个生产标签有没有**可接受的规范概念（CL 术语）**？」

允许的取证路径（`derivation_rule` 受控词表）：

| 路径 | 规则 |
|---|---|
| `identity_carry` | `production_cl_id` 非空，且审定者在冻结 OBO 里复核该 CL 号可解析、其 preferred name 或 synonym 与该标签相符 → 沿用（`same_as_production`） |
| `name_exact` | 标签字符串（去库前缀后）逐字等于冻结 OBO 的 preferred name（大小写/复数按既有 `resolve_label` 程序）→ 给出该 CL 号 |
| `synonym_exact` | 标签逐字等于冻结 OBO 的某条 EXACT synonym → 给出该 CL 号（仅作「标签→CL 号」映射取证，**不作父子判定**） |
| `parent_term_review` | `kept_separate` 这类「生产层为了保分层而 withhold 键」的行：审定者判定该标签的**自身概念**是否对应某一规范 CL 术语；若是，给出该 CL 号（如 `conjunctival epithelial cell → CL:1000432`）。**不得**用「它是三个 layer 标签的父，所以给 coarser」这种推理（外审否掉的 K2 方向）——要判的是「这个标签自己对应哪个 CL 概念」 |
| `none` | 冻结版本下没有可接受的规范概念 → `evaluation_cl_id` 留空、`mapping_status=no_acceptable_cl_mapping` |

**禁用的依据**（与 spec §4.2 一致）：CL 数字前缀、名称相似/字符串相似、同义词命中当层级、共享祖先、`part_of` 等非 `is_a` 边、
A4 结果/簇号/得分。每条非空票必须写 `mapping_evidence`（引 OBO 版本 + 匹配类型 + 审定记录号）。

---

## 4. 票数、一致与分歧裁定（写死）

### 4.1 票型

| 情形 | 判定 | `reviewer_status` | `mapping_status` |
|---|---|---|---|
| R1、R2 给出**同一** `evaluation_cl_id`（都非空，字符串逐字相等） | 一致 | `confirmed_2of2` | `same_as_production`（若等于 production_cl_id 且非空）或 `resolved_by_review` |
| R1、R2 都留空（都认为无可接受映射） | 一致 | `confirmed_2of2` | `no_acceptable_cl_mapping` |
| R1、R2 不一致（一方有号一方空 / 两方给的号不同） | 交 R3 | 见 4.2 | 见 4.2 |
| R3 裁定出单一结论 | 定稿 | `confirmed_tiebreak` | 按 R3 结论：`resolved_by_review` 或 `no_acceptable_cl_mapping` |
| R3 也裁不出（例如两号都缺证据、或 R3 认为需升级 CL 版本） | 未决 | `unresolved` | `unresolved_disagreement` |

- 「一致」的判据只有 `evaluation_cl_id` 相同（或同为空白）；`derivation_rule` 不同但 `evaluation_cl_id` 相同 → 判一致，
  但在 `adjudication_note_id` 里记下两种路径（不改变结论）。
- R3 的选项固定四个：`= R1` / `= R2` / `= 第三号（需给 CL 号 + 证据）` / `= 无可接受映射`；R3 不能选「再讨论」。

### 4.2 分歧裁定的记录与计分影响

- 每条分歧行都要落一份 `adjudication_log.tsv` 行：`production_label_key`、R1 号、R2 号、R3 裁定、R3 证据、日期、审定记录号。
- `unresolved_disagreement` 在评分时按 `unmappable` 处理（`evaluation_cl_id` 留空）；**不得**为了让数字好看而任选一个号。
- 报告里必须给出：一致率（行级，raw agreement）、Cohen's κ（三分类：same_as_production / resolved_by_review / no_acceptable_cl_mapping，
  未决单列）、分歧行清单与 R3 裁定。**κ 只作描述，不设「必须 ≥ 某值」的通过线**（口径令：不自设更严门）。

### 4.3 什么时候不需要 R3

- 没有分歧行 → 不启动 R3，记「0 分歧」。
- 分歧行 > 0 → 启动 R3（同一个人可裁全部行，也可逐行轮换，但**同一条**只能有一个 R3）。

---

## 5. 步骤（后续落地卡照这个顺序做）

1. **冻结输入快照**：对 `CANDIDATE_SET.tsv`、`markers_cl_alignment_v2_unified.json`、`LABEL_MAP_A4_v1.tsv`、
   `cl-base.obo` 做 sha256 快照（已有值见 `02b_EVAL_MAPPING_SCHEMA_v0.1.json`；开工时重算一次，写入 `PRECHECK.sha256`）。
2. **建盲评包**：`04_CANDIDATE_UNIVERSE_WORKLIST.tsv`（91 行、盲评安全）+ `02_EVAL_MAPPING_SPEC_v0.1.md` §4 +
   `cl-base.obo` 只读副本路径 + 两张空白票表（`votes_R1.tsv` / `votes_R2.tsv`）；算包哈希。
3. **派两位独立审定者**（建议不同 profile / 未接触 A4 读数的 PI），各自提交票表。
4. **对票**：机械脚本（先断言两票表 91 行都在、无重复、无 A4 字样）→ 一致行定稿；分歧行 → 匿名化成 option A/B 交 R3；
   收 R3 票 → 定稿全表（91 候选 + 10 真值）。
5. **生成 `markers_cl_eval_mapping_v1.0.tsv` + `.meta.json`**（meta 含：ontology_version、行数、票型分布、一致率/κ、
   分歧行 R3 表、盲评包哈希、开工前/后冻结件 sha 对照、`supersedes: none`）+ `MANIFEST.sha256`（最后写，排除自身）。
6. **影子自证**：用「identity 继承版」（只允许 `same_as_production` 行，其余按 unmappable）重算 A4 五类表，必须逐值复现冻结五类表
   （cluster 18 / cell 22,042 两种权重）。通过才发 `v1.0`。
7. **改冻结件记录**：全流程不得改 v1/v2 对齐件、marker 库、树件、A4 主表；收尾用 sha 对账（开工快照 == 收尾快照）。
8. **报告**：一致率、κ、R3 条数、未决条数、覆盖 91/91、与冻结主表的关系（不变）、措辞按 `06_WORDING_AND_BOUNDARY.md`。

---

## 6. 验收线（审定方案自身的）

| 项 | 线 |
|---|---|
| 盲法 | 评审包不含 A4 命中/得分列；包哈希先记后开；两位审定者提交前无通信记录 |
| 覆盖 | 候选 91/91 行有票；真值 10/10 行有票；无重复 key |
| 终态 | 0 行 `pending`；`unresolved` 逐条列限制段（如为 0 要写「0」） |
| 票型记录 | `confirmed_2of2` + `confirmed_tiebreak` + `unresolved` 计数 = 91（候选行）；三者之和一致 |
| 一致率 | 报行级一致率与 κ（描述性，不设通过线） |
| 分歧处理 | 每条分歧行有 R3 记录；`unresolved` 行评分为 unmappable |
| 证据 | 每条非空号在冻结 OBO 可解析；`mapping_evidence` 非空、含版本与记录号 |
| 冻结件零改写 | 开工/收尾 sha 快照一致 |
| 自证 | identity 继承版重算 == 冻结五类表（cluster + cell 逐值） |

---

## 7. 预估工作量与待决点

- 工作量：91 候选中 79 行是 `identity_carry` 快核（每行核 OBO 可解析 + 名称相符），真正要判的 ~12 行（2 no_match + 1 kept_separate + 9 not-in-alignment）；
  加真值 10 行；两名审定者各 ~1–3 小时；R3 仅分歧行。
- 待决点（留给落地卡/用户拍板的）：
  1. 审定者人选（须满足 §2.1 的独立性）；
  2. `cl_eval_mapping_v1.0` 的 `mapping_evidence` 采用什么记录号体系（建议 `RV-<审定者>-<行号>`，简单可查）；
  3. 是否把「真值侧配套件」写进同一个文件（建议分开文件、同规则：候选映射件 vs 卷级 truth map）；
  4. 是否在本月内落盘 v1.0（本卡**不**落盘；外审 §1「K2 新映射件的探索性制作 = 有条件允许（独立版本，不进入冻结主评测）」）。
