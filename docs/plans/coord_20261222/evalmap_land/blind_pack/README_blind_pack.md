# 盲评包（blind review package）· R13 KB-EVALMAP-LAND

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

## 你在这干什么

你是**独立审定者**（reviewer）。你要对下面两类条目**各自独立地**回答同一个问题：

> 在**当前冻结的 CL 版本**（`cl/releases/2026-06-08`，`cl-base.obo`，见下）与本包 `04_SPEC_EXCERPT.md` §4 的规则下，
> 这个**生产标签**有没有**可接受的规范概念（CL 术语）**？有 → 给出 CL 号；没有 → 留空。

1. **候选侧 91 行**（`01_CANDIDATE_WORKLIST.tsv`）：生产候选集的每个 `production_label_key`
   → 你的 `evaluation_cl_id`。
2. **真值侧 10 行**（`02_TRUTH_SIDE_LABELS_A4.tsv`）：外部卷 A4 的作者标签 10 个
   → 同样给 `evaluation_cl_id`（这 10 个标签来自 A4 卷的作者注释词表；现存的 `cl_id` 只是"现行真值映射"的
   参考值，你可以确认也可以否决，判法规则与候选侧**完全相同**）。

## 你能读什么（白名单，只读）

- 本包全部文件：`01_CANDIDATE_WORKLIST.tsv`、`02_TRUTH_SIDE_LABELS_A4.tsv`、`03_ALIGNMENT_RECORDS.tsv`、
  `04_SPEC_EXCERPT.md`、`05_ADJUDICATION_RULES_EXCERPT.md`、`06_SCHEMA_v0.1.json`、`07_CL_TERMS_INDEX.tsv`、
  `templates/`。
- 冻结 OBO（只读）：`/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`
  （sha256 `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`；
  3335 个非废弃 term；可查 `name:` / `synonym:` / `is_a:` 父链）。
- 本包 `07_CL_TERMS_INDEX.tsv` 是上面 OBO 的机械抽取（`cl_id / name / synonyms / parents`），可用来做精确匹配。
  默认以 OBO 原件为准；索引只作检索便利。

## 你不能读（盲法红线）

**禁止**打开/检索任何含 A4 卷评测结果的文件，例如（不限于）：
`/mnt/D/EyeKB/plans/p0_4_external_run/08_score/*`、`.../09_report/*`、
`/mnt/D/EyeKB/plans/coord_20261222/cl_eval_mapping/00_README.md` 与 `05_*`、
`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/` 下除 `blind_pack/` 之外的一切文件、
以及任何名字含 `PER_CLUSTER` / `FIVE_CATEGORY` / `SENSITIVITY` 的文件。

理由：审定必须**不知道各条对 A4 得分的影响**（`05_ADJUDICATION_RULES_EXCERPT.md §2`）。

## 判法（受控词表，写死）

每行必须给：`evaluation_cl_id`（CL 号或空串）、`derivation_rule`、`mapping_evidence`、`adjudication_note_id`、`reviewer_id`。

`derivation_rule` ∈ {`identity_carry`, `name_exact`, `synonym_exact`, `parent_term_review`, `none`}：

- `identity_carry`：表里已给的 `prod_cl_id`（生产对齐件当前给出的 CL 号）非空；你在冻结 OBO 里复核该号可解析，
  且其 preferred name 或某条 synonym 与该标签**语义相符**（大小写/复数/常见缩写按你的判断）→ 沿用该号。
- `name_exact`：标签字符串（去库前缀后）逐字等于候选标签的 preferred name（大小写/复数按常规归一）→ 给出该 CL 号。
- `synonym_exact`：标签逐字等于冻结 OBO 的某条 EXACT synonym → 给出该 CL 号（仅作「标签→CL 号」取证，**不得**用于判父子）。
- `parent_term_review`：生产层为了保分层而 withhold 键的行（`prod_alignment_status=kept_separate`）：
  判该标签**自身概念**是否对应某一规范 CL 术语；是 → 给出该 CL 号。
  **不得**用「它是三个 layer 标签的父，所以给更粗的术语」这种推理（外审否掉的方向）；
  要判的是「这个标签自己对应哪个 CL 概念」。
- `none`：冻结版本下没有可接受的规范概念 → `evaluation_cl_id` 留空。

**禁用的依据**（`04_SPEC_EXCERPT.md §4.2` 一致）：
CL accession 数字前缀、名称/字符串相似（不算证据链的替代）、同义词命中当层级、共享祖先、
`part_of`/`has_part`/`develops_from`/`overlaps` 等非 `is_a` 边、**任何 A4 结果/簇号/得分**。
你也**不得**因为"某个生产标签已有一个 CL 号"就无条件沿用——必须复核该号仍可解析且与标签相符。

`mapping_evidence` 每行**非空**，形如：
`<证据类型> | source: cl-base.obo(2026-06-08) <cl_id> <name> | syn:"<syn>" | <评审记录号>`。
`adjudication_note_id` 用 `RV-<你的 reviewer_id>-<行号>`（候选行号用 `candidate_row`；真值行用 `T01..T10`）。
`reviewer_id` = 你被指派的名字（见任务）。

## 你要交的两个文件（TSV，制表符分隔，带表头，**UTF-8 无 BOM**）

写入本包 `votes/` 目录，文件名必须与你被指派的名字一致：

- `votes/votes_candidates_<你的 reviewer_id>.tsv` —— 表头：
  `production_label_key	evaluation_cl_id	derivation_rule	mapping_evidence	adjudication_note_id	reviewer_id`
  必须**恰好 91 行数据**，`production_label_key` 取 `01_CANDIDATE_WORKLIST.tsv` 的
  **`class_name_as_in_CANDIDATE_SET` 列**（91 个唯一键；不要用会重复的 `plain_label_key`）。
- `votes/votes_truth_<你的 reviewer_id>.tsv` —— 同表头列，但第一列写
  `02_TRUTH_SIDE_LABELS_A4.tsv` 的 `label`（10 个）；**恰好 10 行数据**。

另外写一份 `votes/attestation_<你的 reviewer_id>.md`：一句话声明 + 你实际打开过的文件路径清单
（例如「我只读了 blind_pack 内文件与 cl-base.obo；未读任何 A4 评分文件」）。

## 独立性

- 不要读取任何其他人的票表（`votes/` 下除你自己两个文件以外的任何文件）。
- 不要修改本包内除 `votes/` 下你自己的三个文件之外的任何文件。
- 若某行的证据你认为不足以定案，仍然要投票（留空 + `derivation_rule=none` 也是一种投票）；**不要留空行、不要写 pending**。

## 提示（不改变判法，只是工程便利）

- `06_SCHEMA_v0.1.json` 是列定义与受控词表的机器可读版。
- 79 行 `prod_alignment_status=mapped`：可先批量做「`prod_cl_id` 是否在 OBO 可解析 + name/syn 是否相符」的机械核对，
  相符的走 `identity_carry`；**不相符的（缩写、复形、复合名、layer 标签等）请逐条自己判**，不要放行成 identity。
- 12 行需要实质性判断：`no_match` 2 行、`kept_separate` 1 行、`NOT_IN_UNIFIED_ALIGNMENT` 9 行
  （`03_ALIGNMENT_RECORDS.tsv` 只有那 79 个在统一对齐件里的标签的记录；9 个无记录是正常的）。
- 9 个 `NOT_IN_UNIFIED_ALIGNMENT` 行**同样必须逐行投票**，不许跳过。
