口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# R12【KB-CN-v4-DEV】开发版参考树 CN-v4：用 author_cell_type 重组 corneal epithelial 叶

卡 `t_c01f24ec`（assignee AGENT_ROLE，2026-12-22）｜**开发版、独立版本号 CN-v4**：不改 CN-v2、不改 CN-v2 marker 表、
不改生产默认、不 commit main、不新增下载。
上游：`PLAN_AMENDMENT_20261222_CNv4.md`（PI 12-22 批准的**唯一例外**）；`PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md` §3 措辞；
`cn_ref_audit/REPORT_CN_REF_AUDIT_20261222.md` §2/§3；`OUT_REVIEW_FIX_A4_20261222.md` §3。
冻结主读数 `REPORT_P0_4_A4_20261222.md` **一字未改**（96/96 文件 sha256 校验仍 OK，见 §8）。

---

## 0. 一句话结论

1. **CN-v4 建成**：`cn_ref_v4.h5ad` 27,040 细胞 × 35,468 基因 / **22 叶** / 9 粗类 / 45 供者。
   相对 CN-v2（19 叶 / 22,869 细胞）**只动了一个叶**：`epithelial cell` 按 `obs.author_cell_type` 重组为
   3 个角膜上皮细分叶（`Corneal_superficial_TDC` 1,500 / `Corneal_suprabasal_PMC` 1,500 /
   `Corneal_basal_lTAC` 1,171）+ 余下的角膜缘上皮仍叫 `epithelial cell`（1,500）。其余 18 叶逐细胞照搬 CN-v2。
   **互斥规则**（外审 §3.2 第 2 条）：一细胞只进一片叶 —— 角膜三支按 author 层拿走，余集（Limbus_basal_LSC/LPC、
   Limbus_suprabasal_eTAC_*、Limbus_superficial_TDC_like）留在 `epithelial cell`。
2. **goblet 不建叶**（卡片第 2 条）：312 细胞 / 3 供者（Hu0216 50、Hu0220 211、Hu0235 51），**3/3 供者已在
   cn_ref_v2 的 45 供者集合里**，单研究单平台、供者完全混杂 → 只登记（`T03`）。
3. **marker 表重建并自己过闸**：`precomp_cn_v4.h5` → `cn_ref_markers_v4/reference_markers.h5`（231 对 = C(22,2)）；
   **CN-v4 自己的 C1/C2 兼容闸**（未继承 CN-v2 的 COMPATIBLE）：A4 盲件 **C1=0.940 / C2=0.015 / C3=0.851 → 通过**
   （CN-v2 冻结值 C1=0.924 / C2=0.038；另 3 个 CN 目标集也全部通过）。
4. **回归**：
   - **8 卷 150 簇（tree 臂、簇级、与冻结 tree 评估同口径）**：CN-v2 重放 54/150 宽（36.00%）/ 47 严（31.33%）
     → CN-v4 **55/150 宽（36.67%）/ 48 严（32.00%）**；逐簇配对 **原对→新错 0、原错→新对 1**
     （`CX13_central_cornea` 簇 6 真值 corneal epithelial cell）→ **不降**。
     CN-v2 重放与冻结 `runs_all/CN-v2__*.tsv` **7/7 卷逐簇逐字节一致**（同一 `result_hash`，`n_processors=4`）。
   - **28 卷（1,511,831 细胞）**：见 §6 —— **721 簇这个单位对 tree 臂不可复算**（该语料没有细胞→簇归属表，
     `oss_check_20261019/build_ledger.py` 自述「无簇归属表」）；已按能复现的最细单位**逐细胞**配对，
     并在 §6 把两套叶→CL 读法、分卷掉落与 R1 反转全部列明。
5. **A4 上的 CN-v4 读数只作开发性证据（post-hoc、单列）**：在 dev 概念回退读法下 **宽 15/18=83.33%、严 14/18=77.78%**
   （CN-v2 冻结列 14/18=77.78%、11/18=61.11%）——**恰好落在外审给的上限**（见 §4 措辞），**不得**写成改进后准确率；
   名称解析读法下为 宽 12/18（三个新叶在 CL 里无词条 → 不可映射，见 §4）。**冻结主表逐字不动**。

---

## 1. 改了什么（只此一项例外）

| 项 | CN-v2 | CN-v4 |
|---|---|---|
| 叶数 / 粗类 / 供者 | 19 / 9 / 45 | **22** / 9 / 45 |
| 细胞数 | 22,869 | **27,040** |
| `epithelial cell` 叶内容 | cell_type=='epithelial cell' 全量（角膜+角膜缘混在一个叶） | **只余角膜缘上皮**（author ∉ 角膜三支） |
| 新增叶 | — | `Corneal_superficial_TDC` / `Corneal_suprabasal_PMC` / `Corneal_basal_lTAC` |
| 其余 18 叶 | — | **逐细胞照搬 CN-v2**（21,369 细胞，行序不变） |
| 基因空间 / 归一化 | 35,468 × log2(1+CPM) | 同 CN-v2（逐基因对齐，零补） |

**抽样规则 = cn_ref_v2 原法**：dev-20 供者池（与 `build_cornea_splits.py` 同一 `np.random.default_rng(2026)` 洗牌、
同一 28 供者排序；本次复算得 dev-20 池 `cell_type=='epithelial cell'` 97,295 细胞，**与 R10 审计 §2 的 97,295 逐位一致**）、
每叶 `min(可用, 1500)`、`pandas .sample(..., random_state=2026)`：

| 叶（重建） | dev-20 池可用 | 实取 | 缺口 | n_donors | n_studies | 来源拆分 |
|---|---:|---:|---:|---:|---:|---|
| Corneal_superficial_TDC | 34,927 | 1,500 | 0 | 19 | 4 | chen_cornea 1125; chen_limbus 368; chen_pub_GSE153515 3; chen_sclera 4 |
| Corneal_suprabasal_PMC | 29,325 | 1,500 | 0 | 20 | 3 | chen_cornea 1027; chen_limbus 385; chen_pub_GSE153515 88 |
| Corneal_basal_lTAC | 1,171 | **1,171** | **329** | 20 | 3 | chen_cornea 811; chen_limbus 260; chen_pub_GSE153515 100 |
| epithelial cell（角膜缘余集） | 31,872 | 1,500 | 0 | 20 | 3 | chen_cornea 164; chen_limbus 1173; chen_pub_GSE153515 163 |

- **两条同时记账**（R10 §2 要求：细胞数达标 ≠ 供者多样达标）：22 叶逐叶 `n_cells / n_donors / n_studies /
  max_cells_per_donor / donor_share_top1 / 是否满 1500 / 供者数 ≥10` 见 `T01`。四片新叶的**供者数 19–20**（≥10），
  但 `Corneal_basal_lTAC` **未满 cap**（1,171 / 缺口 329）——如实登记，不硬凑。
- **未做**：不改 `epithelial cell` 的名字（仍叫 epithelial cell，但内容已窄化为角膜缘 → 列入 §9 限制）；
  不改 goblet；不补免疫 marker；不开 specificity rank。

## 2. marker 表与注册（repo 未动）

| 件 | 路径（均在 `cn_v4_dev/`） | 关键读数 |
|---|---|---|
| 参考 | `cn_ref_v4.h5ad` | 27,040 × 35,468，22 叶，sha256 见 `MANIFEST.sha256` |
| precompute | `precomp_cn_v4.h5` | hierarchy `["majorclass","cell_type"]`，log2CPM，31,873,344 B |
| marker 表 | `cn_ref_markers_v4/reference_markers.h5` | **n_pairs=231 = C(22,2)**，metadata.precomputed_path 指向 CN-v4 precomp |
| 注册（**dev 本地**） | `registry/TREE_REGISTRY_DEVCNV4.{tsv,json}` + `refmarkers_index_DEVCNV4.json` | 走 `EYEKB_TREE_REGISTRY_TSV/JSON` + `EYEKB_REFMARKERS_INDEX` 覆盖，**repo `TREE_REGISTRY.*` 未改** |

## 3. CN-v4 自己跑的 C1/C2 兼容闸（`T09`）

`gate_comparability.py --ref cn_ref_v4.h5ad --query <4 集>`，四目标集**全部通过**（不继承 CN-v2 的 COMPATIBLE）：

| 目标集 | n | 共用基因 | C1（≥0.90） | 目标核糖体 | C2（≤0.25） | 结论 |
|---|---:|---:|---:|---:|---:|---|
| A4 盲件 `input_blind.h5ad` | 26,628 | 23,229 | **0.940** | 0.867 | **0.015** | 通过 |
| `cn_qry_cal_v2.h5ad` | 2,025 | 35,468 | 0.968 | 0.876 | 0.024 | 通过 |
| `cn_qry_internal_v2.h5ad` | 2,270 | 35,468 | 0.967 | 0.767 | 0.085 | 通过 |
| `cn_qry_ext_v2.h5ad` | 5,279 | 35,468 | 0.984 | 0.871 | 0.020 | 通过 |

参考侧 C3 = **0.851**（≥0.60，通过；CN-v2 冻结值 0.828）。冻结 CN-v2 的对照值：C1=0.924 / C2=0.038（只引冻结值，不继承）。

## 4. A4 上的 CN-v4（**开发性证据，post-hoc 单列**）

CN-v4 树跑 A4 盲件（`05_a4_tree/tree_CN-v4.json`，n_cells 26,628，input_digest 与 CN-v2 冻结值**同为**
`348b5e1c…7717`，n_processors=8，rng_seed=20261201）；逐簇取多数叶（与冻结树臂同一装置 `aggregate_cluster`）。

**叶→CL 两套读法并列**（新叶在 CL 里**没有**对应的规范词条，所以怎么读必须写明）：

| 读法 | 规则 | 宽（same+subsumed） | 严（same） |
|---|---|---:|---:|
| **R1 名称解析**（同 `CN-v2__leaf_to_cl.json` 建法：叶名对 CL 词库解析） | 3 个新叶 **unresolved → 不可映射** | **12/18 = 66.67%** | 11/18 = 61.11% |
| **R2 概念回退（dev，声明）** | 角膜上皮亚型叶 = 角膜上皮细胞 → **CL:0000575** | **15/18 = 83.33%** | **14/18 = 77.78%** |
| 对照：CN-v2 冻结列（`PER_CLUSTER.tsv`，未改） | — | 14/18 = 77.78% | 11/18 = 61.11% |

- `CL:0000575` 是 CL 术语「corneal epithelial cell」本身（计划修订件里点名的就是这一叶的名字/概念），
  由参考侧概念关系定的，**不是**从 A4 簇真值里挑出来的；R2 是 **dev 局部**映射，冻结对齐件 `markers_cl_alignment_v2_unified.json` 未改
  （评测映射解耦属 R11 独立轨）。
- **逐簇变动（R2 读法，18 簇里 5 簇换叶、3 簇判分变）**：簇 0（真值 CL:0000575）`epithelial cell→Corneal_superficial_TDC`，
  subsumed→**same_cl**；簇 3 `epithelial cell→Corneal_suprabasal_PMC`，subsumed→**same_cl**；
  簇 1 `conjunctival epithelial cell→Corneal_superficial_TDC`，mismatch→**same_cl**；
  簇 10（`conjunctival epithelial cell→epithelial cell`）、簇 12（`epithelial cell→Corneal_superficial_TDC`）真值无 CL 词条，
  **判定仍为 unmappable**（变叶不变分）。
- **R1 下掉分的两簇**：簇 0、簇 3 由 subsumed 掉成 unmappable（新叶无 CL 词条）→ 宽 14→12。**这条必须与 R2 并列披露**。

### 必须照写的措辞（外审提醒，原样）

> **宽口径上限：CN-v2 现 14/18=77.78，加叶最多到 15/18（簇 1）或 16/18（若簇 17 也变对）。**

CN-v4 的 A4 实测落在上限的 **15/18**（簇 1 变对；**簇 17 未变对** —— 本轮不建 goblet 叶）；
且这是在 R2 读法下。**只能写成**「检查 A4 错误案例后开展的探索性、事后再分析，单列；不构成 CN-v4 的独立外部验证；
不说明泛化性能提高、也不说明对未见数据有效」。

## 5. 8 卷 150 簇 tree 臂配对回归（`T05`）

- 基线 = **CN-v2 同法重放**（`run_one.py`，`n_processors=4`；与冻结 `runs_all/CN-v2__*.tsv` **7/7 卷逐簇逐字节一致**：
  簇号、叶、vote_frac、result_hash 全同 → 基线可信）。`n_processors` 会影响 bootstrap 结果（8 vs 4 会换 hash），已对齐为 4。
- CN-v4 同法（同 `n_processors=4`）跑 7 个人卷（CX17 鼠标卷按物种规则不参与 tree 臂评分）。共 150 簇。

| 臂 | 宽（same+anc+desc） | 严（same+anc） |
|---|---:|---:|
| CN-v2 重放 | 54/150 = 36.00% | 47/150 = 31.33% |
| CN-v4（R2） | **55/150 = 36.67%** | **48/150 = 32.00%** |
| CN-v4（R1） | 54/150 = 36.00% | 47/150 = 31.33% |

**逐簇配对（R2）**：换叶 8 簇（5.3%）；**原对→新错 0 簇、原错→新对 1 簇**（`CX13_central_cornea` 簇 6，
真值 corneal epithelial cell，`corneal endothelial cell → Corneal_superficial_TDC`）。→ **不降**。

## 6. 28 卷配对回归 —— 单位登记与实测（`T06–T08`、`T10`）

**单位登记（必须先看）**：卡要求「28 卷 721 簇配对回归」。**721 簇这个单位对 tree 臂不可复算**：冻结语料
（`oss_check_20261019/dl/workdir/<vol>/input.h5ad`）**没有细胞→簇列**（`build_ledger.py` §2 自述「无簇归属表」；
本卡再次实测 obs 只有 `author_cell_type / cell_type / sample / source_row`）。要从 721 簇回归就必须重跑 stage_a 聚类
（scrublet+harmony+leiden 在 1.5M 细胞上数小时，且不保证簇号复现）——不在本卡范围、也已如实登记为缺口。
**本卡改为按能复现的最细单位（逐细胞）配对**：真值 = `obs.cell_type`（28 卷 1,511,831 细胞中 1,511,479 可映到 CL 精确名；
仅 `CX04_cowan_organoid` 352 个 `unknown` 记不可映射），两臂同 `n_processors=8` 同输入（28 卷 × 2 臂 = 56 次树跑，1,511,831 细胞；
每卷 `result_hash` 与 `input_digest` 落 `07_reg28/run_record.jsonl`）。

| 分层 | 细胞数 | 宽 CN-v2 → CN-v4(R2) | 原对→新错 / 原错→新对（宽） | 严 CN-v2 → CN-v4(R2) |
|---|---:|---|---|---|
| **全 28 卷** | 1,511,831 | 30.35% → **30.89%**（+8,111 细胞） | 10,933 / 19,044 | 19.67% → **20.64%**（+14,686） |
| 眼表 9 卷（anterior segment） | 427,280 | 58.68% → **59.97%** | 5,857 / 11,357 | 41.18% → **43.26%** |
| 非眼表 19 卷 | 1,084,551 | 19.19% → **19.43%** | 5,076 / 7,687 | 11.19% → **11.72%** |
| **全 28 卷（R1 名称解析）** | 1,511,831 | 30.35% → **29.29%**（−16,126） | 28,771 / 12,645 | 19.67% → 19.53% |

**分卷不全是「不降」——如实列**：R2 下 **11/28 卷宽口径掉**（最大 `CX10_hiPSC_RPE` 851→177、`PRE_OA-D004` 60,428→59,972、
`PRE_OA-D002` 63,320→62,938、`CX07_iPSC_organoid_POAG` 482→135），**3/28 卷严口径掉**
（`CX12_ocular_surface_snRNA` 19,914→18,006、`PRE_OA-D002` 50,248→46,967、`CX08_RPE_choroid_scRNA` 29,641→29,630）。
主因是**语义搬家**：原先把角膜/眼表细胞叫 `epithelial cell`（与真值 generic 名逐字相同→same_cl），
CN-v4 把它们叫角膜亚型叶（R2 下是 CL:0000575，比 CL:0000066 更细 → 落 subsumed，宽仍算对、严丢掉）；
`T08` 叶跃迁表给出全部 3,362 种 `旧叶→新叶` 组合（最大宗：`epithelial cell→Corneal_superficial_TDC` 15,047 细胞、
`epithelial cell→Corneal_suprabasal_PMC` 11,771）。
**非眼表卷的新角膜叶叫法**（`T10`）：19 卷非眼表里 **16 卷**出现「换到角膜叶但真值不是角膜上皮」的细胞，
合计 **45,257 细胞**（最大 `PRE_OA-D068` 10,259、`CX07_iPSC_organoid_POAG` 6,742、`CX04_cowan_organoid` 3,411、
`CX04_cowan_periphery` 1,130）。拆开看（`work/reg28_newcorneal_breakdown.json`）：其中 7,503 细胞真值就是
`epithelial cell`（CL:0000066）；**7,514 个在 CN-v2 下宽口径判对**，CN-v4 下 5,591 个仍算宽
（CL:0000066 是 CL:0000575 的祖先 → 落 descendant/subsumed），**1,923 个掉出宽**；**5,684 个原本 same_cl（严格对）
全部掉出严格** —— 这就是 CX12 / `PRE_OA-D002` 严口径掉幅的主因；其余 37,743 个在 CN-v2 下已是 off-branch 误判。
**「非眼前节组织出现角膜叶」的暴露量必须如实记账**（外审 §"非眼前节组织新增误报"一项）。

结论口径：**簇级（8 卷 150 簇，与冻结 tree 评估同口径）不降（0 伤 1 益）；28 卷细胞级总量在 R2 下不降（+8,111 宽 / +14,686 严），
但分卷有 11 卷宽掉、3 卷严掉；R1 读法下总量反而掉**。这两条一起给 PI 定线，不替 PI 判「不降通过」。

## 7. 措辞纪律（v0.2 §3，写进所有对外文本）

- 冻结主表永久保留（KB 38.89% / CN-v2 77.78% 宽、61.11% 严 / 基线 27.78%；CN-v3 只诊断）。
- CN-v4 的 A4 重算 = **「检查 A4 错误案例后的探索性、事后再分析，不构成独立外部验证」**，单列。
- 禁写：「修复后准确率提高至 XX%」「泛化性能提高 X 个百分点」「28 卷回归不降证明普适」「没有训练模型所以不存在调参或数据泄漏」。
- LPC / Limb.supra：**在当前冻结的 CL 版本与映射规则下无可接受的规范概念映射**。
- 下一份外部卷（GSE199013 Pt14）只支持特定机制复现，不支持完整眼表谱系/goblet/多供者泛化。

## 8. 边界与不污染核验

- 冻结件 sha 未变（`work/untouched_check.txt`）：`cn_ref_v2.h5ad` `9bfe7467…`、`cn_ref_markers_v2/reference_markers.h5`
  `a4f717ba…`、`precomp_cn_v2.h5` `fcd9a234…`、`REPORT_P0_4_A4_20261222.md` `0bc356cf…`、
  `PER_CLUSTER.tsv` `9ed1c8a5…`、`CN-v2__leaf_to_cl.json` `d2ec0244…`；A4 冻结包 `sha256sum -c MANIFEST.sha256` **96/96 OK**。
- repo：**本卡全程零写入**（所有脚本只写 `cn_v4_dev/`，其余路径一律只读；CN-v4 的注册表覆盖件放 `cn_v4_dev/registry/`，
  走 `EYEKB_TREE_REGISTRY_TSV/JSON` + `EYEKB_REFMARKERS_INDEX` 环境变量）。开工快照 HEAD `4c1782ee`（17:30）在运行期间被
  **另一张卡**推进：`a1be4d15`「R1 release-freeze docs alignment…」(18:11:13)，工作区另有 `mcp_server/server.py` 改动 +
  `mcp_server/eyekb_tree_matrix.py` / `tree_matrix_helper.py` 未跟踪件（均非本卡产物——本卡脚本清单见 `scripts/`，
  无任何 repo 写入）。**未 commit、未改生产默认**。
- 未看 A4 得分调叶表/marker（叶表只来自 author 层、抽样只来自 dev-20 池、CL 概念来自本体）。

## 9. 限制与未做（如实登记）

1. **`epithelial cell` 叶名字与内容已不匹配**：CN-v4 里它只剩角膜缘上皮（Limbus_*），但叶名仍叫 epithelial cell、
   按名称解析仍映射 CL:0000066（`epithelial cell`）。这是继承 CN-v2 叶名不新造词条的结果 → 列为已知限制；
   A4 簇 10/12 因此换叶（判定不变，均 unmappable）。
2. **三个新叶在 CL 里没有规范词条**：R2 的 CL:0000575 是 dev 概念回退，**不是**冻结评测映射；R1 下它们不可映射，
   宽掉到 12/18。两者并列，不许只用 R2。
3. **`Corneal_basal_lTAC` 未满 cap**（1,171/1,500，dev-20 池只这么多）——供者 20 个，不是供者问题，是可及细胞数问题。
4. **28 卷的 721 簇单位未复算**（无细胞→簇表）；本文给的是细胞级配对。若 PI 要簇级，需要另开卡重跑 stage_a 聚类。
5. **28 卷 R2 下分卷有掉落**（宽 11 卷 / 严 3 卷），未做任何「调叶表/调抽样」去消伤（G4 禁）；只如实登记。
6. **未做**：goblet 叶、免疫 marker、specificity rank、E1 分辨率重跑、任何正式外部验证（GSE199013 Pt14 另排）。

---

## 附录 · 产物清单（全部落 `/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/`）

| 文件 | 内容 |
|---|---|
| `REPORT_CN_V4_DEV_20261222.md` | 本报告 |
| `README.md` | 目录导览 + 复算命令 |
| `cn_ref_v4.h5ad` | CN-v4 参考（22 叶 / 27,040 细胞） |
| `precomp_cn_v4.h5` | precompute 统计 |
| `cn_ref_markers_v4/reference_markers.h5` | CN-v4 marker 表（231 对） |
| `registry/TREE_REGISTRY_DEVCNV4.{tsv,json}`, `registry/refmarkers_index_DEVCNV4.json` | dev 本地注册表覆盖件 |
| `tables/T01_CN_V4_PER_LEAF.tsv` | 22 叶逐叶记账（细胞数 + 供者多样两条） |
| `tables/T02_CN_V4_SAMPLING_LEDGER.tsv` | 4 个重建叶 dev-20 池可用 vs 实取 |
| `tables/T03_GOBLET_REGISTRY.tsv` | goblet 不建叶登记 |
| `tables/T04_A4_CN_V4_PER_CLUSTER_DEV.tsv` | A4 18 簇 CN-v2 vs CN-v4（R1/R2 两读法） |
| `tables/T05_REG8_PER_CLUSTER_CNV4_VS_CNV2.tsv` | 8 卷 150 簇配对回归 |
| `tables/T06_REG28_PER_VOLUME_PAIRED.tsv` | 28 卷逐卷细胞级配对 |
| `tables/T07_REG28_PER_STRATUM_PAIRED.tsv` | 28 卷 × cell_type 层（484 层）配对 |
| `tables/T08_REG28_LEAF_TRANSITIONS.tsv` | 28 卷叶跃迁 3,362 种 |
| `tables/T09_C1C2_GATE_CN_V4.tsv` | CN-v4 自己的 C1/C2/C3 闸 |
| `tables/T10_REG28_NEW_CORNEAL_LEAF_CALLS_NONCORNEAL_TRUTH.tsv` | 非角膜真值却换到角膜叶的暴露量 |
| `scripts/01..10_*.py` | 全部脚本（复算入口见 README） |
| `logs/` | 各步 stdout |
| `work/*.json` | 机器可读汇总（T 表的来源） |
| `MANIFEST.sha256` | 本目录交付件 sha256（`sha256sum -c` 结果见 `../cn_v4_dev_MANIFEST_CHECK.txt`） |
