口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-M1-P1】A4 = GSE299152 主结果表（三臂 × 簇级/细胞级，五类分解）

卡 `t_f846504b`（assignee AGENT_ROLE，2026-12-22）｜产物目录 `/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222`
上游冻结读数：`/mnt/D/EyeKB/plans/p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md`（sha256 `0bc356cfa85c4d23372d6c0093b3a5221d232eca104a73ea0ab2670eb40af432`）
评估协议 `/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md` sha256 `4b3e50c606b09962273c2a625bb090606f10805aaac96311d7068cfdd8e54a8b`；预注册 `/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_A4_GSE299152_v1.0.md` sha256 `e3934d9cca83e3a493b889d74db505a7d73f31776d6df95cd52ddfd26ac1a53b`
机器可读版：`MAIN_RESULT_TABLE.tsv`（本文件的所有数字与它同源；同源表 `08_score/FIVE_CATEGORY.tsv` sha256 `0254c56a36b5cb17ef6a355c6ff0ba15578a3815951ea85e5d469e7a4d8bfe59`）

## 0. 读表约定（先读这一节）

- **主轨（承重，宽口径）** = `wide_pct` = (same_cl + subsumed) / N。**严格档** = `strict_pct` = same_cl / N，只作并列，不得用于承重或判阴性。
- **覆盖率** `coverage_pct` = (N − abstain − unmappable) / N；abstain / unmappable 一律留在分母（不做排除法）。
- **N 与分母**：簇级 N = 18 个冻结 Leiden 簇；细胞级 N = 22,042 个有作者逐细胞标签的 QC 后细胞（预测是簇级、真值是逐细胞）。
- **单位**：统计单位以簇为最小报告单位；细胞级是附注（不当作数万个独立重复）。
- **不做显著性检验**：本卷只报描述性五类计数 + 闸状态（预注册 §0.4 / EVAL_PROTOCOL §11 第 8 条）。
- **诊断臂** CN-v3（闸 OUT_OF_DOMAIN）不进本表，只在 §4 附录列出，**不得称准确率**。

## 1. 主结果表（3 臂 × 2 权重 = 6 行）

| arm | weight | denom | same_cl | subsumed | mismatch | abstain | unmappable | wide_n | wide_pct | strict_n | strict_pct | coverage_pct | gate_state |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kb | cluster | 18 | 7 | 0 | 4 | 3 | 4 | 7 | 38.89 | 7 | 38.89 | 61.11 | NOT_APPLICABLE |
| kb | cell | 22042 | 7615 | 0 | 3673 | 8532 | 2222 | 7615 | 34.55 | 7615 | 34.55 | 51.21 | NOT_APPLICABLE |
| tree_cnv2 | cluster | 18 | 11 | 3 | 2 | 0 | 2 | 14 | 77.78 | 11 | 61.11 | 88.89 | COMPATIBLE |
| tree_cnv2 | cell | 22042 | 15639 | 3238 | 873 | 0 | 2292 | 18877 | 85.64 | 15639 | 70.95 | 89.6 | COMPATIBLE |
| baseline | cluster | 18 | 5 | 0 | 4 | 2 | 7 | 5 | 27.78 | 5 | 27.78 | 50.0 | NOT_APPLICABLE |
| baseline | cell | 22042 | 3102 | 0 | 2106 | 14641 | 2193 | 3102 | 14.07 | 3102 | 14.07 | 23.63 | NOT_APPLICABLE |

注：`kb` 的 `n_kb_lacks_class` = 0（mismatch 单列子项，不并入）；`n_off_scope` = 0（三臂同）。
subsumed 方向（簇级，tree_cnv2）：we_finer 1 / we_coarser 2；kb、baseline 的 subsumed = 0。

## 2. 闸状态（`04_gate/MODE_GATE.json`，sha256 `7a1d0755…` 全串见 `RUN_MANIFEST.tsv`）

| 臂 | gate_applicable | gate_state | C1（≥0.90） | C2（≤0.25） | C3（参考侧核糖体，只记录） |
|---|---|---|---|---|---|
| tree_cnv2（A4 × CN-v2，主） | APPLICABLE | **COMPATIBLE** | 0.924 | 0.038 | 0.828 |
| kb | NOT_APPLICABLE_MARKER_ONLY | **NOT_APPLICABLE** | — | — | —（共享输入属性，非对该注释器的适用域判定） |
| baseline | NOT_APPLICABLE_MARKER_ONLY | **NOT_APPLICABLE** | — | — | —（与 KB 臂同输入通道：只吃 cluster_markers.csv） |

副臂 A4 × CN-v3 = OUT_OF_DOMAIN（C1 0.837、C2 0.712、C3 0.155）：**只作诊断，不进本表、不得称准确率**。

## 3. Release identity 锚（全部为盘上现值）

| 字段 | 值 | 来源 |
|---|---|---|
| repo commit | `4c1782eef94e37e8b50f0b600162e7255945eb24` | `logs/GIT_HEAD.txt` |
| 实际部署 core `eyekb_core.py` sha256 | `21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8` | 盘上重算 |
| 预注册（FROZEN v1.0） sha256 | `e3934d9cca83e3a493b889d74db505a7d73f31776d6df95cd52ddfd26ac1a53b` | 盘上重算 |
| 评估协议 v1.0 sha256 | `4b3e50c606b09962273c2a625bb090606f10805aaac96311d7068cfdd8e54a8b` | 盘上重算 |
| 主结果源表 `08_score/FIVE_CATEGORY.tsv` sha256 | `0254c56a36b5cb17ef6a355c6ff0ba15578a3815951ea85e5d469e7a4d8bfe59` | 盘上重算 |
| 上游报告 sha256 | `0bc356cfa85c4d23372d6c0093b3a5221d232eca104a73ea0ab2670eb40af432` | 盘上重算 |
| 标签映射版本 | `LABEL_MAP_A4_v1.tsv`（8 mapped / 2 unmappable；程序 sha `307298b949ab0316`） | `08_score/LABEL_MAP_A4_v1.meta.json` |
| N 冻结 | N_clusters = 18，n_cells_qc = 26,329；pipeline 默认参数（resolution 1.0 / min_genes 200 / max_pct_mt 20 / seed 20260929 / top_genes_n 10 / llm_assist false） | `08_score/N_FROZEN.json` |
| 盲件 | n_obs = 26,628，n_var = 36,601，barcode 对齐 3/3 供者 100% | `03_blind/A4/BUILD_SUMMARY.json` |

## 4. 附录（非主口径，单列）

### 4a. 并集上限（KB ∪ tree_CN-v2，非主口径）

| note | weight | n | denom | pct |
|---|---|---|---|---|
| union_upper_bound(NON_PRIMARY; KB∪tree_CN-v2) | cluster | 16 | 18 | 88.89 |
| union_upper_bound(NON_PRIMARY; KB∪tree_CN-v2) | cell | 19729 | 22042 | 89.51 |
| union_strict_upper_bound(NON_PRIMARY) | cluster | 13 | 18 | 72.22 |
| union_strict_upper_bound(NON_PRIMARY) | cell | 16237 | 22042 | 73.66 |

### 4b. 诊断臂 CN-v3（闸 OUT_OF_DOMAIN，不得称准确率）

| arm | weight | denom | same_cl | subsumed | mismatch | abstain | unmappable | wide_pct | strict_pct | coverage_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| tree_cnv3 | cluster | 18 | 12 | 1 | 3 | 0 | 2 | 72.22 | 66.67 | 88.89 |
| tree_cnv3 | cell | 22042 | 18647 | 585 | 518 | 0 | 2292 | 87.25 | 84.6 | 89.6 |

## 5. 并排敏感性读数（非预注册、单列、不改主判据）

见 `SENSITIVITY_KEPT_SEPARATE.tsv`：KB 首候选 `conjunctival epithelial cell`（= `CL:1000432`，真值同名 CL）因冻结对齐件 `kept_separate`（`cl_id=None`）被判 `unmappable`。两种读法（父子同义视作 same_cl / 单列 subsumed=we_coarser）使簇级宽口径 9/18 = 50.0%；**主轨 7/18 = 38.89% 不变**。

## 6. 误差与限制

见 `ERROR_LIMITATION_ANALYSIS.md`；数据谱系见 `lineage.svg` / `lineage.png` + `LINEAGE_NODES.tsv` + `NUMBER_TO_SOURCE.tsv`。

---

生成脚本：`scripts/01_build_main_table.py`（全部数字从 `08_score/*.tsv` 与冻结件现读，禁手敲）。
