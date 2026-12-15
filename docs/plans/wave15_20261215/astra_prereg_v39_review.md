# Wave 1.5-A — Preregistration v3.9 审查回稿

**审查结论：C38-1 可以关闭，C38-2、C38-3 各剩明确的跑前判定问题，C38-4 剩版本同步问题。暂不建议冻结 v3.9。**

本轮严格沿用 C38-1 … C38-4 的审查范围。v3.8 已经 CLOSED 的九项维持 CLOSED，不重新讨论实验设计，也不要求增加任何 qualification run。

本次审查依据你贴出的预注册全文和变更表。没有直接取得 `decide.py`、测试源码或当前 `FROZEN_INPUTS.json`，因此 111/111、33/33 和三个历史哈希 MATCH 均作为你报告的验证结果接受，未独立复跑或核验。

---

## 1. 总体裁决

| 原编号 | v3.9 裁决 | 剩余问题 |
|---|---|---|
| C38-1 | **CLOSED** | 三个空交集已删除，事实 15 的共现集合和观测级互斥规则成立 |
| C38-2 | **PARTIAL** | 33a/33b 在部分证据损坏状态下仍有冲突，解析期拒绝与 I4 适用性存在交界问题 |
| C38-3 | **PARTIAL** | gate 调用成立的证据标准尚未登记，P2 适用条件仍缺一个状态的明确判定 |
| C38-4 | **PARTIAL** | §11 仍指向 v3.8，当前冻结清单与修改后的判定工具尚未完成版本一致性证明 |

这次我认可 v3.9 已经解决了 v3.8 最重要的两个判定漏洞。

- 完整输入不再自动代表检查已经执行。
- 所有适用检查完成且失败集为空，不再自动代表 gate 已经执行。

下面剩余的问题都可以在不运行 gate 的条件下构造和解决。

---

# 2. C38-1 — CLOSED

## 2.1 三个空交集已经消失

我重新按事实 7–11、14–15 与 §7 的七行表做了交叉核对。

对于一次模块位置观测：

| 位置状态 | entry | non-entry |
|---|---|---|
| 位置完全不可核实 | F05 | F05 |
| 已核实，在两个 S2 之外，名称在 S3 | F03 | F04 |
| 同侧 S2 内，entry 文件错误，无冻结身份 | F03 + F05 | — |
| 同侧 S2 内，无冻结身份 | 依 entry 身份事实决定 | F05 |
| 异侧 S2 内，有冻结身份 | F03 | F04 |
| 异侧 S2 内，无冻结身份 | F03 + F05 | F04 + F05 |

§7 的贡献表、事实 15 的 co-existing F 列、T37-01、T37-02 与 T38-01 现在可以共同成立。

特别是：

```text
fact 15 ∧ fact 7    possible
fact 15 ∧ fact 9    possible
fact 15 ∧ fact 10   possible

fact 15 ∧ fact 8    impossible on the same observation
fact 15 ∧ fact 11   impossible on the same observation
```

这部分关闭。

## 2.2 incoherence 的作用域已经正确

T38-01 的结果正确：

```text
observation A → fact 11
observation B → fact 15
A ≠ B

failure_set    = {F04, F05}
primary        = F04
primary_reason = NAME_SHADOWING
verdict        = INVALID_RUN
```

缺少区分观测所需的标识时采取保守拒绝，也符合本轮登记的规则。

代码中将全局互斥与观测级互斥拆开，按变更表描述，修正方向正确。

这里保留一个实现验收注意点，不构成新冻结条件。如果同一个事实在一次 run 内有多个观测实例，`obs` 的表示需要保留全部相关实例，避免事实去重同时丢失互斥检查所需的信息。由于本轮没有代码，不能据此认定实现存在缺陷。

## 2.3 两处文字同步，归 C38-4 处理

正文开头的历史说明 `(j)` 仍有：

> It now names facts 7 and 10

§6.1.2 原子事实表后的解释仍有：

> fact 15 when an S2 location has no frozen identity and fact 7 or 10 also holds

两处都遗漏了 9。

规范表本身已经正确。这两处属于摘要没有跟上正文，不重开 C38-1。

**C38-1 CLOSED。**

---

# 3. C38-2 — 检查完成状态及证据归属

## 3.1 已经关闭的内容

以下逐项接受。

| 项目 | 裁决 |
|---|---|
| §5.4.1 I1 失败停止冻结，不产生 per-run 事实 | CLOSED |
| §5.4.1 I2 失败停止冻结，不产生事实 12/13 | CLOSED |
| §5.4.1 I3 失败停止冻结 | CLOSED |
| raw 身份元素非法 → 事实 26 | CLOSED |
| 实际执行的 I4 比较失败 → 事实 27 | CLOSED |
| `NOT_EVALUATED` 的三种情形 | CLOSED |
| §6.4.2 的存在及十二个检查族 | CLOSED |
| 完整比较输入不证明比较执行 | CLOSED |
| 非身份字段非法时，I4 可以继续适用 | CLOSED |
| 执行工具已核实身份变化 → F08 | CLOSED |
| freeze builder 不属于执行工具身份 | CLOSED |
| 事实 2b 的取证时刻 | CLOSED |

T38-05 与 T38-05b 尤其重要。它们明确了 raw 可接受性与身份集合可比较性之间的关系，这个处理我接受。

剩下两件事。

---

## 3.2 C39-1 — `gate_path_passed` 在场但不可核实，33a 与 33b 的归属冲突

这是可以直接从 v3.9 正文构造的反例。

### T39-01

```text
launch_confirmed                       = true
gate_invocation_established            = true

gate_path_declared                     = present, verified
gate_path_passed                       = present, corrupt
gate_sha256                            = present, verified

gate_execution_path_comparison         = cannot evaluate
all_other_applicable_checks            = PASS
P1/P2/raw/exit                         = complete, verified
```

假定损坏局限于 `gate_path_passed` 字段，其余记录仍可独立核实。

现在分别应用正文。

**事实 20**

> `gate_path_passed` was not recorded before the call

字段存在，不满足事实 20 的 absent 条件。

**事实 33a**

> an applicable evidence field ... is absent or unverifiable, and no more specific fact covers it

满足。

**事实 33b 的前置边界**

> a check that could not run because its prerequisite evidence is missing is covered by that evidence's own fact

执行路径无法核实，比较缺少可用前置证据，应由字段事实覆盖。

但是**事实 2b 的 strongest claim 列**写的是：

> Missing or unverifiable execution-path evidence is F11 under facts 20 / 33b

这里径直把不可核实的路径证据指向了 33b，漏掉 33a。

于是同一证据状态可以得到两个原子事实集合：

```text
implementation A → {33a}
implementation B → {33b}
```

虽然两者最终都产生 F11，仍然影响 `primary_fact`、缺陷归属、completion record 及事后调查。

这恰好属于 C38-2 要求消除的歧义。

### 建议登记为四态

| 证据状态 | 事实 | 路径比较状态 |
|---|---|---|
| `gate_path_passed` absent | 20 | `NOT_APPLICABLE` |
| `gate_path_passed` present but unverifiable | 33a | `NOT_APPLICABLE` |
| 所需路径证据完整可核实，比较未完成 | 33b | `NOT_EVALUATED` |
| 比较完成，实际路径与冻结路径不一致 | 2b | `FAIL` |

对其中最后一种情况，F08 分工维持不变。

建议将事实 2b 的相关文字替换为：

> An absent `gate_path_passed` field is fact 20. A present but unverifiable execution-path field is fact 33a where no more specific evidence fact applies. A path-conformance comparison that was required and evaluable but did not complete is fact 33b.

顺带修正事实 2a 的一句话：

> a completed comparison that was never performed is 33b

`completed` 与 `never performed` 自相矛盾，改成 `a required and evaluable comparison that was never performed` 即可。

---

## 3.3 C39-2 — 解析期重复成员与 I4 的适用性

这里涉及的是你本轮新增的 partial-prerequisite 规则。

### T39-02

构造一份其他字段全部合法的 GATE153 raw，仅在一行内重复非身份成员：

```json
{
  "study": "S",
  "ct": "C",
  "want": "W",
  "n": 10,
  "pred": "A",
  "pred": "B",
  "ok": true,
  "tissue": "T",
  "top3": []
}
```

假定所有行的身份字段唯一、完整，且冻结 inventory 可核实。

§9.1 已经规定：

> The registered decoder refuses a repeated member

并且明确为 parse-time rejection。

事实 26 明确包含：

> repeated member

另一方面，事实 25b 包括：

> exists but does not parse

本轮 §6.1.2 boundary 3 又规定：

> I4 needs exactly three things: the raw parses reliably ...

以及：

> A failure of some non-identity field does not by itself remove I4's applicability.

因此需要明确，登记 decoder 因重复成员而拒绝时，到底属于哪一种状态。

| 可能读法 | 事实 | I4 |
|---|---|---|
| decoder 拒绝，归为无法解析 | 25b | `NOT_APPLICABLE` |
| 重复成员是专门登记的 raw 违规 | 26 | `NOT_APPLICABLE` |
| 非身份字段违规，身份仍可提取 | 26，若未比较再加 33b | `NOT_EVALUATED` |

第三种会把失败集从 `{F10}` 变为 `{F10,F11}`。

这已经影响 primary F。

### 建议采用与现有 decoder 最接近的处理

建议明确：

> A rejection by the registered decoder for a repeated object member or a specifically registered prohibited numeric literal establishes fact 26. Where that rejection prevents the production of a reliably parsed raw object, I4 is `NOT_APPLICABLE`. No secondary fact 25b or 33b is contributed by that same rejection.

普通语法损坏仍走 25b。

例如：

| raw 状态 | facts | failure set |
|---|---|---|
| JSON 截断，无法形成对象 | `{25b}` | `{F10}` |
| 重复 `pred`，登记 decoder 拒绝对象 | `{26}` | `{F10}` |
| 重复身份成员，登记 decoder 拒绝对象 | `{26}` | `{F10}` |
| 对象正常解析，`pred` 类型非法，I4 未执行 | `{26,33b}` | `{F10,F11}` |
| 对象正常解析，`pred` 类型非法，I4 比较失败 | `{26,27}` | `{F10}` |

这项修正不要求修改 binary64 等价域、`.v2` schema、序列化规则或合法输入的 canonical 字节。

它只决定登记 decoder 已经拒绝的 raw 如何进入原子事实层。

---

# 4. C38-3 — 生命周期

## 4.1 已关闭的内容

以下修改全部接受。

- launch intent 与 child creation 的区分。
- 21a、21b、启动结果不可核实的分离。
- 已确认未创建子进程时不产生 `TERMINATION_UNKNOWN`。
- 已启动 observer 拒绝执行时仍要求退出记录。
- `GATE_INVOCATION` 和 `POST_GATE` 不再预设 baseline 一定在场。
- baseline due but absent 的正常退出和异常退出分别处理。
- 无理由未调用 gate 不得获得 `VALID_RUN`。
- 有已建立拒绝理由时保留该理由，不机械追加 F11。

T38-07 与 T38-08 的预期结果正确。

不过，新加入的 `gate_invocation_established` 仍需要解决一个证据层问题。

---

## 4.2 C39-3 — `gate_invocation_established` 的判真依据尚未登记

这是本轮我认为最重要的剩余问题。

v3.9 已经登记：

```text
VALID_RUN ⇒ gate_invocation_established
```

也已经在两个测试层输入不同 gate 状态进行穷举。

这证明了合成规则对该状态的依赖。

但目前正文还没有说明，controller 应根据哪些**实际取得的证据**将该状态判为 true。

重新看 §6.4.1 的四个步骤：

| step | evidence |
|---|---|
| 1 | `gate_path_declared` |
| 2 | `gate_path_passed` |
| 3 | `gate_sha256` |
| 4 | `runpy.run_path(gate_path_passed)` is invoked |

第四步的取证列目前是 `—`。

三个已有字段全部产生于调用之前。

### T39-03

```text
launch_confirmed             = true

baseline                     = complete, verified
gate_path_declared           = correct
gate_path_passed             = correct
gate_sha256                  = correct

observer reaches the end of step 3
observer returns normally before step 4

exit_record                  = verified
exit_status                  = 0
```

这里预期判决已经由 T38-07 决定：

```text
fact 33b naming GATE_INVOCATION
failure_set = {F11}
INVALID_RUN
```

但如果 controller 将以下条件直接当作调用成立：

```text
gate_path_passed present
∧ gate_sha256 verified
∧ no refusal ground
```

就会在这个状态错误建立 gate invocation。

更精确地说，v3.9 的逻辑已经规定该 run 必须失败，但证据到生命周期状态的映射仍允许实现把它放错阶段，从而改变 P1、raw 是否适用以及最终事实集合。

### T39-03b

再考虑另一个状态：

```text
launch_confirmed             = true
baseline                     = complete, verified
gate_path_passed             = present
gate_sha256                  = verified

run_path actually invoked
gate raises before P1
no raw output
verified exception evidence exists
```

这个状态应进入 gate 已调用的阶段。它不能因为没有 P1 返回记录，就被归入 T38-07 的未调用状态。

两种状态共同说明：

- 调用前字段不足以证明已经调用。
- P1 缺失不足以证明没有调用。

这两个方向需要同时登记。

### 最小修正

不增加 P3，不引入 gate 内部 instrumentation，不要求修改任何 gate。

建议在 §6.4.1 后补一个很短的证据归属规则：

> `gate_invocation_established` requires verifiable evidence attributable to the registered run that execution entered the registered `run_path` call. Pre-call path and hash records alone do not establish invocation. A verified return from the call establishes invocation. Verified evidence of an exception arising during the call may also establish invocation. Absence of P1 does not establish non-invocation.

然后根据实际 observer 已能产生的记录，写出允许的证据来源。

还要明确这三个状态：

| gate 状态 | 含义 |
|---|---|
| established | 有证据证明进入调用 |
| established not invoked | 有证据证明调用没有发生 |
| unverifiable | 现有证据无法核实调用是否发生 |

后两者均不得产生 `VALID_RUN`。已建立的拒绝理由仍按 Step 0 处理。

尤其注意，`unverifiable` 不支持报告：

> the gate was never invoked

它只支持：

> gate invocation could not be established from the available evidence

二者可以共享 F11，却必须保留不同的证据陈述。

**本项要求补齐现有生命周期条件的判真依据。** 不要求证明 gate 内部每一行被执行，也不要求证明每一次 `query_marker` 调用。

---

## 4.3 C39-4 — `OBSERVER_PRE_GATE` 时 P2 的适用性

§6.1.2 Step 0 的阶段表仍然只列 P1，没有 P2。

正文确实在阶段表之后补充了：

> Whether P2 applies is decided by the observer's registration order, specifically whether the P2 handler had already been registered when the baseline refused ...

这一方向正确，但它目前只点名 baseline refusal。v3.9 新增的正常退出但未调用 gate 的情况，也会遇到同一问题。

### T39-04

```text
launch_confirmed              = true
baseline                      = complete, clean
P2_handler_registered         = true
gate_invocation               = established not invoked

exit_status                   = 0
exit_record                   = verified
P2_record                     = absent
```

无其他失败。

T38-07 已决定这里有：

```text
33b naming GATE_INVOCATION
```

现在的问题是事实 19 是否也成立。

两种实现都可能从当前文字获得支持：

```text
A: gate 未调用，下游证据不适用
   facts = {33b}

B: P2 handler 已注册，正常退出时 P2 适用
   facts = {19,33b}
```

两者都是 F11，但 primary reason 不同。

| facts | primary reason |
|---|---|
| `{33b}` | `F11` |
| `{19,33b}` | `OBSERVATION_MISSING` |

因此这项并非单纯补充描述。

### T39-04b

保持其他状态不动，只改变：

```text
P2_handler_registered = false
```

此时 P2 没有机会存在，不应产生事实 19。

### 建议的最小修正

在 Step 0 的阶段表补一列 P2 applicability，或补一条覆盖整个 `OBSERVER_PRE_GATE` 阶段的规则：

| stage | P2 applicability |
|---|---|
| `CONTROLLER_PRELAUNCH` | `NOT_APPLICABLE` |
| `OBSERVER_PRE_GATE`，handler 尚未注册 | `NOT_APPLICABLE` |
| `OBSERVER_PRE_GATE`，handler 已注册 | applicable |
| `GATE_INVOCATION` | applicable |
| `POST_GATE` | applicable |

其中 P2 适用后，已有的缺失/不可用区分继续使用事实 19 和 23。

同时登记**实际 observer 的固定注册顺序**，避免运行之后再决定某个 pre-gate failure 是否要求 P2。

这里不会破坏事实 17 的已有状态：

```text
baseline finds S3
gate refused
P2 not applicable or P2 evidence complete
exit record verified

→ {F05}
```

只有独立的、已经适用的 P2 证据缺陷成立时才计入 F11，这与独立事实并集规则完全一致。

---

# 5. C38-4 — 文字、回归、冻结对象同步

## 5.1 已关闭的内容

以下修改接受。

- §5.6 撤销裸 F10 到 `SCORING_EXCEPTION` 的路由。
- `{18,21a}` 的细号修正。
- 子事实自然序。
- §7 F11 补充 21a、21b、33a、33b。
- §9.4 batch-integrity 的 I1/I2 与 §5.4.1 的身份检查分开。
- T37-06 由 T38-06a/06b 取代。
- evidence → facts 与 facts → verdict 分层。
- 历史 canonical SHA-256 的重新计算结果按报告登记。

对 `infer_facts()` 分层，我尤其认可。这是 v3.9 相比 v3.8 实质性提高测试证明力的部分。

剩下的主要问题在 §11。

---

## 5.2 C39-5 — §11 当前版本仍登记为 v3.8

v3.9 的 §11 原文仍然是：

```text
PREREG_WAVE15A_v3_8.md
CHANGES_v3_7_to_v3_8.md
```

而且第一行后面还有：

```text
this document; its SHA-256 is the frozen version
```

正确的当前候选引用应为：

```text
PREREG_WAVE15A_v3_9.md
CHANGES_v3_8_to_v3_9.md
```

如果下一稿编号为 v3.10，则相应改为：

```text
PREREG_WAVE15A_v3_10.md
CHANGES_v3_9_to_v3_10.md
```

这个问题直接涉及 §0 和事实 1。审计者按 §11 的目录树寻找 governing document，目前会找到上一版本。

因此这一项属于冻结前必须修正的版本引用。

---

## 5.3 C39-6 — `decide.py` 更新后，当前冻结清单的匹配声明没有证据支持

请把下面三条放在一起看。

变更表：

> `decide.py` 90 → 111

以及新增 `infer_facts()`、修改 incoherence 处理等，表明 `decide.py` 实现发生了修改。

变更表又说：

> `FROZEN_INPUTS.json` ... not modified

§11 仍声称：

> The measured state is therefore that the registered hashes of all four executed tools match the files on disk; there is no stale entry ...

这里要区分历史版本 diff 的说明和当前候选版本的测量结果。

§11 那张 nested diff 表登记的是：

```text
v3.5 → v3.6
tools.decide.sha256 = ffaacca7…
```

该表可以作为历史说明保留。但它无法支持 v3.9 当前工具仍与登记 SHA-256 匹配的结论。

我没有实际文件，无法认定当前清单中 `tools.decide.sha256` 的具体值，也不会虚构一个 mismatch 结果。不过，仅根据你报告的修改情况，这个当前时态的匹配结论尚未得到证明。

### T39-05

```text
registered tools.decide.sha256 = H_old
current decide.py SHA-256      = H_new

H_old ≠ H_new
all other tool identities match
```

按照本轮刚刚关闭的事实 2a：

```text
failure_set = {F08}
```

也就是说，如果冻结时仍沿用旧清单，v3.9 新登记的执行工具身份检查会直接报告 harness 身份不符。

这不需要重新讨论 F08 的归属。F08 归属正确，正因为它正确，冻结对象才必须在冻结前完成一致性核对。

### 收口要求

当前尚未授权冻结，可以保留现有 `FROZEN_INPUTS.json` 不动。

但正文应将当前状态如实写成：

> The historical v3.5-to-v3.6 diff is retained as provenance evidence. Current candidate preregistration and execution-tool identities require reconciliation and verification before freezing. No current-version hash-match claim is made until that verification is complete.

冻结前再核验：

| 对象 | 要求 |
|---|---|
| `preregistration.path` | 指向最终获批版本 |
| `preregistration.sha256` | 与最终获批文档一致 |
| `tools.observer.sha256` | 与实际文件一致 |
| `tools.canonicaliser.sha256` | 与实际文件一致 |
| `tools.decide.sha256` | 与修改后的实际文件一致 |
| `extractor` | 保留现有冻结证据链并核实 |

**这里没有要求现在覆盖旧冻结清单。** §11 已经登记冻结清单不可覆盖的规则，继续适用。

---

## 5.4 其他文字同步，合并处理即可

以下均无须单独增加实验条件或事实。

| 位置 | 当前文字问题 | 修正 |
|---|---|---|
| 开头历史说明 `(j)` | 事实 15 只列 7、10 | 补 9，或明确限定为 v3.8 历史状态 |
| §6.1.2 原子事实表后 | 再次只列 7、10 | 补 9 |
| §6.1.2 事实 2a | `completed comparison that was never performed` | 删除 `completed`，改为 required and evaluable |
| §6.1.2 Step 4 | `VALID_RUN` 总结与后面的合取分别表述 | 直接引用完整合取，防止以后再漂移 |
| §9.4 `VALID_RUN` 行 | 仍只有空失败集与证据完整 | 直接引用 §6.1.2 Step 4 全部条件 |
| 变更表 C38-4 | 声称 T38 全部登记在 §9.3 | 实际位于 §6.1.2，部分 batch 状态另见 §9.3 |
| §6.1.2 测试说明 | T37-10/T37-11 的数学论证指向 §8 | 四对比较的规范正文位于 §9.3 |
| §6.1.2 测试说明 | `Three entries` 后列 T36-15…17、T37-10/11 | 改成 five states 或 two groups |

另外 T38-02 是 freeze-stage 测试，T38-10 是 batch-level 测试。建议在 executable coverage 的文字中一并注明它们与普通 per-run 测试的边界。

---

# 6. 对 111 条测试的裁决

我接受你现在对两层测试证明能力的划分。

可以作如下记录：

| 验证对象 | 本轮评价 |
|---|---|
| 给定事实集合后的 F 编号合成 | 报告已覆盖 |
| F 编号全序 | 报告已覆盖 |
| 同码最低事实号 | 报告已覆盖 |
| 输入排列不变性 | 报告已覆盖 |
| 事实 33b 可由缺失检查完成状态推导 | 报告已覆盖 |
| 部分 raw 前置状态下的 I4 | 报告已覆盖主要状态 |
| `VALID_RUN ⇒ gate_invocation_established` | 报告已覆盖 |
| 实际 gate invocation 证据如何建立 | **待 C39-3** |
| 解析期专门拒绝如何进入事实层 | **待 C39-2** |
| `OBSERVER_PRE_GATE` 的 P2 适用性 | **待 C39-4** |
| 最终冻结清单与当前工具一致 | **待 C39-6** |

有一点需要保持精确：

```text
对 gate_invocation_established 的 true/false/None 穷举
```

能够证明判决程序如何消费这个状态。

而：

```text
从实际观测记录推导 gate_invocation_established
```

是另一个证据转换步骤。

后者正是 T39-03/03b 要覆盖的内容。现有性质测试应保留，无须推翻或重写。

---

# 7. 下一稿所需的最小合成回归

本轮只要求以下新增状态。已有 T36、T37、T38 状态继续保留。

其他独立证据均假定完整，其他适用核验均完成。

| ID | 输入状态 | 必须建立的事实或结果 |
|---|---|---|
| T39-01 | `gate_path_passed` 在场但不可核实 | `{33a}`，无 20，无 33b，无 F08 |
| T39-01b | 路径字段均可核实，路径比较未执行 | `{33b}`，点名路径比较 |
| T39-02 | 非身份成员重复，登记 decoder 拒绝产出对象 | `{26}`，I4 `NOT_APPLICABLE`，无 25b/33b |
| T39-02b | 身份成员重复，登记 decoder 拒绝产出对象 | `{26}`，无 27/33b |
| T39-03 | 调用前三个字段正确，step 4 未发生，正常退出 | `{33b}`，点名 `GATE_INVOCATION` |
| T39-03b | 已进入调用，有可核实的调用内异常证据，P1 缺失 | invocation established，按实际 P1/raw/termination 事实判，不得归为无理由未调用 |
| T39-04 | gate 未调用，P2 已注册，正常退出，P2 缺失 | `{19,33b}`，primary reason `OBSERVATION_MISSING` |
| T39-04b | 同上，P2 尚未注册 | `{33b}`，无事实 19 |
| T39-05 | 当前执行工具哈希与旧清单不符 | 冻结一致性核验不通过，若作为运行期已核实不符则 F08 |

T39-05 是准备阶段的一致性核验。无需为证明它而执行资格运行。

---

# 8. 明确维持关闭的项目

以下内容不因本轮发现重新开放：

- 四臂、annex A、`ON_P`。
- P1/P2 两个登记观察点。
- S1/S2/S3 的划分。
- 每 gate 八次、合计十六次的计划。
- 九列原子事实表。
- F 编号总序。
- 同码最低事实号理由规则。
- F02 与 F08 的分工。
- 已核实异侧位置的 F04 归属。
- entry 的 F03/F04 局部归属。
- 同侧错误 entry 与 F05 的共存。
- 21a/21b 分离。
- `{F12,F08}` 的 primary F12。
- extractor 与 freeze builder 的身份区别。
- binary64、signed zero、`.v2` canonical schema。
- 完整 canonical payload 判等。
- 四对跨臂组合。
- F09 的四对比较数学结论与适用臂限制。
- `NON_REPRODUCIBLE` 禁止通过补跑转换为通过。

其中 C39-2 只处理解析失败的事实映射，不重开 canonicalisation 规则。

---

# 9. 本轮授权状态

沿用你给出的授权边界。

| 动作 | 状态 |
|---|---|
| 修订下一版预注册及变更表 | 允许 |
| 修正准备阶段判定工具 | 允许 |
| 纯合成回归 | 允许 |
| 静态读取并核对工具与已有登记哈希 | 允许 |
| 修改正式 gate、core、评分逻辑 | 未授权 |
| 冻结 v3.9 | **暂不建议** |
| 复制 gate | 未授权 |
| 启动原始或复制 gate | 未授权 |
| 调用 `query_marker` | 未授权 |
| 评分 | 未授权 |
| 十六次 qualification runs | 未授权 |

本次审查没有执行上述任何实验动作。

---

# 10. 最终收口条件

下一稿继续按原来的四条收口，不新设实验设计议题。

| 原编号 | 剩余关闭条件 |
|---|---|
| **C38-1** | **CLOSED**，仅同步两处历史摘要 |
| **C38-2** | C39-1：路径字段 33a/33b 分界。C39-2：登记 decoder 专门拒绝与 I4 适用性 |
| **C38-3** | C39-3：调用成立的实际证据标准。C39-4：整个 `OBSERVER_PRE_GATE` 阶段的 P2 适用性 |
| **C38-4** | C39-5：§11 当前文件版本。C39-6：当前工具与冻结清单的匹配声明，并完成 §5.4 所列文字同步 |

**我对 v3.9 的总体判断是，判决程序的主体结构已经稳定。** 目前最需要补齐的是两个证据转换环节，即证据不可用时如何归属原子事实，以及实际生命周期证据如何建立 gate invocation 状态。

下一稿把上述具体状态逐一钉住即可。无需增加观察点、实验臂、运行次数、F 编号或 canonical 版本。