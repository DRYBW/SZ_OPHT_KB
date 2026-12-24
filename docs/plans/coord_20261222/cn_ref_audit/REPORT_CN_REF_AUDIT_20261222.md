口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# R10【KB-CN-REF-AUDIT】CN-v2 参考标签与叶表来源只读审计（含 1500 均衡算术澄清）

卡 `t_9779f838`（assignee AGENT_ROLE，2026-12-22）｜只读，未改任何参考件、未重建树。
上游：`PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md`；外审 `OUT_REVIEW_FIX_A4_20261222.md` §1 K1 / §3 T1 / §4 措辞；
冻结主读数 `p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md`（未改）。

复算入口（一条命令重出全部表）：
`/mnt/D/EyeKB/envs/ctm_venv/bin/python /mnt/D/EyeKB/plans/coord_20261222/cn_ref_audit/01_audit_cn_ref_v2.py`

---

## 0. 一句话结论

1. **1500 是「每叶上限（cap）」，不是目标配额、不是重采样数、不是 bootstrap 抽样目标**。
   19×1500 = 28,500 是**理论上限**；实际 22,869 = 18 叶 21,369（13 叶满 1500 + 5 叶供数不足）+ CE 叶 1,500。
   逐叶实测 == `min(dev-20 供者池可用细胞数, 1500)`，**18/18 叶完全相符、0 例不符**（脚本内断言）。
2. **`corneal epithelial cell`（CL:0000575）在两份源数据的所有标签层（cell_type / author_cell_type /
   celltype_legency / published_annotation / public_label）里 0 命中**——它在 `cell_type` 层被并入更粗的
   `epithelial cell`；但**更细一层在源数据里存在且被保留**（`author_cell_type`：D002 chen 四研究角膜上皮
   细分 105,210 细胞 / 28 供者；0f7d022a 另有 `Corneal_Superficial_Epi` 5,330 细胞 / 25 供者，其 cell_type 被写成
   corneal endothelial cell，已被 CE 叶双门排除）。
   **不是"数据里没有角膜上皮"，是"CL 层没单列这一叶"**。
3. **`goblet cell` 在源数据里存在，但只在 1 份文件的 1 个来源子组**：`0f7d022a_ocularsurface`
   的 `sanes_csw_GSE199013`，cell_type=`conjunctiva goblet cell` **312 细胞 / 3 供者**
   （Hu0220 211、Hu0235 51、Hu0216 50）。D002（chen 四研究，28 供者、578K 细胞）**0 命中**。
   且这 3 位供者**已全部在 cn_ref_v2 的 45 供者集合里**（同一批 Hu 供者，见 §3 重叠核查）——
   若另开 goblet 卷，供者/研究/平台与现有参考**完全混杂**。
4. **值不值得另开参考卷**：**本月不建议另开卷**（详见 §4：支持 2 条 / 反对 2 条 + 外审 §3.2 三条要求原样附）。
   外审已把"新参考卷 / 19→21 叶重算 marker"列为**第 1 个月暂不允许**；本审计不改变该边界。
5. 顺手核对：CN-v2 19 叶的 marker 表（refmarkers）落在
   `/mnt/D/EyeKB/plans/refmap_plan_20261201/cn_ref_markers_v2/reference_markers.h5`
   （sha256 `a4f717ba…a89ec`，171 对 = C(19,2)，19 叶名与 `cn_ref_v2.h5ad` 逐字一致），
   其 `metadata.precomputed_path = precomp_cn_v2.h5`（该文件由 cn_ref_v2.h5ad 生成，见 `run_cornea_v2.sh`）。
   A4 树臂 `tree_CN-v2.json` 的 `engine.markers` 正指向这一份 ⇒ **是由 cn_ref_v2 派生的**。

---

## 1. cn_ref_v2.h5ad：19 叶逐叶细胞数 / 来源研究 / 供者数

文件 `/mnt/D/EyeKB/plans/refmap_plan_20261201/cn_ref_v2.h5ad`
22,869 细胞 × 35,468 基因｜19 叶 / 9 粗类｜45 供者 / 7 个来源子组
sha256 `9bfe746744dcc2c31710d52405207ceb26db6174bd1aab49a0207d91bbd10522`（与 A4 冻结报告 §5 记的 ref sha 逐字一致）

| leaf | majorclass | n_cells | n_donors | n_studies | 来源子组拆分 | count_mode |
|---|---|---:|---:|---:|---|---|
| Schwann cell | Schwann Cells | 1500 | 17 | 3 | chen_cornea:28; chen_limbus:920; chen_sclera:552 | scRNA_exon |
| capillary endothelial cell | Endothelium | 1500 | 18 | 3 | chen_cornea:60; chen_limbus:803; chen_sclera:637 | scRNA_exon |
| conjunctival epithelial cell | Epithelium | 1500 | 17 | 4 | chen_cornea:290; chen_limbus:1099; chen_pub_GSE153515:19; chen_sclera:92 | scRNA_exon |
| corneal endothelial cell | Corneal Endothelium | 1500 | 25 | 3 | chen_snrna:1240; sanes_cornea_GSE199013:202; sanes_csw_GSE199013:58 | **snRNA_intron** |
| endothelial cell of lymphatic vessel | Endothelium | 1500 | 19 | 4 | chen_cornea:185; chen_limbus:1231; chen_pub_GSE153515:3; chen_sclera:81 | scRNA_exon |
| endothelial cell of venule | Endothelium | 1500 | 19 | 4 | chen_cornea:121; chen_limbus:943; chen_pub_GSE153515:6; chen_sclera:430 | scRNA_exon |
| epithelial cell | Epithelium | 1500 | 20 | 4 | chen_cornea:813; chen_limbus:613; chen_pub_GSE153515:71; chen_sclera:3 | scRNA_exon |
| fibroblast | Fibroblasts | 1500 | 19 | 4 | chen_cornea:43; chen_limbus:831; chen_pub_GSE153515:1; chen_sclera:625 | scRNA_exon |
| keratocyte | Fibroblasts | 1500 | 16 | 3 | chen_cornea:1080; chen_limbus:416; chen_sclera:4 | scRNA_exon |
| lymphocyte | Immune Cells | 1500 | 20 | 4 | chen_cornea:210; chen_limbus:872; chen_pub_GSE153515:13; chen_sclera:405 | scRNA_exon |
| macrophage | Immune Cells | 1500 | 20 | 4 | chen_cornea:457; chen_limbus:808; chen_pub_GSE153515:1; chen_sclera:234 | scRNA_exon |
| melanocyte | Melanocytes | 1500 | 17 | 4 | chen_cornea:231; chen_limbus:953; chen_pub_GSE153515:43; chen_sclera:273 | scRNA_exon |
| pericyte | Pericytes | 1500 | 17 | 3 | chen_cornea:39; chen_limbus:650; chen_sclera:811 | scRNA_exon |
| smooth muscle cell | Smooth Muscle Cells | 1500 | **2** | 3 | chen_cornea:20; chen_limbus:155; chen_sclera:1325 | scRNA_exon |
| endothelial cell of artery | Endothelium | 809 | 17 | 3 | chen_cornea:61; chen_limbus:583; chen_sclera:165 | scRNA_exon |
| mast cell | Immune Cells | 433 | 16 | 3 | chen_cornea:18; chen_limbus:359; chen_sclera:56 | scRNA_exon |
| myelinating Schwann cell | Schwann Cells | 348 | 17 | 3 | chen_cornea:16; chen_limbus:234; chen_sclera:98 | scRNA_exon |
| monocyte | Immune Cells | 142 | 8 | 3 | chen_cornea:22; chen_limbus:110; chen_sclera:10 | scRNA_exon |
| B cell | Immune Cells | 137 | 13 | 4 | chen_cornea:3; chen_limbus:84; chen_pub_GSE153515:1; chen_sclera:49 | scRNA_exon |

- 按来源子组（obs.study）：chen_limbus 11,664 / chen_sclera 5,850 / chen_cornea 3,697 / chen_snrna 1,240 /
  sanes_cornea_GSE199013 202 / chen_pub_GSE153515 158 / sanes_csw_GSE199013 58（合计 22,869）。
- 按粗类：Endothelium 5,309 / Immune Cells 3,712 / Epithelium 3,000 / Fibroblasts 3,000 / Schwann Cells 1,848 /
  Melanocytes 1,500 / Pericytes 1,500 / Smooth Muscle Cells 1,500 / Corneal Endothelium 1,500。
- **19 叶中 14 叶正好 1500**（含 CE 叶）；5 叶不足 1500（见下）。
- **`author_cell_type` 全部保留（0 个空）**：叶表（`cell_type`）是粗化层，但更细的作者层随细胞带在 obs 里
  （例：`epithelial cell` 叶内 author 有 7 个水平：Corneal_superficial_TDC 559、Corneal_suprabasal_PMC 435、
  Limbus_basal_LSC/LPC 232、Limbus_suprabasal_eTAC_ConjFate 171、Limbus_superficial_TDC_like 69、
  Corneal_basal_lTAC 20、Limbus_suprabasal_eTAC_CorFate 14）。
  ⇒ **不是"构建时把原有分辨率丢了"，是"叶子只按 cell_type 一层建"**（可回查 author 层，未丢原始信息）。

---

## 2. 「每叶 1500 均衡」与 19×1500 = 28,500 ≠ 22,869 的算术澄清

**正确答案：1500 = 每叶细胞数上限（cap），只对 18 个 scRNA 叶生效；CE 叶另用"25 供者 × 最多 65 / 供者、合计 1,500"的供者分层抽样。**
**不是**目标配额（不会硬凑到 1500）、**不是**重采样数、**不是** bootstrap 抽样目标
（bootstrap 在映射阶段另设：`bootstrap_iteration 100, bootstrap_factor 0.5, rng_seed 20261201`）。

机制（`build_cornea_splits.py`）：
- `PER = {"ref": 1500, ...}`；`p = pd.concat([s.sample(min(len(s), PER[k]), random_state=SEED) for _, s in sub.groupby("cell_type")])`
  → 在 **dev 20 供者池**里按 `cell_type` 分组、每叶取 `min(该叶可用数, 1500)`，`SEED=2026`。
- 复算（同种子重建 dev-20 供者切分）逐叶完全复现：**18/18 叶实测 == min(可用, 1500)，0 例不符（脚本断言通过）**。

| 项 | 数 |
|---|---:|
| chen 池供者 / dev-20 | 28 / 20 |
| 18 叶理论满配（18×1500） | 27,000 |
| 18 叶实测（cn_ref_v1） | 21,369 |
| 欠量（5 叶供数不足） | **5,631** |
| CE 叶（cn_ref_v2 新增） | 1,500（25 供者，每人 ≤65） |
| **实际合计** | **22,869** |
| 19 叶若全满的上限 | **28,500**（= 19×1500，只是天花板） |

未满 1500 的 5 叶（dev-20 池可用数 → 实取）：

| leaf | dev20 池可用 | 实取 | 距 1500 缺口 |
|---|---:|---:|---:|
| endothelial cell of artery | 809 | 809 | 691 |
| mast cell | 433 | 433 | 1,067 |
| myelinating Schwann cell | 348 | 348 | 1,152 |
| monocyte | 142 | 142 | 1,358 |
| B cell | 137 | 137 | 1,363 |

⇒ 对"新增叶是否有充分参考支持"的含义：**上限是 1500，但能否达到取决于该叶在 dev 供者里的可得细胞数与供者数**；
本数据里 `smooth muscle cell` 虽满 1500 却只有 **2 位供者**、`monocyte` 142 / 8 供者、`B cell` 137 / 13 供者——
**"细胞数达标"不等于"供者多样达标"**，这两件事要分开看（另开新叶时也应按这两条同时记账）。

（CE 叶的口径见 `AUDIT_CN_V2_SOURCE_ISOLATION_20261202.md` §六：过门 12,700 / 25 供者，每人 cap 65，
19 人用满 65 + 6 人不足 = 1,500，按研究 chen_snrna 1,240 + sanes_cornea 202 + sanes_csw 58。）

---

## 3. 回到源数据：原始标签有没有 corneal epithelial cell / goblet cell

两份源件：
- `D002_ocularsurface/D002_allcells_578K.h5ad`：578,081 细胞，9 个 study，其中 **chen_cornea / chen_limbus /
  chen_sclera / chen_pub_GSE153515** 四子组为 CN-v2 的 18 叶来源（参考池 28 供者）。
- `0f7d022a_ocularsurface/9ddcf89a-…h5ad`：147,484 细胞，3 个 study（chen_snrna 92,617 /
  sanes_cornea_GSE199013 31,543 / sanes_csw_GSE199013 23,324），为 CE 叶来源。

### 3.1 逐标签列扫描（只读，命中即报）

| 源件 | 子组 | 列 | goblet 命中 | `corneal epithelial cell` 精确命中 |
|---|---|---|---:|---:|
| D002（chen 四研究） | ALL + 各 study | cell_type / author_cell_type / celltype_legency / published_annotation | **0** | **0** |
| 0f7d022a | ALL / sanes_csw_GSE199013 | cell_type / author_cell_type / majorclass / public_label | **312**（不是 "goblet cell" 字面，是 `conjunctiva goblet cell` / `Goblet`） | **0** |

- `corneal epithelial cell` 这个 **CL 术语级字符串**在两份源件的**所有层**都是 0 命中。
- `conjunctival epithelial cell` 是存在的（D002 chen 四研究 23,315 细胞 / 28 供者；0f7d022a 1,958 / 8 供者），
  且在 cn_ref_v2 里**已经是一个叶**（1,500）。
- 0f7d022a 里 `goblet` 的 312 细胞：cell_type=`conjunctiva goblet cell`（312）、author_cell_type=`Goblet`（312）、
  majorclass=`Goblet`（312）、public_label=`Goblet` 287（另 25 个被标成 VascEndo 17 / Conj_Epi-Wing 4 / 其他 4 ——
  public_label 与 cell_type 不一致，属该件内部标签噪声，如实登记）。

### 3.2 `corneal epithelial cell`：被合并到更粗的上皮标签（是），更细一层存在（是）

- **D002 chen 四研究**：`cell_type='epithelial cell'` **175,253 细胞 / 28 供者** —— 角膜 + 角膜缘 + 结膜基底/上基层
  全被压在这个粗标签下（`cell_type` 在 chen 四研究共 18 个水平，无 `corneal epithelial cell`、无 goblet）。
  其 **`author_cell_type` 细分**（更细一层，源数据里就有、且 cn_ref_v2 obs 里已随细胞带出）：

| author_cell_type（D002，chen 四研究，epithelial cell 内） | 细胞数 |
|---|---:|
| Corneal_superficial_TDC | 59,364 |
| Corneal_suprabasal_PMC | 41,108 |
| Limbus_basal_LSC/LPC | 24,005 |
| Limbus_suprabasal_eTAC_ConjFate | 16,346 |
| Limbus_suprabasal_eTAC_CorFate | 15,193 |
| Limbus_superficial_TDC_like | 14,499 |
| Corneal_basal_lTAC | 4,738 |

  其中**明确是角膜的**三支：Corneal_superficial_TDC 59,364（28 供者）/ Corneal_suprabasal_PMC 41,108（28 供者）/
  Corneal_basal_lTAC 4,738（27 供者）——**角膜上皮细胞本身在源数据里数量充足、供者充足**。
- **0f7d022a**：`cell_type='epithelial cell'` 81,904 细胞，author 层 = Epi-TDC 50,366 / Epi-PMC 23,875 /
  Epi-TDC/PMC 4,174 / Epi-TAC 1,770 / Limbus_Epi 1,719；public_label 另有 K_Epi-Superficial 6,713、K_Epi-Wing 14,316、
  K_Epi-Basal 7,201、K_Epi-TA 301。
  另发现一处**源件标签错配**（如实登记，不修改）：`author_cell_type='Corneal_Superficial_Epi'` 的 5,330 细胞
  （chen_snrna 3,092 / sanes_cornea 2,003 / sanes_csw 235；25 供者）在 `cell_type` 层被写成
  **`corneal endothelial cell`**。CE 叶的双门（author ∈ {Corneal Endothelium_C1,C2} + COL8A1/SLC4A11/CDH2 ≥2/3）
  把这 5,330 个全部挡在门外（author 门只收 C1/C2），**未进入 CE 叶**（`cn_v2_splits.json` 的 `qc_2x2` 可复核）。
- 结论：**"源数据没有 corneal epithelial 标签"成立，但"源数据没有角膜上皮"不成立**——缺的是 CL 层单列这一叶，
  不是缺细胞、不是缺供者、不是缺作者层细分（作者层细分 retained、未丢）。

### 3.3 `goblet cell`：只在 0f7d022a 的 sanes_csw_GSE199013，312 细胞 / 3 供者

| 文件 | study | donor | n_cells |
|---|---|---|---:|
| 0f7d022a_ocularsurface | sanes_csw_GSE199013 | Hu0220 | 211 |
| 0f7d022a_ocularsurface | sanes_csw_GSE199013 | Hu0235 | 51 |
| 0f7d022a_ocularsurface | sanes_csw_GSE199013 | Hu0216 | 50 |

- 仅 1 研究 / 1 子组 / **3 供者**（n=312）。
- **供者重叠**：{Hu0216, Hu0220, Hu0235} 全部 ∈ cn_ref_v2 的 45 供者集合（同一批 Hu 供者已贡献 CE 叶 1,500 中的
  对应份额）⇒ 若新开 goblet 叶，**供者必与现有参考重叠**，且**单一研究 / 单一测序平台（snRNA GSE199013）完全混杂**。
- 还有 1 处需如实登记：这 312 个 goblet 的 `public_label` 只有 287 个是 `Goblet`（25 个被标成 VascEndo 等）。
- D002（chen 四研究）0 个 goblet（四层标签全 0 命中）⇒ **不能**从 Chen 池补 goblet。

---

## 4. 若源数据确实没有这两类：值不值得另开参考卷（支持 / 反对 各二条）

> 前提校正（按 §3 实测）：**corneal epithelial cell** = 源数据无此 CL 层叶、但有充足角膜上皮细胞与供者（作者层可识别）；
> **goblet cell** = 源数据「有」，但只有 1 研究 / 3 供者 / 312 细胞，且供者与现有参考重叠。

**支持另开（2 条）**
1. **叶表存在明确缺口、且缺口落在论文想主张的范围上**：CN-v2 19 叶里没有 `corneal epithelial cell` 与 `goblet cell`；
   A4 18 簇中 **Cornea ep. 占 3 簇**（簇 0/1/3，CL:0000575）、**Goblet 占 1 簇**（簇 17，n_cells 79、众数占比 0.9367）。
   若论文主张「覆盖眼表主要上皮精细分型」，这个缺口是实质性内容缺口，而不是噪声（外审 §3.2 表第 2–3 行同判）。
2. **角膜上皮侧的支持量是够的**：D002 chen 四研究的角膜三支（superficial TDC 59,364 / suprabasal PMC 41,108 / basal lTAC 4,738；
   28/28/27 供者）足以支撑 ≥1500 上限的分层抽样，且与现有 18 叶同源同平台，风险可控（若要做，角膜侧比 goblet 侧更像"可做"）。

**反对另开（2 条）**
1. **goblet 侧与「研究 / 供者 / 平台混杂」正面对撞**：312 细胞全在 `sanes_csw_GSE199013` 一个子组、3 位供者，
   而这 3 位供者**已在 cn_ref_v2 里** ⇒ 新叶几乎必然与现有参考供者重叠 + 单研究单平台；
   参考构成本身会因此产生"一个类只由一个研究撑"的结构（正是外审 §3.2 第 1 条明令禁止的情形）。
2. **成本与边界**：按外审 §3.2 末段，**只要改了参考标签/叶表并重算 marker 表，就等于重建分类器**（"没有训练神经网络"≠"没有重建分类器"）；
   且外审第 1 个月**明文暂不允许**"19→21 叶重算 marker / 重建树 / 新增公开参考卷 / 重新标注参考细胞"；
   同时现 A4 读数（CN-v2 77.78%）是冻结主表，扩卷会把版本号推到 CN-v4、须重做适用域闸且不得默认继承 COMPATIBLE，
   本轮收益（可能换来 1–3 簇）与代价/合规风险不成比例。

**净判断（本审计的建议）**：**本月不另开参考卷**。可做且已到位的上限动作 = 把缺口**在正文里如实写成"叶表缺口 + 源数据哪一层有"**
（本审计 §3 即取证），并保留"CN-v4 立项论证"待下一版再议（外审 §3.1「同意立项论证，不同意本月直接扩充」）。

### 外审 §3.2 的三条要求（原样附，做 CN-v4 时逐条对照）

1. **新增类别不能完全与单一研究、供者或测序平台混杂**；
2. **现有泛叶 `epithelial cell` 与新增具体叶之间必须有明确的互斥或层级回退规则**；
3. **不得根据 A4 的错误结果反向给参考细胞补标签**。

（同节其余两条同列为硬约束：**新参考卷不得同时作为独立外部验证卷**；**CN-v4 需重新执行相应的兼容性判定，不能默认继承 CN-v2 的 `COMPATIBLE` 结论**。
另原文两句照录：「即使不增加任何新数据，只要改变了参考标签、叶表并重新计算 marker 表，就已经改变了分类器。」「"没有训练神经网络"不等于"没有重建分类器"。」）

---

## 5. 顺手核对：CN-v2 19 叶的 refmarkers 落在哪 / 是否由 cn_ref_v2 派生

| 件 | 路径 | 大小 | mtime | sha256 |
|---|---|---:|---|---|
| cn_ref_v2.h5ad | `/mnt/D/EyeKB/plans/refmap_plan_20261201/cn_ref_v2.h5ad` | 122,276,054 | 2026-12-01 23:51 | `9bfe746744dcc2c31710d52405207ceb26db6174bd1aab49a0207d91bbd10522` |
| precomp_cn_v2.h5 | `…/refmap_plan_20261201/precomp_cn_v2.h5` | 27,587,832 | 2026-12-01 23:52 | `fcd9a2340953ddb78bf52a92093b2e1aea38d7a26fb6c12ec4e35c7de1e645b8` |
| cn_ref_markers_v2/reference_markers.h5 | `…/refmap_plan_20261201/cn_ref_markers_v2/reference_markers.h5` | 796,410 | 2026-12-01 23:52 | `a4f717ba8e6404229f8b82caba1cbfdc96828b8ef724a2a83e77e658573a89ec` |
| tree_A4_CN-v2.json | `/mnt/D/EyeKB/plans/p0_4_external_run/06_tree/A4_CN-v2/tree_CN-v2.json` | 2,700 | 2026-12-22 14:12 | `b0b74d09cc530c66a24227bc40046f28f2b2bec01d8a0dec954d3151350d0e62` |

- 派生链（机械可核）：`cn_ref_v2.h5ad` →（`run_cornea_v2.sh` 步 2：`precompute_stats_scrattch --h5ad_path cn_ref_v2.h5ad
  --hierarchy '["majorclass","cell_type"]' --normalization log2CPM --output_path precomp_cn_v2.h5`）→
  `precomp_cn_v2.h5` →（步 3：`reference_markers --precomputed_path_list '["…/precomp_cn_v2.h5"]' --output_dir cn_ref_markers_v2`）
  → `cn_ref_markers_v2/reference_markers.h5`。
- 该 marker 件 `metadata` 内 `precomputed_path = /mnt/D/EyeKB/plans/refmap_plan_20261201/precomp_cn_v2.h5`、
  `timestamp = 2026-12-01-23-52-27`、`n_pairs = 171`（= C(19,2)）；`pair_to_idx.cell_type` 键 = 19 叶名，
  与 cn_ref_v2 obs `cell_type` 的 19 个水平**逐字一致**（清单见 `RUN_LOG.txt` `[mk] 叶表=…`）。
- A4 树臂引用：`tree_CN-v2.json` `engine.markers = …/cn_ref_markers_v2/reference_markers.h5`、
  `engine.precomp = …/precomp_cn_v2.h5`、`engine.markers_declared_stats = …/precomp_cn_v2.h5`、`tree_id = CN-v2`
  ⇒ **A4 主树臂用的就是这份由 cn_ref_v2 派生的 marker 表**（`tree_A4_CN-v2.log` 同步显示该路径）。
- 旁证：`cn_ref_markers_v1/reference_markers.h5`（752,798 B，18 叶）为 v1 件，未被 A4 引用；后续
  `eye_merge_20261207/.../CN-v2/refmarkers/reference_markers.h5`、`cornea_on_gap_20261207/cn_v3_refmarkers` 属别批产物，与 A4 主臂无关。

---

## 6. 限制与未做（如实登记）

1. **只读**：未改 cn_ref_v2 / markers / 任何参考件，未重建树；本审计不动 `REPORT_P0_4_A4_20261222.md` 冻结读数。
2. **done 判据 = 文件级**：所有数字由 `01_audit_cn_ref_v2.py` 从盘上 h5ad obs 读出，脚本内断言 §2 逐叶相等。
3. **未做的**：未做 CN-v4 任何构建/试算；未给 goblet/角膜上皮补标；未改映射。
4. **发现的源件坑（只登记、未修）**：0f7d022a 的 `Corneal_Superficial_Epi` 5,330 细胞在 `cell_type` 层写作
   `corneal endothelial cell`（author 层正确；已被 CE 叶双门排除）；该件 public_label 与 cell_type 对 goblet 有 25/312 不一致。
5. **叶级供者不均可视为既有事实**（非本轮缺陷）：smooth muscle cell 仅 2 供者、monocyte 8、B cell 13 —— 已在 §2 末点明。
6. **未评价**：A4 之外的数据卷；未做显著性/功效（本件只有计数，无检验）。

---

## 附录 · 产物清单（全部落 `/mnt/D/EyeKB/plans/coord_20261222/cn_ref_audit/`）

| 文件 | 内容 |
|---|---|
| `01_audit_cn_ref_v2.py` | 唯一复算脚本（只读；自带断言） |
| `CN_REF_V2_PER_LEAF.tsv` | 19 叶：n_cells / n_donors / n_studies / 来源子组拆分 / count_mode |
| `CN_REF_V2_CAP_ARITHMETIC.tsv` | 18 叶 dev-20 池可用 vs min(·,1500) vs 是否满上限 / 缺口 |
| `SOURCE_LABEL_SCAN.tsv` | 两份源件 × 子组 × 标签列的 goblet / corneal epithelial cell 命中扫描 |
| `SOURCE_D002_EPITHELIAL_AUTHOR_LABELS.tsv` | D002 chen 四研究 epithelial cell 内的 author 细分数 |
| `SOURCE_GOBLET_DONORS.tsv` | goblet 312 细胞的 study × donor 明细 |
| `SOURCE_0F7D_AUTHOR_X_CELLTYPE.tsv` | 0f7d022a author × cell_type 交叉表（含 Corneal_Superficial_Epi→CE 错配） |
| `CNV2_MARKER_LINEAGE.tsv` | cn_ref_v2 / precomp / markers / tree json 的 sha256 + mtime |
| `RUN_LOG.txt` | 本次脚本完整 stdout |
| `MANIFEST_CN_REF_AUDIT.sha256` | 本目录交付件清单（不含自身与运行期件） |
