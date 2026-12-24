口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-B1-PRESCREEN】B1 胎视网膜（CXG c8cba7d2 · 主卷 97fc8fab）条件性下载 + 六道预筛门

卡 `t_17b480bd`（assignee AGENT_ROLE，board=pi-briefing，2026-12-23）｜PI 2026-12-23「okokok」批主卷下载
上游 BRIEF：`plans/coord_20261223/BRIEF_KB_B1_PRESCREEN_20261223.md`（sha256 `73511ee011291357…`）
预注册（FROZEN v1.0，2026-12-22 02:59 落盘）：`plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`
（sha256 `406731535affcff4b01bd7aac0b3d33ae70b0bbda6e86908447024f2a176e440`）
上游协议：`plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md` v1.0（sha256 `4b3e50c606b09962273c2a625bb090606f10805aaac96311d7068cfdd8e54a8b`，与 [P01] 一致，本轮现算复核）
上级裁定：`plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md` §6.2（B1 下载前 Go 门 1–6）

**本卡性质**：条件性下载 + **首次读取只限输入与元数据检查**。**不评分、不跑注释、不碰准确率、不改判据、不建新树、不动 kb/**。

---

## 0. 结论（先给）

**结论 = 条件合格（CONDITIONAL PASS）** —— 六门：**5 门 PASS + 门 2 CONDITIONAL**（无 FAIL、无 OUT_OF_DOMAIN、无 UNASSESSABLE）。

| 门 | 名称 | 判 | 一句话 |
|---|---|---|---|
| G1 | 研究问题匹配（胎视网膜 / snRNA 跨输入主张，DEV-RET-v1 / DEV-EYE-v1） | **PASS** | 预注册 §3.1/§5.6/§6 写死：DEV-RET-v1 主臂 + DEV-EYE-v1 副臂 + 2×2 匹配格 (B,B)；§5.7 禁成人树 |
| G2 | 输入可用（计数层 / 单核来源 / 基因标识 / 预处理记录） | **CONDITIONAL** | 计数层=**raw/X** 整数（X 本体是归一化值）；核来源/基因标识齐；**预处理记录缺**、D2 计数定义 unknown |
| G3 | 作者标签可用（作者原始标注，非仅平台 CL） | **PASS** | obs 有 `author_cell_type`（10 类）+ `cluster`（43 个）；与 CXG `cell_type` 1:1 —— 作者提交、CL 映射。（粒度=粗 10 类，披露） |
| G4 | 独立性可审计（研究/供者/参考/隐性循环） | **PASS** | 30 供者 vs 基线池 0（369 行/341 值/78 family）、vs DEV-RET-v1 8 供者 0、vs DEV-EYE-v1 70 供者 0；无 DOI/PMID → lit_db 0、kb/ 0 |
| G5 | 评价单位可用（供者级归因） | **PASS** | 30 供者（1,199–48,204 核/供者，中位 11,990）；36 样本全嵌套在 30 供者内；低支撑类（lens epithelial 286 核）披露 |
| G6 | 域适配规则已冻结（胎期 snRNA 评价协议） | **PASS** | 预注册 FROZEN v1.0 早于下载 1 天；闸阈值 C1≥0.90 / C2≤0.25 / C3≥0.60（只记录）；ST-B1-1..3 写死 |

**条件（进主评估前必须照做，四条）**：
1. **计数层取 `raw/X`**（float32 整数 counts，max 抽样 3,015；每核 counts 中位 1,404.5、检出基因中位 1,040）。**`X` 本体是归一化值**（float64，max 8.488，integer_fraction 0.9627，≈ log1p(CP10k)，逐行 max|Δ|=0.0045）→ 把 `X` 当 counts 喂冻结 pipeline 会错。
2. **预处理记录缺**：h5ad 内无 QC 列（无 n_counts / n_genes）、`uns` 无 preprocessing/method 键（uns 仅 citation / cluster_colors / default_embedding / is_pre_analysis / organism / organism_ontology_term_id / schema_reference / schema_version / title）；仅有 CXG schema 7.1.0、`is_primary_data=True`、CXG 元数据 `mean_genes_per_cell=1320.87`。→ 若进主评估，须把「无 QC/预处理记录」写成披露；**D2 计数定义（exon/intron）= `unknown`**（无分层可判，预注册 §1.4 允许）。
3. **统计单位 = 供者 30，不是样本 36、不是核**：6 个供者各有 2 个样本（EH4251/EH4252/EH4333/EH4452/EH4469/EH4477，N/T = 鼻侧/颞侧视网膜），0 个样本跨供者 → 按样本算 = 伪重复（供者级 bootstrap CI 可报，只作描述）。
4. **标签粒度 = 10 粗类**（`author_cell_type` 与 CXG `cell_type` 逐类 1:1，逐类计数相同）；无命名亚型，更细的只有作者匿名簇号 c1..c43（43/43 簇单类纯度 1.0）。低支撑类：lens epithelial 286 核（≥10 细胞仅 3 供者、≥100 细胞仅 1 供者）—— 按预注册 §5.4 **不出局、照实披露**。

---

## 1. 下载事实（PI 批准范围：只下主卷）

| 项 | 值 |
|---|---|
| dataset | `97fc8fab-39b6-4a99-b1e2-2c9bf260cc96`（version `4fdc4108-e945-4b49-bcc9-c31b669cc748`） |
| url | https://datasets.cellxgene.cziscience.com/4fdc4108-e945-4b49-bcc9-c31b669cc748.h5ad |
| 落盘 | `/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad`（B1 预留空槽位） |
| bytes | **2,472,259,098** = HEAD content-length = CXG 元数据 filesize（相等：yes） |
| sha256 | `2adadce0a8e8737ff4e53943be9b7cd3628a87380db8357dfa6d036000af512b` |
| 方式 | 单流 `curl -L -C - --limit-rate 2M`（串行、无并行），systemd user unit `b1-download` |
| 起止 | 2026-12-23T17:35:43+08:00 → 17:57:47+08:00，**1,324 s**，均值 **1.78 MiB/s**，curl rc=0，重试 0 |
| 未下 | `72d789d6`（2.27 GB）、`02c49c0f`（0.57 GB）—— 等预筛结论再定；三卷同 collection 同 30 供者，**不是三个独立队列**，只主卷一份进 N（预注册 §1.2 / ST-B1-3） |

记录：`01_download/DOWNLOAD_RECORD.tsv`、`01_download/download.log`、`00_approval/APPROVAL_CHECK.txt`；同目录 `BYTES.local` / `SHA256SUMS.local`（与 h5ad 同放）。

## 2. 元数据实测（首次读取仅此范围）

- **n_obs = 402,993**（= 预注册 [B11-97fc8fab] 402,993，差 0.000% → **ST-B1-1 未触发**）；**n_vars = 35,458**。
- **obs 列 23 列**：`sample, cluster, donor_id, development_stage_ontology_term_id, sex_ontology_term_id, self_reported_ethnicity_ontology_term_id, disease_ontology_term_id, tissue_type, tissue_ontology_term_id, retina_region, cell_type_ontology_term_id, assay_ontology_term_id, suspension_type, author_cell_type, is_primary_data, cell_type, assay, disease, sex, tissue, self_reported_ethnicity, development_stage, observation_joinid`（逐列 nunique/取值见 `02_meta/B1_97fc8fab_obs_columns.tsv`）。
- **矩阵**：`X` = CSR float64 (402,993 × 35,458) 归一化值（≈log1p(CP10k)）；`raw/X` = CSR float32 整数 counts（同 shape、同基因序 raw_var_equal_var_index=True）；`layers` = 无；`obsm` = X_umap；`varm`/`varp`/`obsp` = 空。
- **基因标识**：var index = `gene_ids` = Ensembl（ENSG…），另有 `gene_symbols`、`feature_name`、`feature_reference`、`feature_biotype`=gene、`feature_is_filtered`=全 False；`feature_type` 列为 biotype 值（protein_coding 19,253 / lncRNA 15,487 …）。
- **供者/样本**：`donor_id` 30（与 CXG 元数据 30 个 donor_id **集合完全相等**）；`sample` 36 → **样本数 ≠ 供者数**（6 供者各 2 样本 N/T；0 样本跨供者）；每供者核数 1,199–48,204（中位 11,990）；每供者单发育阶段（12 标签：9–15 pcw + Carnegie 18–22）；`retina_region`：whole 268,346 / temporal 79,360 / nasal 55,287。
- **标签**：`author_cell_type` 10 类（Retinal Ganglion Cells 173,346｜Retinal Progenitor Cells 125,475｜Amacrine & Horizontal Cells 44,800｜Photoreceptors 26,192｜Mesenchymal Cells 15,888｜Retinal Pigment Epithelium 7,318｜Glial Cells 4,987｜Bipolar Cells 3,371｜Vascular Endothelial Cells 1,330｜Lens 286）；与 `cell_type` + `cell_type_ontology_term_id` 10 对 **1:1**；10 对字符串/CL id 与 `LABELMAP_DRAFT_B1_v0.tsv` **逐字一致**（match=true，draft_only=[]，obs_only=[]）；`cluster` 43 个作者簇（纯度 1.0：43/43）。
- **D1/D2**：D1=nucleus（402,993/402,993）、D2=3prime（10x 3' v3 / EFO:0009922，402,993/402,993）；**D2 计数定义（exon/intron）= unknown**。
- **uns 元数据**：schema_version=7.1.0；`is_pre_analysis=False`；`is_primary_data=True`（全细胞）；`disease=normal`；`self_reported_ethnicity=unknown`（全细胞）；无 PMID/DOI（collection_doi=None）。

## 3. 六门表

见 `03_gates/SIX_GATES_PRESCREEN.tsv`（逐门 verdict + 实测 + 证据文件 + 备注）。
判读要点：G2 的唯一缺口是「预处理记录」（四要素中三项齐），故判 CONDITIONAL 而非 PASS；其余五门逐条有实测证据（非自述）。

## 4. 独立性四维更新（预注册 §9 第 5 项；只元数据层）

见 `02_meta/B1_INDEPENDENCE_DIMS_UPDATE_POSTDOWNLOAD.tsv`：
dim2 = INDEPENDENT（30 供者实名 + 0 交叠）；dim3 = INDEPENDENT（作者逐细胞标签，1:1 CL 映射，另有 43 簇）；
dim5 = **PARTIAL_TBD**（D1/D2 已定，**C1/C2/C3 闸未跑——本卡不跑闸**）；dim6 = READY_TO_RERUN（obs 10 对 = 预注册草案 10 对，resolve_label 重跑属主评估步）。
⇒ 对外仍**不得称「完整独立外部验证」**（预注册 §2 总判：有限独立 + 披露）。

## 5. 本卡不做 / 未做（边界）

- 不评分、不跑注释、不碰准确率、不跑闸（C1/C2/C3）、不建盲件、不建新树、不改判据、不动 `kb/`、不跑 resolve_label 重跑。
- 未下另两卷（72d789d6 / 02c49c0f），未对它们做任何读取。
- 未对 3 卷做任何并表。

## 6. 产物清单（本目录）

```
00_approval/APPROVAL_CHECK.txt
01_download/DOWNLOAD_RECORD.tsv ; download.log
02_meta/B1_97fc8fab_obs_columns.tsv            # obs 23 列逐列 dtype/nunique/top5
02_meta/B1_97fc8fab_label_values.tsv           # 4 个标签列逐值计数
02_meta/B1_97fc8fab_per_donor_cells.tsv        # 30 供者核数
02_meta/B1_97fc8fab_donor_cols.tsv
02_meta/B1_97fc8fab_donor_x_celltype_counts.tsv
02_meta/B1_97fc8fab_sample_to_donor.tsv        # 36 样本→30 供者
02_meta/B1_97fc8fab_cluster_majority.tsv       # 43 簇 × 作者类 纯度
02_meta/B1_97fc8fab_cluster_x_author_cell_type.tsv
02_meta/B1_97fc8fab_author_x_cxg_celltype.tsv
02_meta/B1_97fc8fab_retina_region_x_celltype.tsv
02_meta/B1_97fc8fab_obs_detail.json ; B1_97fc8fab_meta_summary.json ; B1_97fc8fab_struct_checks.json
02_meta/B1_97fc8fab.sha256.txt
02_meta/obs_donor_set_equals_metadata.json ; GATE4_overlap_predownload.json
02_meta/B1_label_pairs_match_draft.json ; B1_INDEPENDENCE_DIMS_UPDATE_POSTDOWNLOAD.tsv
02_meta/INPUT_METADATA_AUDIT.tsv               # 29 条逐项审计（期望 vs 实测）
03_gates/SIX_GATES_PRESCREEN.tsv               # 六门表
scripts/audit_b1_meta.py ; audit_b1_struct.py ; audit_donor_set.py
scripts/check_label_pairs.py ; make_meta_tables.py ; make_gates.py ; dl_b1_main.sh
logs/                                          # 运行日志
MANIFEST.sha256
```

## 7. 复算入口

```
python3 scripts/audit_b1_meta.py      # sha256 + h5 结构 + obs/label/供者 清点
python3 scripts/audit_b1_struct.py    # sample↔donor / cluster 纯度 / var / raw counts 抽样
python3 scripts/audit_donor_set.py    # 供者集合与元数据一致、阶段、区域
python3 scripts/check_label_pairs.py  # obs 10 对 vs 标签映射草案
python3 scripts/make_meta_tables.py && python3 scripts/make_gates.py   # 出两张表
```
输入矩阵 sha256 与字节：`02_meta/B1_97fc8fab.sha256.txt` / `01_download/DOWNLOAD_RECORD.tsv`。
