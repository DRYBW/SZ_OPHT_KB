口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# EVALCALIB · 评测语义与统计口径缺口闭合（t_711dffd2）

目录：`/mnt/D/EyeKB/plans/coord_20261223/EVALCALIB/`
上游：`../BRIEF_KB_EVALCALIB_20261223.md`（REVIEWER_LLM 12-23 T3 第一件）
**只读 + 新增分析件**：不写冻结主表、不写 `kb/`、不写 repo、不重跑模型。

## 入口

- 主报告：`REPORT_EVALCALIB_20261223.md`
- ① 评价版本矩阵 spec：`01_EVAL_VERSION_MATRIX_SPEC_v1.md` + `01_EVAL_VERSION_MATRIX_SCHEMA_v1.json`
  + `tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv`（24 条读数的 8-元组）
- ② 原子关系与三处「严」统一：`02_ATOMIC_RELATION_TAXONOMY_v1.md` / `.json`
  + `tables/02_HISTORICAL_STRICT_TRANSLATION.tsv` + `tables/02_METRIC_CATALOG.tsv`
- ③ 跳数敏感性：`tables/03_ISA_HOP_SENSITIVITY.tsv`、`tables/03_ISA_HOP_PAIRS_A4.tsv`
- ④ 28 卷逐卷逐方向归因：`tables/04_REG28_ATTR_PER_VOL.tsv`、`04_REG28_ATTR_TOTALS.tsv`、
  `04_REG28_WIDE_LOSS_COMPOSITION*.tsv`、`04_REG28_MAINCAUSE_R2_WIDE11.tsv`、
  `04_REG28_MAINCAUSE_R2_STRICT3.tsv`、`04_REG28_MAINCAUSE_R1_WIDE15.tsv`
- ⑤ 8 卷 7/7 重放 + 第 8 卷：`05_VOL8_PROVENANCE.md`、`tables/05_REG8_REPLAY_AUDIT.tsv`、
  `tables/05_REG8_SURFACE_8VOL.tsv`
- Go/No-Go：`tables/06_GO_NO_GO_SELFCHECK.tsv`

## 复算（在 EVALCALIB 目录下）

```bash
cd /mnt/D/EyeKB/plans/coord_20261223/EVALCALIB
/usr/bin/python3 scripts/01_a4_atomic.py          # A4 cluster 原子分解
/usr/bin/python3 scripts/01b_a4_cell_atomic.py    # A4 cell 原子分解
/usr/bin/python3 scripts/02_reg8_atomic.py        # 8卷 原子分解
/usr/bin/python3 scripts/03_reg28_atomic.py       # 28卷 逐细胞（~40 s）
/usr/bin/python3 scripts/04_reg28_attribution.py  # 28卷 五类归因
/usr/bin/python3 scripts/04b_loss_composition.py  # 宽掉叶跃迁（R2+R1）
/usr/bin/python3 scripts/04c_maincause.py         # 11/3/15 卷主因表
/usr/bin/python3 scripts/05_hop_sensitivity.py    # 跳数敏感性
/usr/bin/python3 scripts/06_reg8_replay_audit.py  # 7/7 重放 + 8卷面
/usr/bin/python3 scripts/07_evalmap_atomic.py     # A4 EVAL_MAPPING_v1 原子分解
/usr/bin/python3 scripts/08_reconciliation.py     # 38 主数字对账 + Go/No-Go
/usr/bin/python3 scripts/09_registry.py           # 8元组登记表 + schema
/usr/bin/python3 scripts/10_taxonomy_catalog.py   # 三处严对照 + 指标目录
/usr/bin/python3 scripts/11_manifest.py           # 重建 MANIFEST
sha256sum -c MANIFEST.sha256                      # cwd 必须在本目录
```

## 依赖的只读输入（未改）

- `/mnt/D/EyeKB/plans/p0_4_external_run/08_score/{PER_CLUSTER.tsv,FIVE_CATEGORY.tsv,LABEL_MAP_A4_v1.tsv,cell_cluster.tsv}`
  + `03_blind/A4/truth_per_cell.tsv`
- `/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/tables/T04/T05/T06`、`07_reg28/cells/*.tsv.gz`
- `/mnt/D/EyeKB/plans/coord_20261222/evalmap_land/markers_cl_eval_mapping_v1.0.tsv`
  + `05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv`
- `/mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/{runs_all/CN-v2__*.tsv,TREE_MATRIX_STATUS.tsv}`
- `/mnt/D/EyeKB/plans/tree_wire_decide_20261206/w7_before_after/W7_BEFORE_AFTER_PER_CLUSTER.tsv`
- `/mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir/<vol>/input.h5ad`（只读 obs）
- `/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo`（sha256 `c6274fb6…`）

## MANIFEST 说明

`MANIFEST.sha256` 覆盖本目录除 `logs/`（运行期 stdout）与自身外的所有文件；`sha256sum -c MANIFEST.sha256` 须在
本目录为 cwd 运行（路径是相对本目录）。重新跑任一脚本会重写对应表/日志：`tables/` 的字面量由脚本从盘上重算、
应逐字节相同；`logs/` 不在清单内。
