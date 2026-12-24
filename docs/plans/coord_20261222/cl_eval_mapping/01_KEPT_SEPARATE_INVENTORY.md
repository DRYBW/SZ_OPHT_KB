口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 01 · 现状清点：`kept_separate` 条目全表（只读）

卡：R11 `t_c863f298`（KB-CL-EVALMAP，2026-12-22）｜脚本：`scripts/01_inventory.py`（只读；产物见同目录 TSV）

源件：`/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json`
- `schema = eyekb-cl-labelmap/1.0`；`version = cl-labelmap-unified-v1.3`；`generated_at = 2026-10-20`
- 文件 sha256 = `cd05ad71ae779e24e38dfa5074c3517e47baead0ea10c16d6c41eda240d0c93f`
- `cl_release` 说明为「Cell Ontology (CL) OBO release, name-indexed at build time」；`cl_terms_loaded = 3335`
  （与冻结评分所用 `cl-base.obo`（`data-version: cl/releases/2026-06-08`，sha256 `c6274fb65cdf740b…`）载入的非废弃 term 数一致）

---

## 1. 全表 status 分布（labels，共 79 条）

| status | 条数 |
|---|---:|
| `mapped` | 64 |
| `no_match` | 14 |
| **`kept_separate`** | **1** |

`cl_id` 为空（null）的 labels 合计 **15** 条 = 14 `no_match` + 1 `kept_separate`。
（`no_match` 不是 kept_separate：它们是「CL 没有相应术语 / 不是 CL 细胞类型 / 细胞周期状态」——14 条清单见 §4。）

---

## 2. kept_separate 条目（alignment 语义；全表只有 1 条）

| 字段 | 值 |
|---|---|
| container | `labels`（键 = `conjunctival epithelial cell`） |
| `status` | `kept_separate` |
| `cl_id` | **null**（不作 CL 键） |
| `cl_id_observed` | `CL:1000432`（conjunctival epithelial cell） |
| `cl_label` | null |
| `qualifier` | `parent term` |
| `merge_decision` | `keep_separate` |
| `libraries` | `antseg_v10`（`markers_v10_antseg_increment.json`，default_on） |
| `reason`（原样） | 「CL:1000432 conjunctival epithelial cell is the parent of the production layer labels (Conj_epithelium_basal, Conj_epithelium_superficial, Conj_epithelium_suprabasal); mapping it to the same key would collapse the layer granularity, so it is kept as a separate candidate and never used as a CL key」 |

另：`overlap_decisions` 共 2 条，其中 **1 条 `keep_separate`**（同一条 CL:1000432）：
`{"cl_id": "CL:1000432", "decision": "keep_separate", "parent_of": "Conj_epithelium_basal, Conj_epithelium_superficial, Conj_epithelium_suprabasal", "rationale": "new label is the parent of the production layer descriptors; merging would delete layer granularity"}`。
（另一条是 `CL:0000132` 的 `merge`（Corneal Endothelium），不是 kept_separate。）

> **注意（后面设计要用）**：这里的「parent of the production layer labels」是**生产分类学**的陈述（三个 layer 标签
> `Conj_epithelium_basal / superficial / suprabasal` 按名字都映射到 `CL:1000432`），**不是 CL OBO 的 `is_a` 陈述**。
> 冻结 `cl-base.obo` 里 `CL:1000432` 只有 1 个父（`CL:0000066 epithelial cell`）、1 个子（`CL:2000084 conjunctiva goblet cell`）。
> 这一点必须写清，否则会重复外审否掉的 K2 方向混淆。
> （实测，只读：`CL:1000432` parents = `[CL:0000066]`；children = `[CL:2000084]`）

完整条目见 `01_KEPT_SEPARATE_UNIFIED.tsv`（2 行：labels 1 行 + overlap_decisions 1 行）。

---

## 3. 另一语义的 kept_separate（increment 库 entries 的 `cl_status`；**不在** unified 对齐表里）

`kb/markers/` 下 v11/v12/v13 增量库的 `entries[]` 里也有 `cl_status = kept_separate`，共 **7 条**，但那是
「**库条目**与既有 shipped 条目同 CL 术语、为避免重复投票而保留为独立候选行」的语义，且这 3 个库**不在**
`markers_cl_alignment_v2_unified.json` 的 libraries 清单里（unified 只含 10 个库：retina / membrane / retina_interneuron /
retina_v6 / face_v6 / k9_ocs / lacrimal_v6 / retina_v7 / retina_dev / antseg_v10），**不进入 A4 评分的对齐查找**：

| 库文件 | version | 条目 | class_name | cl_id |
|---|---|---|---:|---|
| `markers_v11_lensiris_increment.json` | v11.0-lensiris-20261021 | entry 2 | pigmented epithelial cell | CL:0000529 |
| `markers_v12_holefill_increment.json` | v12.0-holefill-20261021 | entry 0 | endothelial cell | CL:0000115 |
| 同上 | 同上 | entry 11 | macrophage | CL:0000235 |
| 同上 | 同上 | entry 12 | monocyte | CL:0000576 |
| 同上 | 同上 | entry 15 | retinal rod cell | CL:0000604 |
| 同上 | 同上 | entry 16 | retinal pigment epithelial cell | CL:0002586 |
| `markers_v13_onfibro_increment.json` | v13.0-onfibro-20261022 | entry 0 | Fibroblast | CL:0000057 |

（明细 + 各自 `cl_overlap_note` 见 `01_KEPT_SEPARATE_OTHER_SENSE_INCREMENT.tsv`。这些「kept_separate」是**另一个词义**，
不是本卡要解的 alignment kept_separate；列出来只为「全表清点」不留盲区。）

---

## 4. 14 条 `no_match`（cl_id=null；非 kept_separate；列出供对照）

- `membrane`（2）：`APC_MHCII_high`（marker-defined APC 表型，非 CL 细胞类型）、`Proliferating`（cell-cycle state）
- `lacrimal_v6`（1）：`Lacrimal_duct_epithelial`（本 release 无泪腺导管上皮术语）
- `retina_dev`（11）：`AC_precursor`、`BC_precursor`、`Cone_precursor`、`HC_precursor`、`NRPC_early`、`NRPC_late`、
  `RGC_precursor`、`Retinal_Proliferating`、`Rod_precursor`、`TAC_proliferating`、`glia_precursor`

---

## 5. 影响面：候选与 A4 簇

### 5.1 候选集（A4 的 `CANDIDATE_SET.tsv`，91 行）

| 候选状态 | 行数 | 占比 |
|---|---:|---:|
| `mapped` | 79 | 86.81% |
| `no_match` | 2 | 2.20% |
| **`kept_separate`** | **1** | **1.10%** |
| `NOT_IN_UNIFIED_ALIGNMENT`（v16 choroid 8 + v12 optic nerve 1） | 9 | 9.89% |
| 合计 | 91 | |

- **受 kept_separate 影响的候选 = 1 个**：`conjunctival epithelial cell`（antseg_v10）。
- 91 行候选去重后 = 55 个 plain label key（多库前缀同名行如 `retina_interneuron::AC` 等）。
- 9 个 `NOT_IN_UNIFIED_ALIGNMENT` 候选：`SMC_choroid`、`artery_choroid`、`choriocapillaris`、`fibroblast_choroid`、
  `melanocyte_choroid`、`pericyte_choroid`、`vein_choroid`（v16 choroid）、`microglial cell`、`oligodendrocyte precursor cell`（v12 optic nerve）
  —— 它们 `cl_id` 查不到不是 kept_separate，是「对齐件里没有这个键」（设计件要求审定也要覆盖它们）。

### 5.2 A4 评分里被 kept_separate 顶到 unmappable 的簇（`PER_CLUSTER.tsv` 实测）

| 臂 | 簇（top candidate = `conjunctival epithelial cell`） | 簇数 | 标了作者标签的细胞数 |
|---|---|---:|---:|
| KB 臂 | 4、9 | 2 / 18 | 3,343 + 4,541 = **7,884**（= 22,042 的 35.77%） |
| 公平 marker 基线臂 | 4、6、7、8、9 | 5 / 18 | 3,343+1,169+2,911+2,133+4,541 = **14,097**（= 22,042 的 63.95%） |
| 树臂 CN-v2 / CN-v3 | —（预测直接是 CL 号，无标签查找） | 0 | 0 |

- 这些簇的真值 `truth_cl` 都是 `CL:1000432`（`modal_author_label = Conj. ep.`）。
- 同一卷里 KB 臂另有 3 个簇（6、7、8）的 top candidate 是 `Conj_epithelium_basal`（`status=mapped`, `cl_id=CL:1000432`）
  与 1 个簇（13）是 `Conj_epithelium_suprabasal`（mapped）→ 已按 `same_cl` 计，**不受 kept_separate 影响**。
- 明细：`01_A4_AFFECTED_CLUSTERS.tsv`（7 行）；计数：`01_INVENTORY_COUNTS.tsv`（20 行）。

---

## 6. 引数溯源（表 → 脚本 → 列）

| 数字 | 脚本 | 源文件（列） |
|---|---|---|
| status 分布 64/14/1 | `scripts/01_inventory.py` | `markers_cl_alignment_v2_unified.json` → `labels[*].status` |
| kept_separate 条目字段 | `scripts/01_inventory.py` | `labels["conjunctival epithelial cell"]`（`cl_id`、`cl_id_observed`、`qualifier`、`reason`、`libraries`） |
| overlap_decisions keep_separate | `scripts/01_inventory.py` | `overlap_decisions[*].decision` |
| increment 7 条 | `scripts/01_inventory.py` | `markers_v11/12/13_*.json` → `entries[*].cl_status` |
| 候选 91 / 1 kept_separate | `scripts/01_inventory.py` | `CANDIDATE_SET.tsv`（`class_name`、`source_lib`）+ 对齐件 labels 查找 |
| A4 受影响簇 2 / 5 | `scripts/01_inventory.py` | `PER_CLUSTER.tsv`（`kb_align_status` / `baseline_align_status`、`kb_top_candidate` / `baseline_top1`、`n_cells`） |
| CL:1000432 parents/children | 只读 OBO 查询（本卡命令行） | `cl-base.obo`（`is_a:` 边） |
