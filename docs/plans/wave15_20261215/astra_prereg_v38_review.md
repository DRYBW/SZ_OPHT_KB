# Wave 1.5-A — Preregistration v3.8 审查裁定

**裁定：暂不冻结。建议提交 v3.9，限于下文列出的修正，不重新设计实验。**

这一轮已经解决了 v3.7 的几个实质性问题，尤其是事实 2a/2b 的分离、事实 33b 的引入、启动意图与启动成功的区分，以及 Stage II 全四对比较的解释。

但逐行核对你贴出的预注册全文后，我仍然能构造出几个无需运行 gate 就成立的反例。其中最重要的两个是：

- §6.1.2 新增的检查完成状态表，实际写入了错误的检查与事实映射。
- 已确认启动的进程可以在 baseline 完整通过后、调用 gate 之前正常退出，现有判决规则仍可能给出 `VALID_RUN`。

第二个问题与上一轮 T37-03 属于同一类问题，值得在冻结前消除。

**审查证据范围**：以下裁定基于你提供的预注册全文和变更表。我没有取得 `decide.py`、测试源码及 `FROZEN_INPUTS.json` 的实际内容，因此 90/90、33/33、5/5 和三个历史哈希保持不变，均作为你报告的验证结果接受，尚未由我独立复核。我没有执行任何程序。

---

## 1. C37-1 … C37-4 逐项裁定

| 编号 | 裁定 | 理由 |
|---|---|---|
| C37-1 | **PARTIALLY CLOSED** | 核心身份归属规则接受。§7 仍保留三个不可能的交集，事实 15 的同次观测共存说明也未覆盖事实 9 |
| C37-2 | **PARTIALLY CLOSED — BLOCKING** | 2a、2b 接受。33b 的基本判据接受。检查完成状态表存在错误映射，检查登记范围及证据适用性仍未闭合 |
| C37-3 | **PARTIALLY CLOSED — BLOCKING** | 21a/21b 的设计接受。§5.2、§9.4 仍使用旧启动定义，另有一个正常退出的 pre-gate 反例 |
| C37-4 | **PARTIALLY CLOSED** | 大部分指定修改已经完成。§5.6、§7、测试预期及若干交叉引用仍需要同步 |

以下子项我明确判定 **CLOSED**，下一轮不需要重新论证：

- 已核实错误侧位置独立建立 `OTHER_SIDE_OBSERVED`。
- 入口模块的 F03/F04 局部归属规则。
- 同侧错误入口与身份不可取得可以同时建立 F03、F05。
- 事实 2a 的对象范围收窄。
- 事实 2b 使用 F08。
- 事实 21a 与 21b 的语义分离。
- `{F12,F08}` 的 primary 为 F12。
- extractor 属于冻结证据链，freeze builder 不属于登记的冻结工具身份。
- T37-10、T37-11 关于全四对比较的数学解释。

C36-3、C36-5、C36-6、C36-7 继续保持 CLOSED。下面指出的章节同步问题不要求重新设计这些已经接受的规则。

---

# 2. C37-1 — 身份交集仍有三处残留

## 2.1 §7 的表格仍然登记了不可能成立的条件

你在变更表中说事实 11/15 的不可能交集已删除。事实 15 的正文确实修改了，但 §7 的表格仍然存在以下内容。

| §7 当前行 | 当前文字 | 问题 |
|---|---|---|
| outside both，entry | `F03 (F05 also if fact 15 holds)` | 同一观测不可能在两个 S2 域外，同时又满足事实 15 |
| outside both，non-entry | `F04 (F05 also if fact 15 holds)` | 同样是空交集 |
| inside S2，non-entry，无冻结身份 | `F05, and F04 when fact 10 or 11 also holds for the same observation` | 事实 11 与此行在同一观测上互斥 |

这个问题现在更容易指出，因为你已经明确把 11/15 登记为 incoherent。

令：

\[
S=S2_\mathrm{serving}\cup S2_\mathrm{repository}
\]

对同一观测 \(o\)，有：

\[
fact_{11}(o)\Rightarrow location(o)\notin S
\]

\[
fact_{15}(o)\Rightarrow location(o)\in S
\]

因此：

\[
fact_{11}(o)\land fact_{15}(o)=\mathrm{false}
\]

入口的事实 8 与事实 15 同理。

建议直接将三格改成：

| 状态 | failure contributed |
|---|---|
| outside both，entry，S3 | F03 |
| outside both，non-entry，S3 | F04 |
| inside S2，non-entry，无冻结源身份 | F05，若同一观测满足事实 10 则同时贡献 F04 |

不同观测建立的独立事实继续取并集。

## 2.2 事实 15 还漏了事实 9

目前事实 15 的 `co-existing F` 写的是：

> for the same observation it coexists with fact 7 (entry) or fact 10 (non-entry), never with fact 11

但你自己的 T37-02 已经证明以下状态可达：

```text
entry
verified location inside permitted S2
resolved path != registered entry path
no frozen source identity
```

对应：

```text
facts = {9, 15}
failure_set = {F03, F05}
primary = F03
```

因此事实 15 的共存说明至少应列出：

- 事实 7，错误侧入口。
- 事实 9，同侧错误入口。
- 事实 10，错误侧非入口。

建议采用以下文字：

> For the same observation, fact 15 may coexist with fact 7 or fact 9 for an entry module, or fact 10 for a non-entry module. It cannot coexist with fact 8 or fact 11 for the same observation. Independently established facts from other observations remain counted.

同时将 §5.1 的一般性 `file identity cannot be obtained → F05` 限定为事实 14、15 所覆盖的身份不可取得状态，避免重新引入 outside-both 的歧义。

## 2.3 更重要的是 incoherent 检查的作用域

**T38-01 — 两个模块分别建立事实 11 和事实 15。**

合成如下：

| 观测 | 模块 | 状态 | 事实 |
|---|---|---|---|
| P1/o1 | `eyekb_states` | S3 非入口，位置核实在两个域外 | 11 |
| P1/o2 | 某个其他受保护模块 | 同侧 S2 内的非 S1 类型，无冻结源身份 | 15 |

假设 P2 重复相同状态，其他条件正常。

正确结果：

```text
failure_set = {F04, F05}
primary = F04
primary_reason = NAME_SHADOWING
verdict = INVALID_RUN
```

这两个事实完全可以在同一 run 中并存。

若 `decide.py` 的 incoherent 检查实际上采用这样的逻辑：

```python
if FACT_11 in facts and FACT_15 in facts:
    raise ...
```

它就会拒绝一个完全一致、应当判决的证据状态。

我没有看到源码，因此**不能断言当前实现存在这个错误**。但 T37-09 只证明同一观测上的矛盾被拒绝，尚不能证明不同观测的并存会被接受。

应当补一个反向断言。

此外，以下两种互斥关系的作用域不同：

| 互斥事实 | 作用域 |
|---|---|
| 21a / 21b | 同一次启动尝试 |
| 25a / 25b | 同一个要求产生的 raw 输出 |
| 8 / 15 | 同一个模块位置观测 |
| 11 / 15 | 同一个模块位置观测 |

保留现有九列即可。只需要保证 incoherence 在事实来源仍可区分的层次判定。

## 2.4 两处纯文字问题

- §5.1 的 `Rows two and three are the wrong-side entries` 仍然不对。按照现在的表格，它们是第五、六个数据行。建议用条件名称引用，取消行号。
- §7 的贡献表中同侧错误入口那一行仍然写了 `primary F03`。这个结果本身正确，但既然表格已经改为贡献表，就应将 primary 移至表后的合成示例。

**C37-1 的核心判决已接受。关闭还需要章节同步及 T38-01。**

---

# 3. C37-2 — 事实 33b 的原则接受，具体登记仍有错误

## 3.1 直接回答你的第二个问题

你登记的两个边界是正确的。

| 条件 | 裁定 |
|---|---|
| 前置证据确实不可取得，检查没有执行机会 | 前置证据自己的事实，不附加 33b |
| 前置证据齐备，适用检查未执行 | 33b，F11 |
| 检查本应能够执行，但完成状态无法核实 | 33b，F11 |

这三个方向我接受。

但还有第三类值得单独构造的状态：

**检查已经启动，未能产生已核实的符合或不符合结论。**

例如，检查执行中断、内部异常、检查返回了无法解释的结果。

你的事实 33b 中 `was not completed` 已经足以覆盖它，但完成状态表的：

> should and could have run, but did not

容易让实现者把“已经调用过”视为完成。

无需增加第五种完成状态。将 `NOT_EVALUATED` 明确覆盖以下三种情况就够：

1. 未启动。
2. 已启动，但未产生可核实的判定结果。
3. 完成状态不可核实。

有更具体事实时，继续使用更具体事实。

不过，比这个措辞更重要的是下面的登记错误。

---

## 3.2 §6.1.2 的 `FAIL` 映射实际写错了

这是本轮明确的冻结阻断项。

你现在的检查完成状态表写道：

> `FAIL` ... contributes the fact §5.4.1 registers for that failure (I1 → fact 33b only if unreported otherwise; I2 → fact 12/13; I3 → fact 27)

逐项核对：

| 检查 | §5.4.1 的正式定义 | §6.1.2 目前映射 | 裁定 |
|---|---|---|---|
| I1 | 冻结期预期身份唯一性 | 33b | 错误 |
| I2 | 冻结期排序键唯一性 | 12/13 | 错误 |
| I3 | 冻结期身份元素类型 | 27 | 错误 |
| I4 | 运行期身份多重集比较 | 未明确列出 | 缺失 |

事实 12/13 是 P1/P2 的模块身份替换和同侧集合变化。它们与排序键碰撞没有任何语义联系。

事实 27 是已执行的身份多重集比较失败。它也不能表示身份元素类型不合法。

而一个已经执行并确定失败的 I1，不可能因为它失败而满足“检查没有完成”的事实 33b。

### T38-02 — 冻结期排序键碰撞

```text
expected identities:
    ("A|B", "C")
    ("A", "B|C")
```

结果应当是：

```text
I1 = PASS
I2 = FAIL
freeze = STOP
```

此时没有任何 measured process，没有 P1/P2，没有运行期模块身份事实。

事实 12 和 13 均不可建立。

### T38-03 — 运行期身份类型失败

```json
{
  "study": null,
  "ct": "A"
}
```

假设其他 raw 字段合法。

正确结果：

```text
fact 26
F10
CANONICALISATION_REJECTED
```

如果身份多重集无法形成，I4 为 `NOT_APPLICABLE`，不建立事实 27，也不建立事实 33b。

### 最小修法

建议将 §6.1.2 这一行改成：

> `FAIL` — The check completed and established a registered failure. A freeze-stage check failure stops the freeze under §5.4.1. A per-run check failure contributes its applicable registered Stage I fact. In particular, a completed I4 comparison that establishes inequality contributes fact 27.

并增加简单的对应表：

| check | scope | completed failure |
|---|---|---|
| I1 | freeze | stop freeze |
| I2 | freeze | stop freeze |
| I3 | freeze | stop freeze |
| raw identity-element admissibility | per run | fact 26 |
| I4 | per run | fact 27 |

冻结阶段的 I1/I2/I3 结果可以由 per-run manifest 引用，不要求每个 run 重新执行一次。

§9.4 还复用了 I1/I2 指代 batch integrity 条件。如果保留原编号，建议引用时至少写成 `§5.4.1 I2` 和 `§9.4 Stage I I2`，不要裸写 I2。

---

## 3.3 事实 33b 引用了不存在的 §6.4.2

事实 33b 的 source 列目前写道：

> §5.4.1 check list, §6.4.2 completion records

但你提交的预注册全文在 §6.4.1 后直接进入 §7。

**§6.4.2 不存在。**

这恰好也是当前完成状态设计尚不完整的地方。

你现在明确要求记录完成状态的只有：

> Every check §5.4.1 registers

然而 §5.4.1 只登记 I1–I4，其中只有 I4 是 per-run 检查。

事实 33b 的谓词本身却覆盖：

> a required and evaluable Stage I check

二者的量词范围不同。

### T38-04 — 输入哈希均已记录，比较没有执行

合成：

```text
all required pre-run input hashes present
all required post-run input hashes present
all hash values happen to be equal
the registered pre/post comparison was never performed
all other Stage I checks completed
```

此时：

- 事实 2a 不成立，未建立任何输入差异。
- 事实 33a 不成立，所有要求记录的哈希字段都存在。
- §5.4.1 中 I4 可以完全正常完成。
- §6.1.2 Step 4 的全部适用谓词已评估条件不成立。

正确结果必须是：

```text
fact = 33b
check = INPUT_INTEGRITY_COMPARISON
failure_set = {F11}
verdict = INVALID_RUN
```

现有 33b 的抽象定义可以给出这个结果，但当前登记的完成状态来源无法保证识别这个状态。

这里需要补上 §6.4.2，至少说明：

> Completion evidence is required for every applicable Stage I verification, including evidence acquisition and comparison checks whose successful completion is not established by the presence of their input fields alone.

可以按检查族记录，前提是一个族的 `PASS` 能够覆盖其中所有适用的成员。

例如：

| 检查族 | 完成证据覆盖 |
|---|---|
| frozen object checks | 原件、登记副本以及适用的冻结工具身份 |
| configuration checks | §4.3 环境和执行配置 |
| input integrity | 前后输入完整性比较 |
| baseline | §6.2 |
| gate execution identity | 实际传参路径、内容身份 |
| protected inventory | S1 哈希及目录成员 |
| runtime identity | S2/S3、入口身份、P1/P2 比较 |
| observation evidence | P1/P2 可用性与核实 |
| raw admissibility | §5.4、§9.1 的 raw 规则 |
| identity multiset | I4 |
| canonical construction | §9.1 构造 |
| lifecycle evidence | 启动、退出、manifest 证据 |

这没有增加实验检查，也不改变九列。它只是让已经登记的检查具有可核实的完成证据。

---

## 3.4 33b 还有一个需要固定的边界——部分前置证据可用

### T38-05 — raw 可解析、身份完整，但某个非身份字段非法

例如：

```text
raw parses successfully
all item identities are obtainable
frozen inventory is available
one retained numeric field violates its declared domain
I4 is not performed
```

事实 26 成立。

接下来有两种可能的实现：

| 阅读 | I4 状态 | failure set |
|---|---|---|
| raw 未通过全部 admissibility，因此不允许提取身份进行 I4 | `NOT_APPLICABLE` | `{F10}` |
| 身份可完整提取，I4 具备执行条件，检查被跳过 | `NOT_EVALUATED` | `{F10,F11}` |

你目前只明确登记了 raw 缺席、raw 无法解析，以及 raw 完全合法三种情况。

这个中间状态还没有决定。

我的建议是按 I4 的**实际必要前置条件**划分：

- raw 可可靠解析。
- 身份字段可完整、无歧义地取得。
- 冻结 expected multiset 可核实。

如果三者齐备，其他非身份字段的失败不自动取消 I4 的适用性。

采用这条规则时：

| raw 状态 | I4 状态 | 判决 |
|---|---|---|
| 无法解析 | `NOT_APPLICABLE` | 25b |
| 身份字段本身非法，无法形成合法身份集合 | `NOT_APPLICABLE` | 26 |
| 非身份字段非法，身份完整，I4 执行且一致 | `PASS` | 26 |
| 非身份字段非法，身份完整，I4 执行且不一致 | `FAIL` | 26 + 27 |
| 非身份字段非法，身份完整，I4 未完成 | `NOT_EVALUATED` | 26 + 33b |

选择明确登记的 fail-fast 策略也可以接受，但必须预先决定哪些 raw 失败使 I4 不再适用，并与实际实现一致。

这就是我对你第二个问题的完整回答。

**33b 的基本二分正确，仍须固定部分前置证据可用时的适用性，以及已启动但未完成的含义。**

---

# 4. 事实 2b 使用 F08 — CLOSED

直接回答你的第三个问题：

**符合我的意向。固定为 F08，不建议再改成 F02。**

三个判据现在能够清楚分开：

| 检查对象 | 问题 | 判决 |
|---|---|---|
| 登记副本 | 副本内容是否满足该臂的登记变换 | F02 |
| 执行配置 | 实际执行路径是否符合该臂登记路径 | F08 |
| 执行路径证据 | 是否能够核实实际传递的路径 | F11 |

相应的合成状态应保持如下结果：

| 登记臂 | 实际情况 | failure set |
|---|---|---|
| A1 | 正确副本，实际执行登记的 A1 路径 | ∅ |
| A1 | 正确副本，实际执行 A0 路径，字节相同 | `{F08}` |
| A1 | 错误副本，实际执行 A1 登记路径 | `{F02}` |
| A1 | 登记副本本身错误，实际还执行 A0 路径，两者均已独立核实 | `{F02,F08}` |
| A1 | 路径证据缺失，其他正常 | `{F11}` |

第四行 primary 为 F08。

还有两处需要同步。

### 4.1 事实 2b 的 moment

当前写的是 `pre-launch`。

但 `gate_path_passed` 由已经启动的 measured process 内的 observer 获得，时间顺序为：

```text
controller pre-launch
    ↓
child launch confirmed
    ↓
observer captures gate_path_passed
    ↓
run_path(...)
```

因此建议把 moment 改成：

```text
OBSERVER_PRE_GATE — immediately before run_path
```

预先检查 controller 配置与核实 observer 实际传参可以分别保留。

### 4.2 §7 的 F08 detector

当前 detector 仍然只写 `§4.3 checks`。

补入：

```text
§6.4.1 gate execution-path conformance (fact 2b)
```

同时明确使用登记臂的冻结路径作为比较基准，以免只比较两个可能同时填错的 manifest 字段。

这两处均为同步修正，F08 的分类决定已经关闭。

---

# 5. C37-3 — 启动生命周期还有一个可达的空失败集

## 5.1 21a / 21b 的设计正确

以下规则我接受：

| 已核实状态 | 结果 |
|---|---|
| 只有启动意图 | 不推断子进程存在 |
| 确认启动，必需 exit 缺失 | 21a，F11，`TERMINATION_UNKNOWN` |
| 已证明没有创建子进程 | 21b，F11，不作终止状态断言 |
| 已登记尝试，但启动结果无法核实 | 33b，F11，点名 launch verification |

不过你改了 §6.1.2 后，§5.2 和 §9.4 仍然没有完全同步。

### §5.2 现有规则 1

> A run with a start record and no exit record is registered as `TERMINATION_UNKNOWN`

### §9.4 现有 reason 定义

> a start record with no exit record

二者都将启动意图直接当作确认启动。

T37-07 同时满足这两个旧定义和新事实 21b，因此仍有章节冲突。

§5.2 规则 2 也存在同类问题：

> A run with a start record and no observation record is registered as `OBSERVATION_MISSING`

这会给确认启动失败的状态额外制造 P1/P2 缺失理由。

建议固定为：

> An established measured-process launch requires a verifiable exit record. Its absence establishes fact 21a. A registered launch attempt alone does not establish that requirement. Observation-record absence is assessed only for observation points applicable under §6.1.2 Step 0.

§5.2 的 append-only 日志也要能够表达确认启动、确认启动失败或启动结果不可核实的证据来源。当前只列 start/exit 两类事件，无法单独说明 T37-07 的证明材料从哪里取得。

---

## 5.2 T37-06 的预期结果缺少一个前提

你在解释部分写得正确：

> 同时满足事实 29，独立加 F10。

但合成表的 T37-06 写成：

> process started, baseline due but absent, gate never invoked

直接给出：

```text
{F10, F11}
```

这里没有声明异常终止。

仅有 baseline 缺失并不能建立事实 29。

应拆成两个测试：

| 编号 | 状态 | 结果 |
|---|---|---|
| T38-06a | started，baseline due but absent，gate 未调用，exit 0 | `{F11}` |
| T38-06b | 同上，且有异常终止证据 | `{F10,F11}`，primary F11 |

二者均不得生成 `SCORING_EXCEPTION`。

---

## 5.3 真正的冻结阻断反例——正常退出但从未调用 gate

### T38-07

构造以下完全一致的合成证据：

```text
controller pre-launch checks = PASS
launch attempt registered = true
child launch confirmed = true

observer baseline = present, verified
baseline S3 contamination = false

gate invocation = established not to have occurred
registered refusal ground = none

process exit = 0
exit record = present, verified

manifest = present
all applicable pre-gate checks = PASS
```

可以令 observer 在 baseline 成功之后、注册 P2 handler 之前正常提前返回。即使 P2 已注册，也可以只讨论其应有记录存在的情况。

现在逐条代入 v3.8：

| 判据 | 结果 |
|---|---|
| 阶段 | `OBSERVER_PRE_GATE` |
| baseline | 完整，事实 17 不成立 |
| P1 | 不适用 |
| raw scoring output | 不适用 |
| gate execution path | 尚未进入必需采集阶段 |
| 21a | exit 已有，不成立 |
| 21b | 子进程已创建，不成立 |
| 29 | 正常退出，不成立 |
| 33a | 所有当前适用字段齐全 |
| 33b | 已登记的 pre-gate 检查全部完成 |
| 其他身份与完整性事实 | 均不成立 |

于是：

\[
F(E)=\varnothing
\]

若只按当前阶段的证据适用性作 Step 4 判决，就可能给出：

```text
VALID_RUN
```

这个 run 没有调用任何 gate。

即使 §9.4 因身份记录不完整最终将 batch 拦在 `INCOMPLETE`，per-run 的错误 verdict 仍然存在。

### 最小修法

无需新增第五阶段、新 F 编号或新观测点。

将下面的要求登记为资格运行的必要生命周期条件：

> A qualification run cannot be valid unless the registered gate invocation was established. Where the measured process started but the gate was not invoked, the run is invalid. An established refusal is attributed to its registered ground. An unexplained failure to proceed to the required gate invocation is a harness-completion defect under fact 33b, naming `GATE_INVOCATION`.

保持以下区别：

| 状态 | 判决 |
|---|---|
| baseline 检出 S3，按规定拒绝调用 | 17 → F05 |
| baseline 应有但缺失，无法继续 | 33b → F11，点名 baseline |
| baseline 成功，无理由提前正常退出 | 33b → F11，点名 `GATE_INVOCATION` |
| gate 确已调用，随后异常退出 | 使用已有适用事实 |
| 启动本身失败 | 21b → F11 |

不能因为尚未调用 gate 就无条件附加 F11。例如事实 17 已经完整解释了为什么没有调用，这时仍应保留 T36-09 的 `{F05}`。

建议同时在 Step 4 明确登记必要条件：

\[
VALID\_RUN \Rightarrow
launch\_confirmed\land gate\_invocation\_established
\]

这条性质应直接进入合成测试。

---

## 5.4 GATE_INVOCATION / POST_GATE 中的 baseline 仍写成 present

当前阶段表后两行：

```text
GATE_INVOCATION  baseline = present
POST_GATE        baseline = present
```

### T38-08

```text
child launch confirmed
gate invocation established
P1/P2 complete
raw complete
normal exit
baseline record absent
```

这可能来自 baseline 写入失败但 wrapper 继续执行，也可能来自证据丢失。

当前四行中：

- 前两行不满足，因为 gate 已调用。
- 后两行要求 baseline present。

因此严格按照表格描述，又出现了无法归入任何阶段的状态。

建议后二行的 baseline 改为：

```text
required; actual availability and verification recorded
```

沿用你在 `OBSERVER_PRE_GATE` 中已经采用的修法。

判决为 F11，缺失 baseline 不支持污染存在或不存在的结论。

---

# 6. 一个额外的冻结前反例——冻结工具身份发生变化

这是我在检查事实 2a 收窄后的覆盖范围时发现的。

你现在明确冻结以下工具：

```text
observer
canonicaliser
decision procedure
extractor
```

你也正确地决定：

> An object is not independently classified under F08 merely because its identity is stored in FROZEN_INPUTS.json.

但需要再回答一个问题。

**运行时工具与其已冻结身份不一致时，哪一个事实建立失败？**

### T38-09

```text
preregistration SHA-256 unchanged
FROZEN_INPUTS.json unchanged

registered canonicaliser SHA-256 = H1
actual canonicaliser SHA-256 = H2
H1 != H2

gate originals unchanged
gate copies correct
all core files unchanged
all inputs unchanged
all applicable environment conditions correct

the changed canonicaliser happens to produce identical canonical bytes
```

逐条核对：

| 事实 | 是否成立 |
|---|---|
| 1 | 否，预注册文档未变化 |
| 2a | §4.3 没有明确列出工具身份 |
| 2b | 否，gate 路径正确 |
| 4–6 | 否，工具不属于 S1，也不是 gate 副本 |
| 30 | 否，未产生未登记字段 |
| 31 | 否，渲染规则存在 |
| 32 | 否，只覆盖 gate originals 和 cores |
| 33a | 工具身份已经取得并核实，差异明确 |
| 33b | 工具身份比较已执行并发现差异 |

事实 24 中存在 `evidence chain is broken`，可以考虑使用它，但当前文本没有明确把已核实的工具身份变化登记为事实 24 的触发条件。

因此至少存在两种阅读：F11，或无明确触发事实。

### 我的裁定建议

**运行时冻结工具身份不符，登记为 F08。**

理由与事实 2b 相同，资格运行使用了未经登记的执行配置。

可以在事实 2a 中明确列入：

> the registered execution-tool identities defined in §11

配套区分：

| 状态 | 判决 |
|---|---|
| observer / canonicaliser / decision procedure 已核实与登记身份不符 | F08 |
| 要求取得的工具身份不可核实 | 33a，F11 |
| 身份证据齐备，但适用的身份比较未完成 | 33b，F11 |
| extractor 在冻结证据链验证时身份不符 | 暂停冻结，重新审查 inventory 证据链 |
| freeze builder 身份变化 | 不因该身份本身触发任何既有失败 |

无需把所有 `FROZEN_INPUTS.json` 对象重新纳入 F08，只需明确登记工具身份这个对象类别。

同样，冻结文件自身的批准哈希应当能从独立的冻结记录取得，防止 manifest 仅引用当时重新计算出的文件哈希，却没有办法证明它与批准版本一致。若现有实现已通过事实 24 覆盖这种情况，正文明确引用即可。

---

# 7. C37-4 — 其余文字同步

以下项目不要求改变实验设计，也不需要重新选择判决原则。

| 位置 | 问题 | 修正 |
|---|---|---|
| §5.1 | `Rows two and three` 引用错误 | 用状态名称引用 |
| §5.2 | start event 仍被称为 run `started` | 明确为 launch attempt registration |
| §5.2 规则 1 | start 无 exit 直接判 termination unknown | 限定 confirmed launch |
| §5.2 规则 2 | start 无 observation 直接判缺失 | 限定适用观测点 |
| §5.6 | 修改后的条件句之后仍保留 `"F10 fires and ..."` 路由至 `SCORING_EXCEPTION` 的旧段尾 | 删除旧段尾，保留事实 28 和独立理由并集 |
| §6.1.2 事实 2b | moment 写 `pre-launch` | 改为 observer before invocation |
| §6.1.2 事实 15 | 未列事实 9 | 补充 9，明确同次观测互斥 8/11 |
| §6.1.2 事实 33b | 引用不存在的 §6.4.2 | 增补完成记录定义 |
| §6.1.2 completion table | I1/I2/I3 映射错误，I4 缺失 | 按第 3 节修正 |
| §6.1.2 Step 3 | 仍使用 `{facts 18,21}` | 改为 `{facts 18,21a}` |
| §6.1.2 T37-06 | 未声明异常终止便给出 F10 | 拆分有无事实 29 |
| §7 身份贡献表 | 三处空交集、行内 primary | 按第 2 节修正 |
| §7 F08 | 未明确登记执行路径不符 | 加入事实 2b 及 detector |
| §7 F11 | 未明确列出未完成检查及启动失败 | 补入 21b、33a、33b |
| §9.4 | `TERMINATION_UNKNOWN` 仍用 start record 定义 | 改为 confirmed launch |
| 变更表 Stage II 总结 | 可能读成任意 F09 必然产生 F06、F07 | 限定参与有关比较的臂 |

另有一个很小的登记问题。既然事实编号现在使用 a/b 后缀，建议在最低事实号规则中明确自然顺序：

```text
2a < 2b < 3
21a < 21b < 22
25a < 25b < 26
33a < 33b
```

这不改变任何已登记的 F 编号全序。它只让 `primary_fact` 在存在同号细分事实时也能够确定。

---

# 8. Stage II — 全四对规则继续接受

T37-10 和 T37-11 的数学结论正确。

设某臂两次 payload 为 \(X,Y\)，且 \(X\ne Y\)，另一臂两次 payload 为 \(U,V\)。

若四对均相等，则至少有：

\[
X=U,\qquad Y=U
\]

由传递性得到：

\[
X=Y
\]

与已知条件矛盾。

因此：

\[
X\ne Y
\Rightarrow
\exists(i,j),\ A_i\ne B_j
\]

这个证明成立，解释为描述性跨臂差异也正确。

需要注意的只是 F06/F07 的具体适用臂：

| 唯一发生内部不一致的臂 | 必然伴随的 qualification 跨臂失败 |
|---|---|
| A0 | F06、F07 |
| A1 | F06、F07 |
| A2 | F07 |
| B | 无必然的 F06/F07 |

以上假设其他臂均完成合法运行。

例如：

```text
A0 = [X, X]
A1 = [X, X]
A2 = [X, X]
B  = [X, Y]
```

则：

```text
F09 = true
F06 = false
F07 = false

batch_class = NON_REPRODUCIBLE
```

A2/B 的比较存在差异，最终仍由 B1 决定。

因此 T37-10、T37-11 保留原样即可。变更表最后的概括应限制到有关臂，不应无条件写成：

\[
F09\Rightarrow F06\land F07
\]

**C36-7 继续 CLOSED。**

---

# 9. v3.9 建议增加的纯合成回归

无需任何 gate、评分调用或资格运行。

| ID | 合成条件 | 预期 |
|---|---|---|
| T38-01 | 两个不同模块各自建立 11、15 | `{F04,F05}`，允许判决，primary F04 |
| T38-01b | 同一位置观测同时建立 8、15 | 拒绝 incoherent |
| T38-02 | 冻结期两个不同身份产生同一排序键 | 停止冻结，无运行期事实 12/13 |
| T38-03 | raw 身份元素 `null` | 26 → F10，无 27，无额外 33b |
| T38-04 | 所有输入哈希齐全且相等，比较未执行 | 33b → F11，点名输入完整性比较 |
| T38-04b | 检查已启动但中断，前提齐备且无专用失败事实 | 33b → F11 |
| T38-05 | 非身份字段非法，身份可完整提取，I4 未运行 | 按预先固定的 I4 适用规则判决 |
| T38-05b | 非身份字段非法，同时实际 I4 比较失败 | 26 + 27，两个独立理由，前提是采取允许该比较的策略 |
| T38-06a | baseline due but absent，exit 0 | `{F11}` |
| T38-06b | baseline due but absent，异常终止已确立 | `{F10,F11}`，primary F11 |
| T38-07 | baseline 完整通过，无拒绝理由，gate 未调用，exit 0 | 33b → F11，不能 `VALID_RUN` |
| T38-08 | gate 已调用，baseline 记录缺失，其余完整 | F11，仍保留其他有效证据 |
| T38-09 | 运行时冻结工具身份已核实不符 | 按新增明确归属，建议 F08 |
| T38-10 | 仅 B 臂内部不一致，A0/A1/A2 全等 | F09，无 F06/F07，`NON_REPRODUCIBLE` |

不要求将测试数增加到某个特定数字。要求覆盖这些状态及其判决来源。

还有一点需要延续上一轮的接口意见。

你说 T37-03 已改为断言：

```python
primary_fact == CHECK_NOT_COMPLETED
```

这个断言有价值，但其证明范围取决于测试输入。

如果输入已经是：

```python
facts = {CHECK_NOT_COMPLETED}
```

那么再断言 `primary_fact == CHECK_NOT_COMPLETED`，仍然只能证明事实合成器正确选择了该事实。

若输入表达的是：

```text
raw = available
frozen_inventory = available
identity_extraction = successful
I4 completion = NOT_EVALUATED
```

然后由实际事实生成逻辑得到 33b，这才能验证 v3.7 的缺口已经堵住。

下一轮请明确区分两类测试覆盖：

1. evidence → facts。
2. facts → failure set → primary → verdict。

目前第二类的 1024 个子集性质测试值得保留，第一类仍需要独立证明。

---

# 10. v3.9 的冻结关闭条件

我将剩余问题收敛为四条，不再扩大实验边界。

## C38-1 — 身份交集与 incoherence 的观测作用域

- 删除 §7 残留的三个空交集。
- 事实 15 明确包含事实 9。
- 同次观测的 8/15、11/15 互斥。
- 不同观测的独立事实允许正常合成。
- T38-01、01b 成立。

## C38-2 — 完成状态及冻结工具身份

- 修正 I1/I2/I3/I4 的错误映射。
- 填补 §6.4.2，明确适用 Stage I 检查的完成证据。
- 明确检查中断及部分前置证据的处理。
- 明确冻结运行工具身份不符的失败归属。
- 保留事实 2b 的 F08 决定。
- 合成测试证明能够从证据状态生成 33b。

## C38-3 — 生命周期

- §5.2、§9.4 与 21a/21b 同步。
- 正常提前退出、没有调用 gate 的资格运行不能取得 `VALID_RUN`。
- 已进入 gate 的阶段仍能表达 baseline 证据缺失。
- baseline 缺失与异常终止独立判定。
- 每项缺失判断仍服从已有证据适用性边界。

## C38-4 — 文本与回归同步

- 完成第 7 节列出的文字同步。
- 保持 Stage II 已关闭的比较规则，修正 F09 的概括范围。
- 更新相关工具和文档哈希。
- 报告合成回归结果，并区分事实生成与事实合成覆盖。

以上四项均可在准备阶段完成。

---

# 11. 冻结范围与授权边界

虽然本轮尚未批准冻结，但可以现在就明确下一轮的冻结对象，避免继续扩大范围。

## 11.1 可以保持不变的设计

以下设计已通过本轮审查，无须因上述修正而重新打开：

- 四臂 A0/A1/A2/B。
- annex A 的唯一登记修改。
- `ON_P` 唯一适用域。
- P1/P2 两个观察点及其证据限制。
- S1/S2/S3 分离。
- 每臂两次、每 gate 八次，总计 16 次。
- 九列原子事实结构。
- F 编号总序。
- 同一 F 下最低事实号规则。
- F03/F04 的入口局部归属。
- F02 与执行路径 F08 的分工。
- raw F10 与构造工具 F11 的分离。
- binary64 等价域、signed zero 和重复成员拒绝规则。
- `g153.v2`、`g82.v2`。
- 完整 canonical payload 判等。
- 跨臂全部四对组合。
- 每 gate 独立分类。
- `NON_REPRODUCIBLE` 禁止补跑、替换及追认通过。
- 历史产物的有限交叉验证与 provenance 限制。
- 运行期属性变化的证据边界。

## 11.2 下一轮拟批准冻结的对象

在 C38-1 … C38-4 关闭后，拟冻结：

1. 最终预注册文档及其完整 SHA-256。
2. 对应版本的 `FROZEN_INPUTS.json` 及其身份。
3. 已登记的 expected identity multisets。
4. `EXTRACTOR_VALIDATION.json` 及关联证据身份。
5. observer、canonicaliser、decision procedure、extractor 的登记身份。
6. 登记的 gate 原件身份、预期副本身份、输入、环境、保护清单。
7. 已登记的失败谓词、组合规则、canonicalisation 与 batch classification。
8. 对应的准备阶段验证记录，作为冻结审查依据。

冻结对象中登记副本的**预期身份**，不要求在冻结批准前创建可执行副本。

## 11.3 本轮授权状态

| 动作 | 状态 |
|---|---|
| 修改预注册草稿与变更表 | 允许 |
| 修正准备阶段判决工具 | 允许 |
| 纯合成回归 | 允许 |
| 核对历史参考产物与登记哈希 | 允许 |
| 重建尚未批准的冻结候选文件 | 允许 |
| 正式冻结 v3.8 | **暂不批准** |
| 复制 gate | **未批准** |
| 启动原始或复制后的 gate | **未批准** |
| 调用 `query_marker` | **未批准** |
| 评分 | **未批准** |
| 16 次资格运行 | **未批准** |
| 修改任何正式 gate、core 或评分逻辑 | **未批准** |

---

# 12. 最终意见

v3.8 已经具备稳定的实验设计，剩余工作集中在判决程序的覆盖完整性和正文一致性。

我认为下一轮最值得优先消除的是这三个可构造状态：

1. **排序键碰撞被错误映射为 P1/P2 模块身份变化。**
2. **所有必要输入字段存在，但非 I4 的适用完整性比较没有执行。**
3. **baseline 通过，进程正常退出，却从未调用 gate，仍可能获得空失败集。**

其中第三条应当直接成为判决程序的一条全局回归性质：

\[
\boxed{
VALID\_RUN
\Rightarrow
launch\_confirmed
\land gate\_invocation\_established
\land all\_applicable\_checks\_completed
\land all\_required\_evidence\_verified
\land F(E)=\varnothing
}
\]

至于你询问的两个核心选择，我的裁定明确：

**事实 33b 保留，补齐适用性与完成证据。事实 2b 固定 F08，关闭讨论。**

提交 v3.9 时无需调整实验臂、观测点、运行次数、canonical schema 或比较关系。只需围绕 C38-1 … C38-4 收口。

**当前状态为 `DRAFT — FREEZE PENDING`。没有任何 gate 复制或运行授权随本次审查产生。**