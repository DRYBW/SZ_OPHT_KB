# Wave 1.5-A v3.7 审查裁定

**裁定：`HOLD — NOT YET FREEZABLE`。**

七条关闭条件中，**四条 CLOSED，三条 PARTIALLY CLOSED**。v3.7 的主要决策结构可以保留，尤其是两级全序、原子事实合成、拒绝依据与启动状态分离，以及完整 canonical payload 支配比较的规则。

剩余问题已经可以收敛到几个具体的证据状态。其中最重要的一条是 **Stage I 仍允许「证据全部存在，但一个适用检查没有执行」落入没有对应失败事实的状态**。这一条直接影响 `VALID_RUN` 的可判定性，因此我不能批准当前版本冻结。

本次裁定基于你贴出的预注册全文与变更表。我没有访问盘上源码、`FROZEN_INPUTS.json` 或测试文件，没有独立复跑合成测试或核验哈希。下文将文本审查结论与实现核验状态分开。没有复制 gate、执行 gate、调用 `query_marker` 或评分。

---

## 1. C36-1 … C36-7 逐项裁定

| 编号 | 裁定 | 理由 |
|---|---|---|
| C36-1 | **PARTIALLY CLOSED** | 五个指定状态的规范性结果正确，但 §5.1 仍有旧条件，§6.1.2 事实 15 有不可能成立的同对象交集，另有入口缺少冻结身份的交集需要明确 |
| C36-2 | **PARTIALLY CLOSED** | 事实 6、32、33 修复了原来的三个反例，但未执行的适用检查仍可逃出事实表，事实 2 的作用域也可能重复吞入其他冻结对象 |
| C36-3 | **CLOSED** | 两级全序足以唯一决定 primary F 和 primary reason，空集量词正确 |
| C36-4 | **PARTIALLY CLOSED** | 拒绝动作不再自动产生 F08，四阶段方向正确，但启动后、baseline 完成前的真实状态仍无法表达 |
| C36-5 | **CLOSED** | 独立触发、求并集及 raw/tool 分界成立，§5.6 尚有一段需要同步删除的旧叙述 |
| C36-6 | **CLOSED（文本与设计层面）** | builder 排除可接受，真实嵌套 diff 满足原要求，盘上 5/5 一致性沿用你的核验报告 |
| C36-7 | **CLOSED** | 完整 payload 支配比较，四对跨臂组合登记明确，F09 与其他差异可共同保留 |

这里的 CLOSED 表示该条原始关闭条件已经得到满足。个别章节仍有陈旧引用，集中列在第 8 节处理，不要求为这些引用重新设计实验。

---

# 2. C36-1 — F05 的核心修复成立，仍有三个需要收口的地方

## 2.1 原先要求的五个状态，我接受

按照 §6.1.2 的规范性事实表与 Step 2 合成规则，在其余证据完整、没有其他独立失败的前提下：

| 状态 | 成立事实 | failure set | primary |
|---|---|---|---|
| 入口，在两个域外，位置已核实，无 S1 | 8 | `{F03}` | F03 |
| 非入口 S3，在两个域外，位置已核实 | 11 | `{F04}` | F04 |
| 非入口，同侧 S2，无冻结源身份 | 15 | `{F05}` | F05 |
| 非入口，另一侧 S2，无冻结源身份 | 10、15 | `{F04,F05}` | F04 |
| 位置完全无法核实 | 14 | `{F05}` | F05 |

我同意保留两类 F05 的不同最强断言。

- 事实 14 不允许作位置判断。
- 事实 15 允许记录已核实的位置，同时明确无法建立冻结源身份。

这一部分无需再改。

## 2.2 §5.1 实际上还没有删干净

你在变更说明里说已经删除 wrong-side 的 `both hashes matching` 条件，但全文 §5.1 的 runtime rules 仍然写着：

> resolves to the wrong side while both are frozen and both hashes match, and the module is not that arm's entry module

以及：

> resolves to the wrong side, and the module is that arm's entry module | F03 only

第二句尤其需要处理，因为事实 7 已经明确允许入口的 F03 与 F05 同时成立。

### 可构造反例 T37-01

假设：

- B 臂；
- 入口模块解析到 serving 保护域内一个子目录中的模块；
- 位置已核实；
- 找不到冻结源身份；
- 没有直接目录层级的新增 `*.py`；
- 其他证据完整。

规范性事实为 7、15。

```text
failure_set    = {F03, F05}
primary        = F03
primary_reason = F03
verdict        = INVALID_RUN
```

§5.1 的 `F03 only` 却排除了 F05。

§6.1.2 已规定自己有最高规范效力，因此最终答案实际上可以确定。但同一份待冻结文本仍给出了两个不同的实施指示。

建议直接替换 §5.1 的两行：

> A verified wrong-side location establishes `OTHER_SIDE_OBSERVED` independently of hash availability. For a non-entry module, this contributes F04. For the entry module, this contributes F03, with `counted_as_f04 = false`. Any independently established F05 remains counted.

这样与事实 7、10、15 完全一致。

## 2.3 事实 15 的 co-firing 引用了一个不可能的交集

当前事实 15 写着：

> it co-fires with F04 when fact 10 or 11 also holds for the same observation

事实 15 的必要条件是位置在 S2 内。

事实 11 的必要条件是位置在两个 S2 域外。

对于同一位置观测：

```text
fact15 ∧ fact11 = false
```

两个事实当然能够由不同模块分别建立，但不存在这里所写的 `for the same observation`。

建议改成：

> For the same observation, fact 15 may coexist with fact 7 for an entry module or fact 10 for a non-entry module. Independently established facts concerning other observations remain counted.

同时保留事实 9 的适用可能性，见下一条。

## 2.4 同侧入口已核实为错误文件，同时没有 S1 身份

这是你五个指定状态之外的一个交集。

### 可构造反例 T37-02

```text
arm                     = B
entry                   = true
location_verified       = true
inside_permitted_S2     = true
path_equals_expected    = false
frozen_source_identity  = unavailable
```

令该文件位于子目录，避免额外触发事实 4。

此时：

- 事实 9 成立，已经证明入口文件与登记文件不同。
- 事实 15 成立，位置在 S2 内且没有冻结源身份。

根据现有原子事实合成规则，答案应当是：

```text
failure_set    = {F03, F05}
primary        = F03
primary_reason = F03
```

但 §7 六行表第四行使用 `any`，并将 primary 写为 F05。第六行以前也没有专门覆盖这个同侧错误入口的交集。

建议把 §7 该列改为 `failure contributed`，由 §6.1.2 决定合成后的 primary。也可以专门补充一行同侧错误入口。

**我接受 `{F03,F05}`。** 两项结论分别有独立证据，符合你已经登记的合成原则。

---

# 3. C36-2 — 原来的三个缺口已经修复，但穷尽性仍有反例

这是本轮最重要的冻结阻断项。

## 3.1 对事实 6、32、33 的原始修改予以接受

| 原反例 | 新事实 | 裁定 |
|---|---|---|
| gate 原件变化，S1 无变化 | 32 | 接受 |
| A1 错误应用 annex A | 6 | 接受 |
| A2 或 B 遗漏 annex A | 6 | 接受 |
| `gate_sha256` 缺失 | 33 | 接受 |

事实 33 使用有界兜底也是正确方向。它明确排除 `not applicable`，并让已有具体事实优先归属，这一点应该保留。

## 3.2 最硬的新反例 T37-03 — 证据齐全，但 I4 从未执行

§5.4.1 明确规定 I4：

> the observed identity multiset equals the frozen expected multiset

事实 27 的条件是：

> the identity multiset comparison was performed and failed

Step 4 又要求：

> every applicable Stage I predicate has been evaluated

现在构造以下状态：

| 条件 | 值 |
|---|---|
| gate、core、输入身份 | 全部正确 |
| baseline、P1、P2、exit | 全部存在且核实 |
| raw output | 存在，可解析，schema 合法 |
| canonical payload | 成功构造 |
| expected identity multiset | 存在且核实 |
| observed identity multiset | 可从 raw 完整取得 |
| I4 比较 | **由于 harness 缺陷而没有执行** |
| 其他检查 | 全部完成且通过 |

逐条应用事实表：

- 事实 25 不成立。
- 事实 26 不成立。
- 事实 27 不成立，因为比较没有执行。
- 事实 30、31 不成立。
- 所有明确列出的原始证据字段都存在。
- 事实 33 能否成立取决于是否把「检查完成状态」本身登记为必需证据字段。当前 §6.4 没有明确登记这一点。

于是存在一种符合当前字段定义的实现，得到：

```text
all_required_evidence_verified = true
all_applicable_checks_evaluated = false
failure_set = {}
```

Step 4 要求 `INVALID_RUN`，但没有已登记事实能够必然提供 F 编号。

这重新产生了你在 C36-2 中试图消除的状态。

更重要的是，另一个实现如果只把证据齐全与 failure set 为空作为通过条件，还会错误给出 `VALID_RUN`。

你贴出的 T36-14 只测试了：

```text
required evidence incomplete
```

它没有覆盖：

```text
required evidence complete
required evaluation incomplete
```

这两个状态必须独立测试。

### 最小修法

无需新加 F 编号，也无需修改九列结构。

可以把事实 33 扩展为：

> An applicable evidence field required by this document is absent or unverifiable, **or a required and evaluable Stage I check was not completed or its completion cannot be verified**, and no more specific fact accounts for that defect. Record F11 and identify the affected field or check explicitly.

然后在 §6.4 或 §6.1.2 中补充适用检查的完成状态。

建议登记四种值：

| 检查状态 | 含义 |
|---|---|
| `PASS` | 已执行，符合登记条件 |
| `FAIL` | 已执行，确定了具体失败事实 |
| `NOT_APPLICABLE` | 根据阶段或前置证据，检查不适用 |
| `NOT_EVALUATED` | 应当且能够执行，但未执行或无法核实完成状态 |

`NOT_EVALUATED` 在没有更具体事实覆盖时触发事实 33。

特别要保留两个边界：

1. raw 缺席或不可解析时，I4 无法执行，已有事实 25，不能凭此额外制造 F11。
2. raw 合法、身份可取得、冻结 inventory 可用，而 I4 被跳过时，必须 F11。

这不会改变任何评分、容差或实验条件。

## 3.3 T37-04 — 事实 2 的 `frozen input` 作用域仍然过宽

事实 2 当前写着：

> a frozen input, config or environment value differs from the arm's registration

但 §5.1 的 `Frozen inputs` 同时包含：

- gate originals；
- expected copy identities；
- core sources；
- scoring inputs；
- tool identities；
- canonicalisation；
- protection list 等。

于是只改变一个 gate original，也可以按字面满足以下两个事实：

```text
fact 2  → F08
fact 32 → F01
```

合成得到：

```text
failure_set = {F08, F01}
primary     = F08
```

这与已经登记的 T36-03 `{F01}` 不一致。

同样的问题还可能作用于 F02。

事实 2 的 `source` 列引用 §4.3，已经提供了合理的限缩解释。我建议把这个限制移入谓词本身，避免实现者需要靠 source 列推断语义。

建议替换为：

> A registered scoring input, execution configuration or environment condition within the scope of §4.3 differs from its registered value, or an applicable pre/post input-integrity comparison fails.

再补一句：

> An object is not independently classified under F08 merely because its identity is stored in `FROZEN_INPUTS.json`. Dedicated integrity and copy-identity predicates retain their registered scope.

这个修正保留多重独立失败的求并集机制。例如一个 gate original 修改，同时环境变量设置错误，仍然得到 `{F01,F08}`。

## 3.4 T37-05 — gate 参数实际传错，但文件字节身份正确

§6.4.1 很有价值地保留了三个不同字段：

```text
gate_path_declared
gate_path_passed
gate_sha256
```

但当前事实表没有明确规定前两个字段之间的路径不一致如何判决。

构造一个不需要制造任何文件内容差异的状态：

```text
arm                = A1
gate_path_declared = dist/gates/GATE153.a1.py
gate_path_passed   = 原始 GATE153.py 的路径
gate_sha256        = A1 预期 SHA-256
```

由于 A1 本来就要求与原件逐字节相同：

- 事实 6 的字节差异条件不成立。
- 事实 20 不成立，传入路径确实被记录了。
- 事实 33 不成立，路径和哈希都已核实。
- 原件、core、环境及输出都可以完全正常。

但 A1 实际上执行了 A0 的位置，A0/A1 的复制保真比较失去了登记的实验条件。

事实 2 中的 `config` **可以**被解释为覆盖这件事，但目前没有显式把 `gate_path_passed` 的实际路径符合性纳入其中。

建议在事实 2 或事实 6 中择一明确登记。我的倾向是使用现有 F08，表示实际执行配置偏离登记臂，同时保留 F02 专门处理副本字节身份。

例如：

> The actual gate execution path must resolve to the registered gate path for the arm. A verified mismatch is F08, even when the two files have identical bytes. Missing or unverifiable execution-path evidence remains F11 under the applicable evidence fact.

如果你选择将实际执行文件身份扩展到 F02，我也可以接受。需要同时协调 A0 没有副本这一点，并在跑前固定选择。

这个反例值得进入合成测试，因为对于 A0/A1 来说，相同哈希是预期正常状态，不能替代路径符合性检查。

---

# 4. C36-3 — CLOSED

这一条可以完整关闭。

## 4.1 两级规则足以证明 primary 的唯一性

设：

- \(E\) 为已成立的原子事实集合；
- \(F(E)\) 为完成入口归属处理后的失败编号集合；
- \(\prec_F\) 为登记的 F 编号报告顺序。

对于任意非空一致失败集合：

\[
p(E)=\min_{\prec_F}F(E)
\]

由于登记顺序是全序，且集合有限、非空，所以 \(p(E)\) 唯一。

再定义贡献 primary F 的事实集合：

\[
C(E)=\{e\in E:p(E)\in contribution(e)\}
\]

其 primary reason 由最低登记事实号决定：

\[
r(E)=reason\left(\arg\min_{e\in C(E)} ID(e)\right)
\]

相同 ID 的 25a/25b 互斥，且拥有相同 reason。因此不产生歧义。

这个证明依赖两个前提：

- 每个实际计入的 F 都有对应的贡献事实。
- 每个贡献事实的 reason 已登记，或按 F 编号回退。

v3.7 的两级设计满足这一要求。前面 C36-2 讨论的是某些应失败状态能否产生贡献事实，属于另一个问题。

## 4.2 25a/25b 共用事实号，明确接受

你的第二个问题，我的回答是 **接受，而且建议保留现在的分组**。

| 属性 | 25a | 25b |
|---|---|---|
| 证据状态 | absent | present, unusable |
| F 编号 | F10 | F10 |
| reason | `CANONICALISATION_REJECTED` | 同左 |
| 允许的 completeness 断言 | 无 | 无 |
| 与事实 28 并存时的 primary reason | 相同 | 相同 |

这里需要区分三种身份：

- 事实组编号 `25`；
- 证据子状态 `25a` / `25b`；
- 报告优先级 `25`。

你把三个维度登记清楚之后，共用编号完全成立。

不过，我会略微修正你给出的理由。**事实编号既然承担同一 F 内的优先级，它本身就是决策规则的一部分。** 将 25b 编为 34 确实会改变优先级。

因此建议把理由写成：

> Facts 25a and 25b are mutually exclusive evidence-state variants of registered priority group 25. They retain distinct evidence-state labels and share the same reason, permitted claim and reporting priority.

这样未来新增事实时也不会误以为编号只是排版。

## 4.3 1023 个子集测试的证明范围

接受你现在的空集量词。

需要保留限定条件：

> over all subsets of the registered ten-fact representative set

1023 个非空子集证明了这个代表集合上的合成性质。一般性的唯一性来自登记全序及上面的论证。两者相互补充。

不要求枚举整个 33 事实空间。

---

# 5. C36-4 — 四阶段解决了原反例，但还缺少启动后的早期失败状态

## 5.1 已关闭的部分

以下结果全部接受：

| 状态 | failure set |
|---|---|
| preregistration 哈希不符，拒绝启动 | `{F12}` |
| 复制身份不符，拒绝启动 | `{F02}` |
| 环境前提不符，拒绝启动 | `{F08}` |
| 多个拒绝依据均已确立 | 对应集合并集 |
| observer baseline 发现 S3，退出记录完整 | `{F05}` |
| observer baseline 发现 S3，同时退出记录缺失 | `{F05,F11}` |

P2 是否已经登记 handler 决定其适用性，我也接受。

## 5.2 T37-06 — 进程已启动，baseline 记录尚未产生

当前四阶段的关键字段是：

| 阶段 | measured process | baseline |
|---|---|---|
| `CONTROLLER_PRELAUNCH` | never started | not applicable |
| `OBSERVER_PRE_GATE` | started | **present** |
| `GATE_INVOCATION` | started | present |
| `POST_GATE` | started | present |

构造如下状态：

```text
controller start record     = present
measured process started    = true
baseline record             = absent
run_path called             = false
P2 handler registered       = false
controller exit record      = present
abnormal exit established   = true
```

例如 observer 初始化过程中发生异常，尚未来得及产出 baseline。

这个状态完全可能发生，也不需要任何 gate 执行。

四行没有一行覆盖它：

- 第一行要求进程从未启动。
- 第二行要求 baseline 存在。
- 后两行要求调用已发生。

因此当前文档无法确定：

- baseline 的缺失是 F11 还是不适用；
- 是否应错误要求 P1；
- 是否应错误要求 raw output；
- 是否可以推断 baseline 检出 S3 并产生 F05。

### 最小修法

无需增加第五个实验阶段。把 `OBSERVER_PRE_GATE` 泛化为：

> The measured process has started and gate invocation has not yet occurred.

其中 baseline 一列改为：

> Required when its registered collection stage has been reached. Record its actual availability and verification state.

并明确两种情况：

| 已确立证据 | 结果 |
|---|---|
| baseline 完整，确实发现 S3 | 事实 17，F05 |
| baseline 应当产生，但不存在或不可核实 | 事实 33，F11 |

对于启动后异常终止，若满足事实 29 的登记条件，再独立加入 F10。

如果采用后一种解释，T37-06 在 baseline 已到应采集阶段的前提下，应为：

```text
failure_set    = {F10, F11}
primary        = F11
primary_reason = F11
```

这里不能制造 `SCORING_EXCEPTION`，因为没有任何评分调用证据。

## 5.3 T37-07 — 控制器写下 start，但实际启动尚未得到确认

§5.2 要求：

> record that run r started ... before launching the measured process

这在审计生命周期上有一个语义问题。启动前写入的事件只能直接证明启动意图已经登记。

构造：

```text
controller start event = present
process creation       = failed
child process          = never created
child exit record      = absent
```

这与下面的情况显然不同：

```text
controller start event = present
child started          = established
child exit record      = absent
```

当前事实 21 将两者都解释为 `TERMINATION_UNKNOWN`。第一种情况已经有独立证据表明子进程不存在，不应产生关于子进程终止状态未知的断言。

建议保留现有 append-only JSONL 生命周期，同时区分：

```text
launch attempt registered
child launch confirmed
launch failure established
```

不要求新增 P 点，也不要求增加任何实验进程。

事实 21 的条件建议限定为：

> A measured-process launch was established and no required process-exit record is available.

对于已确认的启动失败，使用现有 F11 记录启动取证或执行基础设施缺陷，除非已有其他更具体的登记依据。

对于启动本身是否成功也无法建立的状态，只允许陈述启动状态无法核实。

这项修正还能解决 Step 0 中「没有依据的拒绝」目前只有调查指示、没有明确判决路径的问题。你可以把有确切证据的拒绝与无法核实启动依据的取证缺陷分别登记。

---

# 6. C36-5 — CLOSED，但 §5.6 有一段必须同步

## 6.1 reason 求并集的规则正确

现有事实定义可以得到以下矩阵：

| 评分异常 | raw 状态 | I4 | 已确立 reason |
|---|---|---|---|
| 有 | 缺席 | 未执行 | `SCORING_EXCEPTION`, `CANONICALISATION_REJECTED` |
| 有 | 不可解析 | 未执行 | 同上 |
| 有 | 合法 | 比较失败 | `SCORING_EXCEPTION`, `ITEM_SET_MISMATCH` |
| 有 | 合法 | 比较通过 | `SCORING_EXCEPTION` |
| 无 | 合法 | 比较失败 | `ITEM_SET_MISMATCH` |
| 无 | raw 合法，工具无法构造 | 已通过或独立处理 | F11，不能仅因此添加 raw rejection |

如果存在其他独立失败，例如异常终止，则对应 reason 继续加入。

这满足原关闭条件。

## 6.2 §5.6 仍然保留了你说已经撤回的断言

在 `Withdrawn 3` 后面还有这段：

> The emitted set would then be smaller than the eligible set, and F10 would fire.

以及：

> routes "F10 fires and the run's stderr shows an exception from the scoring call" to `INVALID_RUN` (I2) with reason `SCORING_EXCEPTION`, not to a completeness verdict.

这两句仍可能让读者把一次评分异常直接推导成确定的 eligible/emitted 数量差异，并且把 `SCORING_EXCEPTION` 读成排他路由。

建议整段替换为：

> A scoring exception may prevent subsequent eligibility evaluation or output production. The exception establishes fact 28 and contributes `SCORING_EXCEPTION`. A difference between the observed and frozen identity multisets is reported only when the registered comparison was performed and established it. Other independently established failures and reasons remain recorded.

§14 item 9 已经使用 `can be smaller`，可以保留。

这属于章节同步修正。C36-5 的规范性裁定仍然 CLOSED。

---

# 7. C36-6 与 C36-7 — 两条均可关闭

## 7.1 builder 不纳入冻结工具身份，接受

你的第三个问题，我的回答是 **接受**。

`build_frozen_inputs.py` 可以作为准备脚本保留，不需要仅因其生成冻结文件，就把它自动提升为 qualification 条件。

当前需要保持的审计关系是：

```text
approved preregistration
        ↓
frozen input inventory
        ↓
registered identities and validation evidence
        ↓
per-run reference to frozen inventory hash
```

只要最终冻结对象本身有明确身份、内容可审查、变更受 §0 及 §11 约束，builder 不进入运行期工具身份是合理的。

我也不要求为了冻结 builder 重新生成实验条件。

### §11 尚有一句范围过宽

当前写着：

> Only tools that execute during a qualifying run are frozen.

但 extractor 在 §5.6 和 §11 均被明确登记为冻结对象，而它属于准备阶段工具。

建议改为：

> The registered tool identities comprise the observer, canonicaliser and decision procedure used by the qualification harness, together with the extractor required by the frozen inventory evidence chain. The freeze builder is a preparation utility outside this registered tool list.

这样能够解释 extractor 与 builder 为何采取不同处理。

### 关于 5/5 哈希

我接受你报告的嵌套 diff 形式，它解决了原先变更表过度简化的问题。

但我这里没有实际 JSON 与文件字节，因此本轮不能将你的 5/5 报告升级成独立核验结论。尤其需要区分：

- 注册文档与四个工具身份的五项核验；
- §5.1 全部冻结对象的完整性核验。

前者通过不能单独推出后者全部具备。

---

## 7.2 完整 canonical payload 支配 Stage II，接受

C36-7 的主要修正完整成立。

设某 gate 的 canonical payload 为 \(P_{a,r}\)，则：

\[
F09 \iff \exists a:\ P_{a,1}\ne P_{a,2}
\]

跨臂差异登记为：

\[
D(a,b)\iff
\exists i,j\in\{1,2\}:P_{a,i}\ne P_{b,j}
\]

进而：

\[
F06=D(A0,A1)
\]

\[
F07=D(A1,A2)\lor D(A0,A2)
\]

A2/B 的差异仍由 B3/B4 在前置条件成立时分类。

这一套关系是确定的。

### 四对跨臂组合有一个必然推论，需要在报告时注意

假设：

```text
A0 = [X, Y]
A1 = [X, X]
A2 = [X, X]
B  = [X, X]

X ≠ Y
```

则：

| 条件 | 结果 |
|---|---|
| F09 | 成立 |
| F06 | 成立 |
| F07 | 成立，A0/A2 至少一对不同 |
| A2/B difference | 不成立 |
| 最终类别 | `NON_REPRODUCIBLE` |

甚至：

```text
A0 = [X, Y]
A1 = [X, Y]
```

两个臂按 repetition index 完全一致，也会在全四对规则下产生跨臂差异。

因为只要某臂内部存在不一致，该臂与任何另一个非空臂的全部组合中必然至少有一对不同。

你已经登记 F09 同时成立时不作因果归因，因此这个数学推论不会破坏分类。我建议将它写入报告解释，避免读者把 F06/F07 同时成立看成额外独立的复制失败证据。

**保留四对组合，不要求改成 index 配对。**

---

# 8. 仍需修正的陈旧文字与内部引用

下面这些不需要重新设计判决结构，但在计算最终文档 SHA-256 前应统一清理。

| 位置 | 当前问题 | 修正 |
|---|---|---|
| 变更表 C36-1 | `outside both scopes triggers F05 only if no S1 counterpart exists, which is F03/F04 instead` | 删除其中错误的 F05 触发陈述，与正文 consequence 1 一致 |
| §5.1 | wrong-side 仍写 `both hashes match` | 与事实 7、10 对齐 |
| §5.1 | 入口仍写 `F03 only` | 仅排除同对象 F04，保留独立 F05 |
| §5.6 | `would then be smaller` | 使用条件性陈述 |
| §6.1.2 Step 1 开头 | `The following table is exhaustive for Stage I` | 与后文限定后的覆盖声明统一 |
| §6.1.2 事实 15 | 允许事实 11 与 15 对同一位置同时成立 | 删除此不可能的交集 |
| §6.1.2 九列解释 | `only row 5 has one` | 事实 7 已有 co-existing F05，事实 15 也有 co-firing 说明 |
| §6.1.2 Coverage | `Fact 34 separates an unparseable output ...` | 改成 `Fact 25b`，目前不存在事实 34 |
| §6.1.2 Step 0 历史说明 | `{F12,F08}` 被说成 primary F08 | 登记顺序中 F12 在 F08 之前 |
| §6.1.2 Step 3 fallback 列表 | 列表遗漏 F08 | 补 F08 或直接引用事实表 |
| §6.1.2 合成状态说明 | `twenty Stage I states above` | 表内实际为 19 行，T36-01 与旧状态 1 合并，T36-10 与旧状态 6 合并 |
| §11 | `Only tools that execute during a qualifying run are frozen` | 显式容纳 extractor 的准备阶段冻结依据 |

其中 F12/F08 的顺序问题，我还要特别纠正一下。

你在回稿和变更说明里重复了 v3.6 中「F12 拒绝产生 `{F12,F08}`、primary F08」的说法。如果 v3.6 使用的确实是你声称一直保留的全序：

```text
F12 > F08 > F01 > F02 > F03 > F04 > F05 > F11 > F10
```

那么该组合的 primary 应当是 **F12**。

如果之前我的回稿也把它写成 F08，那是我的错误。这里应当一起纠正。

原关闭要求依然成立，因为错误添加 F08 本身已经改变了 failure set。至于 `{F02,F08}` 的 primary 确实为 F08。

无需改变现有全序。

---

# 9. 对现有测试的评价与最小补充集

你报告的四套合成测试及历史 canonical 哈希结果，作为回归证据是有用的。

尤其认可：

- 原反例逐条断言 failure set；
- 同时断言 primary 和 primary reason；
- 检查输入排列不变性；
- 保留旧版反例以证明修复效果；
- 验证合法历史输入的 canonical bytes 没有漂移。

不过，当前测试描述展现的强项主要集中在**给定事实集合后的决策合成**。

本轮的新反例主要集中在**如何把实际证据状态归入事实集合**。二者之间仍有一个需要测试的接口。

例如，直接将 `fact33` 传给决策函数并断言得到 F11，能够证明 F11 的合成处理。它无法单独证明原始状态 `I4 未执行，所有原始字段齐全` 一定会生成 fact33。

建议补以下纯合成状态，无需接触 gate。

## 9.1 最小新增测试

| ID | 合成证据状态 | 要求 |
|---|---|---|
| T37-01 | 入口，错误侧 S2，已核实，无冻结身份 | `{F03,F05}`，primary F03 |
| T37-02 | 入口，同侧 S2，已证明为错误文件，无冻结身份 | `{F03,F05}`，primary F03 |
| T37-03 | raw 与预期 inventory 全部存在，I4 应当执行但未执行 | `{F11}`，明确记名 I4 |
| T37-03b | raw 不可解析，I4 无法执行，其他证据完整 | `{F10}`，不额外制造 F11 |
| T37-04 | gate original 单独变化，并且它也登记在 `FROZEN_INPUTS.json` | `{F01}`，没有笼统的 F08 |
| T37-04b | gate original 变化，同时独立环境前提不符 | `{F01,F08}`，primary F08 |
| T37-05 | A1 实际执行 A0 路径，字节哈希完全正确 | 必须 `INVALID_RUN`，使用事先确定的 F 编号 |
| T37-06 | 子进程已启动、baseline 应产生却缺失、尚未调用 gate | F11，其他失败按实际证据加入 |
| T37-07 | 控制器登记启动意图，已证明子进程创建失败 | 不产生虚假的子进程 `TERMINATION_UNKNOWN` |
| T37-08 | F12 与真实独立 F08 同时成立 | `{F12,F08}`，primary F12 |
| T37-09 | 同一位置被输入为同时满足事实 11、15 | 拒绝不一致状态，或在事实生成层证明不可达 |

其中 T37-04 与原 T36-03 的预期结果相同，但建议从对象所属的冻结字段类别进行合成，覆盖事实生成时可能发生的重复分类。

## 9.2 两个建议保留的 Stage II 合成例

| ID | canonical payload 状态 | 结果 |
|---|---|---|
| T37-10 | A0 `[X,Y]`，其余三臂 `[X,X]` | F09、F06、F07，最终 `NON_REPRODUCIBLE` |
| T37-11 | A0 `[X,Y]`，A1 `[X,Y]` | F09 与 F06 同时成立，全四对规则，不作复制因果归因 |

这些可以直接使用小型合成 payload 或彼此不同的代表值完成。

不要求为了本次审查新增 16 次运行中的任何一次。

---

# 10. 冻结裁定与下一版关闭条件

本轮不批准将 `PREREG_WAVE15A_v3_7.md` 的 SHA-256 登记为最终 governing preregistration。

建议下一版使用 v3.8，实际需要处理的范围如下。

## C37-1 — 身份交集及章节一致性

- 同步 §5.1、§6.1.2、§7 的 wrong-side 条件。
- 明确错误侧入口与同侧错误文件入口独立成立 F05 时的结果。
- 删除同一位置事实 11 与 15 的不可能交集。

## C37-2 — 补齐检查执行状态及冻结对象归属

- 扩展事实 33，覆盖应执行却没有执行的适用检查。
- 区分前置证据缺失导致的无法执行。
- 限定事实 2 的对象范围。
- 明确实际 gate 路径符合性及路径错误的失败编号。

## C37-3 — 补齐启动生命周期

- 允许表达进程已启动、baseline 尚未完成的状态。
- 区分启动意图登记与子进程已确认启动。
- 对实际证据分别决定 exit、baseline、P1、P2、raw 的适用性。

## C37-4 — 文本同步与纯合成回归

- 修正第 8 节列出的残留文字。
- 补足上述可以由纯合成证据确定的反例。
- 更新最终文本及对应登记哈希。

这四项都可以在准备阶段解决。

---

## 11. 明确保留的范围

以下决定本轮继续接受，下一版无需因为这次审查重新打开。

| 对象 | 裁定 |
|---|---|
| 四臂 A0/A1/A2/B | 保留 |
| annex A | 保留 |
| A1 字节身份控制 | 保留 |
| `ON_P` | 保留 |
| P1/P2 两个观察点 | 保留 |
| S1/S2/S3 | 保留 |
| 原子事实与集合合成 | 保留 |
| 九列结构 | 保留 |
| F 编号全序 | 保留 |
| 同一 F 内最低事实号规则 | 保留 |
| 25a/25b 共用优先级 25 | **接受** |
| raw F10 与构造 F11 分离 | 保留 |
| binary64 等价域及 signed zero | 保留 |
| `.v2` canonical schema | 保留 |
| 完整 canonical payload 判等 | 保留 |
| 四对跨臂 repetition 组合 | 保留 |
| builder 不作为冻结工具身份 | **接受** |
| 两个 gate 分别分类 | 保留 |
| 16 次 qualifying process runs | 保留 |
| `NON_REPRODUCIBLE` 不许选择性补跑 | 保留 |
| 评分规则与容差 | 不变 |

**当前授权边界仍然保持在准备阶段。** 本次裁定不包含 gate 复制、改写、启动、`query_marker` 调用、评分、qualification run 或正式 baseline 生成。

---

## 最终结论

v3.7 的两级决策规则已经具备清晰的唯一性，25a/25b 的处理合理，builder 的排除也合理。Stage II 的完整 payload 判等与全四对规则可以关闭。

仍然阻止冻结的关键问题，可以浓缩成三个状态：

1. **所有证据都在，但一个必须完成的检查没有执行。**
2. **执行文件的字节完全正确，但实际执行的是另一个登记路径。**
3. **测量进程确实已经启动，但 baseline 还没有成功写出。**

这三个状态都能在运行前构造出来，都可能影响资格判决，并且都可以在不增加观察点、不改变实验条件、不执行任何 gate 的情况下完成规范修复。

因此本轮裁定为 **`HOLD — NOT YET FREEZABLE`**。现有主体结构保留，下一版只需围绕上述证据状态及章节一致性收口。