# CN-v4 开发版参考树 · CN-v4 DEV（卡 t_c01f24ec / R12）

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

**这是什么**：在 cn_ref_v2 的已有参考里，用随细胞带出的 `obs.author_cell_type` 层把
`epithelial cell` 叶重组为角膜上皮细分叶（`Corneal_superficial_TDC` / `Corneal_suprabasal_PMC` /
`Corneal_basal_lTAC`），余下（角膜缘）上皮留作 `epithelial cell` 叶。**开发版、独立版本号 CN-v4**：
不改 cn_ref_v2、不改 CN-v2 marker 表、不改生产默认、不 commit main。**goblet 不建叶**（只登记）。

**先读**：`REPORT_CN_V4_DEV_20261222.md`（结论 + 全部读数 + 措辞纪律）→ 再按需查表。

## 目录

| 路径 | 内容 |
|---|---|
| `cn_ref_v4.h5ad` | CN-v4 参考（27,040 细胞 × 35,468 基因，22 叶 / 9 粗类 / 45 供者） |
| `precomp_cn_v4.h5` | precompute_stats（log2CPM，hierarchy `["majorclass","cell_type"]`） |
| `cn_ref_markers_v4/reference_markers.h5` | CN-v4 marker 表（231 对 = C(22,2)） |
| `registry/` | **dev 本地** tree 注册表覆盖件（repo 未改；run_tree 走 `EYEKB_TREE_REGISTRY_TSV/JSON` + `EYEKB_REFMARKERS_INDEX`） |
| `tables/T01_CN_V4_PER_LEAF.tsv` | 22 叶：n_cells / n_donors / n_studies / 单供者占比 / 细胞数达标 vs 供者多样达标（两条同时记账） |
| `tables/T02_CN_V4_SAMPLING_LEDGER.tsv` | 4 个重建叶的 dev-20 池可用 vs 实取（cap 1500、SEED=2026） |
| `tables/T03_GOBLET_REGISTRY.tsv` | goblet 不建叶登记（312 细胞/3 供者，3/3 供者已在参考里） |
| `tables/T04_A4_CN_V4_PER_CLUSTER_DEV.tsv` | A4 18 簇：CN-v2 冻结列 vs CN-v4 列（两套叶→CL 读法 R1/R2） |
| `tables/T05_REG8_PER_CLUSTER_CNV4_VS_CNV2.tsv` | 8 卷 150 簇 tree 臂配对回归（CN-v2 重放 vs CN-v4） |
| `tables/T06–T08_REG28_*` | 28 卷**细胞级**配对（CN-v2 重放 vs CN-v4）逐卷 / 逐层 / 叶跃迁 |
| `tables/T09_C1C2_GATE_CN_V4.tsv` | CN-v4 自己跑的 C1/C2/C3 兼容闸（4 个目标集） |
| `tables/T10_REG28_NEW_CORNEAL_LEAF_CALLS_NONCORNEAL_TRUTH.tsv` | 非角膜真值却换到角膜叶的暴露量（含其中 CN-v2 原本宽对的细胞数） |
| `scripts/01..10` | 全部落盘脚本（见各文件头注释） |
| `logs/` | 各步 stdout |
| `work/` | 机器可读 JSON 汇总（T 表的来源） |
| `MANIFEST.sha256` | 本目录全部交付件 sha256（不含自身与运行期件） |

## 复算（按序）

```
PY=/mnt/D/EyeKB/envs/ctm_venv/bin/python
cd /mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev
$PY scripts/01_build_cn_v4.py
$PY -m cell_type_mapper.cli.precompute_stats_scrattch --hierarchy '["majorclass","cell_type"]' \
    --h5ad_path cn_ref_v4.h5ad --normalization log2CPM --output_path precomp_cn_v4.h5 --n_processors 16
$PY -m cell_type_mapper.cli.reference_markers --precomputed_path_list "[\"$PWD/precomp_cn_v4.h5\"]" \
    --output_dir cn_ref_markers_v4 --n_processors 16 --clobber True
$PY scripts/02_registry_override.py
export EYEKB_TREE_REGISTRY_TSV=$PWD/registry/TREE_REGISTRY_DEVCNV4.tsv \
       EYEKB_TREE_REGISTRY_JSON=$PWD/registry/TREE_REGISTRY_DEVCNV4.json \
       EYEKB_REFMARKERS_INDEX=$PWD/registry/refmarkers_index_DEVCNV4.json
$PY /mnt/D/EyeKB/plans/refmap_plan_20261201/gate_comparability.py --ref cn_ref_v4.h5ad \
    --query /mnt/D/EyeKB/plans/p0_4_external_run/03_blind/A4/input_blind.h5ad \
    --query /mnt/D/EyeKB/plans/refmap_plan_20261201/cn_qry_cal_v2.h5ad \
    --query /mnt/D/EyeKB/plans/refmap_plan_20261201/cn_qry_internal_v2.h5ad \
    --query /mnt/D/EyeKB/plans/refmap_plan_20261201/cn_qry_ext_v2.h5ad > logs/04_gate_cn_v4.log 2>&1
$PY /home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine/run_tree.py --tree-id CN-v4 \
    --adata /mnt/D/EyeKB/plans/p0_4_external_run/03_blind/A4/input_blind.h5ad \
    --workdir $PWD/05_a4_tree/a4_CN-v4/work --out $PWD/05_a4_tree/tree_CN-v4.json --n-processors 8
$PY scripts/03_score_a4_cn_v4.py
# 8 卷 tree 臂（n_processors=4 才与冻结 runs_all 逐字节一致）
#   run_one.py --tree CN-v4 / CN-v2 --vol <8 卷> --out 06_reg8/runs_* --threads 4
$PY scripts/04_score_reg8.py
# 28 卷（细胞级；见报告 §6 单位口径登记）
$PY scripts/05_run_reg28.py
$PY scripts/06_score_reg28.py
$PY scripts/10_newcorneal_breakdown.py
$PY scripts/07_gate_table.py
$PY scripts/08_goblet_registry.py
```

校验：`cd .. && sha256sum -c MANIFEST.sha256`（在 cn_v4_dev 目录内跑）。

## 边界（已核）

- 未改 `cn_ref_v2.h5ad` / `cn_ref_markers_v2/` / `precomp_cn_v2.h5` / `REPORT_P0_4_A4_20261222.md`（sha 见报告 §8）。
- repo 未改（`git status` 与开工前一致；CN-v4 只在 dev 本地注册表里）。
- 叶表与 marker 只从参考侧（author 层 + dev-20 池 + CL 本体）定义；未看 A4 得分调参（R2 的 CL:0000575 是
  CL 术语 "corneal epithelial cell" 本身，不是从 A4 簇真值挑的；R1/R2 两读法并列呈现）。
