# 裁定：有条件批准

**v3.2 的设计方向批准，当前文本暂不批准写入 SHA-256 并冻结为执行规范。** 剩余问题可以在 v3.3 一次性收口，无须再做一轮实验设计。

现在可以继续写 `extractor`、做只读验证、完善 `observer` 和 `canonicaliser`、修订预注册。**尚未批准复制 gate、启动 gate、调用 `query_marker` 或开始 16 次资格运行。**

剩余冻结条件如下。

| 编号 | 冻结前必须完成 | 性质 |
|---|---|---|
| R07a | 消除 F09 的立即停止语义与八次运行完成后才能分类之间的冲突 | 分类规则 |
| R09a | 闭合原始 JSON 到 canonical payload 的字段映射及身份排序规则 | 规范确定性 |
| R10a | 解决 `__main__`、`__init__` 等通用名称造成的保护范围误判 | 检测器正确性 |
| R10b | 统一 §5.1、§6.4、§7 的身份验证及目录完整性规则 | 检测器与规范一致性 |
| R11a | 修正版本、文件路径、运行记录及失败证据的存储约定 | 审计链 |
| R12 | 登记 extractor 的独立验证方法及历史产物的证据地位 | 冻结清单出处 |
| R13 | 明示 GATE82 的运行期属性改写及证据边界 | 结论边界 |

其中 R12、R13 是本轮提问引出的补充条件。其余是对 R07–R11 落实情况的复核。

**四臂、annex A、`ON_P`、保守结果类、P1/P2、16 次运行继续批准，不重新讨论。**

以下审查依据是你贴出的 v3.2 正文、变更表及静态核查记录。我没有实际读取 gate 源文件、三个工具的源码或历史 JSON，因此能够裁定规范是否成立，不能替工具实现签署通过。

---

# 一、历史产物能否作为 extractor 复刻正确性的证据？

## 裁定：可以。不违反 §14.3，但必须限定证据地位。

你对上一轮裁定的核心理解是正确的。

上一轮限制针对的是**冻结对象的定义依赖评分结果**。只要冻结清单能够独立地从评分输入和事前确定的规则产生，历史产物可以作为独立的一致性检查。

这里要分清三个对象。

| 对象 | 是否允许参与冻结 |
|---|---|
| 从评分输入独立产生的身份清单 | 允许，作为权威清单 |
| 历史产物中经静态确认与评分无关的字段 | 允许，作为交叉验证证据 |
| 历史预测、命中结果、评分值及依赖这些结果产生的身份 | 不允许决定清单成员 |

### 依据

§2 允许读取实际评分输入以核验身份和重数。

§5.1 要求在首次资格运行之前冻结 expected test-item identity multiset。

§14.3 要求身份不唯一时停止冻结，禁止事后发明 `occurrence_index`。

上述三条可以同时满足。

但你这段说明里有三处需要纠正。

### 错误 1：你给出的行号不能支持“全部入选判定发生在唯一 KB 调用之前”

你自己写的是：

- GATE153 `query_marker` 在 `:283`
- `ct` 的判断在 `:292-294`

按你提供的行号，后者发生在前者之后，至少不能从这张表推出你声称的执行顺序。

**这里必须撤回“全部发生在调用之前”的断言。**

冻结资格真正需要证明的是身份及入选规则在数据依赖和控制依赖上均可独立确定。源代码中的先后位置本身不足以证明这一点。

如果尚不能证明独立性，就保留为未决条件。历史产物的一致不能代替这项证明。

### 错误 2：`src` 没有出现在你登记的 GATE153 行级输出字段中

§5.3 明列：

```text
study, ct, want, n, pred, ok, tissue, top3
```

没有 `src`。

`by_src` 是汇总对象，不能自然推出每一行都具有可供核验的 `src` 字段。

因此，当前版本不能声称已具备逐行比对 `src` 的依据。需要根据实际可见的历史产物字段修正验证声明。

### 错误 3：“对不上就是 extractor 的 bug”不成立

至少还存在以下可能：

- 历史产物对应的输入版本不同。
- 历史 gate 的版本或启动配置不同。
- 历史产物本身不完整。
- 对字段含义的静态理解有误。
- extractor 确实存在实现错误。

所以不一致应登记为**来源或复刻一致性未解决**，停止冻结。不得直接把历史产物视为正确答案，再修改 extractor 直到吻合。

### 我批准的证据关系

```text
独立产生的冻结清单
        │
        ├── 作为 F10 的完整性参照
        │
        └── 与历史产物的获准字段交叉验证
                    │
                    ├── 一致：增加复刻正确性的支持证据
                    └── 不一致：停止冻结，调查来源
```

历史产物不具有向冻结清单增删成员、补齐身份或裁定歧义的权限。

**代价：** 需要保存历史参照物的来源、SHA-256、可比性依据和验证结果。历史来源不充分时，能够作出的验证声明会变弱。

**反证条件：** 若发现某个身份、成员资格或用来确定它的字段必须通过实际评分结果才能得到，或者 extractor 需要读取历史输出才能决定清单中有哪些成员，则本项批准自动失效，返回 §14.3。

---

# 二、是否需要采用备选方案 (a) 或 (b)？

## 裁定：两个都不采用，保留 F10 的完整身份多重集相等。

### 依据

§5.1、§7 F10、§8 和 §9.3 已共同注册完整性要求。

你提出的历史交叉验证方案在上述边界内成立，因此没有必要降低完整性要求。

而且两个备选方案都有实质损失。

| 方案 | 缺陷 | 裁定 |
|---|---|---|
| (a) 子集检查，未解释的额外项只报告 | 额外成员仍可能改变评估对象和汇总分母 | 不批准 |
| (b) 只核总数 | 无法发现等数量的缺失与替换 | 不批准 |
| 现行身份多重集相等 | 能识别缺失、额外及重数变化 | 继续批准 |

举一个与具体评分内容无关的反例。

```text
冻结身份：A B C D
运行身份：A B C E
```

总数完全一致。实际评估对象已经发生变化。

你已经解决了用集合比较会吞掉重数差异的问题，现在没有理由再通过只核总数把同类问题引回来。

还有一个容易混淆的地方：**F10 所需的权威清单只需要包含登记的身份及重数。** 用来支持 extractor 正确性的其他字段可以放在验证记录中，不必全部升级成 F10 的冻结身份字段。

**代价：** extractor 的独立性和完整性必须在首次资格运行之前得到支持。无法建立清单时，资格运行推迟。

**反证条件：** 如果最终证明预注册身份无法在评分前独立确定，停止冻结并重新审查完整性设计。不得自行启用 (a) 或 (b)。

---

# 三、extractor 要不要由同一套 observer 监测？

## 裁定：不要求使用相同的 P1/P2 观察机制，但必须纳入冻结证据链。

extractor 是资格测试的参照物生成工具。它出错可能同时污染全部 16 次运行的完整性判断，确实不能只靠“工具已经写完”来担保。

### 依据

§5.1 已经要求冻结三个工具的源码 SHA-256。

§6 的 P1/P2 主要用于观察 gate 执行后的受保护模块身份。它不能验证 extractor 对输入语义的理解是否正确。

两类工具的风险不同。

| 风险 | 应有证据 |
|---|---|
| extractor 源码事后改变 | 源码 SHA-256 |
| 实际使用了另一份输入 | 输入身份及 SHA-256 |
| 清单生成不能稳定复现 | 独立生成结果的一致性记录 |
| 实现与预注册身份定义不一致 | 静态审查及独立交叉验证 |
| 身份重复或存在歧义 | 明确的冻结停止记录 |
| 历史参照物来源不明 | 来源、版本及可比性声明 |
| extractor 越过评分边界 | 工具依赖及实际执行范围记录 |

建议把这些证据合并为独立的冻结验证记录，例如：

```text
EXTRACTOR_VALIDATION.json
```

由 `FROZEN_INPUTS.json` 引用其 SHA-256。

不要求 extractor 获得一个资格运行编号，不计入 16 次，不要求它模拟 gate 的观察时点。

还要注意一个证据强度问题。

你报告 canonicaliser 对同一份历史产物运行两次得到相同 SHA-256，这支持**确定性**。它无法单独证明 canonicaliser 的语义正确。extractor 也一样。稳定地重复同一个错误仍然会得到一样的散列值。

因此独立交叉验证有实际价值。

**代价：** 增加一份冻结验证记录和少量只读准备工作。

**反证条件：** 如果 extractor 实际需要进入评分执行路径、加载受测 core，或者读取预测才能构造身份，当前的准备工具定位失效，停止冻结并返回审查。

---

# 四、GATE82 的运行期属性改写是否需要新增检测器？

## 裁定：不新增检测器。批准你提出的明示披露方案，并要求写入规范。

这是本轮最重要的证据边界补充。

### 依据

你指出 GATE82 `:90-91` 会给 `kb._load_marker_dbs` 赋予 `PATCHED`。

而 v3.2 当前的证据范围是：

- §3 的模块来源与文件身份。
- §5.1 的磁盘源文件清单。
- §6 的注册观察点。
- §7 F01 的磁盘完整性。
- §7 F03 的目标入口身份。

这些证据都不足以支持“模块在执行期间没有被修改”的结论。

在 Python 中，文件身份保持不变与模块对象的属性保持不变是两件独立的事。

因此，以下句子均不得进入报告：

- `core was unmodified during execution`
- `the original core behaviour was preserved`
- `no runtime modification occurred`
- `the gate exercised the unpatched core`

建议在 §3 新增一段，并由 §6.3、§11 引用。

> **Runtime mutation boundary.** GATE82 contains a gate-defined runtime assignment to a core-module attribute (`GATE82.py:90–91`). The registered file-integrity and module-identity checks do not establish runtime immutability of module objects, attributes, callables or in-memory state. Qualification findings apply to the gate as shipped, including its registered runtime behaviour. No claim of unmodified runtime core behaviour is permitted.

同时在 F01 的条件中把 `modification` 限定为 `on-disk modification`，避免与这段文字发生冲突。

### 为什么不加检测器

当前资格问题是目标对象选择、磁盘文件身份、观察点上的模块来源及输出资格。

检测运行期对象属性是否被改写会新增一个独立的资格问题。它需要单独定义允许改写的对象、时间和行为范围，超出了本次已经批准的设计。

不需要为了回答一个没有注册的问题扩大观察器。

**代价：** 通过资格测试后，报告结论必须严格限定于 gate 实际包含的运行行为。不能据此声明原始 core 的未改写行为已经得到验证。

**反证条件：** 如果后续研究问题要求证明某个原始函数确实被调用，或要求证明运行期间属性未被替换，那么现有 P1/P2 和文件散列证据不足，需要新的预注册。

---

# 五、R07–R11 逐条复核

## 总表

| 原编号 | v3.2 裁定 | 剩余问题 |
|---|---|---|
| R07 | 主体落实，未完全关闭 | F09 触发与批次完成规则 |
| R08 | 规范主体通过 | 运行实现仍待验证，证据落盘见 R11a |
| R09 | 主体落实，未完全关闭 | 原始字段映射、排序键唯一性 |
| R10 | 静态清单方案通过，检测器映射未关闭 | 通用模块名、保护边界、残留前缀规则 |
| R11 | 未完全落实 | 正文仍然引用 v3.1 文件，失败证据存储未闭合 |

你在文首写的 `R07–R11 (astra) closed` 现在还不能成立。

---

## R07 — 批次分类

### 裁定：两阶段分类设计通过，补 R07a 后关闭。

### 依据

§9.4 现在明确：

- I1 要求八个运行及其记录全部存在。
- I2 要求没有 `INVALID_RUN`。
- 任一失败进入 `INCOMPLETE`。
- `INCOMPLETE` 不签发 Stage II 类别。
- 完整批次按照 B1 → B2 → B3 → B4 排序。

这部分已经解决了上一轮最主要的问题。

但是 §7 末尾仍然写着：

> A stop halts the affected qualification or comparison.

而 F09 仍然登记在 Hard failures 中。

假设某个 gate 按照如下顺序运行：

```text
A0r1
A0r2    ← 两次 canonical payload 不同
A1r1
A1r2
A2r1
A2r2
Br1
Br2
```

如果发现 F09 后立即停止，就永远只能完成两次运行。于是 §9.4 I1 不成立，批次进入 `INCOMPLETE`，无法签发 `NON_REPRODUCIBLE`。

你刚刚建立的 B1 会被停止规则架空。

### R07a 必须补的规则

明确区分单次运行完整性失败和批次比较失败：

- F01–F05、F08、F10–F12 按单次运行完整性规则处理。
- F06、F07、F09 在 Stage II 进行批次判定。
- 即使提前发现比较差异，也不得因此改变已登记的八次运行计划。
- Stage II 的 `stopping at the first match` 仅规定最终类别的优先顺序，所有实际满足条件的失败仍然记录。

这里还要特别保留已有的全部证据。即使批次后来因另一原因进入 `INCOMPLETE`，已经观察到的重复差异也不能从记录中消失。

**代价：** 在已知存在重复差异的情况下，仍可能完成该 gate 余下的有效资格运行。运行上限不增加。

**反证条件：** 任意一组合法运行顺序下，若一个只有重复差异、没有单次运行完整性失败的批次最终只能得到 `INCOMPLETE`，则 R07 未关闭。

---

## R08 — P1/P2 语义

### 裁定：通过。保留原方案。

### 依据

§6.1、§6.2、§6.3 已经明确：

- P1 是 `runpy.run_path` 返回之后。
- P2 是 observer 注册的退出处理器执行时。
- 观察范围受限于两个时点。
- 运行前禁止预加载受保护模块。
- gate 与 observer 的 `atexit` 注册顺序已经说明。
- 异常终止有专门分类。
- A0/A1 无法约束共同的 observer effect。

这些条款已经落实 R08 的核心要求。

有一个措辞建议。§6.1 的：

> P2 therefore observes the post-cleanup state.

可以收紧为：

> P2 observes the state after the gate's later-registered `atexit` handlers have run, when those handlers run normally.

`atexit` 的逆序规则确实成立，但无法证明所有形式的清理工作都已经完成。

这属于证据表述精度，不单独开新的阻断项。

### 关于 observer 目前只测试了拒绝路径

这不构成预注册冻结的先决障碍。

资格运行本身必然是观测路径第一次接受真实 gate 检验的时点。要求在批准前先跑真实 gate 来证明 observer 能观测，会重新制造授权循环。

可以继续使用不涉及真实 gate 的合成测试验证观察器基础设施。

**代价：** 首批资格运行仍有因观察机制实现错误而进入 `INCOMPLETE` 的可能。

**反证条件：** 如果实际 observer 在 P1/P2 之外取得信息并偷偷用于资格判定，或者无法区分观察点缺失与正常观察，则实现不符合已批准规范。

---

## R09 — canonical payload 闭合

### 裁定：excluded/unknown 优先级通过，整体还差 R09a。

### 已落实

§9.1 已经清楚登记：

- 两套 schema。
- 明确排除字段。
- 未知字段 F10。
- 缺失字段 F10。
- `repr(float)`。
- 非有限数失败。
- 列表顺序。
- 序列化参数。
- 不允许事后容差。
- 重复身份停止冻结。

你新增的 excluded 优先于 unknown 的规则是正确的。

### 剩余问题 1：原始 JSON 和 canonical JSON 不是同一个 schema

以 §5.3 和 §9.1 为例。

原始行级字段包含：

```text
study, ct
```

canonical 行级结构包含：

```text
identity
```

原始顶层字段直接包含：

```text
total, correct, acc
```

canonical 结构将它们放入：

```text
agg
```

此外，`schema` 是 canonicaliser 生成的字段。

因此下面这句目前仍有解释空间：

> A key that appears in neither the schema nor the excluded list is F10.

究竟在哪一层对象的哪种 schema 上判断？

若直接拿 canonical schema 校验 raw JSON，合法字段也可能被视为未知。反过来，仅在 canonical payload 构造之后检查，已被构造过程忽略的原始字段可能永远不会触发 F10。

**必须登记原始输入字段白名单和原始字段到 canonical 字段的映射。**

现有 §5.3 可以作为原始字段登记表的基础，不需要再设计第三套 payload。

### 剩余问题 2：身份唯一不保证字符串排序键唯一

§9.1 规定：

```python
"|".join(str(x) for x in identity)
```

考虑：

```text
("A|B", "C")
("A", "B|C")
```

两组不同身份产生同一排序键：

```text
A|B|C
```

如果排序遇到相同键，就可能保留 gate 原有的行顺序。此时 canonical payload 仍会受到原始发射顺序影响。

你不一定要更换排序算法。如果保持现有规则，就在冻结时核验：

- 身份本身唯一。
- 派生排序键也唯一。
- 身份元素的类型与预注册定义一致。

排序键冲突则停止冻结。

另外，§9.1 的 `top3` 第二元素统一 `repr` 与一般规则中的 `int as-is` 需要明确前者是字段专属例外。

**代价：** 增加原始字段映射表和一次排序键唯一性检查。无需改变运行次数或现有比较层级。

**反证条件：** 若两份原始 JSON 包含相同的登记内容，仅行顺序不同，却产生不同 canonical SHA-256，或者增加未知字段仍不触发 F10，则 R09 未关闭。

---

## R10 — 保护范围与检测器映射

### 裁定：全量静态库存方案批准。现有文本的运行时判定仍存在一个可能让全部运行失败的问题。

### 已落实

§5.1 的有限库存已经真正解决上一轮指出的循环定义问题。

你登记的计数也一致：

- serving 10
- repository 11
- 共有名称 7
- serving 独有 3
- repository 独有 4
- 总计 21 个文件

§7 F01 的全量文件散列也能覆盖同目录兄弟文件的原地修改。

§7 F03 将目标入口收紧到指定 `eyekb_core.py` 的精确路径和 SHA-256，这一修改正确。

但以下问题必须修复。

### R10a：不能把库存文件的所有 basename 直接当成运行时保护模块名

§5.1 的 repository 库存里包括：

```text
__init__
__main__
```

又规定：

> resolves outside both directories but carries a protected module name → F04

§6.2 进一步要求：

> it contains no protected module

Python 正常运行时本来就存在：

```python
sys.modules["__main__"]
```

如果 observer 把库存文件的 basename 集合直接作为受保护模块名集合，那么它在运行 gate 之前就可能把自己的 `__main__` 识别为受保护对象。

结果是：

```text
正常 observer 启动
→ __main__ 存在
→ 运行前 F05
→ 所有资格运行无法启动
```

即使预检查绕过去，P1/P2 仍可能把它判为 F04。

类似地，`__init__` 是文件组织和包初始化约定，将其 basename 直接当作全局模块身份也不成立。

`server`、`calllog` 等通用名称还可能与无关依赖发生名称碰撞。

### 必须区分三个集合

| 集合 | 定义 | 用途 |
|---|---|---|
| 磁盘受保护库存 | 21 个实际文件及其冻结身份 | F01 |
| 运行期路径保护范围 | 实际解析到两个受保护目录的模块 | 来源及身份观察 |
| 名称遮蔽检查范围 | 事前明确登记、具有目标导入语义的模块名 | F04、运行前基线 |

三者可以有交集，无须强行相等。

特别是 `__main__.py` 完全可以继续参加磁盘完整性检查，同时不把 Python 的正常 `__main__` 当作全局禁止名称。

**这一项是当前 R10 最实质的剩余缺陷。**

### R10b：正文存在几处尚未同步的规则

#### 第一处，§6.4 仍然是旧 F03

§6.4 写的是：

> vs the arm's declared root prefix

§7 F03 已经写成精确路径和散列相等。

必须统一到 §7 的精确规则。

#### 第二处，§5.1 的正常命中与 F04 有重叠

现在的表写着：

> resolves to a frozen file, hash matches → normal

但如果 B 臂意外加载了 serving 侧一个合法冻结文件，其 SHA-256 完全匹配，仍应触发 F04。

因此 `normal` 必须同时满足：

- 文件属于已冻结库存。
- 文件身份匹配。
- 属于该臂允许的一侧。
- 未违反其他身份一致性规则。

仅仅命中库存不足以判正常。

#### 第三处，F04 缺失名称遮蔽条件

§5.1 明确将名称遮蔽归为 F04。

§7 F04 只列：

```text
OTHER_SIDE_OBSERVED
IDENTITY_REPLACED
SAME_SIDE_SET_CHANGED
```

应在 §6.3 和 §7 增补 `NAME_SHADOWING`，或者明确它属于现有哪个类。

#### 第四处，F01 对新增文件的发现机制没有闭合

对冻结清单中的 21 个文件重新计算散列，只能证明这 21 个已登记文件的状态。

它不能发现第 22 个文件。

必须明确 F01 所说的“未冻结文件出现”究竟由目录成员比较发现，还是仅对实际观测到的模块进行检查。

两种证据覆盖不同。

另外，§5.1 冻结的是 Python 源文件，§7 却写成：

> an un-frozen file appearing under either `mcp_server`

如果按所有文件解释，正常产生的 `__pycache__`、`.pyc` 或其他非源码文件也可能被判 F01。

需要将目录成员完整性检查的文件种类与冻结库存一致地登记。对于真正加载但无法归入冻结源码身份的模块，保留现有保守失败原则。

**代价：** 增加名称保护规则登记、目录成员集合核验，以及少量规范同步。21 个文件继续全部保留。

**反证条件：**

- 正常的 `__main__` 触发预加载失败。
- 另一侧已冻结文件仅因散列匹配就被认定正常。
- 出现未登记的受保护源码却无法发现。
- 非受保护的普通缓存文件被误判为对源码库存的修改。
- 同目录错误入口通过 F03。

任一成立即表示 R10 未闭合。

---

## R11 — 文本与存储一致性

### 裁定：未完全落实。

这一条你确实写了已经修完，但贴出的正文仍然能直接找到反例。

### 依据 1：文首 change table 指向旧版本

现在是：

```text
Change table: CHANGES_v3_to_v3_1.md
```

而本次实际提交的是 v3.1 → v3.2。

文首 governing rulings 也没有列出本轮明确声称遵循的：

```text
astra_prereg_v3_review.md
```

### 依据 2：§11 仍然登记 v3.1 预注册

```text
PREREG_WAVE15A_v3_1.md
CHANGES_v3_to_v3_1.md
```

§0 又要求对批准的本文件计算 SHA-256。

这直接影响将来审计时定位真正 governing document 的能力。它不能作为纯排版错误略过。

### 依据 3：§6.4 执行文件的证据来源存在不确定性

现在写的是：

> observer reads `sys.argv[0]`, hashes it

但 `runpy.run_path` 返回后，执行环境中的 `sys.argv[0]` 通常会恢复。

如果 observer 在 P1 才读取它，拿到的可能是 observer 自身路径。

必须明确执行文件身份的获取时点和证据来源，避免在返回后错误地把 observer 当成 gate。

同理，§4.3 要求记录插入前后的 `sys.path`，§6.2 却只规定了调用 `run_path` 前的基线。要明确这两个记录究竟如何取得，以及能支持哪个时间点的声明。

不要求增加第三个资格观察点，只要求记录名称忠实对应证据取得时点。

### 依据 4：异常退出时的 manifest 写入责任没有登记

§5.2：

> one per run, written when that run ends

§6.1：

```text
os._exit()
crash / SIGKILL
```

这些情况下，进程自身可能根本没有机会写入 manifest。

§9.4 又要求记录缺失或无效的原因。

因此至少需要明确：

- 哪个独立于受测进程的记录主体负责确认运行开始及终止状态。
- 进程无法自行落盘时如何保存缺失观察点的事实。
- manifest 缺失何时归 F11。
- 不得事后补写一个声称观察点实际存在的 manifest。

无需强制采用某一种软件架构，但必须保证死亡进程不承担自己死亡后的唯一审计责任。

### 依据 5：冻结输入的存储位置与替代批次的关系

§11 当前只有一个：

```text
FROZEN_INPUTS.json
```

§9.4 和 §10 又允许在符合条件时存在多个 `qualification_id`。

这可以成立，前提是冻结文件不可覆盖，并且所有引用它的批次确实共用同一冻结身份。

如果新的批次产生新的冻结文件，就必须保存旧文件并让各自的 manifest 引用正确的散列和可定位的文件。

**代价：** 修改文档引用和审计记录的生命周期约定。若现有 observer 没有外部终止记录机制，还需要补全相应基础设施。

**反证条件：** 若只凭归档目录无法唯一定位批准文件、某次运行的真实执行文件、冻结输入或异常退出事实，则 R11 未关闭。

---

# 六、21 个文件全量冻结会不会导致 F01 无法通过？

## 裁定：不会。11 个从未导入的文件无需移出库存。

这个问题值得单独回答，因为它和 R10a 的误判风险不同。

§5.1 的库存是磁盘完整性检查对象。一个文件参加磁盘散列核验，不产生它必须被导入的义务。

| 情况 | 正确处理 |
|---|---|
| 冻结时存在，运行时未导入，散列相同 | 通过该文件的完整性核验 |
| 冻结时存在，运行时已导入，散列相同 | 完整性核验通过，继续进行来源检查 |
| 冻结时存在，运行时未导入，散列改变 | F01 |
| 冻结时存在，运行时文件缺失 | F01，记录缺失事实 |
| 预计库存中的文件在冻结时已经缺失 | 冻结失败，不签发运行资格 |
| 运行中出现未登记的受保护源码 | 按登记的 F01 规则处理 |

你说冻结时逐个 `stat` 成功，这能支持文件存在性，但完整冻结还要求成功取得实际文件身份和 SHA-256。`stat` 成功本身不能替代读取及散列成功。

### 这套方案的真实代价

它确实扩大了资格条件。

即使那个从未导入的文件与当前 gate 行为完全无关，只要它在观测范围内发生变化，整次资格运行仍然失败。

这个代价可以接受，因为你明确选择了两个受保护源码目录的固定库存完整性。

需要在报告中准确解释这种失败：

> A protected source inventory integrity failure was observed.

不能由此进一步推出：

> The changed file affected scoring.

后一句需要额外的因果证据。

### 仍然需要收紧的一句话

v3.2 §5.1：

> it freezes all files that could be.

这句话过强。

全量 `.py` 库存只能保证覆盖冻结时存在、属于已登记范围的 Python 源文件。它无法证明 Python 所有可能执行的代码都来自这 21 个文件。

建议改为：

> It freezes every Python source file present within the registered directory scope at freeze time, independently of whether that file will be imported.

这样恰好符合实际证据。

**代价：** 全部资格运行需要额外的磁盘完整性读取，并承受未使用文件改变导致的保守失败。

**反证条件：** 如果实现要求 21 个文件全部出现在 `sys.modules` 才能通过，或者将所有库存文件 basename 直接视为全局禁止名称，那么实现错误，不能依照该实现启动资格运行。

---

# 七、剩余冻结条件及最终执行授权

## 7.1 下一版应提交的最小变更

我建议直接出 v3.3，不再拆 v3.2.1。

| 编号 | 位置 | 关闭标准 |
|---|---|---|
| R07a | §7、§9.4 | F06/F07/F09 的发现不会提前破坏 Stage I 所需的运行完整性 |
| R09a | §5.3、§9.1 | 原始字段白名单、映射、数值特例、身份及排序键唯一性全部确定 |
| R10a | §5.1、§6.2 | 磁盘库存、路径保护范围、名称遮蔽集合分别定义 |
| R10b | §5.1、§6.3、§6.4、§7 | 精确入口、另一侧命中、名称遮蔽、目录新增及文件类型规则一致 |
| R11a | 文首、§5.2、§6.4、§11 | 正确版本引用、执行文件证据时点、异常退出记录、冻结文件不可覆盖 |
| R12 | §2、§5.1、§14.3 | 清单独立生成，历史记录只作经批准的交叉验证，来源不一致时停止冻结 |
| R13 | §3、§6.3、§7、§11 | 已知运行期属性改写明确披露，禁止超出文件完整性的声明 |

R12 另须纠正你本轮给出的 GATE153 行号与先后关系矛盾，以及 `src` 的行级可见性声明。

## 7.2 建议直接写入预注册的 R12 原则

以下文本可以作为规范文字使用。

> **Authority and independent verification of the frozen identity inventory.**
>
> The expected identity multiset must be derivable independently from the registered scoring inputs and the preregistered identity definition, without executing either gate, invoking scoring, or using prediction outcomes to determine membership.
>
> Existing historical artefacts may provide supplementary verification evidence for fields whose independence from scoring has been established. Their provenance, hashes, applicable versions and comparison scope must be recorded.
>
> Historical artefacts must not supply missing identities, resolve identity ambiguity, determine inclusion, or override the independently derived inventory.
>
> An unexplained discrepancy suspends freezing pending investigation. Agreement establishes consistency with the historical reference within the verified scope and does not independently establish correctness.
>
> Extractor source identity, input identity, deterministic generation evidence and validation results form part of the frozen evidence chain.

这段同时解决了你提出的第一、第二、第三问所涉及的授权边界。

## 7.3 当前授权矩阵

| 动作 | 本轮裁定 |
|---|---|
| 修订预注册为 v3.3 | 批准 |
| 编写准备阶段的 extractor | 批准，受 R12 边界约束 |
| 对已登记输入作只读身份验证 | 批准 |
| 使用已有历史产物中获准字段进行交叉验证 | 批准 |
| canonicaliser 使用历史产物进行确定性自测 | 批准 |
| observer 使用合成对象测试拒绝、记录及退出路径 | 批准 |
| 核验 21 个磁盘源码文件的存在性和散列 | 批准 |
| 新增运行期属性写入检测器 | 不要求 |
| 引入 `sys.meta_path` recorder 参加资格判定 | 不批准，维持 §14.5 |
| 复制、改写正式 gate 形成可执行副本 | 本轮尚未批准 |
| 启动任何真实 gate 或新的评分调用 | 本轮尚未批准 |
| 正式冻结 v3.2 SHA-256 | 不批准 |
| 启动 16 次资格运行 | 等待剩余条件关闭 |

---

# 最后裁定

你这次对 R10 的根本修正是正确的。**以冻结时客观存在的文件库存定义磁盘保护范围，解决了依赖未来导入行为才能定义事前清单的问题。**

目前最值得优先处理的是另外两件事。

第一，`__main__` 已经进入库存。如果 observer 将库存 basename 直接用于运行前禁止名称检查，正常 Python 进程就可能全部被拒绝。你目前测试过的 F08 拒绝路径无法证明这一问题不存在。

第二，历史产物可以作为 extractor 的交叉验证证据，但你给出的 GATE153 行号已经直接否定了“所有判定都在调用之前”这一具体论据。修正这个论据，保留独立性要求，不必降低 F10。

**下一版只复核 R07a、R09a、R10a、R10b、R11a、R12、R13。已经批准的四臂、annex A、`ON_P`、P1/P2、保守结果类、完整身份多重集相等及 16 次运行全部保留，不重新讨论。**