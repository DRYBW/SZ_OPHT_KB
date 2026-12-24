# 独立审定者 R2 · attestation（盲评包 R13 KB-EVALMAP-LAND）

## 声明

我只读了 `blind_pack/` 包内文件与只读冻结 OBO `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`，据此独立给出
`votes_candidates_R2.tsv`（91 行）与 `votes_truth_R2.tsv`（10 行）两张票表；**未打开、未检索任何
外部卷评测结果/报告/得分文件**（含 `08_score/*`、`09_report/*`、`cl_eval_mapping/00_README.md` 与 `05_*`、
`evalmap_land/` 下 `blind_pack/` 之外的一切文件，以及任何名字含 `PER_CLUSTER` / `FIVE_CATEGORY` / `SENSITIVITY` 的文件）；
**未读任何其他审定者的票表内容**（`votes/` 目录下 R1 的两个文件仅出现在目录列表/字节与行数统计中，我没有打开其内容）。
本包内我除 `votes/` 下自己的三个文件外未修改任何文件。

冻结 OBO 复核：`sha256 = c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`，
`data-version: cl/releases/2026-06-08`，以 `/usr/bin/python3` 自行解析（`[Term]` 段、剥掉 `is_a:` 上的 `{…qualifier}`），
得 **3335** 个非废弃 term —— 与 README 记载一致。检索与比对全部基于该 OBO 原件，未使用 `07_CL_TERMS_INDEX.tsv`。

## 判法记录（受控词表使用口径）

| 行类 | 行数 | derivation_rule | 说明 |
|---|---|---|---|
| `mapped`（prod_cl_id 非空） | 79 | `identity_carry` | 逐行复核 prod_cl_id 在冻结 OBO 可解析，且 preferred name / EXACT synonym / 常用缩写语义与标签相符后方沿用；未无条件放行 |
| `kept_separate` | 1 | `parent_term_review` | `conjunctival epithelial cell`：审标签自身概念（逐字等于 CL:1000432 preferred name），不以「它是三个 layer 标签的父」为据 |
| `NOT_IN_UNIFIED_ALIGNMENT` | 9 | `name_exact` 2 / `parent_term_review` 7 | 逐行给出检索记录：`microglial cell`→CL:0000129、`oligodendrocyte precursor cell`→CL:0002453（逐字=preferred name）；`melanocyte_choroid`→CL:4030000 choroidal melanocyte、`fibroblast_choroid`→CL:2000070 optic choroid fibroblast（冻结版本存在保留 choroid 限定的术语）；`SMC_choroid`/`pericyte_choroid`/`artery_choroid`/`vein_choroid`/`choriocapillaris` 无 choroid 专用术语，按部位限定簇→基础细胞类型的既定口径（与本包对齐记录中 `Endo_Arterial`、`Limbus_Sclera_fibroblast_C1` 同口径）给出基础术语并在证据中注明为较粗映射 |
| `no_match` | 2 | `none` | `APC_MHCII_high`、`Proliferating`：证据里写明检索词、命中情况与被考虑后否决的候选（CL:0000145、CL:4033068 系列等） |

**词表使用说明**：受控词表中只有 `parent_term_review` 是「prod_cl_id 为空、由审定判定并给出 CL 号」的路径，
故本表把它用于 1 个 `kept_separate` 行与 7 个无对齐记录的 `NOT_IN_UNIFIED_ALIGNMENT` 行；
`identity_carry` 严格只用于 `prod_cl_id` 非空的行；`none` 与空 CL 号严格一一对应。

**禁用依据自查**：未使用 CL accession 数字前缀、字符串相似、同义词命中当层级、共享祖先、`part_of` 等非 `is_a` 边、
任何外部卷结果/得分/簇号。`mapping_evidence` 每行非空，含 OBO 版本（`cl-base.obo(2026-06-08) cl/releases/2026-06-08`）、
CL 号与名称、判定细节、审定记录号。

**需裁定的分歧线索（供后续比对）**：本表 89/91 非空、2 行留空（`APC_MHCII_high`、`Proliferating`）；
`NOT_IN_UNIFIED_ALIGNMENT` 中 5 个 choroid 血管/管壁簇给的是较粗基础术语，若他票判「无可接受映射」则属可裁分歧，证据已写清检索范围。

## 自校验（python3 读回，均通过）

- 候选票表 92 行（1 表头 + 91 数据），键取自 `01_CANDIDATE_WORKLIST.tsv` 的 `class_name_as_in_CANDIDATE_SET`，91 个唯一且与底册集合相等；
- 真值票表 11 行（1 表头 + 10 数据），键 = `02_TRUTH_SIDE_LABELS_A4.tsv` 的 `label`，10 个唯一且相等；
- `reviewer_id` 全为 `R2`；`adjudication_note_id` = `RV-R2-<candidate_row>` / `RV-R2-T01..T10`；
- 每个非空 `evaluation_cl_id` 均在冻结 OBO 可解析且其 preferred name 与证据串中的名称一致；
- `derivation_rule` 分布：候选 `identity_carry` 79 / `parent_term_review` 8 / `name_exact` 2 / `none` 2（合计 91），
  真值 `name_exact` 5 / `synonym_exact` 2 / `parent_term_review` 1 / `none` 2（合计 10）；
- TSV 为 UTF-8 无 BOM、LF 换行、无空 `mapping_evidence`、无外部卷字样。

## 实际打开过（只读）的文件路径清单

1. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/README_blind_pack.md`
2. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/01_CANDIDATE_WORKLIST.tsv`
3. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/02_TRUTH_SIDE_LABELS_A4.tsv`
4. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/03_ALIGNMENT_RECORDS.tsv`
5. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/04_SPEC_EXCERPT.md`
6. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/05_ADJUDICATION_RULES_EXCERPT.md`
7. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/06_SCHEMA_v0.1.json`
8. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/templates/votes_candidates_TEMPLATE.tsv`
9. `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/templates/votes_truth_TEMPLATE.tsv`
10. `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`（冻结 OBO，只读，sha256 已复核）

未打开：`07_CL_TERMS_INDEX.tsv`、`MANIFEST_BLIND_PACK.sha256`、`votes/votes_candidates_R1.tsv`、`votes/votes_truth_R1.tsv`（后两者仅见文件名与字节数）。

## 我创建的三个文件

- `votes/votes_candidates_R2.tsv`
- `votes/votes_truth_R2.tsv`
- `votes/attestation_R2.md`
