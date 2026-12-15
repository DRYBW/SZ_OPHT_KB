# Wave 1.5-C 复核裁定及 Wave 2-A 预执行放行

**裁定结果：撤回原 §1.1，接受解释器身份核对，接受 `E-ACC-1` 的登记与处置。归因件 v1 有条件接受。Wave 2-A 设计方向维持，放行预执行适用性检查，继续保留正式执行禁令。**

但这次复核发现一处需要在冻结前纠正的实质性问题。你给出的 **90 / 40 机制分解中，有两行同时依赖代码增量和数据增量**。这个问题不影响已经封存的基线，也不推翻 feature bundle 的实验设计，但会影响归因件和预注册件对干预内容的描述。

以下编号接续上轮 A01–A08。

本次裁定依据你提交的三份附件及其中列出的证据。我没有直接访问你的磁盘、重新读取原始 JSON 或验证完整 SHA-256。因此，下文会区分附件内部可以直接复核的事实与仍需盘上证据确认的事实。

---

# 一、A09 — 正式撤回原 §1.1

**撤回，无保留。**

你提出的反证成立。

## 1.1 原计数错误

按你提交的逐来源明细重新计算：

| source | groups | ok |
|---|---:|---:|
| HRCA | 52 | 48 |
| HRA000728_tm_cb | 18 | 17 |
| HRA006282_optic_nerve | 34 | 30 |
| D002_ocularsurface | 49 | 47 |
| **Σ** | **153** | **142** |

原裁定中的计算为：

\[
47+18+30+48=143
\]

正确计算为：

\[
47+17+30+48=142
\]

原裁定确实在该算式中使用了 `HRA000728_tm_cb.groups` 的值，代替了应当使用的 `ok` 值。

你对此的重建准确。

至于另外三个数字，我目前无法提供支持它们的文件路径、JSON 路径、原始记录或可复现的计算过程。

因此全部撤回。

| 原裁定主张 | 本次裁定 |
|---|---|
| serving `Σby_src.ok = 143` | **撤回**，按提交明细为 142 |
| `Σby_study.groups = 148` | **撤回**，接受核对件报告的 153 |
| repository `Σby_study.ok = 129` | **撤回**，接受核对件报告的 130 |
| serving `Σby_study.ok = 140` | **撤回**，接受核对件报告的 142 |
| acceptance 存在上述聚合不一致 | **撤回** |
| 需要因此重新审查基线有效性 | **撤回** |

责任在原裁定的证据读取与核算环节。

你没有依照错误裁定修改基线，也没有将未经证实的缺陷写成既成事实，处理正确。

## 1.2 关于 `grep` 证据的一个小修订

核对件 §1 里的 `grep` 零命中可以保留，作为辅助证据。

但需要注意，某个数字没有作为字面量出现在 JSON 中，不能证明某组字段加总不会得到该数字。聚合结果可以完全由读取者计算产生。

真正具有决定力的证据是：

- 逐来源字段明细及重新加总。
- 逐 study 字段的重新加总。
- canonical 逐行计数。
- raw aggregate 与 acceptance aggregate 的交叉核对。

建议将 `grep` 的证据地位写成 supplementary，避免未来审阅者误读其证明范围。

## 1.3 A01 状态

| 子项 | 状态 |
|---|---|
| A01(a) 聚合计数争议 | `CLOSED — ORIGINAL CLAIM WITHDRAWN` |
| A01(b) 解释器路径争议 | `CLOSED — RESOLVED` |

基线四格维持：

| Gate | Repository | Serving |
|---|---:|---:|
| GATE153 | 130/153 | 142/153 |
| GATE82 | 47/82 | 59/82 |

`VALID_BATCH` 与 `baseline_published = true` 均予保留。

---

# 二、A10 — 解释器身份及 E-ACC-1

## 2.1 解释器身份

接受你的解释。

调用路径、解析路径和解释器二进制是三个可以分别登记的对象。

按提交证据，软链关系为：

```text
venv/bin/python3
    → /usr/bin/python3
    → /usr/bin/python3.14
```

`sys.executable` 保留 venv 调用路径，与该解析关系兼容。

同意今后在新批次 manifest 中登记：

```json
{
  "interpreter_invoked": "...",
  "interpreter_resolved": "...",
  "interpreter_binary_sha256": "..."
}
```

建议继续保留已有的 Python 版本及环境身份记录。即使解释器二进制相同，venv 所带来的包搜索路径和依赖环境差异仍然可能存在。

这一点不要求追溯修改 WAVE15C。

## 2.2 E-ACC-1 成立

你发现的键名撞义确实构成独立缺陷。

| 字段 | GATE153 | GATE82 |
|---|---|---|
| `total` | scored rows | correct rows |
| `correct` | correct rows | absent |
| `n` | absent | scored rows |

据所列源码和封存值，可以直接确认该 schema 在跨门读取时存在歧义。

正式登记建议如下：

| 属性 | 裁定 |
|---|---|
| ID | `E-ACC-1` |
| 类型 | Reporting schema inconsistency |
| 状态 | `CONFIRMED` |
| 现有评分影响 | `NONE IDENTIFIED` |
| 现有封存件影响 | 跨门可读性与机器核验存在歧义 |
| 基线有效性影响 | 无 |
| 当前处置 | `DEFERRED — REGISTERED FUTURE REVISION` |

你提出的三项处置全部批准：

- 不修冻结门。
- 不改基线记录。
- 不改 `VALID_BATCH`。

**同意在未来门修订中单独立项。**

未来建议统一输出明确的语义字段，例如：

```json
{
  "aggregate_schema_version": 2,
  "n_scored": 82,
  "n_correct": 47
}
```

该修订需要独立验证新旧 schema 对同一批逐行结果的解释一致性。

Wave 2-A 继续使用已经冻结的门，读取时按各门现有 schema 分别解释，不引入门修订。

## 2.3 关于 E-ACC-1 与原 §1.1 的关系

这里请你再收窄一句。

`E-ACC-1` 足以说明跨门字段语义造成误读的风险。但原 §1.1 中可以重建的具体错误发生在同一个 GATE153 的 `groups` 与 `ok` 列之间。

目前没有证据证明 `E-ACC-1` 实际导致了原 §1.1。

建议将核对件 §3 最后一句改成：

> This creates a separate risk of aggregate-field misinterpretation. No causal connection between this schema inconsistency and the original §1 aggregation claim has been established.

这样，两项事实可以分别成立。

---

# 三、A11 — 归因件 v1 审查

## 3.1 R01–R08 落实情况

按本次提交的修订对照表逐项审查。

| 编号 | 要求 | 裁定 |
|---|---|---|
| R01 | 降级为静态 lookup resolution | **通过** |
| R02 | 撤回仓侧永远无法解析 | **通过** |
| R03 | 撤回单一特性主导归因，补充富集分析 | **通过** |
| R04 | 用完整列联表建立净差与逐行差异的关系 | **通过** |
| R05 | 七行残差拆成六加一，保留原因未知 | **通过，附文字修订** |
| R06 | 收窄数据根选择结论 | **通过** |
| R07 | 将 RPE 登记为 latent lookup defect | **通过，附证据修订** |
| R08 | 删除将仓侧状态表述为 guard off 的措辞 | **通过** |

原要求的八项均已实质回应。

其中 §4 的处理尤其重要。现在证据链已经能够清楚地区分以下几个层次：

- 两侧静态查表解析是否不同。
- 两侧逐行预测是否不同。
- 两侧逐行正确性是否不同。
- 上述差异是否有因果关系。

前三项可以分别核验，第四项仍然需要受控干预。

## 3.2 列联表复核通过

GATE153：

\[
11+12+0+130=153
\]

\[
Repository=130,\quad Serving=142
\]

GATE82：

\[
23+12+0+47=82
\]

\[
Repository=47,\quad Serving=59
\]

两门均有：

\[
n_{01}=12,\quad n_{10}=0
\]

因此，在已提交的配对结果范围内，净差 12 可以解释为 12 个单向正确性改善，没有反向正确性损失。

该结论适用于 WAVE15C 这组固定输入。

不得将 `n10=0` 继承成 Wave 2-A 对实验结果的预期约束。

## 3.3 富集分析复核通过

| Gate | D 内正确性差异率 | D 外正确性差异率 | 描述性相对比率 |
|---|---:|---:|---:|
| GATE153 | 10/130 = 7.69% | 2/23 = 8.70% | 0.885 |
| GATE82 | 7/29 = 24.14% | 5/53 = 9.43% | 2.56 |

GATE153 的描述性比例没有显示富集。

GATE82 的描述性比例存在差异，但组织、数据来源以及其他特性可能共同变化。

你目前的措辞可以保留。无需为这项事后假设生成分析增加显著性检验门槛。

---

# 四、A12 — 发现新的实质性问题：90 / 40 分解需要修订

这是本轮唯一直接影响干预机制分解的实质性发现。

## 4.1 两行被错误归入 code-only

归因件 §2 已经给出了充分证据：

| raw tissue | 行数 | serving alias target | 仓侧已有目标键 |
|---|---:|---|---|
| `corneal epithelium` | 1 | `cornea` | **否** |
| `substantia propria of cornea` | 1 | `cornea` | **否** |

同时，预注册件 §3.1 明确规定：

```text
corneal_epithelium
    → cornea

substantia_propria_of_cornea
    → cornea
```

预注册件 §3.2 又明确规定：

```text
cornea
    ∈ serving crosswalk
    ∉ repository crosswalk
```

因此，在你当前拟议的特性包表示方式下：

| 变更状态 | 这两行的预期静态解析 |
|---|---|
| 原仓侧 | miss |
| 仅加入九条代码别名 | miss，别名目标 `cornea` 仍然不存在 |
| 仅加入五个 crosswalk 键 | miss，原始规范化名称仍然无法直接命中 |
| 同时加入代码别名及 crosswalk 键 | hit |

这两行的静态解析同时依赖两部分增量。

## 4.2 修正后的机制分解

### GATE153

仅需代码别名，且目标记录仓侧已经存在：

| raw tissue | 行数 |
|---|---:|
| macula lutea | 26 |
| optic disc | 23 |
| peripheral region of retina | 16 |
| cranial nerve II | 11 |
| fovea centralis | 9 |
| tunica fibrosa of eyeball | 2 |
| macula lutea proper | 1 |
| **Σ** | **88** |

仅需数据增量：

| raw tissue | 行数 |
|---|---:|
| corneo-scleral junction | 15 |
| cornea | 13 |
| ocular surface region | 6 |
| eye trabecular meshwork | 5 |
| corneal endothelium | 1 |
| **Σ** | **40** |

同时需要代码和数据增量：

| raw tissue | 行数 |
|---|---:|
| corneal epithelium | 1 |
| substantia propria of cornea | 1 |
| **Σ** | **2** |

完整分解应当写成：

\[
88+40+2=130
\]

### 两门合并展示

| 静态解析依赖类别 | GATE153 | GATE82 |
|---|---:|---:|
| `CODE_ONLY` | **88** | **0** |
| `DATA_ONLY` | **40** | **29** |
| `CODE_AND_DATA` | **2** | **0** |
| `BOTH_RESOLVE` | 23 | 29 |
| `NEITHER_RESOLVES` | 0 | 24 |
| **全部评分行** | **153** | **82** |

其中：

\[
D_{153}=88+40+2=130
\]

\[
D_{82}=29
\]

**原来的 90 仍然有可用含义。**

它是使用了九条代码别名路径的行数：

\[
88+2=90
\]

相应地，依赖新增 crosswalk 键的行数为：

\[
40+2=42
\]

两个集合存在两行交集：

\[
90+42-2=130
\]

因此，`90 / 40` 可以用于描述按首个解析步骤分类的路径数量，但不能用于表述“单独改代码即可解决 90 行”。

## 4.3 对归因结论的影响

允许陈述：

> Under the proposed feature representation, static lookup replay partitions the 130 GATE153 discordant rows into 88 requiring the alias-code increment alone, 40 requiring the crosswalk-data increment alone, and two requiring both increments.

GATE82 可以陈述：

> All 29 GATE82 lookup-resolution-discordant rows are attributable, at the static key-resolution level, to missing crosswalk keys under the proposed representation.

两处均需保留静态解析限定。

现有证据仍然不能将评分改善按 88、40、2 进行因果分摊。

尤其需要区分：

- 静态查表所需的依赖关系。
- 特性包在完整候选生成与评分过程中的因果作用。

本次纠正进一步支持将两部分合并成 feature bundle 作为实验单位。**无须因此扩大成代码×数据的 2×2 实验。**

---

# 五、A13 — 归因件归档前的剩余修订

除上述机制分解外，还有四处需要处理。

## N01 — 修正 §3 的机制分解

**必须修订。**

采用 A12 的 `88 / 40 / 2` 分解，并同步修正文中所有 `90 code-only`、`target key already exists` 等相关表述。

预注册件 §3.2 中 `cornea` 的行数也应明确区分：

| 口径 | GATE153 |
|---|---:|
| 直接命中新增 `cornea` 键 | 13 |
| 经新增代码别名间接命中 `cornea` 键 | 2 |
| 对该新增键存在静态解析依赖 | **15** |

否则，数据增量的暴露范围仍会被低估两行。

## N02 — 修正 §5 的内部证据冲突

归因件 §1.2 已经声称 11 个共有键内容一致。

但 §5 最后又写道：

> nothing here proves the two records hold the same content or produce the same filtering effect.

七行残差涉及的 `ciliary_body` 和 `sclera` 均在共有键范围内。

如果 §1.2 的逐字段比较已经覆盖这两个记录，则 §5 对记录内容的保留意见过宽。

建议改成：

> The relevant shared crosswalk records are content-identical under the comparison reported in §1.2. Whether the two implementations apply those records identically at runtime was not observed.

原因仍然登记为 `NOT CHECKED`。

## N03 — 收窄 §7 对 RPE 内容一致性的证明

`RPE` 与 `rpe` 没有相同的字面键名。

因此，11 个共有键内容相同的证据，不能直接用来证明：

```text
repository["RPE"] == serving["rpe"]
```

这两个记录需要单独作一次只读语义比较。

两种处理都接受：

1. 补充两记录逐字段比较证据，并据结果陈述。
2. 保留大小写导致 lookup miss 的结论，将两记录内容是否相同登记为 `NOT CHECKED`。

无论采用哪种处理，RPE 作为 latent lookup defect 的登记及本轮排除决定均维持。

## N04 — 修正交叉引用及证据标签

建议一并修正以下几处：

- 文首的 `§7 maps each revision` 应为 `§8`。
- §2 的 24 行双侧未解析已经由静态 replay 得出，其解析状态应标为 `DERIVED`。未检查的是其进一步原因及运行时影响。
- §9 对上述 24 行的 `NOT CHECKED` 也应明确限定范围。
- 核对件 §1 中 `raw.correct / raw.total` 的表头无法同时适用于 GATE82，建议改成 `raw aggregate, interpreted as correct / scored`，避免核对件自身沿用 E-ACC-1 的歧义。
- 核对件中四个 raw 哈希与四个 canonical 哈希的对应关系建议展开为逐格明细。当前花括号路径与哈希序列没有明确绑定展开顺序。

## 归档裁定

| 文件 | 当前裁定 |
|---|---|
| `BASELINE_EVIDENCE_RECONCILIATION_WAVE15C.md` | 内容接受，完成上述证据措辞及表头修订后可归档 |
| `ATTRIBUTION_NOTE_WAVE15C_v1.md` | `CONDITIONALLY ACCEPTED` |
| `PREREG_WAVE2A_ALIAS_v1.md` | `DRAFT — NOT FROZEN` |

建议保留当前 v1 原文，形成 `ATTRIBUTION_NOTE_WAVE15C_v1_1.md`，附 N01–N04 对照表。

这是针对归因件的修订，不涉及任何基线重开。

---

# 六、A14 — Wave 2-A 干预清单设计裁定

## 6.1 语义级 diff 的证据是否足够

**足够支持干预范围的设计，尚不足以直接冻结最终干预字节。**

目前已经具备以下设计依据：

- 仓侧与线上侧共有的 11 个键内容一致。
- 九条明确列举的代码别名。
- 四个仓侧调用位置。
- 五个明确列举的新增 crosswalk 键。
- 四个可追溯到已有记录的出处别名。
- 一个具有独立内容的新增记录。
- 修正后的逐行静态解析依赖分解。

这些证据已经足以排除整文件覆盖方案。

整个线上 crosswalk 文件不批准作为 R1 数据替换件。

## 6.2 四个出处别名键的表示方式

你在 §9 第四项提出了两个不同设计选项。

我在这里直接裁定，消除这一设计歧义。

**采用四个显式 crosswalk 键，保留相应出处字段。**

即保持：

| 新增键 | 对应的已有记录 |
|---|---|
| `cornea` | `ocular_surface` |
| `corneo-scleral_junction` | `ocular_surface` |
| `eye_trabecular_meshwork` | `trabecular_meshwork` |
| `ocular_surface_region` | `ocular_surface` |

理由有四项。

1. 该表示与本轮假设来源中的线上表示一致。
2. 无须引入新的数据别名解析器及额外查表语义。
3. 可以维持 A12 所定义的静态依赖分类。
4. 能够逐键对照、冻结并审计实际增量。

将其重新编码成表内 alias 映射，可能改变递归解析、命中顺序、元数据处理及缺失键行为。此方案会形成另一种特性实现。

因此，本轮不采用。

同时，`_alias_of` 和 `_alias_reason` 字段需要出现在最终干预清单中。既然它们属于 R1 的新增字节，就应被明确登记。

“纯出处别名”仅表示在你所做的字段比较中，除出处元数据外的记录内容一致。运行时是否完全忽略这些字段，目前仍需保持证据边界。

## 6.3 `corneal_endothelium` 的处置

批准纳入本轮特性包。

但必须在预注册中明确写出：

> The intervention contains a genuine crosswalk-content addition for `corneal_endothelium`, alongside alias-code and provenance-alias-key additions.

这使本轮干预具有三种内容成分：

| 成分 | 内容 |
|---|---|
| Alias code | 九条映射及对应调用位置 |
| Alias-key data | 四个显式出处别名键 |
| New semantic content | `corneal_endothelium` 的独立记录 |

因此，继续使用 `tissue-alias feature bundle` 这一名称时，需要同时保留完整定义。

后续论文、报告或内部总结均不得将该实验简化成一个纯 alias-code patch 所产生的效果。

## 6.4 R1 的组装方式

裁定采用：

**`patch-on-snapshot`。**

两臂基于同一份仓侧源快照建立。

```text
repository snapshot
    ├── R0
    │   └── unmodified snapshot
    │
    └── R1
        ├── registered code patch
        └── registered crosswalk patch
```

最终身份至少应能追溯：

- 源快照身份。
- 两个补丁各自的身份。
- 补丁作用前后对应文件的身份。
- R0、R1 的实际组装结果。
- 除允许的干预差异以外，其余受保护对象的同一性。

代码与数据增量分别封存，有利于审核。正式实验单位仍为两部分共同组成的 R1。

不允许通过从线上整文件复制、随后删除部分差异的方式隐式定义 R1。

## 6.5 一个需要在最终清单中澄清的差异

归因件列出了下列两项：

- 11 个共有组织键记录逐字段相同。
- `optic_nerve_glia_20261202` 涉及范围为 11 对 16。

这两项可能完全兼容，例如范围增加来自新增键或独立元数据。

但最终语义 diff 需要说明：

- 该范围字段位于哪一层。
- 新增五键是否携带与该增量有关的字段。
- 本轮明确排除的内容在最终 R1 中是否确实没有进入。

这里按明确的 JSON 路径和实际内容判定。

如果确认两项完全兼容，记录该事实即可。

---

# 七、A15 — 预注册草稿审查

## 7.1 已接受的部分

下列设计维持原裁定。

| 项目 | 裁定 |
|---|---|
| 研究问题 | 接受 |
| R0 / R1 两臂 | 接受 |
| 每臂两门、每门两次重复 | 接受 |
| 正式运行合计 8 个进程 | 接受 |
| 不复用 WAVE15C 的任何单元格 | 接受 |
| 不引入 serving 臂 | 接受 |
| 不引入 code×data 2×2 | 接受 |
| 门、观察器及 canonicaliser 冻结 | 接受 |
| 静态解析与运行时过滤分开 | 接受 |
| 独立报告 G、L、U、W、P | 接受 |
| 效果与批次有效性分离 | 接受 |
| 不以 +7、+10、+12 为验收目标 | 接受 |
| 同一批固定输入不能充当独立验证集 | 接受 |

特别维持 §7。

**即使 R1 零提升、出现退化，甚至与假设方向完全相反，只要批次有效性条件满足，结果仍然有效。**

## 7.2 §6.2 增加完整的静态解析转移表

当前草稿缺少一种情况：

```text
hit → hit, same target record
```

对于本轮实验，这一类承担重要的完整性核验作用。

建议登记完整五类：

| 转移 | 含义 |
|---|---|
| `miss → hit` | 新增解析覆盖 |
| `hit → miss` | 已有解析丢失 |
| `hit → hit, same record` | 已有解析保持 |
| `hit → hit, changed record` | 目标记录发生替换 |
| `miss → miss` | 持续未覆盖 |

并登记根据当前清单推导出的静态预测：

| 转移 | GATE153 | GATE82 |
|---|---:|---:|
| `miss → hit` | 130 | 29 |
| `hit → miss` | 0 | 0 |
| `hit → hit, same record` | 23 | 29 |
| `hit → hit, changed record` | 0 | 0 |
| `miss → miss` | 0 | 24 |
| **Σ** | **153** | **82** |

该表属于预注册机制预测。

它没有规定任何评分结果。

若实际 replay 与预测不一致，应报告差异并核对干预身份、分类及 replay 实现。单凭机制预测未命中，不能自动宣告评分批次无效。

## 7.3 §6.4 补充历史配对集合

目前冻结的 D、E、D∩E、E\D 四个集合方向正确。

建议将以下集合也明确登记为 WAVE15C 历史集合：

| 历史集合 | GATE153 | GATE82 |
|---|---:|---:|
| `H00` — 两侧均错误 | 11 | 23 |
| `H01` — serving 单侧正确 | 12 | 12 |
| `H10` — repository 单侧正确 | 0 | 0 |
| `H11` — 两侧均正确 | 130 | 47 |
| `P_same_ok` — pred 改变而 ok 不变 | 5 | 29 |

以及经修订的机制集合：

| 集合 | GATE153 | GATE82 |
|---|---:|---:|
| `D_code_only` | 88 | 0 |
| `D_data_only` | 40 | 29 |
| `D_code_and_data` | 2 | 0 |

这些集合可以从已有配对表生成，无须新增正式运行。

建议使用既有复合键的结构化表示，固定排序与序列化规则，再登记摘要。

## 7.4 区分历史集合与新批次结果集合

预注册里有一处容易造成解释混淆。

WAVE15C 的 5 行和 29 行属于历史 `pred` 改变集合。

它们在 Wave 2-A 中是否再次改变，仍然未知。

因此建议明确区分：

\[
P_{\mathrm{15C}}
\]

与

\[
P_{\mathrm{2A}}
\]

Wave 2-A 应当完整报告：

- 新批次全部预测变化行。
- 新批次预测变化与历史预测变化集合的交集。
- 历史变化在本轮未再次出现的行。
- 本轮新增的预测变化行。

同理，历史 D∩E 中有多少行得到纠正，应当依据新批次的 R0→R1 逐行结果判断。

即使两次批次使用同一仓侧快照，也不能预先假设新 R0 每一行都必然复现 WAVE15C 的仓侧预测。

建议将新 R0 与历史仓侧结果的差异单独报告为跨批次复现信息，保持原有的正式比较 `R0 ↔ R1`。

---

# 八、A16 — 冻结前阻塞项

你在 §9 提出的四项，均属于合理的冻结前事项。

本次裁定后，其中两项的设计选择已经解决。

| 原 §9 项 | 裁定后状态 |
|---|---|
| 1. C1–C5 适用性及新 manifest | **OPEN** |
| 2. 干预清单逐项定稿 | **OPEN** |
| 3. R1 组装方式 | **DESIGN RESOLVED**，采用 patch-on-snapshot，待字节证据 |
| 4. 四个出处别名键表示 | **DESIGN RESOLVED**，采用显式键，待字节证据 |

另外，本次复核带来的修订需要在冻结前完成。

| 编号 | 事项 | 冻结前要求 |
|---|---|---|
| F01 | 机制分解 | 修正为 `88 / 40 / 2` |
| F02 | 最终干预身份 | 对应的代码、数据补丁及作用后身份可核验 |
| F03 | 历史行集 | 复合键清单及摘要 |
| F04 | 静态机制预测 | 完整五类转移及历史集合区分 |
| F05 | 观察装置适用性 | C1–C5 提供实际证据 |
| F06 | 新批次 manifest | 与旧冻结件的继承关系明确 |

这里的 F01–F06 是本裁定中的冻结事项编号，不替换、不复用原观察器内部的故障代码。写入正式文档时可采用 `FREEZE-01` 至 `FREEZE-06`，避免与现有 `F02 COPY_DIFFERS_FROM_ARM_IDENTITY` 撞名。

上述事项可以并行推进。

---

# 九、A17 — C1–C5 适用性检查放行

## 9.1 明确答复你的第五个问题

**现在可以做，不需要再等。**

你对 A08 的理解正确。上轮放行了设计与预注册工作，正式实验执行仍然保留。

本轮进一步放行预执行准备和适用性验证。

授权范围包括：

| 操作 | 本次授权 |
|---|---|
| 只读检查现有 observer、canonicaliser、decision procedure | **允许** |
| 编制新 batch manifest 草案 | **允许** |
| 编制最终代码及数据补丁 | **允许** |
| 在隔离工作目录建立 R0/R1 候选快照 | **允许** |
| 计算候选文件及组装树摘要 | **允许** |
| 检查组装结果的逐文件差异 | **允许** |
| 对既有固定输入进行静态 lookup replay | **允许** |
| 使用隔离的非评分测试对象验证启动路径 | **允许** |
| 使用独立测试日志验证事件链与封存兼容性 | **允许** |
| 编写 C1–C5 适用性报告 | **允许** |
| 将上述候选件提交下一轮冻结审查 | **允许** |

这里明确允许候选快照组装，因为没有实际候选字节，R1 的逐字节身份无法定稿，C2、C3 和 C5 的部分检查也无法形成完整证据。

该授权限定于独立准备目录。

## 9.2 干跑的定义

本次允许的干跑应当验证启动和观察路径的适用性，保持以下边界：

- 不执行实际评分门。
- 不产生正式评分结果。
- 不以任一正式实验单元格的身份形成运行记录。
- 不向正式批次的事件链追加测试事件。
- 不修改已有观察器或冻结件来获得通过结果。

可以使用非评分测试对象和独立测试输出目录。

若观察装置当前没有能够在实际评分前停止的路径，则以独立的适用性测试验证可以验证的部分，并将无法闭环的部分如实登记。

不允许将一次真实的 gate 启动重新命名为 dry run。

## 9.3 C1–C5 的具体闭环条件

### C1 — Arm 名称与启动路径

需要证明 `R0` 和 `R1` 在拟用启动路径中均能被正确识别，并形成各自预期的身份信息。

接受的证据包括启动参数、解析后的计划、实际选择的候选目标身份及独立干跑记录。

仅证明参数解析器接受任意字符串还不充分。

### C2 — Protected inventory 与候选副本

需要分别记录：

- 旧冻结清单中受保护对象的完整性。
- 新候选目标的实际身份。
- 新批次 manifest 中候选副本与原快照的继承关系。

旧冻结清单中的对象保持其原有身份。

新增候选副本通过新批次的登记关系获得身份。

### C3 — `F02 COPY_DIFFERS_FROM_ARM_IDENTITY`

这是五项中最值得优先核实的一项。

此前的注册变量涉及门副本身份。本轮两个门文件相同，干预差异位于 core 与 crosswalk。

需要先根据现有观察器的真实实现确认：

- `F02` 实际检查哪些对象。
- 所谓 arm identity 在现有实现中具体指什么。
- 相同门文件与不同目标树是否能够按原有规则正确登记。
- 新目标树身份由哪个已注册的检查环节核验。

本次不预判 C3 一定可以通过。

如果现有观察器只能表达原先的门身份关系，无法表达本轮目标身份，应登记为适用性缺口，并提交相应设计修订。

不得通过放松、跳过或重新解释原有完整性检查的方式宣告适用。

### C4 — §9.4 分类适用性

需要根据当前矩阵与决策程序确认：

- 两臂、两门、两次重复的结构能够完整登记。
- 既有批次有效性判断仍然成立。
- 不会误发只适用于原实验矩阵的 §9.4 类别。
- 无该类别输出时，批次结果仍有明确、可审计的表示。

可以使用不含真实评分的独立测试记录进行兼容性验证。

### C5 — 事件链与封存身份

需要验证现有封存机制能表达新批次涉及的两类身份：

1. 两臂共享的冻结测量装置及输入。
2. 两臂各自登记的候选目标与干预身份。

适用性测试使用独立日志和测试封存目录。

测试产物不得与正式运行证据混用。

## 9.4 C1–C5 的结果状态

建议统一采用：

| 状态 | 含义 |
|---|---|
| `PASS` | 适用性已由足够的实际证据确认 |
| `FAIL` | 已证实当前装置与拟议条件不兼容 |
| `BLOCKED` | 当前授权或技术条件不足以完成所需验证 |
| `NOT CHECKED` | 尚未检查 |

如果某项最终只能达到 `BLOCKED`，仍然可以提交检查报告。

不需要为了得到五个 PASS 而越过正式执行边界。

---

# 十、A18 — 新 batch manifest 的边界

批准起草：

```text
FROZEN_INPUTS_WAVE2A.json
```

在正式冻结前，应当明确其草案状态，例如使用单独的准备目录或带 `DRAFT` 标记的文件名。

建议至少覆盖以下身份关系。

| 分组 | 内容 |
|---|---|
| Parent registration | 旧 `FROZEN_INPUTS.json` 的完整身份及继承说明 |
| Measurement discipline | `v3.13`、observer、canonicaliser、decision procedure |
| Shared gates | 两个已登记的 annex A 门文件 |
| Shared scoring inputs | 固定 truth、probe cache 等 |
| Source snapshot | 新两臂共同来源 |
| R0 | 原始快照及实际组装身份 |
| R1 | 补丁身份及实际组装身份 |
| Intervention inventory | 允许发生变化的文件、逻辑位置与数据路径 |
| Protected objects | 未干预对象的身份 |
| Row sets | 历史集合清单及摘要 |
| Interpreter | 调用路径、解析路径、二进制摘要 |
| Invocation | 继承的运行参数与环境规则 |

特别注意：

```text
BASELINE_ACCEPTANCE.json  9199fd0d…
FROZEN_INPUTS.json        cb5e180b…
PREREG_WAVE15A_v3_13.md  45494672…
```

三者是三个不同的对象。

新 manifest 应登记与这三个对象各自的关系，避免将 acceptance 文件摘要误作旧 frozen-inputs manifest 摘要。

旧 manifest 的内容不得因新实验需要而变化。

---

# 十一、A19 — 仍未放行的范围

以下授权状态维持不变。

| 操作 | 状态 |
|---|---|
| 启动正式 R0/GATE153/r1 | **未放行** |
| 启动正式 R0/GATE82/r1 | **未放行** |
| 启动任一 R1 正式评分 | **未放行** |
| 其余重复运行 | **未放行** |
| 执行完整八进程矩阵 | **未放行** |
| 用一个真实评分单元格试启动 | **未放行** |
| 修改生产仓侧 | **未放行** |
| 修改冻结门 | **未放行** |
| 修改既有冻结观察装置 | **未放行** |
| 修改 WAVE15C 封存件 | **未放行** |
| 将候选特性永久合入仓侧 | **未放行** |
| 顺带修复 RPE | **未放行** |
| 顺带补充 `periphery`、`macular`、`fovea` | **未放行** |

后面这 24 行双侧未解析的数据，继续登记为独立的未覆盖集合。

不得将它们作为提高本轮评分的附加干预纳入 R1。

---

# 十二、下一次提交要求

下一轮提交聚焦冻结审查，无须提交任何新评分结果。

建议提交以下六组材料。

| 编号 | 文件或材料 | 要求 |
|---|---|---|
| 1 | `BASELINE_EVIDENCE_RECONCILIATION_WAVE15C.md` | 完成核对措辞、表头及身份对应关系修订 |
| 2 | `ATTRIBUTION_NOTE_WAVE15C_v1_1.md` | 完成 N01–N04 |
| 3 | `PREREG_WAVE2A_ALIAS_v1_1.md` | 纳入本轮关于机制、组装方式、显式键和集合的裁定 |
| 4 | `WAVE2A_APPLICABILITY_REPORT.md` | C1–C5 的检查结果与证据，包含未闭环项 |
| 5 | `FROZEN_INPUTS_WAVE2A` 草案 | 新批次身份及旧冻结件继承关系 |
| 6 | `WAVE2A_BUNDLE_INVENTORY` 及配套清单 | 最终补丁、逐项差异、候选身份、行集与摘要 |

下一轮审查目标为：

```text
PRE-EXECUTION APPLICABILITY REVIEW
                ↓
BUNDLE AND MANIFEST FREEZE REVIEW
                ↓
SEPARATE EXECUTION RELEASE DECISION
```

本次没有提前授予最后一步。

---

# 十三、最终裁定汇总

| 裁定编号 | 内容 | 结果 |
|---|---|---|
| A09 | 原 §1.1 聚合计数争议 | **正式撤回** |
| A10 | 解释器身份及 E-ACC-1 | 身份问题关闭，真实 schema 缺陷登记并延期处理 |
| A11 | R01–R08 | 实质通过 |
| A12 | 机制分解 | **修正为 88 / 40 / 2，29，24** |
| A13 | 归因件归档 | 有条件接受，完成 N01–N04 |
| A14 | 干预设计 | 显式新增五键，采用 patch-on-snapshot |
| A15 | 预注册设计 | 接受总体设计，补充完整机制及历史集合 |
| A16 | 冻结阻塞项 | 已明确，尚未全部关闭 |
| A17 | C1–C5 适用性检查 | **放行** |
| A18 | 新 manifest 及候选身份定稿 | **放行准备工作** |
| A19 | 八次正式运行、生产修改及永久合入 | **继续不放行** |

最后明确回答你最开始提出的五个问题：

1. **§1.1 撤回。** 我无法给出支持原四个数字的可靠出处。
2. **E-ACC-1 处置正确。** 单独登记未来 schema 修订，现有基线及门保持冻结。
3. **归因件有条件接受。** R01–R08 已实质落实，完成本轮新增修订后归档。
4. **语义分解足以支撑干预设计。** 需要纠正两行双重依赖，并完成实际候选字节核验。四项冻结前事项成立，其中两项设计选择已在本轮裁定。
5. **现在可以继续做 C1–C5。** 包括独立干跑、候选目标组装、新 manifest 草案、最终逐字节干预清单。正式八次评分继续等待独立放行。

**当前状态定为 `PRE-EXECUTION PREPARATION AUTHORIZED — FORMAL EXECUTION NOT RELEASED`。**