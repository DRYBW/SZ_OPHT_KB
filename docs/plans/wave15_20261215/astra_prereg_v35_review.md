# v3.5 审阅裁决

**v3.5 暂不可冻结。** R12 关闭，R09a 原阻断反例关闭，但仍有一个数值等价域问题需要明确。R10b 的目录边界关闭，身份归属还剩一处规范冲突。R11a 是当前主要阻断项，§6.1.2 的列结构可以接受，行覆盖和多行合成规则均未达到它自己声明的确定性要求。

本次按你贴出的预注册全文和变更表进行文本审阅。33/33、旧代码 11 条失败、产物哈希及提取器验证结果均作为你提交的验证证据，我没有独立运行或复核这些文件。

## 一、裁决总表

| 编号 | v3.5 裁决 | 剩余问题 |
|---|---|---|
| R09a 原 FC1 反例 | **关闭** | 封闭类型域有效 |
| R09a 数值域 | **待补充** | 浮点解析前后的等价关系尚未登记 |
| R10b 边界一 | **关闭** | §5.1 有一处措辞需要同步 |
| R10b 边界二 | **部分关闭** | 已定位到保护范围之外与无冻结身份仍有交集 |
| R11a 列结构 | **关闭** | 接受九列结构 |
| R11a 证据状态覆盖及唯一性 | **未关闭，阻断冻结** | 缺行、重叠、主归属及证据陈述问题 |
| R12 | **关闭** | 两处文字同步，不重开实质条件 |
| `.v2` 版本处理 | **接受** | 在下述数值域处理不改变既有合法输入表示的前提下 |
| 冻结 | **暂不批准** | 见第六节 |

四臂、annex A、`ON_P`、P1/P2、16 次运行、R07a、R10a、R13 以及此前已接受的比较框架均保持原裁决。

---

# 二、R09a —— 原反例关闭，补齐数值等价域

## 2.1 原反例已经被排除

我接受你的方案 A。

现在的规范明确给出了三个必要条件：

- 每个保留位置具有唯一允许类型。
- 嵌套 aggregate 的叶字段集合及类型均受约束。
- 在渲染之前拒绝越域输入。

因此原构造中的 `1.0` 和 `"1.0"` 已经不能同时作为同一位置的合法输入。`true` 与 `1`、`1` 与 `1.0` 同理。

六条补充测试满足上次提出的验证要求。特别是：

**接受 `.v2` 继续使用。**

你报告的两份真实产物 canonical 哈希均保持不变，支持这次修改属于输入域收紧。这里没有理由仅因修复类型检查而强制升级表示版本。

不过，两份真实产物字节不变只能证明这两份产物的兼容性。一般性的兼容性还要由构造规则未变来保证。当前文本基本满足这一点。

## 2.2 仍有一个可以直接构造的反例

你要的那一行，在 GATE82 的 `purity` 或任一 gate 的 `acc` 位置：

```text
0.5    vs    0.50000000000000001
```

其余 raw 内容完全相同。

在通常的 Python JSON 浮点解析语义下：

| raw JSON 数字 | 解析为 Python float | `repr` | canonical |
|---|---|---|---|
| `0.5` | `0.5` | `0.5` | `"0.5"` |
| `0.50000000000000001` | `0.5` | `0.5` | `"0.5"` |

两者都是合法 JSON 浮点形式，也都符合你目前登记的字段类型。

这个构造是否构成 FC1，取决于你所说的 **retained value** 究竟是什么。

- 若是 JSON 数字所表达的精确十进制数学值，两者不同，FC1 仍然成立。
- 若是登记解析器产生的有限 binary64 浮点值，两者相同，可以合法地归入同一等价类。

你当前没有明确选择。§9.1 同时出现了 `raw inputs`、`JSON lexical form`、`repr` 和 `Values compare exactly`，还不足以唯一决定这一点。

这是数值语义问题，与原来的类型碰撞分开处理。

### 我的裁决

采用与你现有实现最接近的第二种定义即可，无须引入 Decimal，也无须改变评分或容差。

建议直接登记：

> Integer and floating-point token classes are distinguished before rendering. A retained floating-point value is defined as the finite IEEE 754 binary64 value produced by the registered JSON decoder. Distinct JSON numeric spellings that decode to the same binary64 value are explicitly equivalent. Canonicalisation compares the resulting floating-point representations without tolerance. Non-finite decoded values are rejected as F10.

再明确 `-0.0` 与 `0.0` 的处理。若继续使用 Python `repr`，二者将保留不同表示，登记这一现状即可。

补充验证只需要覆盖以下语义：

| 输入 | 预期 |
|---|---|
| `0.5` / `0.50000000000000001` | 按明确登记的 binary64 等价规则相同 |
| `0.5` / `0.5000000000000001` | canonical 字节不同 |
| `-0.0` / `0.0` | 按登记的符号零规则处理 |
| `1e400` | F10，不能进入 canonical |

这不会引入统计容差。浮点解析产生的表示等价与评分比较容差是两件独立的事。

## 2.3 两处顺手修正

第一处，§9.1 类型表规定：

```text
top3: list of [string, integer]
```

后面的 Shape 段却写成：

```text
top3 must be a list of 2-element lists [string, number]
```

统一为 `[string, integer]`。

第二处，建议明确 raw JSON 对象禁止重复成员名，并在解析阶段以 F10 拒绝。否则一个采用普通字典解码的实现可能在 whitelist 检查之前就覆盖前面的同名值。若你的现有解析器已经拒绝重复成员，直接把规则写进规范即可。

**R09a 的原始类型域 blocker 已经关闭。不要再修改 envelope、字段顺序、identity 表示或版本字符串来解决上述数值问题。**

---

# 三、R10b —— 目录边界成立，身份归属还有一个交集

## 3.1 边界一关闭

§5.5 的四类区分现在可以接受。

| 事实 | 归属 |
|---|---|
| 注册目录层级新增 `*.py` | F01 |
| S1 文件删除、改名、哈希变化 | F01 |
| 非注册类型文件仅存在 | 不触发 F01 |
| 实际观察到 S2 模块但无法获得冻结源身份 | F05 |

尤其接受你对 `.so` 的处理。没有必要扩大 S1 的文件类型范围。

§5.1 仍保留了略宽的表述：

> a file within either registered directory scope is absent from S1

虽然它引用了 §5.5，建议直接改成：

> a file of the registered S1 type and directory depth is absent from the frozen member set

这样 §5.1 单独阅读时也不会扩大 F01。

## 3.2 边界二的主归属原则接受

以下规则接受：

- 入口模块的错误目标归 F03。
- 非入口模块的已证实错误侧或名称遮蔽归 F04。
- 同一事实不重复计数。
- 独立的磁盘完整性事实仍可触发 F01。
- 无法确定身份时不能声称已经定位错误来源。

不过，你的 §7 最后一段又把两个不同的证据状态合在了一起。

## 3.3 剩余反例

构造如下：

```text
module name     = eyekb_core
is entry        = true
resolved path   = /opt/elsewhere/eyekb_core.py
path verified   = true
file readable   = true
S1 counterpart  = none
```

这里已经获得了可核实的实际路径，它明确位于两个保护范围之外。

按 §7 的 precedence 表：

> entry module has a name in S3 and resolves outside both protected scopes

应当是 **F03**，保留 `NAME_SHADOWING` 标签。

但按同一节紧随其后的文字：

> A module whose `__file__`/`__spec__.origin` cannot be resolved, **or which has no frozen S1 counterpart**, is recorded as ... F05 ... It does not become `NAME_SHADOWING`, and it does not become F03.

又应当是 **F05**。

这两条都适用于同一证据状态。

问题出在：

```text
没有取得实际身份
```

和

```text
取得了实际身份，但它不对应任何冻结身份
```

仍被统称为 identity unavailable。

### 要求的修订

把判定拆为两个证据维度。

| 实际位置能否核实 | 与冻结范围的关系 | 处理 |
|---|---|---|
| 不能 | 未知 | F05，不作位置断言 |
| 能 | 位于两保护范围之外，入口模块 | F03，记录 `NAME_SHADOWING`（若满足 S3） |
| 能 | 位于两保护范围之外，非入口 S3 模块 | F04，`NAME_SHADOWING` |
| 能 | 位于 S2 内，但不能取得要求的冻结源身份 | F05，保留实际路径 |
| 能 | 位于已冻结错误侧，入口模块 | F03 |
| 能 | 位于已冻结错误侧，非入口模块 | F04 |

对已经核实的独立事实继续按现有规则记录。

另外，§5.1 最后一行关于 S3 解析到两个范围之外，直接写 F04 时也应补上非入口限定或明确引用入口优先规则。

还有一个术语细节需要统一。按 §6.3 定义，`OTHER_SIDE_OBSERVED` 要求解析到另一个受保护目录。解析到两个范围之外只满足 `NAME_SHADOWING`，不能仅凭这一事实同时赋予 `OTHER_SIDE_OBSERVED`。

**这一处改完，R10b 即可关闭。无须重新设计 S1/S2/S3。**

---

# 四、R11a —— 主要阻断项

## 4.1 九列结构接受

你的担心是对的。当前问题主要在行覆盖与合成规则。

九列已经足够：

| 列 | 裁决 |
|---|---|
| evidence state | 接受 |
| source | 接受 |
| moment | 接受 |
| necessary evidence | 接受 |
| primary F | 接受 |
| co-existing F | 接受 |
| reason code | 接受 |
| per-run verdict | 接受 |
| strongest claim allowed | 接受 |

不要求再加列。

但我要指出，§6.1.2 目前证明的是：

> 每一行自身至多写一个 primary F。

你所声明的确定性则要求：

> 每一个登记的证据状态，经过所有适用规则的合成之后，恰好得到一个确定的 primary、失败集合和 verdict。

前者不能推出后者。

## 4.2 第一个直接反例：第一行和失败行同时成立

构造：

```text
P1 = present
P2 = present
output = parseable
all values = admissible
item set = expected
entry module = verified wrong-side entry
```

它同时满足：

| §6.1.2 的行 | 判决 |
|---|---|
| all points present, output parses, every value inside its declared domain, item set equals frozen | `VALID_RUN` |
| entry module resolved to the wrong side, hashes match | F03，`INVALID_RUN` |

这已经足以反驳唯一判决表的确定性。

第一行应当变成所有失败规则求值之后的默认结果：

> `VALID_RUN` is issued only after all applicable Stage I predicates have been evaluated, all required evidence has been verified, and the resulting Stage I failure set is empty.

这也与 §9.4 保持一致。

不要让 `VALID_RUN` 作为一个只检查输出和观察点存在性的独立正向匹配行。

## 4.3 第二个直接反例：没有唯一的主失败

构造：

```text
P1 = present
P2 = absent
output = parseable
item set = expected
one retained value = wrong type
```

适用两行：

| 事实 | primary |
|---|---|
| P1 present, P2 absent | F11 |
| output parses, a value outside its declared type domain | F10 |

两行的事实彼此独立，入口特异性规则不能解决这个交集。

失败集合可以确定为 `{F10,F11}`，run verdict 可以确定为 `INVALID_RUN`，但 **primary 仍然无法确定**。

同样的问题还存在于：

- F01 + F08
- F03 + F11
- F05 + F10
- F01 + F03 + F11

解决办法不需要枚举所有交集。增加一个规范性的全局主归属规则即可。

我建议分三步：

1. 对同一事实先适用已有的局部特异性规则，例如入口 F03 优先于同事实 F04。
2. 对所有独立事实求并集，完整保留失败编号与 reason codes。
3. 在该集合上用登记的固定全序选择报告用 primary。

具体全序可以由你选定。它只改变报告排序，不改变事实、失败集合或 run verdict。

如果你希望保留目前表中两个例子的主归属，即缺少两个观察点且无输出时 F11 为主、入口文件哈希变化时 F01 为主，登记的全序要与之相容。评分异常那一行也必须与所选顺序统一。

还有一点，很多行的 reason code 仍为 `—`。如果你坚持规范中的“确定的主 reason”，需要明确无专门 reason 时是否直接以 F 编号作为主 reason，或者给出固定的其他映射。否则目前的形式化承诺仍然没有完整实现。

## 4.4 你要求点名的缺失证据状态

下面是我逐项对照 §4.3、§5、§6、§7 和 §9.4 后确认缺失或覆盖不完整的状态。

这些全部来自已有要求，没有新增检测器。

### A. 启动、退出与证据链

| 缺失状态 | 依据 | 应保留的处理 |
|---|---|---|
| 有 start，无 exit，其他证据可能完整 | §5.2 | F11，`TERMINATION_UNKNOWN` |
| 必需 start 记录缺失 | §6.1.1 | F11 |
| manifest 缺失或无法核实 | §6.1.1、§7 | F11，批次 `INCOMPLETE` |
| `gate_path_passed` 缺失 | §6.4.1 | F11，`OBSERVATION_MISSING` |
| 其他必需启动证据缺失 | §6.1.1、§6.4 | F11 |
| 观察文件存在但截断、损坏、无法验证 | §5.2、§7 | F11，证据不可用 |
| 输出被覆盖、run_id 冲突、证据链断裂 | §7 F11 | F11 |
| 未通过启动前检查，因此没有启动受测进程 | §4.1、§6.2、§7 | 原有检查失败保留，明确未执行阶段的证据适用性 |

最后一行尤其重要。

例如空 `EYEKB_GATE_CORE_ROOT` 已规定在启动前触发 F08。此时 P1/P2、评分输出和受测进程退出记录根本没有生产机会。

必须区分：

```text
required but absent
```

与

```text
not applicable because launch was refused
```

否则所有启动前拒绝都会额外产生 F10、F11，甚至把未启动写成异常终止。

不需要增加观察点，只需要定义证据的适用阶段。九列中的 necessary evidence 可以使用 `not applicable`。

### B. 观察点与进程结果

目前的表把观察点组合和输出状态捆得太紧。

| P1 | P2 | 输出 | 当前覆盖 |
|---|---|---|---|
| absent | absent | 完整合法 | **缺失** |
| absent | present | 不可解析 | **缺失** |
| absent | present | 缺失 | **缺失** |
| present | absent | 不可解析 | F11 有行，F10 缺少对应的通用行 |
| present | present | 缺失 | **缺失** |
| present | present | 完整合法，但进程异常终止 | **缺失** |

最后一个状态完全可能成立。观察和输出均已落盘，进程随后异常终止。

§6.1.1 将异常终止登记为 F10，但 §6.1.2 没有独立的通用异常终止行，反而可能匹配第一行 `VALID_RUN`。

同样，评分调用抛出异常却没有留下任何可解析输出，也需要能够登记 `SCORING_EXCEPTION`。现有 scoring exception 行要求 `item set short`，对于根本没有 item set 的情况无法适用。

### C. 磁盘、复制和身份

| 缺失状态 | 对应失败 |
|---|---|
| 注册范围新增 `*.py` | F01 |
| S1 文件删除或改名 | F01 |
| gate 原件磁盘哈希变化 | F01 |
| 复制件或 annex A diff 不符合登记内容 | **F02，整张表都没有这一编号** |
| 入口解析到同一侧错误文件，文件自身哈希合法 | F03 |
| 非入口 S3 模块解析到两个范围之外 | F04 |
| `IDENTITY_REPLACED` | F04 |
| `SAME_SIDE_SET_CHANGED` | F04 |
| 预期入口在完整的观察记录中不存在 | F05，依已登记的必要身份规则 |
| 输入文件预后哈希不一致 | F08 |

其中 F02 缺失是独立的阻断事实。

§7 明文规定 F02 为 Stage I hard failure，§9.4 也规定触发 F02 的 run 无效，而唯一规范判决表不能产生 F02。

### D. raw 输出与 canonical 构造

| 缺失状态 | 处理 |
|---|---|
| raw 缺少 whitelisted key | F10，`CANONICALISATION_REJECTED` |
| raw 出现额外 key | F10，同上 |
| raw 容器或嵌套结构非法 | F10，同上 |
| 非有限值或无法表示的数值 | F10，同上 |
| 观察证据完整，输出文件本身不存在 | F10 |
| canonical 构造产生未登记字段 | F11，§5.4 规则 4 |
| 已通过 raw 检查，但不存在要求的 rendering rule | F11，§9.1 |

可以把前几种合并成一条完整的 raw schema/domain rejection 规则，无须每个字段单列。

有一点必须保留：raw 不合格和工具构造缺陷目前分别归 F10、F11。扩展通用行时不要把两者重新合并。

## 4.5 建议把表改成可合成的事实规则表

我不要求你把上述所有 P1/P2、输出、退出方式、磁盘状态的笛卡尔积全部展开。

那样表会迅速失去可维护性。

更合适的做法是保留你现在的九列，把证据条件拆成原子事实，并在表之前登记合成规则。

例如：

| 原子证据事实 | F | reason |
|---|---|---|
| 必需 P1 记录缺失 | F11 | `OBSERVATION_MISSING` |
| 必需 P2 记录缺失 | F11 | `OBSERVATION_MISSING` |
| 必需退出记录缺失 | F11 | `TERMINATION_UNKNOWN` |
| 已观察到异常终止 | F10 | 登记的终止原因 |
| 必需输出不存在或不可解析 | F10 | `CANONICALISATION_REJECTED` |
| raw schema/domain 检查失败 | F10 | `CANONICALISATION_REJECTED` |
| 实际执行的身份多重集比较失败 | F10 | `ITEM_SET_MISMATCH` |
| 有评分调用异常证据 | F10 | `SCORING_EXCEPTION` |

其余 F01–F05、F08、F11、F12 按同一结构登记。

然后明确：

```text
Applicable facts
    ↓
局部同事实归属与去重
    ↓
全部独立触发条件的并集
    ↓
固定规则选择 primary
    ↓
failure set 为空且全部必要证据已核实 → VALID_RUN
其余情况按登记规则 → INVALID_RUN
```

这样既可处理多项事实并存，也不会为了补一个组合再写十行。

这是我对 R11a 行覆盖问题的主要建议。

---

## 4.6 仍存在四处直接文字冲突

这些不是新增审阅条件，均来自你已经承诺统一的范围。

### 冲突一：P1 的 `sys.path` 时点仍然写错

§6.1：

> P1 — `runpy.run_path(<gate>)` returns to the observer

§6.4.1：

> P1 — the path state when the gate's module body begins executing

两者分别是 gate 模块体执行完成之后与开始执行之时。

应将 §6.4.1 修正为：

> The measured interpreter's path state when `runpy.run_path` has returned to the observer.

这一处必须改。否则你在 §4.3 收窄的取证承诺，又在 §6.4.1 被扩大了。

控制器 `sys.path` 与受测解释器 `sys.path` 的区分接受。`gate_path_passed` 的四步顺序也接受。

### 冲突二：观察记录缺失仍然被推断为观察点未到达

§6.1.2 中两行最强陈述分别是：

> P1 was not reached

> P2 was not reached

仅凭记录缺失无法支持这两句话。

可能的事实是观察点已经到达，但在写入记录期间发生中断，或者记录发生损坏。

应改为：

> No verifiable P1 observation record was available.

以及对应的 P2 版本。

若另有证据能够证明执行流没有到达某个点，可以基于该独立证据作更强陈述。不能从缺失本身推出。

同样，§5.2 的 `absence plus its cause` 应允许 cause 为 `unknown`。

### 冲突三：`SCORING_EXCEPTION` 与 `ITEM_SET_MISMATCH` 的并存

§6.1.2：

```text
SCORING_EXCEPTION (+ITEM_SET_MISMATCH)
```

§9.4 的 `SCORING_EXCEPTION` 行：

```text
can co-occur with: CANONICALISATION_REJECTED
```

并且写道：

> it may not be reported as a missing or extra item

而下面的 `ITEM_SET_MISMATCH` 行又写可以与 `any` 并存。

我接受以下处理，建议作为唯一规范：

| 已取得的证据 | reason codes |
|---|---|
| 评分异常，输出无法解析 | `SCORING_EXCEPTION` + `CANONICALISATION_REJECTED` |
| 评分异常，输出可解析，实际比较确认短缺 | `SCORING_EXCEPTION` + `ITEM_SET_MISMATCH` |
| 评分异常，没有执行身份比较 | 不得登记 `ITEM_SET_MISMATCH` |
| 无评分异常，实际比较失败 | `ITEM_SET_MISMATCH` |

第二行允许报告已观察到的集合差异，同时禁止将其归因为篡改、擅自排除或其他未经证明的原因。

此外，§5.6 末句仍然保留了旧逻辑：

> F10 firing without such an exception stands as a completeness failure.

这恰好重新引入了你在 v3.5 已经承认并修复的 F10 过度归类问题。

直接撤回。F10 本身不足以支持 completeness failure。

### 冲突四：`os._exit()` 的 P1 可用性自相矛盾

§6.1 写道：

> may be present or absent ... so P1 exists whenever `os._exit()` is reached

同一单元格前后不相容。

`os._exit()` 可以发生在 `run_path` 返回之前，P1 也可能早已完成。

改为仅保留：

> P1 may be present or absent, depending on when termination occurred relative to the verified P1 write.

终止表依然只说明预期可用性。这个设计接受。

---

## 4.7 manifest 生命周期关闭

这一部分我明确关闭，不再要求重写。

```text
append-only start / exit events
→ controller verifies available evidence
→ one-time manifest generation and sealing
→ hash-referenced appended corrections
```

已经消除了 exit event 和 manifest sealing 混为同一时刻的原冲突。

后续只需让唯一判决表完整覆盖记录缺失、损坏以及 manifest 缺失等既有失败条件。

manifest 本身缺失时，F11 与 `INCOMPLETE` 可以由控制器或批次记录承载，不能要求在不存在的 manifest 内记录它自身的缺失。

---

# 五、R12 —— 关闭

三项实质条件均接受。

## 5.1 三个命题已经分离

| 命题 | 裁决 |
|---|---|
| independent extraction | 接受登记的证据范围及其独立性定义 |
| historical consistency | 接受限定字段内的一致性陈述 |
| historical provenance | 接受明确登记为 `not established` |

尤其是这句话：

> Historical execution-source identity has not been independently established.

可以作为后续报告不得越过的上限。

我不要求为了建立历史出处去运行 gate，也不要求废弃历史产物。现有材料足以作为限定范围内的交叉验证证据。

## 5.2 逐 gate、逐字段登记接受

GATE153 的五个字段以及 GATE82 的七个字段已经分别登记，历史产物路径和完整 SHA-256 也已列出。

字段独立性的论证采用数据来源与依赖关系，原先依赖 `query_marker` 前后顺序的错误论证已经撤回。

这一点通过。

## 5.3 `exec` 边界接受

接受当前限定范围：

- 固定的 84 行。
- 固定 SHA-256。
- 正面登记允许构造。
- 明确包含局部函数、循环和 `ARGS` 条件。
- 明确登记 `ARGS=[]` 与所选分支。
- 不主张独立于 gate source。

这里接受的是预注册定义下的**完整 gate 执行独立性和评分结果独立性**。

建议把 §5.6 的：

```text
preparation-stage static mapping extraction
```

改为：

```text
preparation-stage execution of the registered mapping-construction fragment
```

因为 `exec` 确实执行了该片段。精确表述有助于防止以后有人把“不运行完整 gate”扩大成“没有执行任何来自 gate 的源码”。

不因此重开 R12。

另一处文字同步是 §5.7 GATE153 的 Withheld 列表包含 `genes`，但 §5.3 已经明确 GATE153 根本不输出该字段。删去即可。

**R12 CLOSED。**

---

# 六、冻结前必须同步的文件身份

还有一处独立于四项实质审阅的冻结文本错误。

§11 当前仍然写着：

```text
PREREG_WAVE15A_v3_3.md
CHANGES_v3_2_to_v3_3.md
```

而且后文声称：

> Both references are corrected above

实际上未同步到 v3.5。

这会直接影响 §0 所要求冻结的 governing document 身份。必须改成最终提交版本的实际文件名。

此外，§9.1 登记 canonicaliser 的实现位置为：

```text
dist/observer/canonicalise.py
```

§11 又把：

```text
tools/canonicalise.py
```

列为被 `FROZEN_INPUTS` 哈希的源文件。

两者可以同时存在，但需要明确哪个是实际被执行的文件，以及冻结哈希如何覆盖该文件。若是相同内容的来源文件与分发副本，明确二者的身份对应关系即可。

这是既有证据链要求的文字落实，不需要引入新工具或额外运行。

---

# 七、下一版的关闭清单

为了避免下一轮继续发散，我把本次剩余条件限定如下。

| ID | 必须满足的条件 |
|---|---|
| C35-1 | 明确浮点值域、binary64 解析等价、符号零及非有限值处理，修正 `top3` 类型措辞 |
| C35-2 | 区分实际位置不可得与实际位置已核实但无 S1 对应项，消除 §7 的 F03/F04/F05 交集 |
| C35-3 | §6.1.2 采用可合成的事实规则或等价的完备判决方式，覆盖现有全部 Stage I 条件 |
| C35-4 | `VALID_RUN` 作为全部必要检查完成且失败集合为空的结果，明确独立失败并存时 primary 的选择 |
| C35-5 | 区分未启动、必需记录缺失、记录存在但不可用，禁止从记录缺失直接推断观察点未到达 |
| C35-6 | 修正 P1 时点、评分异常 reason 并存规则、§5.6 旧 F10 逻辑及 `os._exit()` 描述 |
| C35-7 | 同步 §11 文件名及实际工具身份引用 |

对 R11a，我建议用下面八个**纯合成证据状态**进行最后一次反例验证。无需任何 gate 或评分产物的新执行。

| # | 合成证据 | 必须得到的结果 |
|---|---|---|
| 1 | 输出完全合法，入口错误侧 | F03，`INVALID_RUN` |
| 2 | P2 缺失，同时 raw 类型错误 | F10 + F11，唯一 primary |
| 3 | 两个观察点均缺失，但合法输出存在 | F11，不凭空增加 F10 |
| 4 | 两个观察点及输出均完整，已证实异常终止 | F10 |
| 5 | 启动前因空环境变量拒绝 | F08，未执行阶段证据按适用性处理 |
| 6 | 评分异常，输出不可解析 | `SCORING_EXCEPTION` + `CANONICALISATION_REJECTED`，无 `ITEM_SET_MISMATCH` |
| 7 | 实际核实的入口路径位于两保护范围之外，无 S1 对应项 | F03，`NAME_SHADOWING` 标签 |
| 8 | 复制件违反登记 diff，其余可用证据正常 | F02，`INVALID_RUN` |

每个状态还应具有唯一的失败集合、主归属、run verdict 和最强允许陈述。

以上均属准备阶段的规范验证。没有要求新 arm、新 detector、新 observation point 或额外 qualifying run。

---

# 八、最终裁决

**R09a 原类型碰撞关闭。R10b 目录边界关闭。R11a 列结构及 manifest 生命周期关闭。R12 整项关闭。**

v3.5 尚不能冻结，决定性原因在于 §6.1.2 仍然允许同一证据同时得到 `VALID_RUN` 和 `INVALID_RUN`，并且无法生成已经登记为 Stage I hard failure 的 F02。仅这两点就足以阻止批准，无须依赖其他文字瑕疵。

这一轮剩余工作的核心是让已经选定的规则能够产生唯一、完备且可复核的判决。实验设计本身维持原状。

**冻结状态：NOT APPROVED。**

**gate 复制、gate 启动、`query_marker`、评分及 16 次正式资格运行：均未获得本轮授权。**