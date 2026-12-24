口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 03 · `epithelial cell` 剩余叶语义改名提案（下一语义版本才实施）

- 卡：`t_10e03e68`；日期 2026-12-23
- 依据：REVIEWER_LLM 12-23 §2.5（「将剩余 `epithelial cell` 的显示名改为反映 Limbus 来源的名称 —— 建议在下一
  语义版本中实施」；并警告「是否能直接规范映射为特定的 limbal epithelial CL 类型，还需看实际组成，
  不能仅凭 `Limbus_*` 前缀认定」）
- **性质：提案（只出建议与依据，不改树、不改显示名、不改生产）。** CN-v4 仍是开发候选归档件。
- 数据来源：`tables/T02_EPITHELIAL_RESIDUAL_COMPOSITION.tsv`、`work/epithelial_composition.json`
  （由 `scripts/11_epithelial_composition.py` 从 `cn_ref_v4.h5ad` obs 与 D002 obs 只读复算）

---

## 1. 实际组成（不是看前缀，是逐作者标签数出来的）

`epithelial cell` 叶的判定式（`01_build_cn_v4.py` §2）：
`cell_type == 'epithelial cell'` **且** `author_cell_type ∉ {Corneal_superficial_TDC, Corneal_suprabasal_PMC, Corneal_basal_lTAC}`。

**参考件抽样（`cn_ref_v4.h5ad`，n=1,500，20 donors，3 studies）**

| 作者标签（D002 `obs.author_cell_type`） | n | 占该叶 |
|---|---:|---:|
| `Limbus_basal_LSC/LPC` | 618 | 41.2% |
| `Limbus_suprabasal_eTAC_ConjFate` | 568 | 37.9% |
| `Limbus_superficial_TDC_like` | 238 | 15.9% |
| `Limbus_suprabasal_eTAC_CorFate` | 76 | 5.1% |

**dev-20 池总体（同一 donor 抽样，残差 31,872 细胞 = 该池 97,295 个 `epithelial cell` 的 32.8%；20 donors）**

| 作者标签 | n | 占残差 |
|---|---:|---:|
| `Limbus_basal_LSC/LPC` | 14,171 | 44.5% |
| `Limbus_suprabasal_eTAC_ConjFate` | 11,076 | 34.8% |
| `Limbus_superficial_TDC_like` | 4,896 | 15.4% |
| `Limbus_suprabasal_eTAC_CorFate` | 1,729 | 5.4% |

**来源侧**（抽样）：study = `chen_limbus` 1,173 / `chen_cornea` 164 / `chen_pub_GSE153515` 163；
tissue = `corneo-scleral junction` 1,173 / `cornea` 164 / `tunica fibrosa of eyeball` 163
（池总体：chen_limbus 24,710 / chen_pub_GSE153515 3,570 / chen_cornea 3,551 / chen_sclera 41）。

⇒ **四条作者标签全部带 `Limbus_` 前缀，且覆盖基底（LSC/LPC）、基底上（eTAC，两个命运方向）与表层
（TDC-like）三个层次** —— 这就是「角膜缘上皮（limbal epithelium）参照组」而不是「泛上皮细胞」的
实测依据（不是仅凭前缀；判定式里残差集合正好等于这四条作者标签的并集，逐条计数如上）。

补充两点避免误读：
- **不是结膜上皮**。结膜上皮在 CN-v4 是另一个叶（`CNV4:L07 conjunctival epithelial cell`，作者标签
  `Conj_basal/Conj_suprabasal/Conj_superficial`），与本叶不重叠。本叶里的 `Limbus_suprabasal_eTAC_ConjFate`
  是**角膜缘基底上层、带结膜方向命运**的早期瞬时扩增细胞（作者标签原文），不等于结膜上皮。
- **不是纯基底干细胞**。基底 LSC/LPC 只占 44.5%（池）/ 41.2%（抽样）；基底上层 eTAC 合计 40.2%（池）/
  43.0%（抽样）；表层 15.4% / 15.9%。

---

## 2. 能不能规范映射到某个 limbal CL 类型？——不能整叶映射

冻结本体（`cl-base.obo` sha `c6274fb6…` 3,540 Term；`cl.obo` sha `7e19b4ae…` 18,914 Term，两套结论一致）里：

| 候选 CL 条目 | 名称 | 覆盖本叶哪部分 | 判断 |
|---|---|---|---|
| `CL:4033093` | limbal epithelial stem cell of cornea | 只覆盖**基底 LSC/LPC**（44.5% 池 / 41.2% 抽样），且该条目语义是 stem cell，LPC（progenitor）只部分相符 | **不足**：把 4 类混合叶整体映上去 = 把基底上层/表层错归为干细胞 |
| `CL:1000432` | conjunctival epithelial cell | 只部分对应 `Limbus_suprabasal_eTAC_ConjFate`（34.8%） | 不覆盖（且结膜上皮另有 CNV4:L07） |
| `CL:0000575` | corneal epithelial cell | 只部分对应 `Limbus_suprabasal_eTAC_CorFate`（5.4%） | 不覆盖 |
| `CL:0000066` | epithelial cell | 内容上 4 类都是上皮；**但 CL 的 is_a 图里 `CL:4033093` 不经 `CL:0000066`**（其链为 `CL:4033093 → CL:0000036 epithelial fate stem cell → CL:0000255 → CL:0000000`，实测） | 只能作为**内容上的粗投影**，不是 is_a 支持的最具体类型 |
| `CL:0000036` | epithelial fate stem cell | 只覆盖基底部分 | 不覆盖 |

**最具体共同祖先（is_a 实测，三候选 `CL:4033093` / `CL:1000432` / `CL:0000575`）= `CL:0000255` eukaryotic cell**
（两套 OBO 同值）——也就是说在 CL 里这三个"具体"条目连"上皮细胞"都不共享为祖先，只有 eukaryotic cell。

**结论（建议，待审定者定稿）**：
1. 改名后这一叶在 R3 v1.0 下应记为 **`mapping_relation=unresolved`、`cl_anchor=null`**（fail-closed：
   没有任何单一规范类型覆盖这个四段混合组；每个具体候选都只能覆盖其中一段）。
2. 若报告层需要一个粗锚点，只能用 `cl_anchor=CL:0000066` + `mapping_relation=local_subtype_projects_to_canonical`，
   并在 `qualifiers` / `mapping_evidence.note` 写明：**内容判断、非 is_a 支持**（CL:4033093 不在
   CL:0000066 之下），且报告措辞只能是「投影至泛上皮类型后一致」。
   —— 推荐 1（unresolved）；2 作为并列选项交审定者，不在本提案里替审定者定。
3. 若未来真要拿 CL 锚点区分层次，只能在**下一阶段建树**时把该叶拆成子叶分别锚定（基底 LSC/LPC →
   CL:4033093 部分；CorFate eTAC → CL:0000575 候选；ConjFate eTAC → 待定；表层 TDC-like → 仍无条目）。
   这属于架构实验，**本月不做**（REVIEWER_LLM §5.5：剩余三周不再改树）。

---

## 3. 改名提案

| 项 | 提案 |
|---|---|
| **主提案显示名** | `Limbal epithelial reference group` |
| 备选 1（带组成） | `Limbal epithelial reference group (LSC/LPC + eTAC + TDC-like)` |
| 备选 2（更直白的局部描述） | `Limbal epithelial residual group (all Limbus_* labels)` |
| **不建议** | 改成任何 CL 同名（如 `epithelial cell` / `corneal epithelial cell` / `limbal epithelial stem cell`）；为通过名称解析器挑近似名 |
| `local_leaf_id`（不变） | `CNV4:L12`（稳定 id；改名不改 id，见 R3 契约字段 1） |
| 别名 | `legacy_display_names: ["epithelial cell"]`（R1/R2 映射件与旧报告按旧名可追溯） |
| 实施时机 | **下一语义版本**（不在 CN-v4 归档件上直接改名；本卡不改） |
| 副作用预警 | ① 现 R1 名字解析给这一叶 CL:0000066，是因为旧名逐字等于 CL 首选名——改名后 R1 会变成 0 命中 → unresolved，**旧读数与新读数不可直接相加**；② 分类器输出标签会变，历史逐簇表需按 `local_leaf_id` 对齐而非按字符串 join |

**落地检查单（下一版本执行者用；本卡不做）**
1. 冻结新名 + `local_leaf_id`，写进树的 display 层（不改叶定义、不改细胞、不改训练）；
2. 新建 `[TREE]__semantic_projection_v1.x.json`（R3 契约九字段），本行 `display_name` 用新名、
   `legacy_display_names=["epithelial cell"]`；
3. 重跑 R1 名字解析并**并列**登记新旧两版读数（不可跨版本相加）；
4. 全臂按同一映射件重算（R3-4）；
5. 旧名在报告里只作为历史别名出现一次，正式表用新名。

---

## 4. 本卡对这一叶做了什么 / 没做什么

- 做了：把 4 条作者标签、抽样与池两层计数、study/tissue 分布、CL 候选覆盖与 is_a 链、LCA 全部只读
  复算并落表（`tables/T02_…tsv`、`tables/T03_LIMBAL_CL_ANCHOR_CANDIDATES.tsv`、`work/epithelial_composition.json`）。
- 没做：改名、重新锚定、重训、改 `TREE_REGISTRY.*`、改归档已冻 117 件。
