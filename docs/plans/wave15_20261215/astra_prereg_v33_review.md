# 裁定：有条件批准，暂不批准冻结，暂不批准复制 gate

**v3.3 的资格设计原则通过。当前文本仍有影响执行确定性和证据解释的内部矛盾，不能直接计算 SHA-256 并签发为不可变执行规范。**

本轮不重开四臂、annex A、`ON_P`、P1/P2、保守结果类、完整身份多重集相等及 16 次运行。这些继续保持。

剩余条件集中在规范内部一致性，无须改变实验设计，也无须通过实际评分来解决。

| 项目 | 裁定 |
|---|---|
| R07a | **关闭**，补一条比较配对规则 |
| R09a | **未关闭，有实质性矛盾** |
| R10a | **设计关闭，库存数字须纠正** |
| R10b | **部分关闭，仍有边界冲突** |
| R11a | **未关闭，观察缺失及取证时点存在冲突** |
| R12 | **部分关闭，历史出处及异常归因须收紧** |
| R13 | **关闭** |
| S3 四个名字 | **批准保留四个** |
| 新增 reason code | **批准增加维度，不批准当前判定逻辑** |
| `frozen/` 目录 | **目录布局批准，补不可覆盖约束** |
| v3.3 原文冻结 | **暂不批准** |
| 复制 gate | **暂不批准** |
| 启动 gate、调用评分 | **未批准** |

本次是对你贴出的变更表及预注册正文的逐项审查。我没有独立读取实际工具源码、冻结 JSON、历史产物或测试日志，因此以下会区分**规范关闭**和**实现已经核验**。你报告的合成测试及交叉验证结果作为提交证据接受，尚不能表述成我独立复验通过。

---

# 一、七条逐项裁定

## R07a — 关闭

**裁定：关闭原条件。**

### 依据

§7、§9.4、§10 现在建立了可以实际到达的分类路径。

我用下面四个情形检验这套规则。

| 情形 | 应有结果 | v3.3 是否支持 |
|---|---|---|
| 八次有效，B 两次不同 | `NON_REPRODUCIBLE` | 是 |
| 八次有效，F09 与 F07 同时发生 | 签发 `NON_REPRODUCIBLE`，同时保留两项发现 | 是 |
| 先观察到重复差异，后来另一次运行无效 | `INCOMPLETE`，保留已观察差异 | 是 |
| 八次有效，重复一致，A0/A1 不同 | `HARNESS_QUALIFICATION_FAILED` | 是 |

原来的不可达问题已经消除。

尤其是这一句应当保留。

> "Stopping at the first match" in Stage II governs only which final class is issued.

它把记录完整性和签发优先级分开了。

### 尚需补齐的一条执行定义

§8、§9.3 没有规定当 F09 已经成立时，F06/F07 如何比较两个各自拥有两次运行的臂。

例如：

| arm | r1 | r2 |
|---|---|---|
| A0 | X | Y |
| A1 | X | X |

比较 r1 得到相同，比较 r2 得到不同。

既然你要求已满足的其他 F 编号都要记录，就不能把这个判断留给执行者。

我建议明确登记同编号重复配对：

- A0r1 ↔ A1r1，A0r2 ↔ A1r2。
- A1r1 ↔ A2r1，A1r2 ↔ A2r2。
- A0r1 ↔ A2r1，A0r2 ↔ A2r2。
- 任一预注册配对不等，记录相应 F06/F07。
- F09 成立时，这些跨臂差异只作为同时观察到的事实，不独立归因为复制效应或参数化效应。

这属于执行规则补全，不重新打开 R07a 的阶段设计。

### 代价

即使很早发现不可重复，也要按计划完成该批次其余可执行的运行。计算成本增加已经被预注册接受。

同编号配对不增加运行次数。

### 反证条件

若控制器仍会因提前发现 F09 而跳过后续计划运行，或者分类器发现 B1 后直接返回、丢弃其他已满足条件，R07a 重新打开。

---

## R09a — 未关闭

**裁定：这是当前最大的冻结阻塞项。**

你解决了白名单应该作用在哪个对象上的问题，但现在 §5.4 和 §9.1 定义了两个不同的 canonical payload。

同一份合法原始输出，两个严格遵守正文不同章节的实现，可以生成不同的哈希。

### 依据一：GATE153 的聚合字段直接矛盾

| 字段 | §5.4 mapping | §9.1 schema |
|---|---|---|
| `total` | 保留 | 保留 |
| `correct` | 保留 | 保留 |
| `acc` | 保留 | 保留 |
| `topn` | 进入 `agg` | 明确排除 |
| `twin` | 进入 `agg` | 明确排除 |
| `by_src` | 未进入 mapping | 必须进入 `agg` |
| `by_study` | 未进入 mapping | 必须进入 `agg` |

这不是措辞精度问题。

假设两个运行只有 `by_study` 不同。

按 §5.4 构造，可能通过重复一致性检查。按 §9.1 构造，F09 必须成立。

资格结果会不同。

### 依据二：GATE82 的结构不一致

§5.4 将以下字段全部放入 `agg`：

```text
mode, collapse, sets, total, n, acc
```

§9.1 则把 `mode`、`collapse` 放在 canonical 顶层。

JSON 对象键排序不能消除结构差异。

### 依据三：行级表示不唯一

§5.4 写的是 `identity` 与 `evidence`，后者看起来是具名对象。

§9.1 写的是有序数组。

例如 GATE153：

```text
[identity, want, n, pred, ok, top3, tissue]
```

如果 §5.4 的 `evidence` 只是解释性字段集合，就应当明确它不构成额外 JSON 层级，并且以 §9.1 注册的数组位置为准。

### 依据四：数值规则仍然冲突

§5.4 第五条写：

> Values are inserted as-is. The one field-specific exception ...

§9.1 则写：

> `float` → `repr(x)`

这会影响 `acc`、`purity` 和其他浮点值。

另外，`top3[1]` 的下标本身也不正确。对于你登记的嵌套列表，`top3[1]` 指第二个候选。你要表达的是：

```text
top3[i][1]
```

还需要明确区分以下两个结果：

```text
repr(1)         → "1"
repr(float(1))  → "1.0"
```

如果 GATE153 的第二元素是整数排名，两条规则生成不同的 canonical 字节。

### 依据五：未知字段规则仍有双重权威

§5.4 将原始顶层和行级对象定义为闭合白名单。

§9.1 又允许 excluded list 中的字段静默丢弃。

假设原始输出新增 `run_id`。

- 按 §5.4，应当 F10。
- 按 §9.1 的现有文字，可以静默排除。

这正是 R09a 原本要求消除的歧义。

### 我的裁定

**保留 §9.1 已登记的 canonical 结构，修正 §5.4 的 mapping，使其忠实描述该结构。**

至少按下表统一。

| 项目 | GATE153 | GATE82 |
|---|---|---|
| canonical 顶层 | `schema, rows, agg` | `schema, mode, collapse, rows, agg` |
| `agg` | `total, correct, acc, by_src, by_study` | `total, n, acc, sets` |
| raw 必须存在、canonical 明确排除 | `topn, twin` | 无 |
| 行级结构 | §9.1 的固定位置数组 | §9.1 的固定位置数组 |
| raw 未登记字段 | F10 | F10 |

并明确以下三层规则。

1. 原始文件先按 §5.4 验证。登记为 raw 必需但 canonical 排除的字段仍须存在。
2. §9.1 提供唯一 canonical 构造规则，包括数值转换及嵌套结构。
3. canonical 构造产生未登记结构属于 F11。不能用 canonical 排除规则放行未知 raw 字段。

`by_src`、`by_study`、`sets` 的动态名称和内部固定字段也应按 §9.1 明确验证。`mode` 是否必须等于 `"B0"`，同样要写明，不能只检查它是否存在。

### §5.4.1 的裁定

三个唯一性检查的设计批准。

但其中这句仍然错误：

> identity uniqueness — ... this is the multiset check of §5.1, restated at the item level

**多重集相等不蕴含身份唯一。**

例如：

```text
expected = {A: 2, B: 1}
observed = {A: 2, B: 1}
```

多重集完全相等，身份仍不唯一。

应当分别登记：

- 冻结阶段检查预期身份的每个 multiplicity 等于 1。
- 冻结阶段检查派生排序键唯一。
- 冻结阶段检查身份元素类型及明确的转换规则。
- 运行阶段检查完整身份多重集相等。

另外，`after the registered coercion` 目前引用了一条没有完整给出的转换规则。必须确定源值允许哪些类型，以及数值身份如何转换，避免 `None` 经过 `str()` 之后变成看似有效的 `"None"`。

### 代价

需要修正文档与 canonicaliser 的一致性，并用合成输入确认同一份输入只有一种预期 canonical 字节序列。

不增加资格运行次数。

### 反证条件

以下任一成立，R09a 均不能关闭：

- 仅改变 `by_src` 或 `by_study`，canonical hash 不变。
- 仅改变 `topn` 或 `twin`，canonical hash 改变。
- 合法 raw 对象存在两种符合预注册的 canonical 表示。
- 未登记 raw 字段能够经由 excluded list 静默消失。
- 同一数值可被两个合规实现分别编码成 `"1"` 和 `"1.0"`。

---

## R10a — 三集合设计关闭，库存数字必须纠正

**裁定：批准 S1/S2/S3 分离，批准 S3 保持四个名字。**

先纠正一个你和我之前都可能被汇总数字带过去的问题。

### 你正文里的库存算术是错的

按 §5.1 实际列出的文件名，双方共有的是：

```text
calllog
eyekb_core
eyekb_states
eyekb_tree_matrix
rewrite_cn
server
softflags
species_route
```

**共 8 个。**

serving 独有：

```text
tree_matrix_helper
verify_db_path_guard
```

**共 2 个。**

repository 独有：

```text
__init__
__main__
corpus_stats
ontology_layer
```

**共 4 个。**

再检查 repository 那一行：

```text
__init__, __main__, calllog, corpus_stats,
eyekb_core, eyekb_states, ontology_layer,
rewrite_cn, server, softflags, species_route
```

这里实际只有 **11 个**，并且没有 `eyekb_tree_matrix`。

因此按你贴出的**实际正文列表**重新计算，正确结果应为：

| 项目 | 数量 |
|---|---:|
| serving | 10 |
| repository | 11 |
| 共有 | **7** |
| serving 独有 | **3** |
| repository 独有 | **4** |
| 两侧文件总数 | 21 |
| 不同 basename 总数 | 14 |

共有七个为：

```text
calllog
eyekb_core
eyekb_states
rewrite_cn
server
softflags
species_route
```

serving 独有三个为：

```text
eyekb_tree_matrix
tree_matrix_helper
verify_db_path_guard
```

**结论是你的原始库存汇总数字正确。无需纠正库存数字。** 上面初步把 `eyekb_tree_matrix` 算成双方共有是错误的，逐项核对后撤回该判断。开头表格中 R10a 的“库存数字须纠正”也一并撤回。

R10a 最终裁定为**关闭**。

### 关于上一轮的 `__main__` 判断

你读现有 observer 得到的反证有效。

我上一轮指出的具体失效路径，只有在实现将 S1 basename 全部用作预加载禁止名单时才成立。

你已说明原实现使用硬编码四名集合，因此我不能把该失效描述成已经存在于原代码中的实际 bug。

v3.3 三集合设计仍然必要，因为它解决了规范承诺与实现覆盖范围不一致的问题。

此外，`runpy.run_path(..., run_name="__main__")` 对 `sys.modules["__main__"]` 的替换发生在 gate 执行期间。正常返回后，原条目会恢复。§5.1、§6.2 中关于 P1 之后该名字仍指向 gate 的句子需要修正。

这不影响 S3 的裁定。

### 代价

可持续维护三个范围，而后续新增受保护文件时，不能自动把其 basename 纳入全局名称禁止名单。

### 反证条件

- S3 的合法基线会因为普通 `__main__` 存在而失败。
- S2 的实际扫描仍然只能观察 S3 中的四名。
- S1 的实际冻结范围与两个目录的登记库存不一致。

---

## R10b — 部分关闭

**裁定：normal 合取、错误侧别、目录成员比较、`NAME_SHADOWING`、F03 精确路径要求均通过。仍有两个边界须统一。**

### 依据

§5.1 现在对 normal 的四项合取是正确的。

```text
S1 身份匹配
AND 文件哈希匹配
AND 属于该臂允许侧
AND 无其他身份违规
```

这消除了合法文件从错误侧加载仍被判 normal 的漏洞。

§6.4、§7 的 F03 也比目录前缀检查严格，批准保留。

### 剩余问题一：S2 的范围大于 S1，分类规则没有闭合

§5.5 规定 F01 目录成员比较只覆盖：

```text
*.py directly inside each registered directory
```

同时明确排除 `.pyc`、`.so`、非 Python 文件。

但紧接着又写：

> F01 if it resolves inside a registered scope but is not in S1

这两条对一个路径位于受保护目录内、没有 S1 源文件身份的实际导入模块可能给出不同结果。

建议明确四种情况。

| 情形 | 裁定 |
|---|---|
| 新增属于 S1 登记类型及目录层级的 `.py` 文件 | F01 |
| 已登记 S1 文件删除、改名、哈希变化 | F01 |
| 非 S1 类型的文件仅出现在目录中 | 不触发 F01 |
| 实际观察到 S2 模块，无法取得符合冻结规则的源身份 | F05，保留实际观察路径及原因 |

若同时满足其他已经明确的身份失败条件，一并记录。

这不要求扩大 F01 的文件类型范围。

### 剩余问题二：F03 与 F04 的记录优先级

§5.1 写错误侧归 F04。

§7 最后一段又写错误侧的入口模块归 F03，其他受保护模块归 F04。

最终规则可以简化为：

- 入口模块与冻结入口不符，记录 F03。
- 其他保护模块来自错误侧，记录 F04。
- 对同一个入口错误，允许保存 `OTHER_SIDE_OBSERVED` 作为观察事实，但明确是否另计 F04。
- 文件本身的磁盘完整性问题独立记录 F01。

我倾向采用 §7 末段已经选择的入口优先规则，避免同一事实在不同实现中产生不同的 F 编号集合。

### 代价

面对没有可验证源身份的实际模块，采用保守失败，可能拒绝部分原本能够正常完成评分的运行。

这与现有资格设计一致。

### 反证条件

- 同一个非 S1 类型的实际观察模块，既能依 §5.5 判为“不属于 F01”，又能依另一段被强制判为 F01。
- 错误侧入口模块在不同 observer 实现中分别产生 F03、F04 或不同的结果组合。
- 同侧合法文件因为哈希相等而绕过其他身份失败条件。

---

## R11a — 未关闭

**裁定：控制器承担最终审计责任的设计批准。当前正文仍然没有形成唯一的取证和失败分类规则。**

### 问题一：§5.2 与 §6.1 的缺失分类相互否定

§5.2 第三条：

> `OBSERVATION_MISSING` is F11.

但 §6.1 的终止表目前是：

| 终止方式 | §6.1 |
|---|---|
| `SystemExit(0)`，P1 缺失 | F05 |
| `SystemExit(non-zero)`，P1 缺失 | F10 |
| 未捕获异常，P1 缺失 | F10 |
| `os._exit()`，P1/P2 缺失 | F05 |
| SIGKILL，P1/P2 缺失 | F05 |

而 §7 的 F05 又引用了 §6.1。

当前文字会允许同一缺失事实生成不同 F 编号。

**建议采用以下统一定义。**

| 事实 | F 编号 |
|---|---|
| 已有观察记录，但必需模块身份无法取得或验证 | F05 |
| 运行前基线违反 S3 | F05 |
| 评分进程异常终止、输出不完整或不可解析 | F10 |
| 注册的观察记录本身缺失 | F11 |
| 必需运行记录、manifest、启动或退出证据缺失 | F11 |

多个独立事实可以同时成立。

例如，未捕获异常导致 gate 中止且 P1 缺失，应当同时记录 F10、F11。

还有一点，§6.1 当前把 SIGKILL 固定写成 P1/P2 均缺失，也不严谨。SIGKILL 可能发生在 P1 已经成功落盘之后。

**终止方式不能覆盖已存在的观察证据。**

终止表应写预期可用性，并明确最终以实际存在且可验证的观察记录为准。

### 问题二：§6.4.1 仍然写错 `gate_path_passed` 的时点

你在提交说明里说：

> 调用 `run_path` 前

正文实际写：

> immediately before `run_path` returns control

两者是不同事件。

后者不能作为启动前取证规则，而且在 `run_path` 未返回时无法保证取得。

改成：

> Immediately before invoking `runpy.run_path`, inside the wrapper, using the exact argument that will be passed to the call.

三项证据应按以下顺序定义。

| 顺序 | 证据 |
|---|---|
| 1 | 控制器登记 `gate_path_declared` |
| 2 | observer 在调用前登记 `gate_path_passed` |
| 3 | observer 根据该路径计算并登记启动时 `gate_sha256` |
| 4 | 调用 `run_path` |

三个证据写成三个独立字段就够了，无须增加观察点。

### 问题三：§4.3 要求的 `sys.path` 轨迹超出了 §6.4.1 实际证据

§4.3 要求：

> before the annex A line and again after the insert

§6.4.1 实际允许取得：

```text
controller pre-launch
observer pre-run_path
P1
P2
```

这些记录可以证明各自时点的路径状态，不能证明 annex A 执行前后两个紧邻时刻的准确状态。

尤其是 A0/A1 根本没有应用 annex A。

我的裁定是**收窄 §4.3 的表述，保持现有观察方式**。

登记为：

- 控制器启动环境。
- observer 调用 `run_path` 前的 `sys.path`。
- P1 的 `sys.path`。
- P2 的 `sys.path`。

明确控制器自身 `sys.path` 不代表受测解释器的 `sys.path`。

没有必要为此插入新的 gate 内部取证代码。

### 问题四：manifest 的封存时点仍须明确

§5.2 第五条规定退出记录写完后不得编辑 manifest。

同时，控制器还需要在进程退出后检查证据、判断缺失、签发最终 verdict。

建议直接写清楚：

1. 启动、退出事件写入控制器的 append-only JSONL。
2. 控制器检查该运行实际存在的证据。
3. 控制器生成并一次性封存最终 manifest。
4. manifest 封存以后只能追加引用原 manifest 的更正记录。

不要把退出事件写入和 manifest 最终封存混为一个时点。

### 代价

异常运行将出现多个 F 编号，这是正常的。

`sys.path` 证据能够支持的结论也更窄，但不会增加新的观察扰动。

### 反证条件

- 同一个 P1 缺失事件仍有多个互斥的规范分类。
- gate 在返回前死亡时，规范却要求从返回事件取得启动前路径。
- 控制器为了补充最终 verdict 必须修改已经被定义为不可编辑的 manifest。
- 报告声称观察到了 annex A 插入瞬间的路径状态。

---

## R12 — 部分关闭

**裁定：库存权威、三项撤回、五字段交叉验证范围均通过。历史出处及独立提取的边界仍须收紧。**

### 依据

§2 的 authority text 和 §5.6 基本解决了原有三个问题。

我接受以下结论：

- `ct in T2G` 的数据依赖论证可以独立讨论。
- `src` 不属于 GATE153 已登记的行级输出字段。
- 比对不一致需要停止冻结并调查。
- 两次确定性生成并不能证明 extractor 的语义一定正确。
- 历史产物只承担限定范围的补充一致性验证。

按你的报告，153/153、82/82 的交叉验证结果是有价值的准备证据。

### 剩余问题一：字节相同不能证明历史执行出处

你在变更表里写：

> Both gates are byte-identical between `panel_ops` and `FROZEN_ARCHIVE` ... so the gate that produced each historical artefact is the gate in the archive.

这个推论仍然不成立。

当前证据能证明：

```text
当前 panel_ops 中的 gate 字节
=
当前 FROZEN_ARCHIVE 中的 gate 字节
```

不能据此单独证明：

```text
历史产物生成时实际执行的 gate 字节
=
当前归档 gate 字节
```

历史执行记录、当时的 manifest、生成器实际记录的源哈希，或者其他可以独立建立关联的出处证据，才能支持后一个命题。

如果没有这些证据，不要求你重新运行 gate，也不要求放弃全部历史比对。

应当将结论登记为：

> The currently inspected gate files are byte-identical across the two locations. The historical artefacts agree with the independently derived inventory within the registered comparison scope. Historical execution-source identity has not been independently established.

将历史产物与当前源码的关联强度如实写入 `EXTRACTOR_VALIDATION.json`。

如果已经存在历史执行来源证据，就引用该证据及其哈希。

### 剩余问题二：“评分前就落盘”仍然是未经证明的表述

你已经撤回全部入选判定发生在评分之前，但变更表仍写：

> fields persisted before the scoring call

你能证明的是这些字段的值来自评分输入、静态常量或已经论证独立于评分结果的计算。

行级 JSON 可能在评分结束后才写出。

统一改成：

> Fields whose values have been established to be independent of prediction outcomes.

不要再用落盘时点证明数据依赖关系。

### 剩余问题三：`exec` 静态片段的授权边界

§2 允许不执行 gate 的独立库存提取。

§5.6 则登记对 `GATE153.py:34-117` 进行 `exec`。

如果该范围已经审查为纯字面量定义、确定性映射构造，且没有加载核心或评分逻辑，我接受把这种行为归入准备阶段的静态映射提取。

但目前登记的三个字符串不存在检查：

```text
query_marker
_load_marker_dbs
open(
```

本身不足以证明被执行片段只有纯映射定义。

因此要补的是**该冻结片段经过静态审核的语义范围及源码身份**。最简单的处理是记录片段哈希、审核结论及允许的构造类型。

不要求因此执行完整 gate，也不要求重写全部映射表。

### 代价

历史比对的出处结论可能降低一级。独立库存仍然可以保留权威，只要其自身来源、确定性和提取规则满足 §2。

### 反证条件

- 历史产物参与填补缺失身份、选择候选、确定 multiplicity。
- 无历史执行出处证据却声称已经证明生成时的源码身份。
- 实际执行的提取片段超出已审核的映射构造范围。
- 发现评分结果参与决定预期身份集合。

---

## R13 — 关闭

**裁定：完整关闭，不新增检测器。**

### 依据

§3.1、§6.3、§7、§11、§14.7 已经形成一致边界。

尤其是你明确披露了：

- GATE82 的运行时属性重新绑定。
- GATE153 的相关运行时行为。
- 文件哈希不能证明运行时对象或属性保持不变。
- 当前资格针对 gate 原有的运行行为。
- 四条禁止性结论。

这是正确的证据范围。

有一处精度修改，建议把 §3.1 的：

> In-memory identity is neither checked nor claimed.

改成更窄的：

> Runtime attribute and callable integrity are neither checked nor claimed.

因为 §6.3 同时登记了 `IDENTITY_REPLACED`，你确实在某种意义上观察运行时模块身份。

另外，§6.1 的表格仍写着 P2 为 `after gate cleanup`，建议同步正文改为：

> Observer atexit callback, subject to the registered callback-order limitation.

### 代价

本轮资格不能回答原始核心函数是否真正被调用、是否被临时替换等问题。

这个限制已经明确接受。

### 反证条件

若报告把文件哈希、P1/P2 身份相等提升为运行时函数完整性证明，或者未来资格问题要求验证原函数调用，R13 的当前边界不再适用，需要新的预注册。

---

# 二、S3 四个名字够不够

## 裁定：够，批准保留四个

```text
eyekb_core
eyekb_states
eyekb_tree_matrix
tree_matrix_helper
```

我不要求将 `server`、`calllog`、`softflags`、`species_route`、`rewrite_cn` 一并加入。

### 依据

§5.1 和 §6.2 已经把三类问题分开。

| 集合 | 要回答的问题 |
|---|---|
| S1 | 已登记受保护源文件的磁盘状态是否保持一致 |
| S2 | 在观察点实际看到哪些来源于两个保护目录的模块 |
| S3 | 哪些具有目标导入语义的名字必须防止被其他路径占用 |

把所有 basename 放进 S3 会扩大预加载拒绝面，也会把普通同名依赖与目标导入污染混为一谈。

没有必要。

### 但你关于 S2 的一句话说得过满

变更表里写：

> S2 is path-based so coverage is not lost as a result.

**这里确实存在覆盖损失，只是可以接受。**

例如一个叫 `calllog` 的模块解析到两个保护目录之外，并且 `calllog` 不属于 S3。

那么：

- S1 可以完全正常。
- S2 不会因为该外部来源而将其列为受保护路径命中。
- S3 不检查这个名字。
- 因此该外部同名模块不会因名称遮蔽规则触发 F04。

S2 可以保留两个目录内实际模块的路径覆盖，无法承担所有外部同名模块的名称保护。

建议把原句改成：

> S2 preserves path-based observation coverage within the registered directories. External name-shadowing coverage is deliberately limited to S3.

### 代价

明确放弃 S3 之外名称的全局遮蔽检测保证。

这一点应进入 §5.1 的范围声明，无须增加检测器。

### 反证条件

如果后续静态依赖证据表明某个被排除的名称实际承担资格所依赖的目标模块导入语义，且外部同名解析会改变受测对象选择，那么四名集合不再充分。

仅仅因为某个文件存在于两个目录中，不构成扩充 S3 的理由。

---

# 三、`SCORING_EXCEPTION` / `ITEM_SET_MISMATCH` 是否越界

## 裁定：不越界。保留分类维度，撤回当前二分逻辑

你主动区分观察事实和可能的异常背景，这个方向合理。

但 §5.6、§9.4、§14.9 现在引入了三个新的错误推论。

### 错误一：F10 并不等于身份集合不一致

§7 的 F10 同时包括：

- gate 中止。
- 缺项或多项。
- 非法原始字段。
- 非有限数值。
- 不可转换数值。
- JSON 解析失败。
- 输出不完整。

假设一份输出包含 `NaN`，身份多重集完全相等，stderr 也没有评分异常。

按现有 §9.4，应被记成 `ITEM_SET_MISMATCH`。

这是误分类。

### 错误二：stderr 中存在异常，不能证明集合短缺由该异常造成

可能同时发生：

- 某项评分异常。
- 另一项独立缺失。
- 一项额外输出。

你目前写的是：

> it may not be reported as a missing or extra item

这会压制已经观察到的身份差异，违反 §7 自己登记的完整记录原则。

还有一种更直接的情形。

GATE153 在 `T2G` 判定之前调用评分。如果异常发生在一个独立注册库存原本就不会纳入的候选上，那么发生异常也未必减少预期身份集合中的任何成员。

因此：

> The eligible set is by construction larger than the emitted set.

这句话过强，必须删除。

### 错误三：没有 stderr 异常不等于不存在异常

没有观察到相应 stderr 记录，可能有多种原因。

同样，评分调用抛出异常也不能自动归因于基础设施故障。

现有证据最多支持“观察到了评分调用相关异常”。

### 我批准的登记方式

允许多个 reason code 同时存在。

| reason code | 触发依据 |
|---|---|
| `ITEM_SET_MISMATCH` | 有可比较的实际身份记录，且完整身份多重集不相等 |
| `SCORING_EXCEPTION` | 存在可归属于评分调用的异常证据 |
| `OUTPUT_PARSE_FAILURE` | 无法解析所要求的原始输出 |
| `RAW_SCHEMA_VIOLATION` | 违反原始白名单、必需字段等要求 |
| `INVALID_NUMERIC_VALUE` | 非有限或禁止的数值 |
| `GATE_ABORTED` | gate 未正常完成 |

这些名字可以沿用工具已有的对应名称，不要求为了命名修改评分路径。

建议 §9.4 直接采用以下规范文字：

> F10 reason codes are non-exclusive. An observed identity-multiset difference is recorded as `ITEM_SET_MISMATCH` whenever the necessary comparison evidence is available. Evidence of an exception originating from a scoring call is additionally recorded as `SCORING_EXCEPTION`. The presence or absence of such evidence does not suppress an observed identity difference and does not independently establish its cause. If the output is unavailable or unparseable, item-set equality is recorded as not assessable. Every applicable F10 condition invalidates the run.

### 代价

一次无效运行可能同时有多个 reason code，报告不再自动把异常归因于基础设施。

换来的是证据完整性，以及对不确定因果关系的正确处理。

### 反证条件

- 有评分异常便不再记录已经观察到的集合差异。
- 没有评分异常便把所有 F10 归类为集合差异。
- 没有可解析输出，却报告身份集合已经确认不相等。
- 仅凭 stderr 便认定篡改或基础设施故障。

**无需删除整个新增维度。删除错误的互斥和因果推断即可。**

---

# 四、`frozen/` 与 §11 的存储约定

## 裁定：目录名和当前树形布局批准，不要求重命名

基于你贴出的 R11a 约束，下面这个布局成立。

```text
wave15_20261215/
  FROZEN_INPUTS.json
  frozen/
    EXTRACTOR_VALIDATION.json
    frozen153.json
    frozen82.json
  qualifications/
    <qualification_id>/
  dist/
    gates/
    observer/
  out/
    <qualification_id>/
```

我没有看到必须把 `frozen/` 改成大写目录，或者必须把 `FROZEN_INPUTS.json` 移入该目录的理由。

但 §11 的不可覆盖约束目前只充分保护了入口 JSON 文件。

## 需要补的是被引用文件的不可覆盖性

假设第一次冻结：

```text
FROZEN_INPUTS.json
    └── frozen/frozen153.json    SHA = X
```

后来产生新的输入版本：

```text
FROZEN_INPUTS_Q2.json
    └── frozen/frozen153.json    SHA = Y
```

即便第一次的 `FROZEN_INPUTS.json` 一字未改，第一次依赖的实际文件仍然被覆盖了。

只保留旧哈希不能恢复旧内容。

### 推荐保持当前首批布局，后续新增输入采用独立目录

```text
frozen/
  EXTRACTOR_VALIDATION.json
  frozen153.json
  frozen82.json

  <new_freeze_id>/
    EXTRACTOR_VALIDATION.json
    frozen153.json
    frozen82.json
```

也可以采用其他不可覆盖存储方式。没有必要为首批重新搬迁已经生成的文件。

需要登记的规则只有：

> Every frozen artefact referenced by a frozen input manifest must remain retrievable at its recorded content identity. This applies transitively to inventories, validation records and tool sources. A later freeze may reuse byte-identical artefacts or create new immutable objects, but must never overwrite an artefact needed by an earlier freeze.

### 另一个需要明确的地方

§11 同时列出了：

```text
tools/observer.py
dist/observer/
```

以及其他工具的两个位置。

§5.1 冻结的工具哈希必须对应实际执行版本。若 `dist/observer/` 只是部署副本，则在启动前验证部署副本和登记源码的字节身份一致。

最终承担运行判定和 manifest 封存职责的控制器源码，也应纳入工具身份记录。它在 v3.3 中已经获得了实质性的判定职责。

### 代价

增加少量冻结存储空间。允许相同内容复用，不要求每轮完全复制所有材料。

### 反证条件

任一旧 manifest 虽能找到原哈希记录，却无法取得对应的原始字节，或者实际执行工具与冻结工具无法建立身份关联。

---

# 五、另外发现的几处文字与证据同步问题

以下不单独改变七条裁定，但应在下一稿一起清理。

| 位置 | 问题 | 修改 |
|---|---|---|
| 提交说明与变更表 | extractor 合成断言分别写 26、25 | 按最终测试记录统一 |
| §9.1 | 仍写 `There is no occurrence_index in v3.2` | 改成当前版本或删除版本号 |
| §6.1 | P2 表格仍写 `after gate cleanup` | 与正文的有限顺序保证一致 |
| §5.1、§6.2 | 将 `__main__` 替换延伸到正常返回后的 P1 | 改为 gate 执行期间 |
| §4.2 | 由有限静态检索得出 `no path confound` | 收窄为未发现已登记的直接路径依赖 |
| §5.1 randomness | 由两个 gate 无 `random` 字面量得出 `none needed` | 登记未发现直接随机调用，依赖栈仍由 F09 检验 |
| §2 与 §4 | A0 原地运行的授权没有单列 | 与复制版本运行一样明确为待批准 |
| 变更表 | R10a 实际实现与假设失效模式混在一起 | 区分原实现覆盖不足和假设 basename 实现的误拒绝 |

其中 §4.2 尤其注意，搜索几个路径相关标识符没有命中，不能证明绝对不存在路径依赖。A0/A1 的复制一致性对照仍有必要，保留即可。

---

# 六、冻结前剩余条件清单

下一版建议叫 **v3.4**，因为涉及 canonical 构造、失败分类及证据规则的实质性修正。当前 v3.3 尚未冻结，不需要开启新资格批次。

我把待处理事项压缩为六项，避免继续扩张审查范围。

| 编号 | 必须关闭的内容 | 关闭标准 |
|---|---|---|
| R07b | 重复不一致时的跨臂配对 | F06/F07 有唯一、提前登记的记录规则 |
| R09b | §5.4 与 §9.1 统一 | 同一合法输入只允许一种 canonical 字节表示 |
| R10c | S1/S2 范围及 F03/F04/F05 边界 | 每类已登记情形都有明确的失败归属 |
| R11b | 缺失记录、终止表、路径取证、manifest 封存、冻结依赖不可覆盖 | 证据时点和失败分类无内部冲突 |
| R12a | 历史执行出处、字段独立性、静态提取片段 | 结论强度不超过已有证据 |
| R12b | F10 reason code | 非互斥、保留全部观察事实、不推断未证明的原因 |

**该清单不要求新增实验臂、增加资格运行次数、增加运行时检测器、修改评分规则或改变正式 gate。**

---

# 七、当前授权边界

| 动作 | 裁定 |
|---|---|
| 继续修订预注册及变更表 | 批准 |
| 静态检查已有源码与历史出处记录 | 批准 |
| 修正准备工具 | 批准 |
| 用合成记录验证分类、canonicalisation、observer 和控制器 | 批准 |
| 重新生成尚未正式签发的准备材料，并保留已有版本 | 批准 |
| 将 v3.3 当前原文冻结为执行规范 | **不批准** |
| 创建 A1 字节副本 | **暂不批准** |
| 创建 A2 annex A 副本 | **暂不批准** |
| 执行 A0 原地 gate | **未批准** |
| 执行 A1/A2/B | **未批准** |
| 调用 `query_marker` 或开展实际评分 | **未批准** |
| 修改正式 gate、核心或评分逻辑 | **未批准** |

## 最终意见

这轮七条中，**R07a、R10a、R13 已经关闭。R10b、R12 的主要设计成立。R09a、R11a 仍然存在可以直接改变执行结果或证据解释的矛盾。**

最需要先处理的是 R09b。现在的 §5.4 和 §9.1 连哪些字段进入哈希都没有达成一致。在这个状态下冻结，未来出现相同或不同的 canonical hash，都可能无法判断它是否符合事先登记的比较对象。

第二优先级是 R11b 和 R12b。一次异常运行究竟留下什么证据、触发哪些失败、哪些事实可以归因，必须在看到真实输出之前决定。

**S3 保持四名，`frozen/` 保持现名，新增 reason code 保留。你的实验设计无须推倒重来。下一稿集中关闭上述六项即可。**