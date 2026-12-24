口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 02 · 独立评测映射件（evaluation mapping）设计 v0.1 —— 生产映射 ↔ 评测映射解耦

卡：R11 `t_c863f298`（KB-CL-EVALMAP，2026-12-22）｜性质：**设计稿 + 只读核查，不落地新映射件、不改任何冻结件**
上游：`PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md` §0-2、`OUT_REVIEW_FIX_A4_20261222.md` §2（K2 被否）与 §4（措辞）

> 一句话：**生产对齐件说「这个候选标签不与任何 CL 键合并」（保分层粒度），并不等于「这个候选在评测里没有规范概念」。**
> 评测映射件把这两件事拆开：生产层保持原样，另建一份独立、版本化、逐条可审的「生产标签 → 评测用 CL 术语」对照表；
> 预测-真值的关系**在评分阶段**按冻结 CL 版本的 `is_a` 关系现算，不预先写死在候选映射里。

---

## 1. 为什么需要解耦（外审判定 K2 被否的直接后果）

外审（`OUT_REVIEW_FIX_A4_20261222.md` §2.1–2.3）否掉的是「把生产标签之间的父子当成预测-真值概念关系，直接给
`subsumed_we_coarser`」这个做法，不是否掉「解决 kept_separate 的语义损失」这个目标。外审给的替代方案就是本件：

1. **保留生产层** `kept_separate`（生产对齐件 `markers_cl_alignment_v2_unified.json` 不动，冻结）；
2. 另建独立、版本化的**评测映射件**（列见 §3）；生产标签仍可保持分层；评测时在证据充分的情况下确认其 CL 语义；
3. 预测概念 vs 真值概念的关系**在评分阶段**按冻结 CL 版本的 `is_a` 关系判定（`same_cl` / `subsumed_we_coarser` /
   `subsumed_we_finer` / `unmappable` / `mismatch`）；
4. **树臂与公平 marker 基线接受同一套语义判定规则**（不能只给 KB 臂一个新口径）；
5. 映射审定**覆盖完整候选集合及相关真值类别**，不是只补簇 4/9 命中的条目；最好由**不知道各条对 A4 得分影响**的
   独立审定者完成（审定方案见 `03_ADJUDICATION_PLAN_v0.1.md`）。

盘上现状（只读，见 `01_KEPT_SEPARATE_INVENTORY.md`）：`markers_cl_alignment_v2_unified.json`（v1.3, 2026-10-20）
79 条 labels 里 `kept_separate` **只有 1 条**：`conjunctival epithelial cell`（libraries: antseg_v10；`cl_id=null`，
`cl_id_observed=CL:1000432`，`qualifier=parent term`）；`overlap_decisions` 里另有 1 条 `keep_separate`（同一 CL:1000432）。

---

## 2. 边界：这个件改什么、不改什么

| 对象 | 本设计是否触碰 | 说明 |
|---|---|---|
| `markers_cl_alignment_v1.json` / `markers_cl_alignment_v2_unified.json` | **不动（冻结）** | 生产层语义原样保留；新件与它们用文件级哈希 + 版本清单区分，不靠「v1/v2」文字 |
| marker 表 / 候选集 / 排序 / `min_shared` / `margin` / antseg_guard | **不动** | 属 K1 线（R8/R9），与本件无关 |
| 树（CN-v2/CN-v3 参考、leaf→CL 冻结件） | **不动** | 树预测已是 CL id，只接受同一套评分规则 |
| 冻结主表读数（A4 报告 §10） | **不动** | 主表永久保留；新读数只进「探索性 post-hoc 单列」 |
| 新评测映射件本体（`cl_eval_mapping_v1.0.tsv`） | **本卡不落盘** | 本卡只出 schema / 工作底册 / 审定方案；落地属后续卡 |
| 名称 | **不得称 errata / bug 修复** | 叫「评测体系修订（evaluation-mapping revision）」；外审 §2.3 明确 |

---

## 3. 评测映射件：列定义（7 个必填 + 可选列）

建议落点（提案，本卡不创建）：`/mnt/D/EyeKB/kb/eval_mapping/markers_cl_eval_mapping_v1.0.tsv`（+ `...meta.json` +
`MANIFEST.sha256`）。文件名为带版本号不可变件；新版本另起文件名并写 `supersedes`。

### 3.1 必填列（外审 §2.3 指定的 7 列）

| 列名 | 类型 | 约束 | 含义 |
|---|---|---|---|
| `production_label_key` | str | 唯一（一行一键；允许同 `evaluation_cl_id` 多行） | 生产候选标签键（与候选集 `class_name` 去库前缀后的名字一致，如 `conjunctival epithelial cell`、`Conj_epithelium_basal`） |
| `production_cl_id` | str | 可为空串 | **冻结生产对齐件当前给出的** `cl_id`：`status=mapped` 时为该 CL 号；`kept_separate` / `no_match` 时为**空串**（不是猜测值） |
| `evaluation_cl_id` | str | 可为空串；非空时必须能在冻结 OBO 里解析 | **评测侧**用于评分的规范 CL 术语。可与 `production_cl_id` 相同（继承），也可在 `production_cl_id` 为空时由审定给出 |
| `mapping_status` | 受控词表 | 见 §3.2 | 这条评测映射是怎么定下来的（判定结果状态，**不是**评分阶段的关系） |
| `mapping_evidence` | str | 非空（每条都要有） | 证据串：证据类型 + 来源 + `ontology_version` + 审定记录号；**不得**写任何 A4 结果 |
| `ontology_version` | str | 全表同一值（除非显式升级） | 冻结 CL 版本标识 + OBO 文件 sha256，如 `cl/releases/2026-06-08|cl-base.obo|c6274fb65cdf740b…` |
| `reviewer_status` | 受控词表 | 见 §3.3 | 独立审定进度/票型 |

### 3.2 `mapping_status` 受控词表（5 值）

| 值 | 定义 | 何时用 |
|---|---|---|
| `same_as_production` | `evaluation_cl_id == production_cl_id` 且非空 | 原 `mapped` 行的继承（审定者确认该 CL 号在冻结 OBO 里仍可解析、名称/同义词对得上） |
| `resolved_by_review` | `production_cl_id` 为空、`evaluation_cl_id` 非空，且两条独立审定给出同一 CL 号 | **kept_separate 的目标出口**（如 `conjunctival epithelial cell → CL:1000432`）；`no_match` 行若审定确认可映射也走这个值 |
| `no_acceptable_cl_mapping` | `evaluation_cl_id` 为空 | 审定结论 = 冻结 CL 版本下无可接受的规范概念映射（含原先 `no_match` 的 `APC_MHCII_high`、`Proliferating` 等） |
| `pending_review` | `evaluation_cl_id` 暂空、未审 | 只允许出现在工作底册/草稿，不得进正式冻结版 |
| `unresolved_disagreement` | 初审两票不一致且第三票未能裁出结论 | 评分时按 `unmappable` 处理（fail-closed，绝不计 wide），并在报告中单列 |

### 3.3 `reviewer_status` 受控词表（4 值 + 终态要求）

| 值 | 定义 |
|---|---|
| `pending` | 尚未审（草稿态） |
| `confirmed_2of2` | 两名独立审定者给出同一 `evaluation_cl_id`（含同为「无可接受映射」） |
| `confirmed_tiebreak` | 初审不一致，由第三名独立裁定者裁定后定稿 |
| `unresolved` | 第三票也未能裁出；对应 `mapping_status=unresolved_disagreement` |

终态要求（正式冻结版）：所有行 `reviewer_status ≠ pending`；`unresolved` 行必须逐条列在报告的限制段。

### 3.4 可选列（建议加，便于审计）

`production_alignment_status`（`mapped`/`no_match`/`kept_separate`/`not_in_unified_alignment`）、
`evaluation_cl_name`、`derivation_rule`（`identity_carry` / `name_exact` / `synonym_exact` / `parent_term_review` / `none`）、
`isa_path`（若涉及父子：如 `CL:1000432 ← CL:0000066 ← CL:0000255`）、`source_library`、
`adjudication_note_id`、`supersedes`。

### 3.5 覆盖范围（全候选集，不是只补簇 4/9）

- 评测映射件主表 = **候选集 91 行**（`CANDIDATE_SET.tsv`；其中 79 mapped / 2 no_match / 1 kept_separate / 9 不在
  unified 对齐件里——见 `04_CANDIDATE_UNIVERSE_WORKLIST.tsv`）。9 个 `NOT_IN_UNIFIED_ALIGNMENT` 的候选（choroid v16 8 个 +
  optic nerve v12 1 个）同样要有行，`production_alignment_status=not_in_unified_alignment`、`production_cl_id` 空。
- 允许 **多对一**（多个 `production_label_key` 共享一个 `evaluation_cl_id`，如 `Conj_epithelium_basal/suprabasal/superficial`
  本就都是 CL:1000432）；**不合并生产键**。
- 真值侧另用**同规则**的配套件（`eval_truth_map`，按卷版本化）：A4 现为 `LABEL_MAP_A4_v1.tsv` 的 8 mapped / 2 unmappable，
  本设计不改它的 `cl_id`；`LPC`、`Limb.supra` 仍为 unmappable（外审 §5.5 措辞：在当前冻结的 CL 版本、真值定义及映射规则下
  尚无**可接受**的规范概念映射）。
- 一张表里 `ontology_version` 只允许一个值；跨版本要另起新文件版本并重跑全表解析。

---

## 4. 评分阶段：预测-真值关系的判定（**唯一权威定义，别处只引用本节**）

### 4.1 关系词表（6 值）

| 关系 | 定义（以 `evaluation_cl_id` 为准；truth 为真值侧、pred 为该臂预测） |
|---|---|
| `abstain` | 该臂在该簇**没有给出候选**（冻结语义：无预测） |
| `unmappable` | 真值侧或预测侧任一 `evaluation_cl_id` 为空（含 `no_acceptable_cl_mapping`、`unresolved_disagreement`、`pending`） |
| `same_cl` | `evaluation_cl_id(truth) == evaluation_cl_id(pred)`（非空） |
| `subsumed_we_coarser` | **预测比真值更粗**：pred 是 truth 的严格祖先（冻结 OBO 里存在 `is_a` 路径 pred → … → truth，≥1 跳），且过 §4.3 守卫 |
| `subsumed_we_finer` | **预测比真值更细**：truth 是 pred 的严格祖先（`is_a` 路径 truth → … → pred）；方向单列；**冻结五类仍按既有口径把它计入宽口径**（不改口径） |
| `mismatch` | 两侧都有 CL 术语，既非同一术语，也无 `is_a` 祖先-后代路径（含被 §4.3 守卫挡下的过宽祖先情形，单列标记） |

主轨（承重）= 宽口径 = `(same_cl + subsumed)/N`；严格档 = `same_cl/N`（**只作并列，不承重、不判阴性**）；
`abstain` / `unmappable` 留在分母（N 不变：簇级 18，细胞级 22,042）。方向列（`we_coarser` / `we_finer`）单列报告。

### 4.2 只用 `is_a` —— 禁止的替代依据（外审 §2.2 逐条照录）

- ✅ 只用冻结 `cl-base.obo` 的 `is_a:` 边（读入时剥掉行尾 `{…qualifier}` 与 `! comment`，与现有 `load_cl` 一致）。
- ❌ 不得以 **CL accession 数字前缀**（`CL:100xxxx`）当层级依据——CL accession 不是层级编码。
- ❌ 不得以**字符串相似/名称近似/同义词命中本身**当层级依据（同义词只允许用于「标签→CL 号」的映射取证，不得用于判父子）。
- ❌ 不得以**共享祖先**（「两者都是 epithelial cell 的后代」）当关系依据。
- ❌ 不得以 `part_of` / `has_part` / `develops_from` / `overlaps` / `adjacent_to` 等非 `is_a` 边替代 `is_a`。
- ❌ 不得要求 CL 前缀一致（外审 §2.2：`same_cl` 只要求概念身份一致，父子只依据冻结版本的 `is_a` 路径）。

### 4.3 过宽祖先守卫（新，写死为两条并列参数；防「泛化到极宽泛祖先后仍算对」）

1. **根级阻断名单**：若 (truth, pred) 的 `is_a` 路径经过 `CL:0000000`（cell）或 `CL:0000255`（eukaryotic cell）——即其中一侧
   就是这两个术语——该对**不计 `subsumed`**，改记 `subsumed_blocked_root`（不计宽口径，单列）。
   （`cl-base.obo` 里 `CL:0000066 epithelial cell` 的父是 `CL:0000255`，`CL:0000575` 到 `CL:0000000` 是 4 跳；
   名单就是「cell / eukaryotic cell」，不扩到 epithelial cell——扩了会把已有 `epithelial cell` 判定的 3 个簇变成 mismatch，属收紧口径，不采用。）
2. **跳数上限**：`is_a` 路径长度 > `HOP_CAP=2` 跳的 `subsumed` 记 `subsumed_deep`（不计宽口径，单列）。
   选 2 的依据（实测，见 `05b_GUARD_HOP_CHECK.tsv`）：A4 当前 4 个 `subsumed` 对**全部是 2 跳**
   （`CL:0000575→CL:0000076→CL:0000066`；`CL:0000235→CL:0000145→CL:0000738`），所以 `HOP_CAP=2` 对现有 A4 读数**零影响**。
   **并列读数**：另报一列「无跳数上限、无阻断名单的纯 `is_a`」结果，供审计（不得只报收紧档）。
   ⚠ 不得把更紧的 1 跳写进承重——那会把 4 个 subsumed 全部改判 mismatch（收紧口径，违反口径令）。

### 4.4 对称适用（外审 §2.3 要求）

同一套（truth eval map + 上述关系函数 + §4.3 守卫 + 宽/严格定义）**必须**同时用于：

- KB 臂（候选标签 → `evaluation_cl_id` 查映射件）
- 公平 marker 基线臂（pred 也是候选标签 → 查**同一份**映射件）
- 树臂 CN-v2（pred 已是 CL id；校验该 CL id 在冻结 OBO 可解析，并受同一 `is_a` 关系与守卫约束）
- 诊断臂 CN-v3（同样规则，但 OUT_OF_DOMAIN，只作诊断、不得称准确率）

**禁止只给 KB 臂套新口径、或只重算 KB 臂**。树臂在 A4 上的读数不变（77.78% 宽 / 61.11% 严格）不是因为「树臂豁免规则」，
而是因为它的预测本来就是 CL 号、不经过 kept_separate 那个标签。基线臂会随映射件变化（见 `05_SENSITIVITY_A4_READONLY.md`）。

### 4.5 与冻结评分器的一个已知口径差异（必须照录，不得默默改）

冻结 `score.py` 的**层间口径差异**：簇级用 `present = bool(raw candidate 名)`，细胞级用 `rel(t, p, bool(p))`
（`score.py:226`）——即某个簇的 pred_cl 为空时，簇级记 `unmappable`、细胞级记 `abstain`。本件的新评分实现**逐字复刻**
这一层间差异，才能与冻结读数逐行可比（`02_sensitivity.py` 的自证断言即卡在这一点上）。
若未来正式重算想统一口径，那是另一条口径修订，须单独冻结、不得夹在本件里。

---

## 5. 版本化与不可变纪律

- 新件不是 v1/v2 对齐件的「补丁」，是**并立的另一类件**：文件名、路径、schema 都不同；用 sha256 清单绑定。
- 每次评分输出必须记录所用评测映射件的版本号与 sha256（未来 score 表加 `eval_map_version` 列）。
- 生产对齐件（v1/v2）与冻结主表读数永久保留，不得删、不得替换、不得降格（外审 §4.1）。
- A4 不得用作映射审定的证据，也不得被修订版再当独立外部验证卷（外审 §4.1 / 本卡 §5 措辞）。
- 本卡**不创建**上述映射件，只出 schema（`02b_EVAL_MAPPING_SCHEMA_v0.1.json`）与工作底册。

---

## 6. 已知边界与待决点（给后续落地卡）

1. **CL OBO 版本**：评分器用 `cl-base.obo`（sha256 `c6274fb65cdf740b…`，`data-version: cl/releases/2026-06-08`，载入 3335 个非废弃 term）；
   磁盘上另有同 release 全量 `cl.obo`（18,703 term，sha256 `7e19b4aef8e7fe77…`）可做并列复核。两文件 relevant 术语的 `is_a` 一致。
2. **`kept_separate` 的 reason 是生产分类学陈述，不是 CL 的 `is_a` 陈述**：`cl-base.obo` 里 `CL:1000432` 只有 1 个父
   (`CL:0000066 epithelial cell`)、1 个子 (`CL:2000084 conjunctiva goblet cell`)；生产层的三个 layer 标签
   (`Conj_epithelium_basal/superficial/suprabasal`) 都按名字映射到 `CL:1000432`——「parent of the production layer labels」
   说的是生产标签分层，不是 OBO 里的 `is_a`。评审说明里要写清这一点，别再重复 K2 的方向混淆。
3. **9 个候选不在 unified 对齐件里**（v16 choroid / v12 optic nerve）：它们的 `production_cl_id` 为空但**不是** kept_separate；
   审定必须同样覆盖（`04_CANDIDATE_UNIVERSE_WORKLIST.tsv` 已列），否则以后算新卷又会冒出「对齐件里查不到 = unmappable」。
4. **多对一**：同一 `evaluation_cl_id` 可被多个 `production_label_key` 共享；不得因此合并生产键或改候选集。
5. **真值侧**：A4 的 truth map 暂不改；`LPC` / `Limb.supra` 保持 unmappable（并按外审 §5.5 的措辞改写）。
6. **若 CL 升级版本**：必须重跑全表「name → CL id」解析 + 全表重审（或明确声明「只升版本不重审」属另一个决定），不得静默沿用。

---

## 7. 验收线（若后续正式卡按本设计落地）

| 项 | 线 |
|---|---|
| 覆盖 | 候选集 91/91 行有行；真值侧 10/10 行有行；每个 `production_label_key` 唯一 |
| 终态 | 0 行 `reviewer_status=pending`；`unresolved` 行逐条列限制段 |
| 证据 | 每条非空 `evaluation_cl_id` 都能在冻结 OBO 里解析；每行 `mapping_evidence` 非空且不含 A4 结果字样 |
| 审计 | 两位独立审定者的原始票表 + 第 3 票裁定记录（如有）+ 盲法包哈希 + `MANIFEST.sha256` 全 OK |
| 冻结件零改写 | v1/v2 对齐件、A4 冻结主表、树件、marker 库 sha 逐一与开工前快照一致 |
| 自证 | 用「identity 继承版」（未审行剔除）影子重算必须逐值复现冻结五类表（cluster + cell） |
| 措辞 | 对外文本只出现「评测体系修订」；不出现 errata / bug 修复 / 准确率提高 |

（数字溯源：本件引用的盘上事实见 `00_README.md` 的「引数溯源」表与 `01_INVENTORY_COUNTS.tsv`、`05_SENSITIVITY_A4_READONLY.tsv`。）
