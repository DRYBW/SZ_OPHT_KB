# Wave 1.5-A 预注册 v3.6 审稿

**审稿结论：NOT APPROVED — 暂不批准冻结及执行。**

v3.6 在判决结构上取得了实质性进展。尤其是把组合行表改成原子事实与合成规则，把 `VALID_RUN` 移出事实表，以及将 raw 不合格与工具构造缺陷分开。这三个决定我接受，下一版应当保留。

但我在全文中仍然找到了几个可以构造具体反例的问题。其中两个直接涉及你本轮声称已经关闭的条件，还有一个会影响最终的批次分类。

**目前不需要重新设计实验，不需要增加实验臂，不需要改变观察机制，也不需要运行任何 gate 来解决这些问题。**

本次审稿依据你贴出的预注册全文、变更表及测试结果报告。我没有取得 `decide.py`、`canonicalise.py`、测试源码及实际 `FROZEN_INPUTS.json`，因此下文会区分规格审查、你报告的实现验证，以及我能够独立成立的反例。我没有独立执行这些测试。

---

# 一、七项关闭条件的裁定

| 原编号 | 审查对象 | v3.6 裁定 | 剩余问题 |
|---|---|---|---|
| C35-1 | 数值等价域、类型、解析 | **CLOSED** | 无实质性遗留 |
| C35-2 | F03/F04/F05 交叉 | **PARTIALLY CLOSED** | §7 的明确规则仍然直接否定自己的判决表 |
| C35-3 | Stage I 判决覆盖性 | **PARTIALLY CLOSED** | F01、F02 和必需证据缺失的覆盖仍有缺口 |
| C35-4 | 唯一 verdict、primary、reason | **PARTIALLY CLOSED** | primary F 已唯一，primary reason 仍不唯一 |
| C35-5 | 证据适用阶段 | **PARTIALLY CLOSED** | controller 拒绝启动与 observer 拒绝调用 gate 被混合 |
| C35-6 | 四处直接冲突 | **PARTIALLY CLOSED** | 其中三项关闭，异常与完整性 reason 的冲突仍有残留 |
| C35-7 | 冻结文件身份 | **CLOSED — 文档层面** | freeze builder 的哈希声明需要核对 |

另外登记一项此前没有充分检查的问题：

| 新编号 | 审查对象 | 裁定 |
|---|---|---|
| C36-7 | Stage II 比较关系是否覆盖完整 canonical payload | **OPEN** |

这里有一个重要区别。原来的 R11a 九列结构、manifest 生命周期、F09 批次处理原则、R12 证据独立性边界、R13 运行时修改边界，均不因本轮裁定而整体重开。

---

# 二、C35-1 正式关闭

## 2.1 数值等价关系已经足够明确

接受 §9.1 的以下定义：

- JSON integer token 与 floating-point token 分开。
- 保留浮点值采用登记解码器产生的有限 binary64 表示。
- 同一 binary64 表示允许不同十进制拼写。
- `repr` 负责浮点表示。
- `-0.0` 与 `0.0` 保留区别。
- 不引入统计容差。
- 非有限值、非标准数值字面量和重复成员名属于 F10。

这套规则能够回答此前的反例。

| 比较 | 判定 |
|---|---|
| `0.5` / `0.50000000000000001` | 等价 |
| `0.5` / `0.5000000000000001` | 不等价 |
| `-0.0` / `0.0` | 不等价 |
| `1` / `1.0` | 依据声明类型，至少一方不合格 |
| `1e400` | F10 |
| 重复 JSON 成员 | F10 |

采用 binary64 没有问题。这里需要的是一个预先确定、可复现的表示等价关系。引入 `Decimal` 并非关闭这一问题的必要条件。

## 2.2 同意继续使用 `.v2`

根据你报告的三个历史产物复测结果：

| 输入 | canonical SHA-256 前缀 |
|---|---|
| GATE153 / optic_v12 | `f75d1851…` |
| GATE153 / panel_ops | `7f573b2b…` |
| GATE82 / optic_v12 | `36981c26…` |

本轮修改收紧了输入接受条件，同时保留了既有合格输入的编码规则。没有必要仅因为增加了解码阶段的拒绝条件就升到 `.v3`。

有一句证据强度需要稍微收窄。

你在回稿中写：

> 收紧之后所有合法输入一个字节没动。

三个历史产物的复测能够直接证明这三个产物的字节没有变化。对于全部合法输入的结论，还需要依据实现变更范围论证。

建议写成：

> The rendering rules for admissible inputs are unchanged. Byte stability was additionally verified on all three registered historical artefacts.

这样可以同时保留规格层面的声明和实测层面的证据。

## 2.3 两份 GATE153 历史产物的处理正确

这项主动修正成立。

| 历史产物 | 正确数 | 准确率 |
|---|---:|---:|
| `optic_v12/.../g153_BASE_ON_P.json` | 139/153 | 0.908497 |
| `panel_ops/.../REGRESSION_BASELINE_153.json` | 143/153 | 0.934641 |

两个文件有各自的 raw SHA-256、canonical SHA-256 和明确路径。保留两份记录，同时限制历史归因的证据强度，符合 R12。

特别是：

- 不能把 139 改写成 143。
- 不能把 143 当成此次尚未运行的资格实验结果。
- 不能由当前 gate 文件相同推出历史执行来源已经建立。
- 不能用历史准确率决定 repository 侧是否迁移成功。

**C35-1 关闭。下一版无需重新讨论数值定义。**

---

# 三、C36-1：F05 的定义仍直接自相矛盾

对应 C35-2。

这是本轮最容易定位的问题。

## 3.1 §7 同一个小节存在互相否定的规定

你的六行表第四行明确登记：

> yes | inside an S2 scope, but no frozen source identity corresponds to it | any | F05

紧接着的 consequence 1 却写：

> A verified location is never F05.

又写：

> Once a location is verified and named, F05 no longer applies and the table's other rows decide.

这三句话不能同时成立。

而且这个冲突并没有被 §6.1.2 的优先权彻底消除。虽然 normative procedure 的事实 15 给出了 F05，§7 仍然向读者明确宣布该判定不允许存在。

## 3.2 反例

设 B 臂的 P1 记录中有一个模块：

```text
entry module                = false
location verified           = true
resolved inside repository  = true
frozen S1 counterpart       = false
source type                 = .so
```

其余记录全部合格。

根据 §5.5：

```text
F05
```

根据 §6.1.2 fact 15：

```text
F05
```

根据 §7 第四行：

```text
F05
```

根据 §7 consequence 1：

```text
F05 forbidden
```

这不是实现边缘情形，正是你专门登记的 S2 比 S1 更宽的情形。

## 3.3 建议直接替换的条款

删除：

> A verified location is never F05.

替换为：

> A verified location outside both protected scopes does not trigger F05 solely because no frozen S1 counterpart exists. Within an S2 scope, a verified location for which the required frozen source identity cannot be established triggers F05, and the observed location is retained. An entirely unverifiable location also triggers F05, without a location claim.

同时，§5.5 这句：

> An unresolvable identity is F05 regardless of the path's location.

也必须限定其适用域，否则上一轮那个 outside-both-scopes 反例仍然可以从这里进入。

## 3.4 还有一个没有被六行表明确解决的交叉

考虑以下状态：

```text
arm                       = B
module                    = non-entry
location verified         = true
resolved side             = serving
inside S2                 = true
frozen source identity    = unavailable
```

§6.1.2 中：

- fact 10 成立，F04。
- fact 15 成立，F05。

按合成规则，结果应为：

```text
failure_set = {F04, F05}
primary     = F04
labels      = {OTHER_SIDE_OBSERVED}
```

这很合理。一个观察说明位置在另一侧，一个观察说明没有获得冻结源身份，两者都值得保留。

但 §7 六行表的 wrong-side 两行仍然要求：

> both hashes matching

如果这被理解为 `OTHER_SIDE_OBSERVED` 的必要条件，上述状态又会丢掉 F04。

建议明确：

> A verified wrong-side location establishes `OTHER_SIDE_OBSERVED` independently of hash availability. Hash verification and frozen-source identification are separate predicates.

入口模块同理。入口去重只处理 F03 与同一对象的 F04 归属问题，不应自动吞掉独立成立的 F05。

### 本项关闭条件

以下五种状态在所有相关章节得到相同结果：

| 状态 | 期望失败集合 |
|---|---|
| 入口，范围外，已核实，无 S1 | `{F03}` |
| 非入口 S3，范围外，已核实 | `{F04}` |
| 非入口，同侧 S2 内，无 S1 身份 | `{F05}` |
| 非入口，另一侧 S2 内，无 S1 身份 | `{F04,F05}` |
| 位置完全无法核实 | `{F05}`，无位置断言 |

无需改变 S1/S2/S3 的定义。

---

# 四、C36-2：事实合成规则成立，但 Stage I 事实列表尚未穷尽

对应 C35-3。

这一项需要把两个问题拆开评价。

## 4.1 接受原子事实与集合合成

你现在的基本结构可以表达为：

\[
F(E)=\bigcup_{p\in P(E)}f(p)
\]

其中：

- \(E\) 是证据状态。
- \(P(E)\) 是证据建立的适用事实集合。
- \(f(p)\) 是经过同对象归属处理后的失败码集合。

再对非空集合 \(F(E)\) 使用登记的全序选择 primary。

这确实解决了 v3.5 的核心结构错误。

特别是下面三个性质可以同时成立：

1. 一个有效输出不会抵消入口身份错误。
2. 两个独立失败可以同时保留。
3. 任何单个失败都足以阻止 `VALID_RUN`。

**我接受这一结构。后续不需要恢复组合判决表。**

但合成规则对任意事实子集有定义，并不能证明每一种实际证据状态都能够映射到正确的事实子集。

现在的问题出在后者。

## 4.2 反例 A：gate 原件变化无法命中 F01 原子事实

§7 F01 明确包括：

> unauthorised on-disk modification of a gate, a core, or any file in S1

检测器也登记了：

> pre/post SHA-256 of the four gate originals and both cores

现在遍历 §6.1.2 的全部 F01 原子事实。

| 事实 | 覆盖范围 |
|---|---|
| 4 | 保护目录直接层新增的 `.py` |
| 5 | 已登记的 S1 文件删除、改名或哈希变化 |

gate 原件位于 `panel_ops_20261203` 等位置，显然不属于两个 `mcp_server` 的 S1 清单。

构造一个纯证据状态：

```text
registered gate original hash    = H1
observed gate original hash      = H2
H1 != H2

all S1 files unchanged
directory membership unchanged
```

§7 要求 F01。

§6.1.2 没有一条 F01 事实能够回答它。

fact 2 的广义 frozen input mismatch 可能给出 F08，但这依然没有实现 §7 登记的 F01。

因此目前只能说 F01 这个编号可达，不能说 F01 的全部已登记触发条件均可达。

### 修订要求

增加一条独立原子事实，或者扩大现有事实的精确定义，以纳入登记 gate 原件的完整性变化，并说明与广义 F08 的关系。

检测时点也需要保持原有 pre/post 规定。仅在 P1/P2 检查 S1 无法代替它。

---

## 4.3 反例 B：A1 的错误复制件没有明确的 F02 条件

目前 fact 6 写：

> a copy differs from the registered annex A change beyond the one registered line

但 A1 的登记状态恰好是 **不应用 annex A**。

考虑：

```text
arm                         = A1
gate copy                   = identical to A2
only changed line           = annex A line
all remaining bytes         = identical
```

A1 应当失败，因为它不再是 byte-identical 的复制控制。

然而当前 fact 6 中的：

> beyond the one registered line

存在一种合法阅读，使这个错误复制件不满足条件。它只改了允许 A2 改动的那一行。

反方向也成立：

```text
arm                         = A2
gate copy                   = identical to A1
annex A applied             = false
```

这个文件完全没有多余的改动，但也没有执行 A2 所要求的改动。

F02 必须依据每个臂自身的期望复制身份。

建议登记为：

> F02 applies when a gate copy differs from the expected copy identity registered for that arm. A1 requires byte identity with the registered original. A2 and B require the exact registered Annex A transformation and no other byte difference.

这也与 §5.1 已经冻结 expected copy identities 的做法完全一致。

---

## 4.4 反例 C：缺少必需证据，失败集合为空

§6.4.1 明确登记三个独立证据字段：

```text
gate_path_declared
gate_path_passed
gate_sha256
```

考虑：

```text
gate_path_declared      = present
gate_path_passed        = present
gate_sha256             = absent
P1                      = complete
P2                      = complete
raw                     = legal
exit                    = normal
manifest                = present
```

fact 20 只检查：

> `gate_path_passed` was not recorded before the call

它不覆盖缺失的 `gate_sha256`。

如果 fact 24 的 evidence chain broken 被用于兜底，那么必须登记它如何覆盖必需字段缺失。否则会出现：

```text
failure_set             = {}
all_required_verified   = false
verdict                 = INVALID_RUN
primary                 = undefined
primary_reason          = undefined
```

这与 §9.4 的定义还存在直接差异。

§6.1.2 Step 4 允许这种 `INVALID_RUN`，而 §9.4 给出的 `INVALID_RUN` 条件是某个 F 码触发。

缺失的 `gate_sha256` 只是一个例子，还可以构造：

- 缺失 `gate_path_declared`。
- 缺失规定时点的 `sys.path`。
- 缺失必要的 pre/post 输入哈希。
- 缺失某个必需环境字段。
- 缺失完整性检查所需的冻结工具身份。

不建议为每一个字段都新增一条组合行。这里可以使用一条有明确边界的通用证据规则。

### 建议登记

> If an applicable evidence field required by the preregistration is absent or unverifiable, and no more specific missing-evidence predicate applies, F11 is registered with the missing or unverifiable field identified explicitly.

同时规定 `not applicable` 的字段不进入这个兜底。

如此才能保证：

\[
\text{INVALID\_RUN}\Rightarrow F(E)\neq\varnothing
\]

对于登记为 incoherent 而拒绝判决的状态，另行处理。

---

# 五、C36-3：primary F 已唯一，primary reason 仍没有唯一选择

对应 C35-4。

这是此次主要的新反例。

## 5.1 接受 F 编号全序

我接受：

```text
F12 > F08 > F01 > F02 > F03 > F04 > F05 > F11 > F10
```

这个顺序是一项预登记的报告约定。只要不删除其他失败事实、不影响有效性判决，其内部优先级有合理依据即可。

你给出的两个例子也成立：

| 失败集合 | primary |
|---|---|
| `{F10,F11}` | F11 |
| `{F01,F03}` | F01 |

## 5.2 同一 primary F 可能来自多个事实

你现在写：

> When the primary fact has a dedicated reason code, that code is the primary reason.

但 Step 3 实际选择的是 primary **F number**。

它还没有从触发该 F number 的多个事实中选择 primary fact。

考虑你已经登记的 synthetic state 6。

```text
scoring exception       = established
output parser failure   = established
```

对应：

| fact | F | reason |
|---|---|---|
| 25 | F10 | `CANONICALISATION_REJECTED` |
| 28 | F10 | `SCORING_EXCEPTION` |

因此：

```text
failure_set = {F10}
primary     = F10
reasons     = {
    CANONICALISATION_REJECTED,
    SCORING_EXCEPTION
}
```

现在问：

```text
primary_reason = ?
```

下面两个答案均满足 v3.6 的文字规定：

```text
SCORING_EXCEPTION
```

和：

```text
CANONICALISATION_REJECTED
```

两者都有专门码，均无需使用 F 编号兜底。

所以当前全序证明的是唯一 primary F，无法推出唯一 primary reason。

## 5.3 这不只发生在 F10

另外两组反例：

| 失败事实 | primary F | 可选 primary reason |
|---|---|---|
| 缺 P1，同时缺 exit | F11 | `OBSERVATION_MISSING` / `TERMINATION_UNKNOWN` |
| 两个非入口模块分别发生错误侧和名称遮蔽 | F04 | `OTHER_SIDE_OBSERVED` / `NAME_SHADOWING` |
| P1 缺失，同时工具构造出现未登记字段 | F11 | `OBSERVATION_MISSING` / `F11` |

现有 fallback 规则无法决定这些情况。

## 5.4 最小修法

不需要增加九列表的列数，也不需要改变 F 编号顺序。

在相同 F 编号内部使用已登记事实编号作为第二顺序即可。例如：

> Among all established facts contributing the reported primary F number, select the fact with the lowest registered fact ID for primary-reason reporting. A dedicated reason code is used if present, otherwise the F number itself is used. All other established reasons and facts remain recorded.

这项建议会使 fact 25 在 fact 28 前面。如果你认为应优先报告评分异常，可以登记另一套明确的同码排序。

我不要求某一个具体顺序，但要求：

- 顺序在运行前确定。
- 相同证据的输入排列不影响结果。
- 全部 reason 保留。
- 同码优先级不得改变失败集合和 verdict。

## 5.5 对 1024 个子集测试的评价

你报告的性质：

> over all 1024 coherent subsets ... exactly one primary

按字面理解还存在一个数学问题。

十个事实的全部子集共有：

\[
2^{10}=1024
\]

其中包括空集。

如果空集代表证据完整且没有失败，那么它应当产生：

```text
VALID_RUN
primary = null
```

不可能同时具有一个失败 primary。

因此准确的测试声明应当是以下两种之一：

- 1024 个子集全部检查，其中 1023 个非空失败子集各有唯一 primary，空集无 primary。
- 如果代表集之外另有固定的失败前提，则明确写出该固定前提。

如果测试程序实际上已经区分空集，修正文档即可。如果程序真的要求空集产生 primary，测试定义需要修改。

此外，现有这项测试即使完全正确，也没有检查 primary reason 的唯一性。

---

# 六、C36-4：启动拒绝需要独立于失败原因登记

对应 C35-5。

## 6.1 接受缺失证据的三分法

以下处理完全接受：

| 状态 | 处理 |
|---|---|
| required but absent | 登记缺失 |
| present but unusable | 登记不可用 |
| not applicable | 不由该字段产生失败 |

以及：

> No verifiable P1 observation record was available.

这句话的证据强度正确。

允许 absence cause 为 `unknown` 也正确。controller 确实可能无法证明文件为什么不存在。

## 6.2 fact 3 把所有启动拒绝都定义成 F08

现在 fact 3 是：

> a pre-launch check refused the launch

结果为 F08。

但预启动检查并非只有环境和配置检查。

例如：

```text
preregistration hash changed
controller refuses launch
```

满足：

| fact | 结果 |
|---|---|
| 1 | F12 |
| 3 | F08 |

按 Step 2 并集：

```text
failure_set = {F12,F08}
```

又例如：

```text
copy does not match frozen expected copy
controller refuses launch
```

满足：

| fact | 结果 |
|---|---|
| 6 | F02 |
| 3 | F08 |

最终：

```text
failure_set = {F02,F08}
primary     = F08
```

这与你展示的 synthetic state 8：

```text
{F02}, primary F02
```

并不自然相容。

拒绝启动是一项生命周期状态。它本身没有给出拒绝原因。

### 建议修订

将 fact 3 缩窄到具体的 F08 条件，例如：

> A registered environment or configuration precondition failed and the controller refused launch.

另外把是否启动作为 Step 0 的独立输入。

| 拒绝依据 | 失败集合 |
|---|---|
| 文档冻结哈希变化 | `{F12}` |
| 复制身份不符 | `{F02}` |
| 空的目标环境变量 | `{F08}` |
| 多个独立拒绝依据同时成立 | 对实际依据取并集 |

不能因为实施了拒绝动作，就自动增加一个 F08。

## 6.3 controller 拒绝启动与 observer 拒绝调用 gate 是两个阶段

这里还有一个更加实质的问题。

§6.2 的 pre-run baseline 由 observer 执行。

这意味着执行该检查时：

```text
measured interpreter started = true
run_path invoked             = false
```

如果 baseline 发现 S3 模块已经存在，fact 17 登记 F05。

但此时 measured process 已经启动。

现有 §6.1.1 的第三格却要求：

> the measured process never started

它覆盖不了这个状态。

因此，下面两个状态需要分别定义：

| 证据 | controller 拒绝启动 | observer baseline 拒绝 gate |
|---|---|---|
| measured process | 未启动 | 已启动 |
| controller launch evidence | 拒绝记录 | 已启动记录 |
| observer baseline | 不适用 | 存在 |
| `run_path` | 未调用 | 未调用 |
| P1 | 不适用 | 不适用 |
| scoring output | 不适用 | 不适用 |
| measured-process exit | 不适用 | 必需 |
| 拒绝原因 | 由具体检查决定 | F05 |

P2 是否适用应依据 observer 的登记顺序决定，特别是 P2 handler 是否已经注册。已经产生的真实记录仍然保留。

这项修订只需要把现有生命周期的阶段区分清楚，无需增加 P3 或任何新的 gate 内观察点。

### 建议登记的最小阶段

```text
CONTROLLER_PRELAUNCH
OBSERVER_PRE_GATE
GATE_INVOCATION
POST_GATE
```

这些是证据适用阶段，不构成新的实验条件。

---

# 七、C36-5：reason 规则仍有两处交叉，另有一处证据过度推断

对应 C35-6。

## 7.1 已关闭的三项

以下三项我正式关闭：

| 项目 | 裁定 |
|---|---|
| P1 的路径取证时点 | CLOSED |
| 缺失记录直接推出未到达 | CLOSED |
| `os._exit()` 与 P1 已写入的关系 | CLOSED |

R12 的文字同步项同样关闭：

- `exec` 片段被正确称为 preparation-stage execution。
- GATE153 的 withheld 字段不再包括不存在的 `genes`。

## 7.2 四行 reason 表的第一行与第三行仍然重叠

v3.6 的表：

| 条件 | reason |
|---|---|
| scoring exception，output does not parse | `SCORING_EXCEPTION` + `CANONICALISATION_REJECTED` |
| scoring exception，no identity comparison was performed | `SCORING_EXCEPTION` only |

现在构造：

```text
scoring exception established
output unparseable
identity comparison not performed
```

这正是你的 synthetic state 6。

第一行成立。

第三行也成立。

两行给出的 reason 集合不同。

尤其是第三行的 `only` 再次引入了此前试图删除的互斥性。

这个问题可以直接通过删除 `only` 并将各 reason 独立定义解决。

我建议采用以下形式：

| 独立建立的事实 | 增加的 reason |
|---|---|
| 评分调用异常已获证实 | `SCORING_EXCEPTION` |
| raw 输出未通过规定的检查 | `CANONICALISATION_REJECTED` |
| identity multiset 比较实际执行且失败 | `ITEM_SET_MISMATCH` |
| 异常终止已获证实 | `TERMINATION_ABNORMAL` |

随后统一求并集。

没有执行 identity comparison，只能推出不能登记 `ITEM_SET_MISMATCH`。它不能排除其他独立 reason。

事实上，§6.1.2 已经采用这一结构，§9.4 应当与它保持一致。

如果上一轮我提供的四行文字保留了 `only`，那么这个交叉是那份建议本身没有处理完整。我在本轮撤回该限定。

## 7.3 `CANONICALISATION_REJECTED` 又被扩大到了工具构造失败

§9.4 目前写：

> `CANONICALISATION_REJECTED` is recorded whenever the payload could not be constructed

但 §6.1.2 已经明确登记：

- fact 30，工具产生未登记字段 → F11。
- fact 31，工具缺少 rendering rule → F11。

两者都可能造成 payload 无法构造。

考虑：

```text
raw input valid           = true
raw schema valid          = true
all declared types valid  = true
rendering rule available  = false
```

根据 fact 31：

```text
F11
reason = F11
```

根据 §9.4 的 whenever：

```text
CANONICALISATION_REJECTED
```

而后一个 reason 在你的 reason 表里属于 F10。

这正是你在本轮专门增加 30、31 两条事实所要避免的问题。

建议直接将 §9.4 该句替换为：

> `CANONICALISATION_REJECTED` is recorded when the raw output is absent, unparseable, or fails a registered raw admissibility check. Construction defects in the harness are reported under F11 according to §6.1.2 facts 30 and 31.

我接受 30、31 的独立设立。需要修改的是 §9.4 残留的扩大性陈述。

## 7.4 评分异常不能自动建立 eligible set 短缺

§9.4 仍有一句：

> The eligible set is by construction larger than the emitted set.

这一句比 §5.6 已经证明的事实更强。

你在 §5.6 明确说明：

```text
query_marker call
    ↓
ct in T2G test
```

评分调用发生在资格判断之前。

因此完全可能具有以下逻辑状态：

```text
query_marker raises
that input would not satisfy ct in T2G
```

对于这个输入，异常阻止了后续判断，但仅凭异常无法证明一个 eligible item 已经丢失。

即使实际 gate 的异常传播最终导致整个文件缺失，仍然需要分别登记实际获得的证据。

正确的证据强度已经写在你自己的 §14 item 9：

> the emitted set can be smaller than the eligible set

这里的 **can be** 正确。

建议统一采用：

> A scoring exception can prevent subsequent eligibility evaluation or output production. A difference between the eligible and emitted identity multisets is asserted only when the registered comparison was performed and established that difference.

评分异常本身仍然是硬失败。这次收紧对 F10 的触发没有任何削弱。

---

# 八、C36-6：冻结文件身份基本关闭，剩余一个可以直接核验的问题

对应 C35-7。

## 8.1 已接受的修正

§11 的版本路径现在正确：

```text
PREREG_WAVE15A_v3_6.md
CHANGES_v3_5_to_v3_6.md
```

canonicaliser 的身份现在统一：

```text
dist/observer/canonicalise.py
```

决策工具也已经明确列出：

```text
dist/observer/decide.py
```

不存在 `tools/canonicalise.py` 的双重身份问题。

这一部分关闭。

## 8.2 freeze builder 是否确实有冻结哈希

§11 的目录树写：

```text
tools/extract.py  tools/build_frozen_inputs.py
    (hashed in FROZEN_INPUTS)
```

但紧接着的 tool-identity table 只有四项：

| 工具 | 哈希登记位置 |
|---|---|
| observer | `tools.observer` |
| canonicaliser | `tools.canonicaliser` |
| decide | `tools.decide` |
| extractor | `extractor` |

没有 freeze builder。

你同时报告了两件事：

1. `build_frozen_inputs.py` 更改了读取路径，从 v3.5 改成 v3.6。
2. `FROZEN_INPUTS.json` 的 `tools` 只有新增 `decide`，其余没有变化。

此外，`canonicalise.py` 本轮明确增加了 `load_raw()`，因此它的源文件哈希应当发生变化。

如果 v3.5 和 v3.6 都确实哈希了这两个修改过的文件，那么仅仅新增 `tools.decide` 无法完整描述嵌套差异。

有三种可能：

- 顶层确实只变化 `preregistration` 和 `tools`，但 `tools` 内部还包含已有哈希变化，变更表描述过度简化。
- builder 实际没有被哈希，目录树的括号声明写错。
- 当前登记的工具哈希存在未更新项。

我没有实际 JSON，无法判定属于哪一种。

下一版只需给出真实的嵌套差异即可。

建议采用：

| JSON 路径 | v3.5 | v3.6 | 原因 |
|---|---|---|---|
| `preregistration.path` | … | … | 版本更新 |
| `preregistration.sha256` | … | … | 文本更新 |
| `tools.canonicaliser.sha256` | … | … | decoder 修改 |
| `tools.decide` | absent | … | 新工具 |
| builder 的实际登记路径 | … | … | 依据真实登记情况 |

如果 builder 未被纳入冻结工具身份，纠正相应声明即可。我不要求仅为形式统一增加一个与实验执行无关的冻结条件。

不过，**已经声明冻结的执行工具，其登记哈希必须对应实际执行文件。**

---

# 九、C36-7：Stage II 尚未定义完整的比较关系

这是本轮新登记的问题，也是我认为除了 Stage I 判决缺口之外最值得现在修正的一项。

## 9.1 §9.1 保留字段与 §9.3 比较字段不一致

§9.1 的 GATE153 canonical evidence：

```text
want, n, pred, ok, top3, tissue
```

GATE82：

```text
truth, tg, n, purity, pred, ok, top3, genes, tissue
```

现在对照 §9.3。

| 字段 | canonical 保留 | §9.3 明确比较 |
|---|---|---|
| `want` | 是 | 是 |
| `tg` | 是 | 是 |
| `pred` | 是 | 是 |
| `ok` | 是 | 是 |
| `top3` | 是 | 是 |
| `genes` | 是 | 是 |
| `purity` | 是 | 是 |
| `n` | 是 | 是 |
| `tissue` | 是 | **未列出** |
| `truth` | GATE82 是 | **未列出** |

§9.2 明确将 canonical payload 哈希相等用于同臂重复。

但 §9.3 与 §9.4 没有同样明确地将完整 canonical payload 相等登记为所有跨臂比较的最终关系。

## 9.2 反例：只有 tissue 改变

设某个 gate 的八次运行均为 `VALID_RUN`，各臂内部重复完全相同。

A0 与 A1 的输出只存在以下一个差异：

```text
A0.rows[i].tissue = "X"
A1.rows[i].tissue = "Y"
```

其他字段全部相同。

根据 §9.1：

```text
canonical(A0) != canonical(A1)
```

根据 §9.2：

```text
F09 = false
```

因为每个臂的内部重复均一致。

现在决定 F06。

实现甲按照完整 canonical payload：

```text
F06 = true
```

实现乙按照 §9.3 明确枚举的比较项目：

```text
identity multiset       equal
item count              equal
per-item verdicts       equal
supporting evidence     equal
aggregate               equal
missing items           none
```

于是它可以得到：

```text
F06 = false
```

这两种实现最终可能分别给出：

```text
HARNESS_QUALIFICATION_FAILED
```

和：

```text
VALID_MATCH_OBSERVED
```

这已经影响最终批次类别。

同一反例还可以通过 GATE82 的 `truth` 构造，或者放到 A2/B 之间，影响 B3 与 B4 的分界。

## 9.3 最小修法

我建议在 §9.3 开头登记一句统一的比较关系：

> For every registered within-gate comparison, including F06, F07, F09 and the A2-versus-B comparison, equality is defined as equality of the complete registered canonical payload. Every retained field participates. The ordered comparison levels below provide diagnostic localisation and reporting, and cannot override a difference in the canonical payload.

然后将诊断项目补全：

- GATE153 的 `tissue`。
- GATE82 的 `truth`、`tissue`。
- 所有已登记的 `agg` 成员。

这样既不增加任何保留字段，也不改变 canonical 定义。

仅仅把现有 canonical 表示和最终比较关系连接起来。

## 9.4 F09 与 F06/F07 同时成立时还要规定比较哪些 repetition

§7 已经要求：

> if a batch satisfies F09 and F07, both are recorded

但如果一个臂的两个 repetition 自己就不同，那么跨臂比较需要知道实际比较的对象。

例如：

| arm | r1 | r2 |
|---|---|---|
| A0 | X | Y |
| A1 | X | X |
| A2 | X | X |
| B | X | X |

此时 F09 必然成立。

F06 是否成立？

- 只比较 r1，得到相同。
- 比较 r2，得到不同。
- 比较全部跨臂组合，至少有一组不同。

最终类别始终为 `NON_REPRODUCIBLE`，但你要求保留的完整 F 集合仍然可能不同。

建议预登记为：

> For each registered cross-arm comparison, compare all four cross-arm repetition pairs. A cross-arm difference is recorded if at least one registered pair differs. If F09 also holds, the cross-arm difference is retained descriptively and no causal attribution to copying or parameterisation is made.

这只增加既有记录之间的离线比较，不增加 process run。

如果你选择相同 repetition index 配对，也可以，但必须明确写出。不能在看到差异之后临时选择配对方式。

---

# 十、还有几处应当同步修正的编辑问题

这些不单独构成拒绝批准的依据。

| 位置 | 问题 | 处理 |
|---|---|---|
| 中文回稿第三节 | 29 条事实 | 改为 31 |
| 中文回稿与变更表 | v3.5 行数分别写 16、15 | 以实际表格核对，或删去不必要的数字 |
| §5.5 | “The four cases” 实际为五行 | 同步 |
| §5.6 标题 | “three claims withdrawn” 实际已有第四条 | 同步 |
| §9.1 | `****Measured` | 修复 Markdown |
| §6.1.2 fact 25 | 不存在和不可解析共用 `present, unusable` | 分别标明 absent / present unusable |
| §6.1.2 facts 18–19 | “no verifiable record” 与 fact 23 的 unusable 有交叉 | 明确 18–19 指 record absent |
| §6.1.2 | `exactly one primary` 覆盖空集 | 修正量词 |
| §5.1 | tool identities 未列 `decide` | 与 §11 同步 |
| §7 F11 | 尚未明确列出 fact 30/31 的工具缺陷 | 与 normative procedure 同步 |

尤其是 fact 18、19、23，应当让 record absent 与 record present but unusable 在事实层面也保持区别。

二者都可以是 F11，但证据来源、原因和允许报告的句子仍然不同。

---

# 十一、对测试证据的评价

你报告的现有测试：

| 套件 | 报告结果 | 审查意见 |
|---|---:|---|
| canonicaliser synthetic | 33/33 | 支持 C35-1 |
| decision synthetic | 53/53 | 支持新的合成结构 |
| observer synthetic | 36/36 | 保留 |
| extractor synthetic | 全过 | 保留 |
| 数值域专项 | 6/6 | 支持关闭 |
| 历史产物复测 | 3/3 字节稳定 | 支持 `.v2` 保留 |

这些正确完成的测试下一版应当保留，不需要为了增加测试规模而重写。

但必须明确区分三个命题：

\[
\begin{aligned}
A &: \text{每个 F 编号都有某个可达触发事实}\\
B &: \text{每个已登记失败条件都有对应触发事实}\\
C &: \text{每个一致证据状态都有唯一且正确的报告}
\end{aligned}
\]

目前报告的测试对 A 提供了支持。

本轮的 gate 原件变化反例表明 B 尚未建立。

同码多个 reason 的反例表明 C 尚未建立。

因此，53/53 与本轮 `NOT APPROVED` 并不冲突。测试通过所覆盖的性质需要和预注册要求的性质逐一对应。

## 11.1 下一版建议增加的最小纯合成反例集

不需要真实 gate，不需要评分，不需要访问知识库。

| ID | 合成状态 | 必须满足 |
|---|---|---|
| T36-01 | 同侧 S2 内、位置已核实、没有冻结身份 | F05，保留路径 |
| T36-02 | 非入口、另一侧 S2 内、没有冻结身份 | F04 + F05 |
| T36-03 | 登记 gate 原件哈希变化，S1 不变 | 至少 F01 |
| T36-04 | A1 错误采用 annex A | F02 |
| T36-05 | A2 未采用 annex A | F02 |
| T36-06 | `gate_sha256` 缺失，其余完整 | F11，有 primary |
| T36-07 | F12 导致 controller 拒绝启动 | F12，不因拒绝自动增加 F08 |
| T36-08 | F02 导致 controller 拒绝启动 | F02，不因拒绝自动增加 F08 |
| T36-09 | observer baseline 因 S3 拒绝调用 gate | F05，按适用阶段处理证据 |
| T36-10 | 评分异常且输出不可解析 | 两个 reason，唯一 primary reason |
| T36-11 | P1 缺失且 exit 缺失 | 两个 reason，唯一 primary reason |
| T36-12 | 两个 F04 专门 reason 同时成立 | 全部保留，primary reason 唯一 |
| T36-13 | raw 合格但 rendering rule 缺失 | F11，不产生 raw rejection reason |
| T36-14 | 无失败、全部证据核实 | `VALID_RUN`，无失败 primary |
| T36-15 | A0/A1 仅 `tissue` 不同 | F06 |
| T36-16 | A2/B 仅 `truth` 不同 | `VALID_DIFFERENCE_OBSERVED` |
| T36-17 | A0 重复不一致，且部分跨臂比较不同 | F09 优先，其他登记差异按固定规则保留 |

此外，对含多个同码 reason 的测试应改变事实输入排列，验证：

```text
failure_set
primary
primary_reason
all_reasons
verdict
```

五项均不因输入顺序而变化。

---

# 十二、已经接受且不得无故重开的条件

为避免审稿不断扩大范围，明确保留下列决定。

| 对象 | 裁定 |
|---|---|
| A0 / A1 / A2 / B | 保留 |
| 两个 gate、每臂两次、共 16 次 | 保留 |
| annex A 的精确变更 | 保留 |
| A1 不测试 fallback | 保留 |
| `ON_P` 域 | 保留 |
| P1/P2 的观察机制和证据边界 | 保留 |
| 不要求连续观察 | 保留 |
| S1/S2/S3 的集合划分 | 保留 |
| S1 的目录深度和文件类型 | 保留 |
| 九列判决结构 | 保留 |
| 原子事实与失败集合合成 | **接受并保留** |
| F 编号 primary 全序 | **接受并保留** |
| binary64 等价域 | **关闭** |
| signed zero 处理 | **关闭** |
| `.v2` canonical schema | **保留** |
| 无统计容差 | 保留 |
| raw F10 / 工具构造 F11 分离 | **接受并保留** |
| Stage I / Stage II 分离 | 保留 |
| `NON_REPRODUCIBLE` 不允许选择性补跑 | 保留 |
| 提取独立性与历史 provenance 的区分 | 保留 |
| R13 运行时修改边界 | 保留 |
| qualification 不得晋升正式 baseline | 保留 |

本次不要求增加 observer control，不要求增加进程次数，不要求新增任何评分字段，也不要求改变现有历史产物的用途。

---

# 十三、v3.7 的关闭清单

建议下一份 `CHANGES_v3_6_to_v3_7.md` 直接按以下七个编号组织。

| 编号 | 关闭条件 | 优先级 |
|---|---|---|
| **C36-1** | 删除 verified location 永不 F05 的错误断言，明确 wrong-side 与无冻结身份的并存 | 必须 |
| **C36-2** | 完成 Stage I 事实覆盖，包括 gate 原件、逐臂复制身份、未被专门事实覆盖的必需证据缺失 | 必须 |
| **C36-3** | 明确同一 primary F 内的 primary reason 选择，修正空集量词 | 必须 |
| **C36-4** | 分开启动状态与拒绝原因，区分 controller pre-launch 与 observer pre-gate 的证据适用性 | 必须 |
| **C36-5** | reason 独立触发并求并集，删除 `only` 交叉，限制 raw rejection 作用域，收窄评分异常的完整性断言 | 必须 |
| **C36-6** | 核实冻结工具哈希与实际修改文件的对应关系，给出真实嵌套 diff | 冻结前必须 |
| **C36-7** | 明确完整 canonical payload 支配 Stage II 比较，并登记重复不一致时的跨臂配对规则 | 必须 |

---

# 十四、最终裁定与授权边界

**Wave 1.5-A Preregistration v3.6：NOT APPROVED。**

当前可以继续：

- 修订预注册与变更表。
- 修订准备阶段的判决及比较工具。
- 增加纯合成测试。
- 核实工具文件及冻结输入的哈希对应关系。
- 在原有批准范围内核对已有历史产物。

当前仍未批准：

- 复制或改写 gate。
- 启动任何 qualification gate。
- 调用 `query_marker`。
- 执行评分。
- 开始 16 次资格运行。
- 生成正式 qualification manifest 或批次结论。
- 建立 repository-side 正式 baseline。
- 推进 Wave 2。

最后明确我的整体判断。

v3.5 的主要障碍是判决结构允许相互冲突的结果。v3.6 已经解决了这个结构性问题。剩余工作集中在四个可以分别验证的环节：

\[
\boxed{
\text{证据适用性}
\rightarrow
\text{原子事实覆盖}
\rightarrow
\text{唯一报告}
\rightarrow
\text{完整比较关系}
}
\]

下一轮无需推翻 v3.6 的主体设计。把这四个环节接完整，并核实工具身份，就可以再次进行冻结前审查。