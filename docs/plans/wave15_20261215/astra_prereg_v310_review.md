# Wave 1.5-A — v3.10 收口审查

**审查结论：`REVISE — LIMITED CLOSURE`。**

六条 C39 条件中，四条可以正式关闭，两条仍有具体的跑前反例。剩余问题集中在**证据状态如何决定适用性**，不涉及实验设计、评分规则、canonicalisation 或批次分类。

我不要求重新设计，也不重开 C38-1。

本轮依据你附上的预注册全文和变更表进行静态审查。我没有取得 `decide.py`、测试源文件及实际清单，因此 135/135、历史哈希 MATCH、工具哈希实测和交叉引用 CLEAN 均作为你提交的验证记录接受，没有独立复算或执行。

---

## 1. C39-1 … C39-6 最终裁定

| 原编号 | 审查结果 | 裁定依据 |
|---|---|---|
| C39-1 | **CLOSED** | 执行路径的四种失败状态已分离，事实归属明确 |
| C39-2 | **CLOSED** | 解析期规则拒绝归入事实 26，I4 适用性及禁止追加的事实已明确 |
| C39-3 | **PARTIALLY CLOSED** | 调用三态及证据标准成立，但 `unverifiable` 尚未进入 Step 0 的适用性判定 |
| C39-4 | **PARTIALLY CLOSED** | 已注册和未注册两种状态已决定，注册状态本身不可核实时仍无确定规则 |
| C39-5 | **CLOSED** | §11 的候选版本及变更表文件名已一致 |
| C39-6 | **CLOSED — reconciliation pending** | 已撤销错误匹配声明，披露实测差异，并登记冻结期对账要求 |

**本轮新增收口条件只有 C310-1、C310-2。** 两者分别继承 C39-3、C39-4，不另开审查方向。

---

## 2. C39-1 — CLOSED

四种执行路径失败状态已经能够独立判定。

| 证据状态 | 原子事实 | F | 比较状态 |
|---|---|---|---|
| 应记录但缺失 | 20 | F11 | `NOT_APPLICABLE` |
| 已记录但不可核实 | 33a | F11 | `NOT_APPLICABLE` |
| 前置证据齐备，比较未完成 | 33b | F11 | `NOT_EVALUATED` |
| 比较完成，确认路径不符 | 2b | F08 | `FAIL` |

正常比较且一致的情形由通用 `PASS` 规则覆盖，不需要再为它增加事实。

尤其认可以下三个边界：

- `gate_path_passed` 不可核实时，由 33a 承担证据缺陷，不追加路径比较的 33b。
- 路径比较的基准是该臂冻结登记的路径，不能通过两个共同填错的 manifest 字段互相证明。
- 路径不符与字节身份不符分别保留 F08、F02 的既有职责。

T39-01 与 T39-01b 已经针对上一轮的具体歧义分别登记。

**本条正式关闭，不再要求增加状态、事实或检测器。**

---

## 3. C39-2 — CLOSED

本版对解析期拒绝的处理成立。

关键区分已经落到可以直接执行的规则上：

| 状态 | facts | I4 |
|---|---|---|
| 语法损坏，无法解析 | `{25b}` | `NOT_APPLICABLE` |
| 重复非身份成员，解码器拒绝 | `{26}` | `NOT_APPLICABLE` |
| 重复身份成员，解码器拒绝 | `{26}` | `NOT_APPLICABLE` |
| 对象成功解析，非身份字段违法，I4 未执行 | `{26, 33b}` | `NOT_EVALUATED` |
| 对象成功解析，非身份字段违法，I4 执行且不一致 | `{26, 27}` | `FAIL` |

这解决了上一轮最重要的分界。即使重复成员与身份无关，只要登记的解码器已经拒绝整个对象，I4 就没有可靠对象可供提取身份。

同一次拒绝不得再产生 25b、27 或 33b 的规则也成立。

### 两处文字同步

这两处属于编辑修正，不影响本条 CLOSED：

1. 变更表将五状态适用性表定位在 §5.4，实际规范表位于 **§6.1.2 Step 1，boundary 3**。
2. 五状态表之后的解释写成了：

   > The reason the third and fourth rows differ from the first two ...

   第三行仍属于解析期拒绝。正确分组应为前三行与后两行。

建议直接写成：

> The first three rows leave no reliably parsed object available to I4. In the last two rows, parsing succeeded and the identity fields remain usable, so I4 remains applicable.

交叉引用检查能够发现不存在的节号，但不能发现一个真实存在、语义却指向错误内容的节号。这里修正文案即可。

---

## 4. C39-3 — PARTIALLY CLOSED

### 4.1 已经关闭的部分

调用成立的证据标准，我接受。

| 证据 | 能否建立调用 |
|---|---|
| 三个调用前字段全部正确 | 否 |
| 正常退出码 0 | 否 |
| 经核实的 `run_path` 返回 | 是 |
| 经核实的调用内部异常 | 是 |
| P1 记录缺失 | 不能据此证明未调用 |
| 有正面证据表明 observer 在 Step 4 前结束 | 可以建立未调用 |
| 无法确定是否进入调用 | `unverifiable` |

你披露的包装函数回退也正好说明，登记三态并不自动保证所有消费路径都保留三态。

```python
ev["gate_invocation"] == "established"
```

这个表达式丢失了两个不同的否定性证据状态。按你的说明，改为原值透传是正确修复。

T39-03c 对这一层有实际价值，建议永久保留。

以下两种报告名称也接受：

- `GATE_INVOCATION`
- `GATE_INVOCATION_VERIFICATION`

两者共享事实 33b 和 F11，同时保留不同的证据陈述。

### 4.2 尚未关闭的反例

**C310-1 — 调用状态不可核实时，Step 0 无法确定后续证据是否适用。**

§6.4.1 已经登记 `unverifiable`，但 §6.1.2 Step 0 仍只有下面四个阶段：

| 阶段 | 对调用事实的要求 |
|---|---|
| `CONTROLLER_PRELAUNCH` | 未启动 |
| `OBSERVER_PRE_GATE` | 已启动，确定尚未调用 |
| `GATE_INVOCATION` | 已调用 |
| `POST_GATE` | 已返回或抛出异常 |

这里没有任何一行能够表达：

```text
launch_confirmed = true
gate_invocation = unverifiable
```

这会影响实际失败集合。

### T310-01

构造以下合成状态，无需执行 gate：

```text
launch                                confirmed
baseline                              complete, verified, clean
refusal_ground                        none
gate_path_declared                    present, verified
gate_path_passed                      present, verified
gate_sha256                           present, verified
path_conformance                      PASS
P2 handler registration              verified registered
gate invocation                       unverifiable
P1 record                             absent
P2 record                             complete, verified, no independent failure
raw scoring output                    absent
exit record                           verified, exit 0
all other independently applicable checks complete
```

此时至少存在两种实现读法：

| 读法 | facts | failure set | primary reason |
|---|---|---|---|
| 将调用未建立按调用前阶段处理 | `{33b}` | `{F11}` | `F11` |
| 将 P1 与 raw 视为应当存在 | `{18, 25a, 33b}` | `{F10, F11}` | `OBSERVATION_MISSING` |

两种读法都会拒绝 `VALID_RUN`，但产生不同的失败集合、原子事实及 primary reason。

更重要的是，第一种实现如果直接将状态归入 `OBSERVER_PRE_GATE`，就会在内部形成“调用没有发生”的事实判断，与 §6.4.1 对 `unverifiable` 的陈述限制发生冲突。

**Fail closed 已经成立，唯一归因尚未成立。**

### 4.3 最小关闭条件

不需要第五个实验阶段，不需要 P3，也不需要增加任何事实编号。

只需要在 Step 0 登记一条贯穿现有阶段表的证据适用性规则。我建议采用以下文字：

> Where launch is confirmed but gate invocation is unverifiable, the run is invalid under fact 33b naming `GATE_INVOCATION_VERIFICATION`. The record shall not assert either that invocation occurred or that invocation did not occur. Absence of P1 or raw scoring output shall not independently establish facts 18 or 25a unless the applicability of the corresponding evidence requirement is independently established. Independently verified evidence and independently established failures remain assessable. Exit evidence remains required, and P2 applicability is determined from its own registered prerequisites.

按此规则，T310-01 应得到：

```text
facts               = {33b}
incomplete_checks   = {GATE_INVOCATION_VERIFICATION}
failure_set         = {F11}
primary             = F11
primary_reason      = F11
verdict             = INVALID_RUN
```

禁止产生：

```text
fact 18
fact 25a
GATE_INVOCATION
```

这里的禁止限于上述状态。若有独立证据建立某项要求的适用性，其对应事实仍然可以成立。

### T310-01b

保持 T310-01 的其他条件，仅令：

```text
P2 handler registration = verified registered
P2 record               = absent
```

应得到：

```text
facts               = {19, 33b}
incomplete_checks   = {GATE_INVOCATION_VERIFICATION}
failure_set         = {F11}
primary_fact        = 19
primary_reason      = OBSERVATION_MISSING
verdict             = INVALID_RUN
```

这个变体保证调用状态不可核实时，已经独立建立的 P2 要求不会被一并取消。

**C310-1 的关闭范围到此为止。**

---

## 5. C39-4 — PARTIALLY CLOSED

### 5.1 已经关闭的部分

本版对两个已知注册状态的处理成立。

在没有拒绝事由、调用确定没有发生、其余证据正常的前提下：

| P2 handler | P2 record | facts |
|---|---|---|
| 已注册 | 完整且核实通过 | `{33b}` |
| 已注册 | 缺失 | `{19, 33b}` |
| 确定尚未注册 | 缺失 | `{33b}` |

T39-04 与 T39-04b 已覆盖其中最关键的两个差异状态。

将注册顺序固定为 baseline 检查返回后立即注册，也消除了事后选择执行顺序来解释缺失的自由度。

这部分接受。

### 5.2 尚未关闭的反例

**C310-2 — handler 注册记录本身不可核实。**

你在变更表中明确写了：

> Applicability is read from the recorded handler registration, never inferred from the absence of the record.

这句话使 handler 注册状态成为一项需要证据支持的判断。

但目前的规范表只提供了：

```text
registered
not yet registered
```

没有提供：

```text
registration unverifiable
```

登记的程序顺序可以规定应当发生什么，无法单独证明某次运行中注册操作确实完成。尤其是本规范已经明确考虑了证据写入失败、记录损坏、工具异常和未执行的检查。

### T310-02

构造以下状态：

```text
launch                                confirmed
baseline                              complete, verified, clean
refusal_ground                        none
gate invocation                       established not invoked
P2 handler registration evidence      present but unverifiable
P2 record                             absent
exit record                           verified, exit 0
other required evidence               complete
```

现有规范允许三种处理结果：

| 实现选择 | facts |
|---|---|
| 将注册不可核实当成未注册 | `{33b}` |
| 根据登记顺序推定注册成功 | `{19, 33b}` |
| 单独登记注册证据不可核实 | `{33a, 33b}` |

前两种都对注册是否发生作出了超出证据的判断。

第三种符合现有 33a 的定义，也最接近本版已经接受的路径证据处理规则。

### 5.3 最小关闭条件

建议在 P2 适用性表补充这一行：

| stage | P2 handler state | P2 applicability |
|---|---|---|
| `OBSERVER_PRE_GATE` | registration required to be recorded, but registration evidence absent or unverifiable | applicability cannot be established from the record. Fact 33a identifies the defective registration evidence. Absence of P2 alone does not establish fact 19 |

并登记：

> A prescribed registration order does not by itself establish that registration completed in an individual run. Where registration evidence is required and unavailable or unverifiable, and no more specific fact accounts for that evidence defect, fact 33a applies. The record shall not infer either registration or non-registration from P2 absence.

这里不要求增加新的 check-completion 枚举，也不需要增加原子事实。只需明确注册证据失效时如何使用已有规则。

T310-02 应得到：

```text
facts                = {33a, 33b}
missing_field        = P2_HANDLER_REGISTRATION
incomplete_checks    = {GATE_INVOCATION}
failure_set          = {F11}
primary_fact         = 33a
primary_reason       = F11
verdict              = INVALID_RUN
```

`missing_field` 只是示意报告应能识别该字段，不要求采用这一具体字段名。

### T310-02b

保持其余条件不变，将注册记录从“存在但不可核实”改为“应记录而缺失”。

预期仍为：

```text
facts = {33a, 33b}
```

两种证据质量在报告中保持区分，均不得仅凭 P2 缺失追加事实 19。

这也要求确定未注册和无法核实注册状态在进入判决器之前保持分离。建议像 T39-03c 一样，让测试经过实际的便利包装函数，避免入口处再次压缩状态。

**C310-2 的关闭范围到此为止。**

---

## 6. C39-5 — CLOSED

本版以下引用已经一致：

```text
PREREG_WAVE15A_v3_10.md
CHANGES_v3_9_to_v3_10.md
```

正文开头、变更表及 §11 的版本身份相互对应。

批准前仍保留 `DRAFT — FREEZE PENDING` 状态，符合当前授权边界。

**正式关闭。**

---

## 7. C39-6 — CLOSED，冻结期对账保留

本轮对工具清单的处理我接受。

按照你提交的测量记录：

| 对象 | 登记 | 当前测量 | 状态 |
|---|---|---|---|
| observer | `abe1e4d9…` | `abe1e4d9…` | MATCH |
| canonicaliser | `55e08bfc…` | `55e08bfc…` | MATCH |
| decide | `e0285eb0…` | `471bb558…` | MISMATCH |
| extractor | `41035227…` | `41035227…` | MATCH |
| preregistration | v3.8 | 候选为 v3.10 | SUPERSEDED |

我接受以下处理原则：

1. 保留旧清单及其完整历史。
2. 本轮不为消除 mismatch 而重写旧清单。
3. 最终批准文本确定后再进行一次完整对账。
4. 使用新冻结对象并保持旧对象可解析。
5. 实际运行时，已核实的 execution-tool identity mismatch 由事实 2a 产生 F08。
6. 冻结阶段的一致性检查失败直接阻止冻结，不伪造一次 per-run F08。

其中第 5 条需要保持贡献语义。若另有证据建立事实 1，则依旧按现有规则并集，`{F12,F08}` 的 primary 为 F12。当前清单指向旧版本这一事实本身，不等于已经建立一次运行中的事实 1。

因此：

| 检查对象 | 状态 |
|---|---|
| C39-6 要求的规范修正 | **CLOSED** |
| 当前候选工具集合的一致性 | **未满足** |
| 最终批准版本的冻结对账 | **PENDING** |
| 当前清单可用于 qualification | **否** |

C39-6 不要求在本轮提交最终匹配的哈希。否则每一次判决程序修订都会迫使你提前更新尚未获批的冻结对象。

下一版如继续修改 `decide.py`，其候选哈希自然还会变化。该变化按来源记录即可，不构成重开 C39-6 的理由。

---

## 8. 你主动发现的 33b 点名机制

**接受，作为 C39-3 已完成部分的一项实现修复。**

本版已经明确区分了三个层次：

| 层次 | 示例 | 作用 |
|---|---|---|
| 原子事实 | `33b` | 决定成立的事实 |
| 失败分类 | `F11` | 参与失败集合与主码选择 |
| 报告元数据 | `PATH_CONFORMANCE`、`I4` | 指明未完成的核验 |

这能够保留九列事实结构及既有事实编号。

你登记的不变性也成立。对相同的已建立事实集合，改变附带的检查名称，不应改变：

```text
failure_set
verdict
primary
primary_fact
primary_reason
```

多个检查共同触发 33b 时，保留所有有记录支持的名称即可。

例如：

```text
facts = {33b}

incomplete_checks = {
    PATH_CONFORMANCE,
    INPUT_INTEGRITY_COMPARISON,
    I4
}

failure_set    = {F11}
primary_fact   = 33b
primary_reason = F11
verdict        = INVALID_RUN
```

不用将 33b 拆成三个事实，也不用给三个检查再建立一套 F 编号优先级。

`named_check` 在存在多个名称时应保持报告可复现性。如果当前实现尚未固定选取方式，可以采用登记顺序或稳定排序。这属于报告一致性建议，**不新增冻结阻断条件**。

---

## 9. 测试与回证的证据强度

根据提交记录，本轮准备阶段的验证情况如下。

| 验证项目 | 提交结果 | 我接受的证明范围 |
|---|---|---|
| 判决器合成测试 | 135/135 | 已登记合成状态在所测实现中的行为 |
| canonicalise | 33/33 | 已测 raw/domain/construction 规则 |
| observer | 全过 | 已覆盖的 synthetic observer 行为 |
| extractor | 全过 | 已覆盖的 synthetic extraction 行为 |
| 历史 canonical SHA-256 | 三个 MATCH | 所测历史输入的 canonical 表示保持一致 |
| 交叉引用审计 | CLEAN | 节号、事实编号与用例标签的结构一致性 |
| 工具身份复核 | 一项 MISMATCH | 当前候选清单尚未完成对账 |

其中 T39-03c 首次失败并暴露真实回退，是有用的回证。它说明新增用例确实覆盖了先前没有覆盖到的状态传递路径。

同时，本轮两个剩余反例也解释了为何现有 135 个断言全部通过，仍不足以宣布全部条件关闭。一个状态可以在判决入口正确保留，却在证据适用性计算时失去对应的规范分支。

因此下一轮对新增用例的要求限定为：

```text
synthetic evidence
    → applicability
    → inferred facts
    → composition
    → report metadata
```

至少让这一条已有的处理路径完整通过所列反例。无需增加真实 gate 测试。

---

## 10. 非阻断性文字清理

以下几项在下一版顺手同步即可，不作为额外 C 条件。

| 位置 | 当前问题 | 修正 |
|---|---|---|
| 变更表 C39-2 | 五状态表指向 §5.4 | 改为 §6.1.2 boundary 3 |
| §6.1.2 boundary 3 | 表后行号解释错误 | 前三行与后两行 |
| §6.4.1 | `The four steps above all produce their evidence before the call` | 前三个步骤产生调用前证据，第四步即调用 |
| §6.4.2 | `Three consequences are registered` | 已有四条 |
| §6.1.2 executable coverage | `these seven` 未纳入新增 T39-05 | 将 T39-05 明列为 freeze-consistency 例外，计数相应更新 |
| 变更表首尾 | `Nothing was executed` 与已经执行的 synthetic suite、历史重算存在字面冲突 | 限定为没有执行 gate、评分及 qualification run |

最后一项可以统一使用：

> No gate was copied, modified or executed. No `query_marker` call, scoring operation or qualification run was performed. Preparation-stage synthetic tests and the registered historical artefact checks were performed.

这也使 §2 的准备工作授权与变更表的执行声明一致。

---

## 11. 下一版唯一收口清单

### C310-1 — Invocation unverifiable and downstream applicability

关闭条件：

- [ ] Step 0 明确处理已确认启动、调用不可核实的状态。
- [ ] 不把 `unverifiable` 降格为已建立未调用。
- [ ] 明确 P1、raw 缺失在该状态下触发对应事实所需的独立适用性证据。
- [ ] 保留可独立确定的 P2、退出记录及其他事实。
- [ ] T310-01、T310-01b 从合成证据推导出规定的事实集合及名称。

### C310-2 — P2 registration evidence unverifiable

关闭条件：

- [ ] 明确区分已注册、确定未注册、注册证据不可核实。
- [ ] 应提供的注册证据缺失或不可核实时适用事实 33a。
- [ ] 不从 P2 缺失反推注册状态。
- [ ] T310-02、T310-02b 从合成证据推导出规定的事实集合。
- [ ] 注册状态通过包装函数时保留上述区分。

### 新增合成用例汇总

| 编号 | 关键状态 | facts | primary fact | primary reason |
|---|---|---|---|---|
| T310-01 | 调用不可核实，P1/raw 缺失，P2 已注册且完整 | `{33b}` | 33b | `F11` |
| T310-01b | 同上，P2 已注册但缺失 | `{19, 33b}` | 19 | `OBSERVATION_MISSING` |
| T310-02 | 确定未调用，P2 注册证据在场但不可核实，P2 缺失 | `{33a, 33b}` | 33a | `F11` |
| T310-02b | 同上，P2 注册证据应有而缺失 | `{33a, 33b}` | 33a | `F11` |

四个状态全部为 `INVALID_RUN`，失败集合均为 `{F11}`。

---

## 12. 保持关闭的设计与授权边界

以下事项全部维持原裁定，不要求重新论证：

- 四臂 A0、A1、A2、B。
- Annex A 的单行变更。
- `ON_P` 域。
- P1/P2 两个观测点。
- S1/S2/S3 的分离。
- 16 次 qualification process runs。
- 九列原子事实结构。
- F 编号全序及同码最低事实号规则。
- C38-1 的按观测范围判定不相容事实。
- F02 与 F08 的现有分工。
- raw F10 与 construction F11 的分工。
- binary64 等价域及 signed zero。
- `.v2` canonical schema。
- 完整 canonical payload 判等。
- 四对跨臂组合。
- T36-15–17、T37-10/11 的既有非 per-run 处理。
- Stage I / Stage II 分离。
- `NON_REPRODUCIBLE` 的不可覆盖性。
- 历史一致性与历史来源证明的分离。
- runtime mutation 的结论限制。

授权状态保持如下：

| 动作 | 裁定 |
|---|---|
| 修订预注册文本 | 允许 |
| 修改准备阶段判决工具 | 允许 |
| 运行合成测试 | 允许 |
| 静态审计与现有历史回证 | 维持既有授权 |
| 覆盖现有冻结清单 | 不允许 |
| 冻结候选版本 | **暂不批准** |
| 创建 gate 副本 | **暂不批准** |
| 启动 gate | **暂不批准** |
| 调用 `query_marker` | **暂不批准** |
| 评分及 16 次 qualification runs | **暂不批准** |

---

## 13. 最终意见

v3.10 的主要进展是，调用是否成立、证据字段是否可用、比较是否完成以及检查结果是否符合要求，已经分别获得了明确的表达方式。

剩余两处问题具有同一个根源：

> **证据不足以确定某项前置条件是否成立时，后续证据要求的适用性也必须依照已建立的证据决定。**

调用状态与 P2 注册状态都需要将这条原则贯彻到 Step 0。

**下一版只处理 C310-1、C310-2，补四个合成状态，顺手同步第 10 节的文字问题。** 无需新增实验条件、检测器、事实编号、观测点或运行次数，也无需提前修改冻结清单。

在本轮规定的收口范围内，C39-1、C39-2、C39-5、C39-6 正式关闭。C39-3、C39-4 已经关闭的部分继续保持关闭，仅保留上述明确编号的两个适用性问题。