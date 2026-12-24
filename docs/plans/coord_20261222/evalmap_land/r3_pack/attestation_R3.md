# 声明（attestation）· 第三名匿名裁定者 R3

本人在 R13 KB-EVALMAP-LAND 的 3 行初审分歧（D01 artery_choroid / D02 choriocapillaris / D03 vein_choroid）
上以第三名匿名裁定者身份逐行裁定，产出 `r3_pack/r3_decisions.tsv`。裁定只依据：

1. 冻结 CL 本体 `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`
   （`data-version: cl/releases/2026-06-08`，实际核对 sha256 = `c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7`）；
   只使用其中术语的 `name` / `synonym`(EXACT) / `def` / `is_a` 父链，以及 `part_of` 关系仅作存在性了解（未用于层级推理）。
2. `blind_pack/04_SPEC_EXCERPT.md` §4、`blind_pack/05_ADJUDICATION_RULES_EXCERPT.md` §3/§4 的规则
   （禁用：CL 数字前缀、字符串相似、同义词命中当层级、共享祖先、非 `is_a` 边、任何 A4 结果）。
3. 三名裁定选项均来自 `R3_REQUEST_candidates.tsv` 的匿名 option A / option B（RV-XX 脱敏证据）。

## 实际打开过的文件（只读）

- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/r3_pack/README_R3.md`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/r3_pack/R3_REQUEST_candidates.tsv`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/r3_pack/R3_DECISION_TEMPLATE.tsv`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/r3_pack/MANIFEST_R3.sha256`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/README_blind_pack.md`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/04_SPEC_EXCERPT.md`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/blind_pack/05_ADJUDICATION_RULES_EXCERPT.md`
- `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`（只读；sha256 已核对）

（另：对 `r3_pack/` 与 `blind_pack/` 做过目录列举以定位上述文件；列举时看到 `blind_pack/votes/` 目录存在，
未打开其中任何文件。未打开 `blind_pack/01_*`、`02_*`、`03_*`、`06_*`、`07_*`。）

## 写出的文件

- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/r3_pack/r3_decisions.tsv`（3 行数据，UTF-8 无 BOM，制表符分隔）

## 盲法声明

未读任何 A4 评分文件、未读初审票表。

R3（匿名）
