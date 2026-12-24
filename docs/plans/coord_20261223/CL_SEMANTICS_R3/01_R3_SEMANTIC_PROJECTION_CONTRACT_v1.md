口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 01 · R3 语义投影契约 v1.0（设计稿）

- 卡：`t_10e03e68`【KB-CL-SEMANTICS-R3】（AGENT_ROLE，2026-12-23）
- 依据：gpt-6.3-REVIEWER_LLM 12-23 回执 `OUT_CNV4_RULING_20261223.md` §2.4（九字段 + 六条规则 + 三栏）与 §2.5（叶名裁决）；
  `BRIEF_KB_CL_SEMANTICS_R3_20261223.md`
- **性质：设计稿（DESIGN ONLY）。不是已生效映射件；不得据此对任何卷打分、不得据此改树/改生产/改
  `TREE_REGISTRY.*`/改 `kb/`/登记 ALT。** 落地必须另开卡，经独立审定（见 `04_INDEPENDENT_ADJUDICATION_PLAN_v0.1.md`）后才成立。
- 机器可读版：`01b_R3_CONTRACT_SCHEMA_v1.json`（字段、受控词表、三栏公式、禁用措辞）

---

## 0. 一句话

把「参考叶的局部身份」与「CL 规范类型」**解耦**：每个局部叶写一张带证据的语义卡片（九字段），
规则先定、盲审定稿、全臂同尺、先锁后开卷；CL 表示只是这张卡片的一个**投影**，不是叶定义本身。

当前 CN-v4 的问题不是「映射给宽了或给严了」，而是**映射从来没有被审过**：R1 是名字解析程序的副产品
（3 个新叶在 CL 词表 0 命中 → unresolved），R2 是开发期事后回退（3 新叶 → CL:0000575）。两者都不能
承担验证性结论——同一批预测换读法，28 卷宽口径净差 24,237 细胞（≈1.60 pp，约 R2 净收益 3 倍），
方向会翻转（REVIEWER_LLM §2.1）。所以下一版要的是一份**可推广的语义政策**，不是第三个能保住分数的读法。

---

## 1. 适用范围与绑定

| 项 | 约定 |
|---|---|
| 契约绑定对象 | `tree_version`（如 CN-v4）+ `cl_version`（冻结本体文件 sha）+ 评分代码 sha |
| 行粒度 | 每个 `local_leaf_id` 一行；该树全部叶都在（CN-v4 = 22 行），缺一行即契约未完成 |
| 适用臂 | KB 默认注释器 / 参考树臂（CN-v2、CN-v4）/ 简单 marker 重叠基线 / 外部卷真值 —— **同一份文件、同一 sha** |
| 不跨树复用 | CN-v4 的契约不自动套到 CN-v2 或未来树；跨树必须各自审定（可引用同一政策文本） |
| 与评测 8 元组接口 | 本契约的 `mapping_id` + 文件 sha 写进 `EVAL_VERSION_MATRIX` 的 `predicted_label_mapping_version`（见 `../EVALCALIB/01_EVAL_VERSION_MATRIX_SCHEMA_v1.json`） |

---

## 2. 九字段（照 REVIEWER_LLM §2.4）

| # | 字段 | 类型 | 必填 | 写什么 | 常见错用（禁） |
|---|---|---|---|---|---|
| 1 | `local_leaf_id` | string | ✔ | 稳定、与显示名无关的局部标识；改显示名不改 id。本契约 v1.0 的 22 叶分配 = `CNV4:L01..L22`（见 `tables/T01_BLIND_LEAF_DOSSIER_22LEAVES.tsv`） | 用显示名当 id；改名后重排 id |
| 2 | `display_name` | string | ✔ | 用户可读名；改名 = 语义版本变更，保留 `legacy_display_names` | 为通过名称解析器改成 CL 同名 |
| 3 | `source_author_labels` | array | ✔ | 作者标签来源与组成条件：`{label, n, frac, source_layer}` | 只写一个标签了事；把来源说成"聚类号" |
| 4 | `leaf_definition` | string | ✔ | 实际包含哪些细胞：判定式 + n_cells + n_donors + n_studies，须可独立复算 | 写宽泛描述（"角膜上皮各层"） |
| 5 | `cl_version` | object | ✔ | `{release, file, sha256, n_terms}`；本库内部有两套（`cl.obo` 18,914 Term / `cl-base.obo` 3,540 Term），**必须写清用哪套**并记另一套交叉核对结论 | 只写 "CL 2026-06-08" 不给 sha |
| 6 | `cl_anchor` | CL 号 / null | ✔ | 经审定的规范类型；null ⇔ `mapping_relation=unresolved`；非空值必须在冻结文件里可解析且非 obsolete | 选一个能得分的号；用数字前缀凑 |
| 7 | `mapping_relation` | enum | ✔ | `exact` / `local_subtype_projects_to_canonical` / `unresolved`（受控词表，见表 §3） | 自造第四值；把投影写成等价 |
| 8 | `qualifiers` | object | ✔ | 层次 / 状态 / 解剖位置等附加属性（无值写 null，不省略键） | 写任何打分相关词 |
| 9 | `mapping_evidence` | object | ✔ | `{basis, is_a_path, adjudication_record_id, note}`；basis 含 OBO 版本+sha+匹配类型；`adjudication_record_id` 记审定票号 | 空 evidence；unresolved 不写"查过什么" |

示例（**候选值，不是已审定结论**）：

```json
{
 "local_leaf_id": "CNV4:L12",
 "display_name": "epithelial cell",
 "source_author_labels": [
  {"label": "Limbus_basal_LSC/LPC", "n": 14171, "frac": 0.445, "source_layer": "D002.obs.author_cell_type"},
  {"label": "Limbus_suprabasal_eTAC_ConjFate", "n": 11076, "frac": 0.348, "source_layer": "D002.obs.author_cell_type"},
  {"label": "Limbus_superficial_TDC_like", "n": 4896, "frac": 0.154, "source_layer": "D002.obs.author_cell_type"},
  {"label": "Limbus_suprabasal_eTAC_CorFate", "n": 1729, "frac": 0.054, "source_layer": "D002.obs.author_cell_type"}
 ],
 "leaf_definition": "cell_type=='epithelial cell' AND author_cell_type NOT IN (Corneal_superficial_TDC, Corneal_suprabasal_PMC, Corneal_basal_lTAC)；ref n=1500 sampled / 31872 dev-20 pool；20 donors / 3 studies",
 "cl_version": {"release": "releases/2026-06-08", "file": "/mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/bundle/stage/ontology/cl-base.obo", "sha256": "c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7", "n_terms": 3540},
 "cl_anchor": null,
 "mapping_relation": "unresolved",
 "qualifiers": {"layer": "mixed (basal + suprabasal + superficial)", "state": "mixed (stem/progenitor + transit-amplifying + superficial)", "anatomy": "corneal limbus / corneo-scleral junction (+ cornea / tunica fibrosa samples)"},
 "mapping_evidence": {"basis": "4 个作者标签名与叶名在两套冻结 OBO 均 0 命中；唯一 limbal 专用条目 CL:4033093 只覆盖基底 LSC/LPC（44.5%），其 is_a 链为 CL:4033093→CL:0000036→CL:0000255，不经 CL:0000066", "is_a_path": null, "adjudication_record_id": "RV-?-12", "note": "unresolved 不等于该生物学类型不存在；也不等于模型判断必错"}
}
```

---

## 3. 六条规则（照抄 REVIEWER_LLM §2.4，并操作化到可机械检查）

| 规则 | 原文 | 操作化（写进 SOP 的动作） | 机械检查点 |
|---|---|---|---|
| **R3-1** | 先根据作者标签定义与细胞来源确定局部概念，而不是先看预测能否得分 | ① 先填字段 3/4（组成 + 判定式）并冻结；② 审定阶段包内不含任何卷得分/簇命中 | 盲评包 grep 得分列 = 0 命中；包 sha 先记后开 |
| **R3-2** | 寻找冻结 CL 中最具体、且有充分依据支持的规范类型 | 候选必须：非 obsolete；依据是首选名 / EXACT 同义 / 定义文本的明确说明；不得凭名称相似、数字前缀、共享祖先 | 每条非空 `cl_anchor` 在冻结 OBO 可解析 + `basis` 非空 |
| **R3-3** | 若只有共同父类型能够得到支持，允许投影，但保留投影关系，不伪装等价 | 此时写 `cl_anchor=共同父类型` + `mapping_relation=local_subtype_projects_to_canonical`；报告措辞只能是「投影至规范 CL 类型后一致」 | 投影行在报告里单列；grep 禁用措辞（见 01b `forbidden_phrasings`） |
| **R3-4** | 对全部预测臂、参考树及真值标签应用一致映射政策，不只特许三个新叶 | 一份文件 + 一个 sha 覆盖全部臂与真值侧；**禁止 per-arm / per-leaf 例外**；任何改动 = 版本升 + 全臂重算 + 旧件标 superseded | 评分脚本读入的映射件 sha == meta 记录的 sha（逐卷断言） |
| **R3-5** | 映射审定者尽可能不接触各卷得分与正确性变化；无法审定的继续 fail-closed | 独立盲评 + 分歧第三人；证据不足 ⇒ `unresolved`（cl_anchor null），不得"挑一个像的号" | 审定票数 == 22；0 行 pending；unresolved 行 cl_anchor 必为 null |
| **R3-6** | 在新外部研究开卷前锁定映射文件及评分代码 | 开卷前把 mapping_id + 文件 sha + 评分脚本 sha 写入 eval 版本登记；开卷后改 = 新版本 + 全臂重算 + 旧版失效 | 开卷时间戳 > 锁定时间戳；sha 一致 |

**关于"不设更严门"（口径令）**：本契约只定义语义与记录格式，**不设任何统计通过线**（如 κ、投影率上限、
一致率下限）；三栏读数只报数、只披露，不判阳性/阴性。

---

## 4. `mapping_relation` 受控词表（三个值，照 REVIEWER_LLM §2.4）

| 值 | 含义 | cl_anchor | 报告措辞 |
|---|---|---|---|
| `exact` | 局部叶概念与规范类型是同一概念 | 非空 | 一致（exact） |
| `local_subtype_projects_to_canonical` | 局部叶是规范类型的更细分类，或只能支撑到共同父类型 | 非空 | **投影一致**（不得写"精确一致/已验证"） |
| `unresolved` | 冻结 CL 下无证据充分的规范类型（fail-closed） | 必为 null | 未解决（计入分母；解释为"未解决"而非"错误类型"） |

**与 EVALCALIB 原子关系（6 类）是两层，禁止混用**：
- `mapping_relation` = **叶→CL 的语义关系**（本契约，审的是映射）；
- 原子关系 `exact / predicted_ancestor / predicted_descendant / incompatible_branch / abstain / unmappable`
  = **预测 CL vs 真值 CL 的比较结果**（`../EVALCALIB/02_ATOMIC_RELATION_TAXONOMY_v1.json`）。
- 衔接规则：`mapping_relation=unresolved` 的叶在评分里落 `unmappable(side=pred)`；`local_subtype_projects_to_canonical`
  的叶即使原子关系判 `exact`，在栏 A 里也要标"投影"，在栏 B 里不得算作"局部叶精确一致"。
- **禁止**把两层的计数相加或互相替代。

---

## 5. 全臂一致政策（R3-4 的落地写法）

1. 一份 `CN-v4__semantic_projection_v1.0.json` 是唯一权威映射源；KB/基线（标签名侧）、树臂、真值侧
   都通过它（或它登记的对应件）转 CL，**不得**为某一臂单开例外。
2. 三个新叶不享有任何特殊待遇：它们与其余 19 叶走同一套字段、同一批审定者、同一 fail-closed 规则
   （REVIEWER_LLM：若审定后三叶都投影到 CL:0000575 也完全可以接受）。
3. 变更控制：任何一行改动 ⇒ `v1.0 → v1.1`，全臂重算，旧件在 meta 里标 `superseded_by`；不允许
   "只对 CN-v4 改一行、其它臂沿用旧件"。
4. 现有 R1/R2 两种读法**留作历史对照**，不删、不混入 v1.0（见 §7）。

---

## 6. 分开报三栏（照 REVIEWER_LLM §2.4 末段）

### 栏 A · 规范 CL 类型一致性（canonical-level concordance）
- 用 `cl_anchor` 与真值 CL；按 EVALCALIB 原子关系六类出表；分母策略写进 8 元组（abstain/unmappable 是否留分母）。
- 由 `local_subtype_projects_to_canonical` 产生的 `exact` 必须单列、措辞为「投影至规范 CL 类型后一致」。
- 不得把栏 A 的数字写成「局部参考叶获得精确生物学验证」。

### 栏 B · 局部叶（细分状态）一致性
- **仅当真值确实提供该粒度时**（作者标签达到叶级粒度，且粒度在开卷前声明）才计算；
- 真值没有该粒度 ⇒ 写 `not_evaluable (truth lacks leaf granularity)`，**不得写 0**，也不得拿栏 A 顶替；
- 分母与单位（簇级/细胞级）单列。

### 栏 C · 映射覆盖率 / 投影率 / unresolved 率
- 叶级：coverage = 非空 cl_anchor 叶数 / 22；projection_rate = `local_subtype_projects_to_canonical` 叶数 / 22；
  unresolved_rate = `unresolved` 叶数 / 22；
- 细胞加权（权重 = 冻结树参考细胞数）：三项同式，**与叶级分开列**；
  （当前 CN-v4 在 R1 下是叶级 19/3/0，但那是 R1 的程序读数，不是本契约 v1.0 的审定结果——本契约落地后按审定表重报）
- 口径令：**只报数，不设通过线**；披露句写清"本栏描述映射件本身，不作任何优劣判定"。

---

## 7. R1 / R2 在本契约下的定位（不许混同）

| 读法 | 是什么 | 在 R3 下算什么 | 能用它说什么 |
|---|---|---|---|
| **R1**（`…/R1_R2_MAPS_20261223/CN-v4__leaf_to_cl.R1_namemap.json`） | 沿用 CN-v2 建法的**名称解析程序**输出：19 叶唯一命中、3 新叶 0 命中 → unresolved | **不是**审定映射；只是程序可比性读数（R3 下 3 行的 `mapping_relation` 与它巧合地同为 unresolved，但 evidence 完全不同） | 只能写「与旧评测程序可比」 |
| **R2**（`…/R2_concept_fallback.json`） | 三新叶 → CL:0000575 的**开发期 post-hoc 概念回退** | `local_subtype_projects_to_canonical` 的**候选**，且未审定；不得预支审定结论 | 只能写「明确标注 post-hoc 的概念投影敏感性」 |
| **R3 v1.0**（本契约落地后的文件） | 独立盲审后的显式语义投影 | 唯一可用于对外正式读数的映射件 | 按三栏 + 原子关系报告 |

REVIEWER_LLM 红线（逐条保留）：当前**不能**选 R1 或 R2 任一个作为「CN-v4 已被独立验证优于 CN-v2」的主证据；
冻结主结果仍是 CN-v2 原表。

---

## 8. 版本化与先锁后开卷

- 文件命名：`[TREE_ID]__semantic_projection_v[MAJOR].[MINOR].json`，同名 `.meta.json` 记
  `{mapping_id, tree_version, tree_artifact_sha256, cl_version, sha256_of_mapping_file, generation_script_sha256,
  adjudication_plan_sha256, adjudicator_count, agreement_counts, unresolved_count, supersedes, locked, locked_at}`。
- MANIFEST 用 `sha256sum -c` 可验（两空格格式、排除自身）；清单在全部交付件写完后再出（防自哈希/运行期件自毁）。
- **先锁后开卷（R3-6）**：新外部卷开卷前，`mapping_id` + 文件 sha + 评分脚本 sha 写进
  `EVAL_VERSION_MATRIX` 的 `predicted_label_mapping_version` 与 eval_id 登记；开卷后任何改动 ⇒ 版本升 + 全臂重算。
- 版本无效条件：`cl_version` 的 OBO sha 变化（本体升级）⇒ 本件显示 `stale_cl_version`，须重审。

---

## 9. 已知未解（登记，不掩盖）

1. **三新叶**（`Corneal_superficial_TDC` / `Corneal_suprabasal_PMC` / `Corneal_basal_lTAC`）：冻结 CL 词表
   0 命中（两套 OBO 同结论）；是否落 `CL:0000575` 投影，**须审定**，本件不预判。
2. **`epithelial cell` 剩余叶**（CNV4:L12）：名实不符（名字给 CL:0000066，内容是 Limbus_* 余集）——
   改名提案见 `03_EPITHELIAL_CELL_RENAME_PROPOSAL.md`；其规范锚点在本契约下也**须审定**。
3. **冻结 OBO 的本体缺口**：CL:4033093（limbal epithelial stem cell of cornea）的 `is_a` 链是
   `CL:4033093 → CL:0000036 → CL:0000255 → CL:0000000`，**不经 CL:0000066**；因此"这些细胞都是上皮细胞"
   这一内容判断在 CL 的 is_a 图上并没有得到表达。审定者不得用"共享祖先 = CL:0000066"来推锚点。
4. 本契约只覆盖**叶→CL 映射**，不覆盖三件其它语义缺口（严/宽关系定义统一、is_a 跳数敏感性、逐卷配对
   归因）——那三件在 `../EVALCALIB/`（t_711dffd2）已另案处理。

---

## 10. 边界：本卡没做什么

- 没有生成 `CN-v4__semantic_projection_v1.0.json`（只出设计 + 审定方案；落地另开卡）。
- 没有改生产/`TREE_REGISTRY.*`/`kb/`/归档已冻 117 件；没有给任何外部卷打分。
- 没有对三新叶或 L12 的锚点下结论（那是审定者的活，不是建卡者的活）。
