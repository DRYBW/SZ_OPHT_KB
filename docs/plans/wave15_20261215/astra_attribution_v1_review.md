## 裁决结论

**撤回原 B 的任务定义。采用你提出的特性整体对齐方向，但将其收窄为仓侧组织别名层的受控干预实验，编号定为 Wave 2-A。**

Wave 1.5-C 的基线与这次事后归因继续独立保存。现有证据足以决定下一步研究什么，还不足以决定应该合入什么。

四项裁决汇总如下。

| 事项 | 裁决 |
|---|---|
| 归因核对的证据分层 | **有条件通过，修订后归档。** 分层框架正确，正文有几处实质性越界 |
| `DERIVED` 能否用于定范围 | **可以。** 无须为了确定范围先增加评分运行 |
| Wave 2 的口径 | **Wave 2-A，组织别名层受控对齐与影响测量。** 不另编 1.5-D |
| 最小实验矩阵 | **仓侧两臂 × 两门 × 两次重复，共 8 次新进程。** 线上侧不必重跑。`RPE` 单独登记，排除在本轮干预之外 |

另有一项需要单独处理。我在交叉核对附件时发现 `BASELINE_ACCEPTANCE.json` 内部存在计数不一致。这个问题不应被归因讨论掩盖，下面专门说明。

本次裁决依据你贴出的四份材料。我没有直接读取磁盘上的源码、原始 `raw.json`、manifest 或事件日志，也没有执行任何新运行。以下涉及文件内容的判断均受这个证据边界约束。

---

## 一、先处理基线附件中的一致性问题

### 1.1 `GATE153` 的聚合计数存在不一致

直接加总你附上的 `BASELINE_ACCEPTANCE.json`，得到以下结果。

| GATE153 | 仓侧 | 线上侧 |
|---|---:|---:|
| `agg.total` | 153 | 153 |
| `agg.correct` | 130 | 142 |
| `sum(by_src.groups)` | 153 | 153 |
| `sum(by_src.ok)` | 130 | **143** |
| `sum(by_study.groups)` | **148** | **148** |
| `sum(by_study.ok)` | **129** | **140** |

尤其是线上侧的 `by_src.ok`。

```text
47 + 18 + 30 + 48 = 143
```

而该单元格的 `correct` 是 142。

这里至少有三种可能性。

- 附件在转录、摘录过程中发生了变化。
- `by_src` 或 `by_study` 存在非互斥、非完备的统计语义。
- gate 的聚合输出或 acceptance 摘要生成过程存在内部不一致。

现有材料不能区分它们。

### 1.2 解释器身份也需要对账

基线报告写的是：

```text
/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3
```

而 acceptance 的四个单元格记录的是：

```text
/usr/bin/python3.14
```

这很可能是虚拟环境解释器入口与解析后的真实路径之间的区别，但目前附件没有证明这一点。需要对照 manifest 中的原始调用路径、解析路径和解释器身份记录。

### 1.3 对已有基线的处理

我的处理意见是：

- 保留现有 `VALID_BATCH` 记录及其全部原始产物。
- 不追溯增加验收条件，不擅自撤销既有资格裁决。
- 不覆盖或重新生成既有 acceptance 文件。
- 增补一次只读的证据一致性核对，确认上述差异的来源。

如果只是附件转录差异，记录核对结果即可。如果实际封存产物也有不一致，应进一步判断它影响的是摘要、分组统计还是正式计分及 canonical payload。

**在这项核对完成前，可以继续做 Wave 2-A 的设计和预注册草案。正式干预实验启动前应把它解释清楚。**

这项核对不需要重新起 gate，也不必因此另开一个评分批次。

---

## 二、对 `ATTRIBUTION_NOTE_WAVE15C_v0.md` 的证据裁决

### 2.1 分层框架通过

你有三点处理得正确。

1. 保持正式基线报告的主张边界，另立事后分析文件。
2. 明确区分静态源码证据、文件身份和基于既有产物的派生分析。
3. 没有把事后找到的特性差异追认成基线预注册时提出的假设。

这些足以支持这份文件成为正式的 post-hoc analysis note。

但 v0 目前还不能原样归档。问题集中在以下八处。

### R01 — 将组织闸状态降格为查表解析状态

这是最重要的一处修订。

你实际重放的路径是：

```text
raw tissue
    ↓
key normalisation
    ↓
alias mapping（线上侧）
    ↓
crosswalk lookup
    ↓
record found / not found
```

据此能够建立的是两侧的 **tissue lookup resolution status**。

完整的运行时组织闸还可能涉及：

- 是否实际进入 `_tissue_scope_split`。
- 是否使用了这一条 tissue 值。
- 查到的记录是否产生有效的过滤约束。
- 过滤是否改变候选集合。
- 候选集合变化是否改变最终排序。

因此，全文建议统一替换。

| v0 用语 | v1 建议用语 |
|---|---|
| `guard-differing` | `lookup-resolution-discordant` |
| `guard status differs` | `crosswalk lookup resolution differs` |
| 组织闸状态不同 | 静态重放的组织键解析状态不同 |
| 130 行 fail-open | 130 行仓侧未解析、线上侧解析成功，按照该静态路径存在 fail-open 条件 |

如果源码能够直接证明某个 lookup miss 必然进入 fail-open 分支，可以把该控制流事实记为 `LINE`。仍然要区分控制流的条件语义与基线运行中实际发生过的事件。

### R02 — 撤回“仓侧组织名永远解析不到”

这个判断与自己的表格直接冲突。

| 门 | 仓侧解析成功 | 仓侧解析失败 |
|---|---:|---:|
| GATE153 | 23 | 130 |
| GATE82 | 29 | 53 |

所以仓侧解析机制显然在部分组织上有效。

建议将 §1.3 的最后一段改成：

> Both sides define default-on tissue-scope switches. Under the statically replayed lookup paths, the repository resolves fewer baseline tissue rows than the serving tree. For rows with unresolved repository tissue keys, the source indicates a potential fail-open path. Runtime traversal and downstream candidate filtering were not independently observed by this analysis.

同样，默认开关语义一致，只能消除已核对的默认值差异。不能据此排除所有与开关、调用路径和其他条件交互有关的差异。

### R03 — 撤回“差异主要由一个特性不对称所支配”

这是 v0 中最实质性的未跑先断。

你现在写的是：

> the pair-level gap is dominated by one identifiable, single-feature asymmetry

目前证据支持一个高优先级的可检验假设，尚不足以使用 `dominated by`。

尤其是 GATE153，需要考虑覆盖集合本身有多大。

| 指标 | GATE153 | GATE82 |
|---|---:|---:|
| 解析状态不同的行占全部行 | 130/153 = **84.97%** | 29/82 = **35.37%** |
| 12 个差异项中落入该集合的比例 | 10/12 = **83.33%** | 7/12 = **58.33%** |
| 集合内差异项比例 | 10/130 = 7.69% | 7/29 = 24.14% |
| 集合外差异项比例 | 2/23 = 8.70% | 5/53 = 9.43% |

以上按你给出的 12 个逐行差异项成立计算。

**GATE153 尤其值得注意。** 解析状态不同的集合已经覆盖约 85% 的全部评分行，其中包含约 83% 的差异项，从这些描述性比例看，并未表现出差异项的富集。

GATE82 的情况更值得追查，集合内差异项比例约为集合外的 2.56 倍。但这仍是事后、描述性的关联，组织和数据来源等共同因素尚未分离。

所以这两个门的证据力度需要分别陈述。

建议替换为：

> The tissue-key resolution asymmetry is a concrete, testable feature-level hypothesis. It overlaps 10 of the reported 12 correctness-discordant rows on GATE153 and 7 of 12 on GATE82. The overlap is descriptive. It does not establish causal attribution, enrichment across both gates, or the number of recoverable items.

这一改动不会削弱 Wave 2-A 的立项理由。源码层面的明确不对称、本身涉及大量行的机制差异，以及可实施的受控干预，已经足以支持立项。

### R04 — 证明“净差 12”和“逐行恰好差 12”的关系

基线报告能够直接支持的是：

```text
142 − 130 = 12
59 − 47 = 12
```

这是正确数量的净差。

逐行正确性分歧可能同时包括两个方向。

设：

- `n01` 为仓侧错误、线上正确。
- `n10` 为仓侧正确、线上错误。

则基线直接给出：

```text
n01 − n10 = 12
```

只有在 `n10 = 0` 时，才能进一步得到：

```text
n01 + n10 = 12
```

你已经使用 `raw.json` 做过逐行核对，因此只需将两门各自的完整配对列联表写进 v1。

| 仓侧 `ok` | 线上 `ok` | 含义 |
|---|---|---|
| 0 | 0 | 两侧均错 |
| 0 | 1 | 线上侧独对 |
| 1 | 0 | 仓侧独对 |
| 1 | 1 | 两侧均对 |

如果确实两门均为 `n01=12, n10=0`，就把它明确登记为 `DERIVED`，并提供对应的 raw 文件身份。

另外，键集合相同还应补充以下核对结果。

- 每个复合键唯一。
- 两侧对应行的真实标签一致。
- 两侧对应行的原始 tissue 值一致，若不一致则单列。
- 归因重放所用的重复编号及输入哈希明确。

这些都可以从既有产物完成。

### R05 — 七行残差的共同签名需要改成六行

你的逐行表已经列出一个例外。

```text
chen_sclera / Schwann Cells / Schwann Cells
repository pred = BC
```

其余六行才是：

- `lens epithelial cell` ×3。
- `trabecular meshwork cell` ×3。

所以应改成 **7 行中的 6 行呈现该签名，另 1 行单列**。

此外，top-1 不同可以由候选清单、候选过滤、打分、排序以及并列决策等多种机制产生。仅凭 top-1，不能认定候选库清单存在差异。

保留为后续线索完全合理。建议将残差原因登记为 `NOT CHECKED`。

同样，两侧都能查到 crosswalk 记录，也没有证明两条记录内容相同、过滤效果相同。七行只能称为“未被解析状态不一致这一指标覆盖的差异项”。

### R06 — 收窄对数据根耦合的断言

下面这个源码证据很有价值。

```python
EYEKB_ROOT = Path(__file__).resolve().parents[1]
KB = EYEKB_ROOT / "kb"
```

它证明了已展示的初始化路径中，数据根默认由实际 core 文件位置派生。

但它没有单独证明：

> 任何调用方式都不能把数据和代码分开指向。

更不能证明混合树必须修改 core 源代码。

例如，复制组装独立的目录树，就可能保留 core 文件字节不变，同时改变相对位置上的数据内容。具体是否兼容当前观察器和注册条件，需要单独检查。

建议改成：

> Under the registered invocation and the inspected root-selection path, no independent data-root selector has been established. Mixed code/data configurations would require a separately specified target construction and a new experimental registration.

结论仍然成立，现有基线调用没有独立分离代码与数据的实验臂。

### R07 — `RPE` 可以登记为静态缺陷，缩小“无影响”的主张

这里有充分的静态依据支持以下陈述。

- 仓侧 crosswalk 存在字面键 `RPE`。
- 已核对的查表路径将 `RPE` 归一化成 `rpe`。
- 静态重放中，该路径不能通过归一化后的键访问该条目。

这可以登记为 **latent lookup defect**。

不过，要补上你在正文引用的 tissue census。当前 §1.2 写的是 `see §2 tissue census`，贴出的 §2 实际上没有完整 tissue census。

建议将影响范围写为：

> No baseline scoring row was identified whose normalised tissue key directly targets the affected `rpe` lookup. No direct scoring exposure through this lookup was found in the inspected rows.

这比断言“对整个运行没有任何影响”更准确。

### R08 — 删除 §4 中“guard off”的表述

v0 写道：

> both gates score lower with the guard off

这句话需要直接删除。

本批没有注册 guard-off 干预臂。你自己已经证明两侧默认开关语义都是 default-on。

可以保留仓侧在两门的观测正确数较低这一事实，但不得用 guard-off 为仓侧实验状态命名。

---

## 三、`DERIVED` 是否足够用于定范围

**足够，而且应当现在就用。**

实验设计过程中，不同决策需要不同强度的证据。

| 决策 | 现有证据是否足够 |
|---|---|
| 确认两侧存在可检查的组织键处理不对称 | 足够 |
| 将别名层列为优先调查对象 | 足够 |
| 确定干预的代码与数据边界 | 足以起草，最终以逐项 diff 为准 |
| 确定预先关注的逐行集合 | 足够，完成 R04 后冻结 |
| 宣称别名层造成了 10+7 项失分 | 不足 |
| 预计补齐后必然追回 10+7 项 | 不足 |
| 认定 alias 特性应该直接合入仓侧生产代码 | 不足 |
| 宣称两侧差异已被解释 | 不足 |

因此，不需要先跑一次探索性评分，再决定正式矩阵。

现有的事后分析正好可以承担生成假设的作用。接下来的注册实验检验这个假设。

还要明确一个限制。由于假设来自同一组已有评分数据，即使后续重新执行两门并得到改善，也只能支持这些固定测试输入上的干预效果。新进程重复不能使这批测试数据成为独立的泛化验证集。

---

## 四、重新定义 Wave 2

### 4.1 编号裁决

我选择 **Wave 2-A**。

| 阶段 | 角色 | 状态 |
|---|---|---|
| Wave 1.5-A | 测量工具资格 | 保持原裁决 |
| Wave 1.5-C | 正式仓侧参考基线 | 保留原记录，补证据一致性核对 |
| Wave 1.5-C post-hoc note | 基于既有证据的假设生成 | v0 修订后归档 |
| **Wave 2-A** | **组织别名层的受控对齐实验** | 本次确定范围 |
| Wave 2 后续 | 根据 2-A 证据决定 | 暂不预判 |

不另编 1.5-D 的理由很直接。1.5 阶段已经建立了可用于测量的工具和参考对象。接下来第一次构造具备不同特性状态的仓侧目标，已经进入对被测系统本身的干预。

这正是 Wave 2 应当承接的工作。

### 4.2 Wave 2-A 的正式问题

建议将下列文字直接作为下一份预注册的研究问题。

> Under the registered measurement conditions, what changes in tissue-key resolution, per-row predictions and per-row correctness are observed when a precisely enumerated tissue-alias feature bundle is introduced into an otherwise unchanged repository-side target?

中文口径：

> 在登记的测量条件下，向仓侧被测目标引入内容逐项冻结的组织别名特性包后，组织键解析、逐行预测及逐行正确性发生哪些变化？

这允许正式回答三个问题。

1. 功能层面，别名层是否消除了预先登记的组织键解析差异。
2. 行为层面，哪些预测发生变化，变化是否集中在预先登记的行集合。
3. 计分层面，哪些错误得到纠正，又有哪些原本正确的项发生回退。

### 4.3 对“树状态对齐”的范围限制

方向同意，但不能把“树状态对齐”写成开放式同步任务。

我建议在预注册中设定以下范围。

| 对象 | Wave 2-A 处理 |
|---|---|
| `_TISSUE_ALIAS` | 允许纳入 |
| `_tissue_alias_enabled()` | 允许纳入，冻结默认语义与实验环境 |
| `_tissue_key()` | 允许纳入 |
| 实际需要接入归一化的调用点 | 允许纳入，逐处列明 |
| 别名特性必需的 crosswalk 键与记录 | 允许纳入，逐键列明并解释必要性 |
| `_tissue_scope_enabled()` 的现有语义 | 保持 |
| 无关 crosswalk 内容 | 保持 |
| `RPE` 大小写改动 | 排除 |
| marker 数据 | 保持 |
| 数据库 pointer | 保持 |
| 候选清单与排序规则 | 保持 |
| `server.py`、`eyekb_states.py` 的其他差异 | 排除 |
| gate、observer、canonicaliser、decision procedure | 保持 |

特别强调一点。

**不能直接将线上侧整个 68,892 B 的 crosswalk 覆盖到仓侧的 53,984 B 文件上，然后把结果命名为 alias-layer effect。**

必须先做语义级别的 crosswalk diff，区分别名目标必需的记录、既有记录内容修改、额外组织覆盖以及其他增量。

如果别名映射仅通过代码就能指向仓侧已经存在且语义充分的规范记录，那么相应的数据增量可以为空。反过来，如果某些规范目标不存在，就逐条登记需要补入的数据。

最终冻结的干预对象由实际依赖决定。

---

## 五、最小矩阵裁决

### 5.1 采用仓侧两臂，共 8 次新进程

这里可以继续沿用前一轮每格两次有效独立重复的纪律。

| 臂 | 被测对象 | GATE153 | GATE82 | 合计 |
|---|---|---:|---:|---:|
| `R0` | 仓侧原始特性状态 | 2 | 2 | 4 |
| `R1` | 同源仓侧目标 + 冻结的 alias 特性包 | 2 | 2 | 4 |
| **总计** | | **4** | **4** | **8** |

两个目标应来自同一仓侧快照，采用可对照的组装方式。优先使用独立实验副本，保留原始仓侧对象及 WAVE15C 证据。

由于已发现根路径耦合，还应特别检查两臂的目录布局、实际解析路径、数据身份和动态加载对象，确保目标组装本身没有意外引入其他差异。

正式比较为：

```text
R0 ↔ R1
```

WAVE15C 的仓侧结果用于已有参考和跨批复现情况的描述。不得拿它填补本轮 `R0`。

线上侧 WAVE15C 输出可以作为带明确批次身份的历史参照，帮助描述某些原有差异是否消失。若要主张本轮与线上侧的同期比较，则需增加本轮线上侧实验臂。

### 5.2 为什么现在不要求四臂

实验臂数量由想要支持的主张决定。

| 希望支持的主张 | 最小设计 | 新运行数 |
|---|---|---:|
| 仓侧引入整个 alias 特性包后发生了什么 | R0、R1 | **8** |
| 干预前后与同期线上侧各有什么差异 | R0、R1、S0 | 12 |
| 区分别名代码、别名数据及二者交互 | 仓侧代码 × 数据的 2×2 | 16 |
| 比较仓侧增加特性与线上侧撤去对应特性的双向效果 | R0、R1、S0、S1 | 16 |

当前研究问题只需要第一行。

需要注意，代码与数据一起改变，可以定义为一个预先冻结的**特性包干预因子**。但它在实现层包含多个成分。

所以两臂实验可以支持：

> 在固定仓侧背景下，引入该特性包所产生的测量变化。

不能自动支持：

- 变化全部来自别名代码。
- 变化全部来自 crosswalk 数据。
- 两者没有交互作用。
- 同样的改变在另一个 tree 上会产生相同效果。
- 原始仓侧与线上侧的全部差异均由该特性包造成。

如果第一轮结果显示有必要进一步分解，再设计 2×2，届时四臂各自回答清晰的问题。现在没有必要预付这 16 次运行的成本。

### 5.3 不要先改仓侧原件再拿旧基线做对照

这里我明确选择新 `R0` 与新 `R1` 同批测量。

原始仓侧保持不变，`R1` 是实验目标。即使 `R1` 取得明显提升，也应在完成结果审阅之后单独决定是否应用到正式仓侧。

这样能同时保留：

- 旧参考基线的对象身份。
- 同批干预比较的效力。
- 后续复现及撤回的能力。

---

## 六、这轮的验收和效果判定需要分开登记

这是我希望下一版预注册提前写清楚的地方。

### 6.1 第一层，实验批次是否有效

继承现有可适用的测量纪律。

- 8 次新进程齐全。
- 每次运行经过相同的 run-level validity 判定。
- 每格两次 canonical payload 一致。
- 调用继续采用 `ON_P`，不传 `--twin`。
- 两臂各自的目标身份符合事前冻结的 manifest。
- 受保护对象及非干预对象满足完整性条件。
- 原有事件链、观察点和封存义务保持。
- 不签发不适用于该矩阵的 §9.4 class。

实验副本及其允许改变的文件应使用新批次自己的登记清单，明确与原冻结对象的关系。不能为了让实验通过而改写旧 `FROZEN_INPUTS.json`。

还要预先核对现有 observer 能否在完全不改动资格工具的情况下接受这两个目标身份。如果原工具存在固定目标路径或固定目标摘要约束，需在正式执行前解决其适用性问题。

### 6.2 第二层，干预是否产生预期的机制变化

至少登记这些指标。

| 指标 | 用途 |
|---|---|
| lookup miss → hit | 直接检查覆盖恢复 |
| lookup hit → miss | 检查解析回退 |
| hit → hit，但目标记录变化 | 检查语义替换 |
| miss → miss | 列出仍未覆盖的组织 |
| 解析变化但 `pred` 未变化 | 区分机制变化和输出变化 |
| 解析未变化但 `pred` 变化 | 发现其他作用路径或需要解释的影响 |

如果解析状态仍通过静态重放得到，应继续使用 `DERIVED` 标签。除非有合格的运行时证据，否则不升级为实际组织过滤行为。

### 6.3 第三层，逐行计分影响

预先登记以下输出，每个 gate 单独报告。

| 符号 | 含义 |
|---|---|
| `G` | `R0` 错 → `R1` 对 |
| `L` | `R0` 对 → `R1` 错 |
| `U` | `R0`、`R1` 均对 |
| `W` | `R0`、`R1` 均错 |
| `P` | `pred` 发生变化的全部行 |

净变化定义为：

\[
\Delta correct=G-L
\]

同时报告 `G` 和 `L`，避免净变化掩盖正反方向同时存在的行为。

比如，净增加 7 项，可能来自：

```text
G = 7,  L = 0
```

也可能来自：

```text
G = 12, L = 5
```

这两种结果对是否合入正式仓侧的意义明显不同。

### 6.4 冻结事后发现的行集合

建议在 Wave 2-A 首次运行前冻结以下集合的复合键清单及摘要。

| 集合 | GATE153 | GATE82 |
|---|---:|---:|
| `D`，两侧解析状态不同 | 130 | 29 |
| `E`，原始正确性差异集合 | 12* | 12* |
| `D ∩ E` | 10* | 7* |
| `E \ D` | 2* | 5* |
| 其他行 | 按完整集合计算 | 按完整集合计算 |

`*` 表示须经 R04 配对核对确认。

新批次应明确报告：

- `D ∩ E` 中纠正了多少项。
- `E \ D` 中改变了多少项。
- 原先两侧均正确的行是否出现回退。
- 原先两侧均错误的行是否意外改善。
- 全部 `pred` 变化，包括不改变 `ok` 的变化。

这里尤其不能继续忽略你在 §4 中登记的 5 行和 29 行 `pred` 变化。这些行对机制分析可能比最终正确数更加有信息量。

### 6.5 不设置追回分数的验收目标

以下数字均不得作为实验有效性条件。

```text
142 / 153
59 / 82
+10
+7
+12
```

即使结果出现零改善、负改善或与假设相反的变化，只要测量条件成立，都应保留为有效实验结果。

本轮负责测量干预效果。正式合入所需的回退容忍度可以另行登记，本次裁决不替你虚构一个业务阈值。

---

## 七、`RPE` 改动的裁决

**算修改被测对象，必须事前登记。本轮明确排除。**

原因有三点。

1. crosswalk 是已登记目标的一部分，改变一个键也会改变文件身份。
2. 大小写修复具有独立、可描述的处理机制。
3. 现阶段没有证据显示两门评分输入直接覆盖这一缺陷。

因此，把它顺手修进 alias 特性包，会增加一个缺乏当前评分暴露的干预成分。

建议作为独立缺陷记录保存。

```text
Issue: repository crosswalk RPE key normalisation mismatch

Evidence:
  LINE
  DERIVED

Current scoring exposure:
  No direct exposure established in inspected baseline rows.

Wave 2-A intervention:
  EXCLUDED

Disposition:
  Separately registered correction and targeted regression check.
```

后续修复时可以采用专门的、范围较小的预注册变更和针对性回归测试。无需现在就承诺也要为它单独跑一套八进程矩阵。

但不能用本轮两门的分数不变来证明 `RPE` 修复正确。没有相应输入覆盖时，这两个门缺少验证该修复的能力。

---

## 八、下一步应形成的文件

建议下一轮提交以下三份材料，不需要再运行评分。

| 文件 | 内容 |
|---|---|
| `BASELINE_EVIDENCE_RECONCILIATION_WAVE15C.md` | 核对 acceptance 聚合计数、解释器身份，以及其对既有基线证据的影响 |
| `ATTRIBUTION_NOTE_WAVE15C_v1.md` | 落实 R01–R08，补配对列联表、tissue census、派生输入身份与行集合 |
| `PREREG_WAVE2A_ALIAS_v1.md` | 冻结研究问题、两臂结构、特性包边界、逐行指标、目标身份、有效性规则及主张边界 |

其中第三份需要附一个可审阅的干预清单，至少能够回答：

```text
Which code symbols change?
Which call sites change?
Which crosswalk keys change?
Which existing record contents change?
Why is each change necessary for this feature?
What remains byte-identical?
How are the two target trees constructed and identified?
```

这份清单将决定 `R1` 实际包含什么。无需先完整移植线上 core，再倒推哪些改动属于别名层。

---

## 九、正式裁决摘要

以下可以直接作为本轮 adjudication 的摘要归档。

> **A01.** The Wave 1.5-C baseline retains its original registration and acceptance record. The observed aggregation and interpreter-identity discrepancies in the supplied evidence require read-only reconciliation.
>
> **A02.** The post-hoc attribution note is accepted as hypothesis-generating evidence subject to revisions R01–R08. Static lookup-resolution replay does not establish runtime filtering or causal score attribution.
>
> **A03.** The formerly proposed function-level attribution objective is withdrawn.
>
> **A04.** Wave 2-A is scoped to a controlled repository-side tissue-alias feature intervention. The intervention may include precisely enumerated code and crosswalk changes required for that feature.
>
> **A05.** The minimum proposed measurement matrix comprises two repository-side targets, two gates and two independent repetitions per cell, for eight fresh processes. No prior run fills a new matrix cell.
>
> **A06.** The feature bundle is the unit of intervention. Separate code effects, data effects and code–data interactions are outside the claims licensed by this matrix.
>
> **A07.** The repository `RPE` key correction is excluded from Wave 2-A and retained as a separately registrable defect.
>
> **A08.** Scope and experimental design are determined by this adjudication. Execution, production-tree modification and permanent integration remain outside its release boundary.

---

**最后，我对你这次归因工作的判断是，原 B 确实应该撤回。** 你发现了一个横跨代码、数据和运行路径的具体特性差异，已经能够据此设计一个比逐函数排查更有判别力的实验。

同时，GATE153 的 130 行覆盖率提醒我们，不能因为一个机制覆盖了大量失分项，就提前认定它解释了这些失分。这个区别会直接影响下一轮对结果的解读。

所以现在确定的是 **Wave 2-A 的研究对象、干预边界和最小矩阵**。保留全部冻结证据，完成上述只读核对和预注册设计，暂不起新运行、暂不修改正式仓侧。