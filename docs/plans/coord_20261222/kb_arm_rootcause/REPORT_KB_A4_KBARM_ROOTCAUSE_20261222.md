口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-A4-KBARM-ROOTCAUSE】A4 外部卷 KB 臂低分归因：antseg_guard 的「在位者」来自跨组织库（只读诊断）

卡 `t_182914ec`（assignee AGENT_ROLE，2026-12-22）｜**只读诊断，不改 kb/、mcp_server/、判据、冻结件；不重跑 A4 评测主表**
｜被诊断对象：`/mnt/D/EyeKB/plans/p0_4_external_run/05_kb/A4_run1/annotation_evidence_report.json`
（A4 = GSE299152 人眼表 3 供者，18 个冻结 Leiden 簇，22,042 个有作者标签细胞）
｜被诊断代码：`/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py` sha256
`21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8`（= A4 报告 §13 记录的 release identity）
｜产物目录：`/mnt/D/EyeKB/plans/coord_20261222/kb_arm_rootcause/`

---

## 0. 一句话

A4 的两处 mismatch（簇 0 判 Granulocyte、簇 3 判 Pericyte）不是 marker 不行，而是
**增量准入守卫（`_antseg_guard_split`）拿一个「跨组织基础库的单基因命中」当了在位者**：
`markers_membrane_v1.json` 的 Granulocyte 只有 1 个共享基因（TGFBI），却把 antseg_v10
角膜上皮（KRT12+MAL2，n_shared=2）的准入线从 2 抬到 3 → 角膜上皮被降级 →
剩下的唯一候选就是那个 1 基因 Granulocyte/Pericyte。
18 簇里 **13 簇**的准入线被这种「不声明组织作用域的生产库」抬过；**13/13** 抬线的在位者都来自
**没有声明 scope_tissues 的库**（membrane / face_v6 / k9_ocs），0 例来自声明了本组织的库。
**6 簇**（0/3/6/7/8/13）的真值类被 `below_increment_eligibility` 降级 —— 与 PI 目测一致。

---

## 1. 18 簇逐簇：guard 在位者是谁、门槛被谁抬起、真值类是否被降级

表：`tables/01_a4_cluster_incumbent_table.tsv`（全列）；摘要 `work/A4_incumbent_summary.json`。

| 簇 | 细胞 | 真值（CL 名） | guard | best_incumbent n | 在位者（n_shared） | 在位者库 | KB top1 | KB 判 | 真值类被降级 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2369 | corneal epithelial cell | in_scope | 1 | Granulocyte(1) | markers_membrane_v1.json | Granulocyte | mismatch | **yes** |
| 1 | 757 | corneal epithelial cell | in_scope | 0 | — | — | corneal epithelial cell | same_cl | no |
| 2 | 139 | melanocyte | in_scope_partial | 4 | Melanocyte(4) | markers_k9_ocs_increment.json | Melanocyte | same_cl | no |
| 3 | 1198 | corneal epithelial cell | in_scope | 1 | Pericyte(1) / Granulocyte(1) / Keratocytes(1) | markers_membrane_v1.json | Pericyte | mismatch | **yes** |
| 4 | 3600 | conjunctival epithelial cell | in_scope_partial | 3 | Conj_epithelium_basal(3) | markers_v6_face_increment.json | conjunctival epithelial cell | unmappable | no |
| 5 | 914 | conjunctival epithelial cell | （无增量候选） | — | — | — | (abstain) | abstain | no |
| 6 | 1247 | conjunctival epithelial cell | in_scope | 2 | Conj_epithelium_basal(2) | markers_v6_face_increment.json | Conj_epithelium_basal | same_cl | **yes** |
| 7 | 3385 | conjunctival epithelial cell | in_scope | 3 | Conj_epithelium_basal(3) | markers_v6_face_increment.json | Conj_epithelium_basal | same_cl | **yes** |
| 8 | 2453 | conjunctival epithelial cell | in_scope_partial | 1 | Conj_epithelium_basal(1) | markers_v6_face_increment.json | Conj_epithelium_basal | same_cl | **yes** |
| 9 | 4826 | conjunctival epithelial cell | in_scope_partial | 1 | Conj_epithelium_basal(1) / Conj_epithelium_suprabasal(1) | face_v6 / k9_ocs | conjunctival epithelial cell | unmappable | no |
| 10 | 1587 | LPC（无 CL） | in_scope | 2 | Conj_epithelium_suprabasal(2) | markers_k9_ocs_increment.json | Conj_epithelium_suprabasal | unmappable | no |
| 11 | 1007 | conjunctival epithelial cell | in_scope | 1 | Granulocyte(1) | markers_membrane_v1.json | Granulocyte | mismatch | no |
| 12 | 815 | Limb.supra（无 CL） | in_scope_partial | 2 | Conj_epithelium_suprabasal(2) | markers_k9_ocs_increment.json | progenitor cell | unmappable | no |
| 13 | 387 | conjunctival epithelial cell | in_scope | 2 | Conj_epithelium_suprabasal(2) | markers_k9_ocs_increment.json | Conj_epithelium_suprabasal | same_cl | **yes** |
| 14 | 1220 | conjunctival epithelial cell | （无增量候选） | — | — | — | (abstain) | abstain | no |
| 15 | 200 | fibroblast | in_scope_partial | 1 | Pericyte(1) / pDC(1) | markers_membrane_v1.json | Pericyte | mismatch | no |
| 16 | 125 | leukocyte | out_of_scope | — | — | — | (abstain) | abstain | no |
| 17 | 100 | goblet cell | in_scope | 0 | — | — | goblet cell | same_cl | no |

**复算计数（盘上，`work/A4_incumbent_summary.json`）**

- guard 跑了 15/18 簇：`in_scope` 9、`in_scope_partial` 6、`out_of_scope` 1（簇 16）；另 2 簇（5、14）无增量候选 → guard 未介入（报告里无 `antseg_guard` 键）。
- **门槛被抬起（`best_incumbent_n_shared > 0`）= 13 簇**：0,2,3,4,6,7,8,9,10,11,12,13,15。
- **抬线者来自哪个库（按簇计，可多库并列）**：`markers_membrane_v1.json` 4 簇（0/3/11/15）、
  `markers_v6_face_increment.json` 5 簇（4/6/7/8/9）、`markers_k9_ocs_increment.json` 5 簇（2/9/10/12/13）。
  **13/13 簇的抬线者全部来自「没有声明 scope_tissues」的库**（`work/A4_incumbent_summary.json`
  `n_bar_raised_by_lib_with_no_scope_declaration = 13`；`n_bar_raised_by_lib_whose_scope_covers_tissue = 0`）。
- **真值类被 `below_increment_eligibility` 降级的簇 = 6**：0,3,6,7,8,13（与 PI 目测 0/3/6/7/8/13 一致）。
  逐条（n_shared → needs）：
  - 簇 0 `corneal epithelial cell` 2 → needs 3（在位者 Granulocyte n=1）
  - 簇 3 `corneal epithelial cell` 1 → needs 3（在位者 Pericyte n=1；同簇 `basal cell` 2、`transit amplifying cell` 2 也一起被降）
  - 簇 6 `conjunctival epithelial cell` 3 → needs 4（在位者 Conj_epithelium_basal n=2）
  - 簇 7 `conjunctival epithelial cell` 4 → needs 5（在位者 Conj_epithelium_basal n=3）
  - 簇 8 `conjunctival epithelial cell` 2 → needs 3（在位者 Conj_epithelium_basal n=1）
  - 簇 13 `conjunctival epithelial cell` 2 → needs 4（在位者 Conj_epithelium_suprabasal n=2）
- 全卷 `below_increment_eligibility` 降级候选合计 **53** 条。
- 10 本默认库 → 生产 incumbent 集合的关系见 `tables/02_default_route_library_scope.tsv`：
  **10 个默认路由库里只有 4 个声明了 scope_tissues**（antseg_v10 / optic_nerve_v12 / choroid_v16 / onfibro_v13），
  另外 **6 个不声明**（retina_core、membrane、retina_interneuron、retina_repair、face_increment、k9_ocs_increment）。

**簇 0 的完整链条（盘上逐字段）**

查询基因（`top_genes`）：KRT12, MGARP, NQO1, ADIRF, UPK1B, C12orf75, CTSV, TGFBI, CRTAC1, MAL2。
→ `gene_to_celltypes`：KRT12→[corneal epithelial cell, basal cell, transit amplifying cell]；
MAL2→[corneal epithelial cell]；TGFBI→[Granulocyte]；其余 7 个基因无命中。
→ 打分（`n_shared`）：corneal epithelial cell 2；basal cell 1；transit amplifying cell 1；Granulocyte 1。
→ tissue_scope（explicit_exclusions，ocular_surface 的 `excluded_classes` 只列 12 个视网膜类）→ Granulocyte 不在 ban 名单，留下。
→ antseg guard：`best_incumbent_n_shared = 1`（Granulocyte，membrane_v1）→ `needs = max(2, 1+2) = 3` →
corneal epithelial cell(2)、basal cell(1)、transit amplifying cell(1) 全被 `below_increment_eligibility` 降级
→ 唯一幸存者 Granulocyte → KB top1 = Granulocyte（CL:0000094）vs 真值 CL:0000575 → mismatch。
簇 3 同构：TGFBI / IGFBP7 / ALDH3A1 三个单基因命中分别来自 membrane_v1 的 Granulocyte / Pericyte / Keratocytes，
best_inc=1 → 角膜上皮类全降 → top1 Pericyte。

---

## 2. 根因链（`eyekb_core.py` @ `21418c65…`，行号+引数）

1. **准入常数**：`L563 ANTSEG_MIN_SHARED = 2`、`L564 ANTSEG_MARGIN = 2`。
2. **守卫适用范围**：只守「增量库」候选，`L580 SCOPED_INC_LIB_IDS = ("eyekb.markers.antseg_increment", "eyekb.markers.choroid_increment")`；
   调用点 `L1762-1768`：只有 `library == "all"` 且增量库已加载时才调 `_antseg_guard_split(...)`。
   增量候选先按**它自己库**声明的 `scope_tissues` 过滤（`L818-829`，判定本体 `L666 _inc_scope_excludes`，声明读自 `L637 _declared_scope`）。
3. **谁算「在位者」**（`_antseg_guard_split` 第 2 步，`L835-842`）：
   ```python
   L835  prod = _production_lib_ids()
   L837  def _is_incumbent(x):
   L838      _p = owner_map.get(x["cell_type"], "")
   L839      return (bool(_p) and _lib_id_of(_p) in prod
   L840              and not _inc_of(x) and not is_state_entry(x))
   L842  best_inc = max([r["n_shared"] for r in kept0 if _is_incumbent(r)] or [0])
   ```
   —— 判据只有三条：**属于生产库集合** 且 **不是本次被守卫的增量库** 且 **不是 state 条目**。
   **对在位者自身没有任何「组织作用域」要求，也没有「在位者自己得先过准入线」的下限**。
4. **生产库集合怎么来的**（`L687-723`）：`_production_lib_keys()` 的起手就是
   `L708 names = ["retina", "membrane", "retina_interneuron"]`（三本基础库写死在生产集合里），
   再并上 8 个白名单（`L709-712`：`V6_DEFAULT_LIBS` 的 face_v6、`K9_DEFAULT_LIBS` 的 k9_ocs 等）。
   于是 **membrane_v1 / face_v6 / k9_ocs 在任何组织都是在位者**，即便它们**根本没声明 scope_tissues**
   （`tables/02_default_route_library_scope.tsv`：10 本默认库里 6 本 `declares_scope_tissues = no`）。
   W5e-1（2026-10-28）那次修复（`L690-706` 注释）只把**未激活的 staging 增量库**（如 lensiris_v11）从在位者里踢出去，
   **白名单激活的 face_v6 / k9_ocs 与三本基础库按设计仍在位** —— 这正是本次命中的那一类。
5. **抬线公式**（`L845-852`）：
   ```python
   L846  r["n_shared"] < ANTSEG_MIN_SHARED
   L847  or r["n_shared"] < best_inc + ANTSEG_MARGIN
   L851  "needs_n_shared": max(ANTSEG_MIN_SHARED, best_inc + ANTSEG_MARGIN)
   ```
   `best_inc` 是**一个标量**（不记录在位者身份）→ 任何在位者只要 n_shared=1，就把所有增量类的准入线从 2 抬到 3。
   A4 的角膜上皮（2）、结膜上皮（3、4）都卡在这一步。
6. **为什么 membrane 的 Granulocyte 没被组织闸挡掉**：组织闸 `L1175 _tissue_scope_split` 只在
   `tissue` 参数存在且开关 ON 时跑；它是**显式排除表**（`L1202 strict=False`；`L1209 if b in banned`），
   而 `kb/baselines/_tissue_class_crosswalk_v1.json` 里 `ocular_surface.excluded_classes` 只有 12 个视网膜类
   （Rod/Cone/RGC/AC/BC/HC/MG/RPE/Astro/oligodendrocyte/OPC/microglial cell）。
   Granulocyte 本来就**不在该组织的基线类清单（`classes` 12 类）里**（`tissue_composition.observed_vs_baseline.flag = no_baseline_row`），
   但按 `L1179-1181` 的设计注释「classes merely absent from the inventory are NOT excluded …
   in-vivo vascular/immune/stromal populations the row set does not enumerate must stay nameable」
   —— 这是**刻意的** fail-open，所以它既没被排除、又当了在位者。
   注：`iris` / `lens` 的 crosswalk `inventory_status = absent`（`classes` 为空），同样是设计内的 fail-open（`L1183-1185`）。

**一句话因果**：两条都属设计意图的规则叠在一起 ——（a）组织闸只排明确外来类、不排未枚举类；
（b）在位者判据不看组织声明、也不看自己在位者是否过线 —— 于是「跨组织库的单基因命中」
把「本组织正确的 2 基因答案」压了下去。**不是 marker 缺失，也不是组织闸失效**。

---

## 3. 影响面：只在眼表触发，还是别处也在发生？（28 卷 / 721 簇 / 1,495,330 细胞）

只用既有回归卷的**已记录 top-10 基因面板**，在**当前 release 代码**上只读复算（不跑 A4 主表、不跑 h5ad）。
产物：`tables/05_corpus28_guard_census.tsv`、`work/corpus28_summary.json`。
**自证**：同一 harness 下 `shipped` 跑法与线上响应逐簇一致（`shipped` 行 `changed = no`，0 例外），
且 guard replay 与线上 `antseg_guard` / `antseg_guard_demoted` 在 A4 18 簇逐字段一致（`tables/03_a4_repro_check.tsv`：ranking 名序 / n_shared / guard / demoted 全 `true`）。
基准读数按本 harness 为簇级 same_cl 34.26%、宽 55.20%、细胞级 same_cl 39.69% / 宽 62.16%
（与 2026-10-20 `RESULT_PER_TISSUE_ANTSEG` 的 39.46% 差 +0.23pp，来自 12-03/12-22 的库与代码增量与面板口径差异，已如实登记；下面所有对比都是**同一 harness 内**的差）。

| 组织 | 簇 | 细胞 | guard 跑了 | 门槛被抬（best_inc>0） | 抬线者来自**无 scope 声明库** | 来自声明本组织的库 | 抬线类不在本组织基线清单 | below_incr 降级数 |
|---|---|---|---|---|---|---|---|---|
| ocular_surface | 94 | 185,038 | 74 | 51 | 44 | 4 | 4 | 182 |
| trabecular_meshwork | 67 | 211,391 | 49 | 36 | 31 | 2 | 12 | 105 |
| iris | 17 | 55,990 | 13 | 7 | 6 | 0 | 7 | 25 |
| ciliary_body | 17 | 32,282 | 13 | 6 | 5 | 1 | 1 | 15 |
| lens | 11 | 13,538 | 7 | 3 | 2 | 0 | 3 | 13 |
| retina | 370 | 667,892 | 0 | 0 | 0 | 0 | 0 | 0 |
| RPE | 79 | 202,505 | 0 | 0 | 0 | 0 | 0 | 0 |
| optic_nerve | 66 | 126,694 | 0 | 0 | 0 | 0 | 0 | 0 |

- 总计：guard 在 **156** 簇上跑（in_scope 84 + in_scope_partial 72），**out_of_scope 275**（视网膜/RPE/视神经：增量候选全被自身 scope 过滤，守卫不介入），290 簇无增量候选。
- **门槛被抬 = 103 簇 = 721 的 14.3%**；其中 **88 簇的抬线者来自「无 scope 声明」的库**，
  且 **52 簇是被单基因在位者抬的**（其中 47 簇确实有增量候选被降级）。
- 抬线库分布（按簇计，可并列）：membrane 61、k9_ocs_increment 32、onfibro_increment 13、face_increment 11、
  retina_interneuron 5、retina_core 2、optic_nerve_increment 2。
  只有 onfibro 那 13 簇是「声明含本组织且 n_shared=2」的正当在位者（Fibroblast），其余全是跨组织/未声明库。
- **结论**：该机制**不是眼表专属** —— 它在 5 个前段组织（眼表、小梁网、虹膜、睫状体、晶状体）都发生，
  眼表占 51/103（一半），另 52 簇在别的组织；视网膜/RPE/视神经为 0（守卫根本不在那里介入）。
  A4 只是第一个「暴露出来并且被判成 mismatch」的外部卷。

---

## 4. 候选修法（只作提案，等 PI 裁；**不落地**）

每条都在**同一 harness** 上算了两套读数：A4 18 簇（簇级，口径同 08_score）与 28 卷 721 簇回归。
变体实现：`scripts/02_a4_repro_and_counterfactual.py::guard_replay`（步骤 1/2 逐行照抄 shipped，只把
`_is_incumbent` 判据参数化；CL-key 合并与 specificity 重排在当前 release 均默认 OFF）。

| 变体 | 判据改动 | A4 簇级 same_cl / 宽 | A4 变动簇 | 28 卷 same_cl（簇/细胞） | 28 卷 宽（簇/细胞） | 28 卷 伤/益（簇；细胞） |
|---|---|---|---|---|---|---|
| shipped | — | 7 / 38.89% | — | 34.26% / 39.69% | 55.20% / 62.16% | — |
| **C1 = S1** 在位者必须是「声明了本组织作用域」的库 | `is_incumbent` 加 `library declared scope covers tissue` | **5 / 27.78%**（−3 簇） | 0 变对；6/7/8 变 unmappable；3/10/11/15 换类（仍 mismatch/unmappable） | 33.98% / 39.54% | 54.23% / 60.74% | **伤 4 簇 10,192 细胞**（全在眼表）；益 2 簇 7,913 细胞 |
| C2 = S2 在位者必须自己过准入线（n_shared ≥ 2） | `_is_incumbent` 加 `n_shared ≥ ANTSEG_MIN_SHARED` | 7 / 38.89%（净 0） | 0 变对；8 变 unmappable（用 Conj_epithelium_basal 换 conjunctival epithelial cell） | 34.40% / 40.17% | 54.92% / 61.67% | 伤 1 簇 840 细胞；益 2 簇 7,913 细胞 |
| **C3 = S5** 在位者必须是「本组织基线清单列举过的类」，组织清单缺失（inventory ≠ available）时 fail-open 回 shipped | `_is_incumbent` 加 `base ∈ crosswalk.classes`，且仅在 `inventory_status=available` 生效 | **8 / 44.44%**（+1 簇，0 伤） | 0 变对；11 换类（仍 mismatch） | **34.54% / 40.22%** | 55.06% / 61.73% | **0 伤**；益 2 簇 7,913 细胞 |
| （变体内参）S3 = C3 不看 inventory 状态 | 同上但恒启用 | 8 / 44.44% | 同 C3 | 34.54% / 40.22% | 54.92% / 61.65% | 0 伤；益 2 簇 |
| （变体内参）S4=C2∧C3；S6=C2∨C3（都 fail-open） | — | 7 / 38.89%；8 / 44.44% | — | 34.40%；34.54% | 54.92%；55.06% | 1 伤 840；0 伤 |

（完整逐簇表：`tables/04_a4_counterfactual_clusters.tsv`、`tables/06_corpus28_counterfactual.tsv`。）

**C1（= 卡面 v0.1 方案里 K1 的字面写法）为什么不能直接上**：
- 它把「未声明作用域」当「不在作用域」→ 六本库（含 membrane/retina/retina_interneuron 三本基础库）就地失去在位者资格；
  在 ocular_surface 上只剩 onfibro_v13 一本声明库还算在位者，守卫的 margin 实际近乎被废掉。A4 上 6/7/8 三簇从 `same_cl`（Conj_epithelium_basal 映射 CL:1000432 真值同 CL）
  掉成 `unmappable`（放出来的 `conjunctival epithelial cell` 在冻结对齐件里 `kept_separate`、cl_id=null）→ **净 −3 簇**。
- 28 卷上伤 4 簇 / 10,192 细胞（全在眼表：CX12 cl9、PRE_GSE199013 cl7/28、PRE_OA-D002 cl1），
  宽口径 −0.97pp（簇级）/ −1.42pp（细胞级），益只有 2 簇 7,913 细胞。**不建议**。

**C2（在位者必须过线）**：A4 上把簇 0 修对，但把簇 8 从 same_cl 掉成 unmappable（净 0）；28 卷伤 1 簇 840 细胞、
宽口径 −0.28pp。**中性偏负**。

**C3（在位者必须被本组织基线清单列举；清单缺失 fail-open）** —— 我建议作为**首选提案**：
- 它只动「1 基因 + 不在本组织清单」的在位者（A4 只动 Granulocyte：簇 0、11），
  不动 Pericyte/SMC（在各自清单里）、不动本组织清单缺失的组织（iris/lens 不降级）。
- A4：簇级 same_cl 7 → 8（38.89% → **44.44%**），宽/严格同步，覆盖率不变（61.11%）；**0 簇受害**。
- 28 卷：same_cl +2 簇（CX13_TM cl5 basal cell、CX13_TM cl16 ciliary muscle cell；+0.53pp 细胞级，+7,913 细胞），**0 伤**；
  代价是宽口径 **−0.14pp（簇级）/−0.43pp（细胞级）**：`same_cl` +2（1 个来自原 `mismatch`：CX13_TM cl5；
  1 个来自原 `subsumed`：CX13_TM cl16），`subsumed` −3（其中 2 个掉成 `mismatch`：PRE_OA-D004 cl5 T→mast cell、cl7 SMC→TM cell）。
  → **在「宽口径不降」的字面闸下 C3 也过不去（差 1 簇）**，这点必须让 PI 看到，不能包装成「零代价」。
- 另：三本库（retina/membrane/retina_interneuron）**没有** crosswalk 可用（它们跨组织），C3 不要求它们声明 scope，
  只要求「在本题组织基线清单里」。若要 C3 做成闸，需先把「tissue → crosswalk classes」表在 28 卷上逐簇留痕
  （本卡 `tables/05_corpus28_guard_census.tsv` 的 `incumbent_in_tissue_crosswalk` 列就是该留痕）。

**哪一项能做成为 28 卷回归门**：C1/C2/C3 都能（`scripts/03_corpus28_census.py` 3.5 s 跑完 721 簇，确定性、零下载、
零 LLM）。建议把闸写死成：**same_cl 不得下降 + 伤（原 same_cl 掉出）簇数 = 0 + 宽口径净变化逐簇登记**——
按这个闸，C3（0 伤、same_cl +2）是唯一通过的；C1（4 伤）与 C2（1 伤）直接红。
若 PI 坚持「宽口径一簇都不许掉」，则三条都不通过，需另设设计（例如只在 `n_shared==1 且不在清单` 时抬线，
或把 SMC/T 这类同名跨库类先并入 CL 对齐件）。

---

## 5. 只读声明与可复算

- **零写入**：本卡未改 `kb/`、`mcp_server/`、判据、冻结件；`git -C /home/ubuntu/EYEKB_REPO status --porcelain`
  与开工前一致（仅既有 `M README.md / docs/W3_MANIFEST.sha256 / docs/W3_PIPELINE_REGISTRY.tsv ?? tests/negative_keyorder_invariance.py`），
  仓库内 17:00 之后无新增文件（`find . -newermt '2026-12-22 17:00' -type f` 为空）。所有写盘都在本卡产物目录。
- **没重跑 A4 评测主表**：只把 18 簇已记录的 `top_genes` 喂回 shipped `query_marker`（纯 marker 打分，无 h5ad、无 Leiden）。
- **闸 0 说明**：本卡是**确定性规则计数普查**（给定基因面板，n_shared/门槛/降级是确定的、无抽样误差），
  不做假设检验，因此 MDE / 统计功效不适用（不是"看不见"，是"没有抽样分布可谈"）。可辨识性三数按 N/A 登记：
  MDE = N/A（无假设检验）、E_exp = 盘上实测（A4 18 簇 + 28 卷 721 簇，全量枚举非抽样）、比值 = N/A。
  若后续要把「same_cl 差 1 簇」当显著性谈，那需要另立预注册（本卡不主张任何显著性）。
- **复算命令**（全部只读，单次 < 10 s）：
  ```
  cd /mnt/D/EyeKB/plans/coord_20261222/kb_arm_rootcause
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/01_a4_incumbent_table.py
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/02_a4_repro_and_counterfactual.py
  PYTHONDONTWRITEBYTECODE=1 python3 scripts/03_corpus28_census.py
  sha256sum -c MANIFEST.sha256
  ```
- **产物清单**：`tables/01`（18 簇在位者表）、`tables/02`（10 本默认库的 scope 声明表）、
  `tables/03`（A4 复现核对）、`tables/04`（A4 逐簇反事实）、`tables/05`（28 卷 guard 普查）、
  `tables/06`（28 卷逐簇反事实）、`work/*.json`（摘要）、`scripts/01-03`、`logs/01-03`。

---

## 6. 待 PI 裁 / 开放问题

1. **修不修、修哪条**：C3 在 A4 上 +1 簇（38.89→44.44%）、28 卷 0 伤但宽口径 −0.14pp（1 簇）。
   若按「宽口径不降」闸 → 三条都不过；若按「same_cl 不降 + 0 伤」闸 → 只有 C3 过。请 PI 定闸的口径。
2. **A4 读数怎么报**：A4 是**已被看过读数**的卷，任何改动后的读数属 post-hoc；本卡不改冻结主表，
   改动后的 A4 只可作并列（与 `PLAN_FIX_A4_BOTH_ARMS_20261222.md` §0 第 3 条一致）。
3. **簇 3 修不动**：簇 3 的角膜上皮 marker 在该簇只有 1 个共享基因（KRT12 之外的第二个没命中）——
   即便门槛降到 2，真值类也进不了候选，最多换成 `basal cell`（仍 mismatch）。那是 marker 覆盖问题，
   不是守卫问题，需另线（K3 类知识补）处理，本卡不把它算进 C3 收益。
4. **`k9_ocs_increment` / `face_increment` 也是「增量库」却被当政企在位者**：现行 `_production_lib_keys`
   把白名单激活的增量库计入在位者（W5e-1 之后仍如此）。这是否符合设计意图，请 PI 一并裁定
   （本卡只指出它们在 A4 抬线 5+5 簇，在 28 卷抬线 32+11 簇）。
