# 独立审定者 R1 · 盲法声明（attestation）

## 声明

我（reviewer_id = R1）声明：本次审定只读了 `blind_pack/` 内的白名单文件与只读冻结 OBO
`/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`（sha256 复核 =
`c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`，解析得 3335 个非废弃 CL term），
**未打开、未检索任何外部卷评测结果 / 报告文件**（`08_score/*`、`09_report/*`、`cl_eval_mapping/00_README.md`、`05_*`、
`evalmap_land/` 下 `blind_pack/` 以外的任何文件，以及任何 `PER_CLUSTER` / `FIVE_CATEGORY` / `SENSITIVITY` 文件），
**未读任何其他审定者的票表**（`votes/` 在我写入前为空），也**未修改** `blind_pack/` 下除我自己三个文件以外的任何文件；
开工时用 `sha256sum -c MANIFEST_BLIND_PACK.sha256` 复核包内 10 个文件全部 `OK`。

审定时间为 2026-12-22；两票表由同一份判定表一次性生成，未按任何外部读数回头调整。
两票表的 `mapping_evidence` / 结论中不含任何外部卷簇号、得分或读数。

补充说明（独立性）：我写入后复核目录时发现 `votes/` 下已出现 `votes_candidates_R2.tsv` / `votes_truth_R2.tsv`；
我只看到文件名（`ls` 输出），**没有打开、没有读取**其内容，我的 R1 两票在写入前后均未作任何改动。

## 实际打开（读取）过的文件路径

白名单盲评包（`/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/`）：

1. `README_blind_pack.md`（全文）
2. `01_CANDIDATE_WORKLIST.tsv`（全文，91 行）
3. `02_TRUTH_SIDE_LABELS_A4.tsv`（全文，10 行）
4. `03_ALIGNMENT_RECORDS.tsv`（全文，79 条对齐记录）
5. `04_SPEC_EXCERPT.md`（全文）
6. `05_ADJUDICATION_RULES_EXCERPT.md`（全文）
7. `06_SCHEMA_v0.1.json`（全文）
8. `07_CL_TERMS_INDEX.tsv`（仅前 3 行，用于确认列结构；判据一律以 OBO 原件为准）
9. `MANIFEST_BLIND_PACK.sha256`（用于完整性复核）
10. `templates/votes_candidates_TEMPLATE.tsv`
11. `templates/votes_truth_TEMPLATE.tsv`
12. 目录清单（`ls`）：`blind_pack/`、`blind_pack/templates/`、`blind_pack/votes/`（写入前为空）

冻结本体（只读）：

13. `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`（只读解析 `name` / `synonym` / `is_a` / `def`；sha256 如上）

## 写入的文件（仅此三个）

- `votes/votes_candidates_R1.tsv`（91 行数据 + 1 行表头）
- `votes/votes_truth_R1.tsv`（10 行数据 + 1 行表头）
- `votes/attestation_R1.md`（本文件）

## 判法口径要点（便于比对与复核，不含任何外部读数）

- 79 个 `mapped` 行：先核对 `prod_cl_id` 在冻结 OBO 可解析（44 个不同 CL 号全部可解析），再逐条判语义；
  缩写（AC/Astro/B/BC/Cone/HC/MG/Micro/NK/RGC/RPE/Rod/T/SMC/cDC1/cDC2/pDC/Schwann/Plasma/Granulocyte）、
  复数（Keratocytes）、复合/位点/状态/层限定（Mac_DAM_LAM、Mac_Tissue、Limbus_Sclera_fibroblast_C1、
  Conj_epithelium_basal/superficial/suprabasal、Endo_Patho、Corneal Endothelium）以及带库前缀的重复键
  （face_v6 / retina_interneuron / retina_v6 / onfibro_v13 / optic_nerve_v12）均逐条写证据后再沿用。
- `kept_separate` 1 行（conjunctival epithelial cell）：按「标签自身概念」判为 CL:1000432（`parent_term_review`），
  未使用「作为三个 layer 标签父节点」的推理。
- `no_match` 2 行（APC_MHCII_high、Proliferating）：判无可接受映射，留空。
- 9 个不在统一对齐件的行：4 个细胞类型行取到规范概念（SMC_choroid→CL:0000192；fibroblast_choroid→CL:2000070；
  melanocyte_choroid→CL:4030000；pericyte_choroid→CL:0000669），2 个与首选名逐字相等（microglial cell→CL:0000129；
  oligodendrocyte precursor cell→CL:0002453）；3 个只命名血管段（非细胞类型）的行（artery_choroid、choriocapillaris、
  vein_choroid）在冻结 OBO 无脉络膜血管/毛细血管术语，判无可接受映射并留空（证据列写明检索过什么）。
- 真值侧 10 行：8 行确认现行 `cl_id`（T06 因 `immune cell` 在冻结版为 RELATED 同义词而非 EXACT，故写
  `parent_term_review` 而非 `synonym_exact`），T07（LPC）、T08（Limb.supra）判无可接受映射并留空。
- 未使用的依据：CL accession 数字前缀、字符串相似当层级、同义词命中当层级、共享祖先、`part_of` 等非 `is_a` 边、任何外部卷读数。
