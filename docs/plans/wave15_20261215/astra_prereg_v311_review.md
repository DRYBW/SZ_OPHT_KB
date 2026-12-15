# Wave 1.5-A — Preregistration v3.11 审查回稿

**审查结论：C310-1 CLOSED，C310-2 尚有一处规范作用域冲突。暂缓冻结，仅保留一项阻断条件。**

本轮严格限定于你提交的两项关闭条件、六处文字同步，以及修复过程中发现的两个实现缺陷。不重新设计，不扩大实验边界。

审查依据为你贴出的 v3.11 全文及变更表。我没有取得 `decide.py`、合成测试源码或实际文件系统，因此以下区分规范审查结论与作者报告的执行结果。150/150、历史哈希重算和交叉引用审计均按你提交的回证记录，未经我独立复跑。

---

## 1. 总裁定

| 编号 | 审查对象 | 裁定 |
|---|---|---|
| C310-1 | 调用不可核实时的证据适用性 | **CLOSED** |
| C310-2 | P2 注册证据缺失或不可核实 | **PARTIALLY CLOSED** |
| 自查缺陷 1 | `33a < 33b` 比较键 | **接受修复及回证** |
| 自查缺陷 2 | 对在场记录错误查询适用性 | **接受修复方向** |
| v3.10 §10 | 六处非阻断同步 | **接受，见第 7 节** |
| C39-1 | 四种执行路径证据状态 | **维持 CLOSED** |
| C39-2 | decoder rejection 与 I4 边界 | **维持 CLOSED** |
| C39-5 | 既有关闭事项 | **维持 CLOSED** |
| C39-6 | 冻结期身份对账 | **维持 CLOSED，保留冻结期动作** |

本轮只登记一个剩余编号：

**C311-1 — P2 注册证据表与已确认调用阶段的适用性表缺少明确的作用域分界。**

这是 C310-2 的剩余问题。无需新增事实、阶段、观察点或资格运行。

---

## 2. C310-1 — CLOSED

### 2.1 规范已经满足上一轮关闭条件

§6.1.2 Step 0 新增的规范段落完整表达了以下状态：

```text
launch_confirmed = true
gate_invocation = unverifiable
```

对应结果为：

```text
fact             = 33b
failure          = F11
verdict          = INVALID_RUN
incomplete_check = GATE_INVOCATION_VERIFICATION
```

并且明确约束了五件事：

1. 不得宣称调用发生。
2. 不得宣称调用未发生。
3. 单凭 P1 或 raw 缺失不能建立事实 18、25a。
4. 独立建立的证据和失败仍然参与判定。
5. 已确认启动所产生的退出记录义务继续有效。

P2 适用性则由自己的前置条件决定。

这里允许四行阶段表之外存在一条证据不可判定规则，我接受。四行阶段表没有必要扩展为五行。

### 2.2 两个提交用例的推导正确

| 项目 | T310-01 | T310-01b |
|---|---|---|
| 启动 | confirmed | confirmed |
| 调用 | unverifiable | unverifiable |
| P1 | absent | absent |
| P2 注册 | registered | registered |
| P2 记录 | complete | absent |
| raw | absent | absent |
| 退出 | verified normal | verified normal |
| facts | `{33b}` | `{19, 33b}` |
| failure set | `{F11}` | `{F11}` |
| primary fact | 33b | 19 |
| primary reason | `F11` | `OBSERVATION_MISSING` |
| verdict | `INVALID_RUN` | `INVALID_RUN` |

两行均正确。

尤其 T310-01b 证明了一个必要性质：调用不可核实不会抹去已经独立建立的 P2 证据义务。

### 2.3 交叉反例检查

我再按现有规则推导三个组合，不要求增加资格运行。

| 附加状态 | 应得 facts | primary fact | primary reason |
|---|---|---|---|
| T310-01，退出记录也缺失 | `{21a, 33b}` | 21a | `TERMINATION_UNKNOWN` |
| T310-01，独立确认异常终止 | `{29, 33b}` | 33b | `F11` |
| T310-01b，退出记录也缺失 | `{19, 21a, 33b}` | 19 | `OBSERVATION_MISSING` |

第二行的失败集为 `{F10, F11}`，其余两行为 `{F11}`。

这些状态均能通过现有规则唯一推导。没有发现需要重开 C310-1 的跑前反例。

**裁定：C310-1 CLOSED。**

---

## 3. C310-2 — 三值加缺失的设计成立

### 3.1 接受四种证据状态

对于需要依赖 P2 handler 注册证据才能判定 P2 缺失含义的运行，你现在登记的状态划分是正确的。

| 注册证据 | P2 缺失贡献 | 允许的陈述 |
|---|---|---|
| `registered` | 19 | 已确认存在 P2 记录义务，记录缺失 |
| `not_registered` | 无 | 已确认该阶段尚无 P2 记录义务 |
| `unverifiable` | 33a | 注册证据在场，无法核实 |
| absent | 33a | 必需注册证据未记录 |

最后两种状态均禁止从 P2 缺失反推注册是否发生。

`uncovered_fields` 保留证据质量的做法也正确。两个状态共享失败码、事实号和判决，同时保持不同的审计含义。

### 3.2 T310-02 / T310-02b 正确

在你登记的状态下，假定没有其他独立失败：

```text
launch_confirmed
gate_invocation = established_not_invoked
baseline = complete
refusal_ground = none
exit = verified_normal
P2 = absent
```

则两种注册证据缺陷分别得到：

| 项目 | T310-02 | T310-02b |
|---|---|---|
| 注册证据 | unverifiable | absent |
| facts | `{33a, 33b}` | `{33a, 33b}` |
| failure set | `{F11}` | `{F11}` |
| primary fact | 33a | 33a |
| primary reason | `F11` | `F11` |
| 33b check | `GATE_INVOCATION` | `GATE_INVOCATION` |
| `P2_HANDLER_REGISTRATION` | unverifiable | absent |

不得产生事实 19。

这里的 33a 和 33b 各自有独立来源：

- 33a 来自注册证据缺陷。
- 33b 来自已经确认、且没有正当拒绝依据的未调用。

两者可以共存，符合 §6.1.2 的独立事实合成规则。

这部分达到上一轮关闭条件。

---

## 4. C311-1 — 唯一剩余阻断项

### 4.1 冲突位置

§6.1.2 Step 0 目前有两张规范表。

第一张是 P2 阶段适用性表，其中最后两行明确规定：

| stage | P2 handler state | P2 applicability |
|---|---|---|
| `GATE_INVOCATION` | — | applicable |
| `POST_GATE` | — | applicable |

按这张表，调用已经建立时，P2 的记录义务已经成立。

紧接着第二张注册证据表又规定：

| recorded registration state | fact |
|---|---|
| `registered` | an absent record is facts 18/19 |
| `not_registered` | `NOT_APPLICABLE`, no fact |
| `unverifiable` | 33a, no 18/19 |
| absent / never recorded | 33a, no 18/19 |

第二张表没有明确限定自己的适用域。

而后面的规范段落又说：

> A prescribed registration order does not by itself establish that registration completed in an individual run.

这句话本身正确。问题在于它能否使已经由调用阶段建立的 P2 记录义务失效。

目前全文允许两种实现。

### 4.2 具体跑前反例 T311-01

取以下合成证据：

```text
launch_confirmed              = true
baseline                      = complete_and_verified
gate_invocation               = established
run_path_return               = verified
gate_path_conformance         = PASS
P1                            = present_and_verified
P2                            = absent
P2_HANDLER_REGISTRATION       = unverifiable
raw                           = legal_and_complete
I4                            = PASS
exit                          = verified_normal
manifest                      = present_and_verified
all_other_applicable_checks   = PASS
```

这组证据完全可以在运行前合成，不需要执行 gate。

#### 实现 A

先读取阶段适用性表。

```text
POST_GATE
→ P2 applicable
→ P2 absent
→ fact 19
```

如果注册字段在此阶段尚有独立记录义务，则还可能产生 33a。

无论是否有该独立义务，事实 19 均已成立。

#### 实现 B

先读取注册证据表。

```text
P2 absent
→ inspect registration
→ registration unverifiable
→ fact 33a
→ no fact 19
```

两种结果如下。

| 输出 | 实现 A | 实现 B |
|---|---|---|
| facts | `{19}` 或 `{19, 33a}` | `{33a}` |
| failure set | `{F11}` | `{F11}` |
| primary fact | 19 | 33a |
| primary reason | `OBSERVATION_MISSING` | `F11` |
| verdict | `INVALID_RUN` | `INVALID_RUN` |

**同一组证据，允许不同的事实集和 primary reason。**

这已经达到阻断标准，即使最终判决和 F 编号没有变化。

### 4.3 更直接的反例 T311-01b

沿用 T311-01，唯一变化为：

```text
P2_HANDLER_REGISTRATION = not_registered
```

即有独立证据确认 handler 没有注册，但 `run_path` 确实已经调用并返回。

这是一个 wrapper 可能发生的实现缺陷。预注册不能用 prescribed order 排除它，你自己已经正确写明规定顺序不能证明实际执行。

此时：

- 按阶段表，P2 applicable，缺失产生 19。
- 按未限定作用域的注册表，P2 `NOT_APPLICABLE`，无事实。

若第二种实现也没有通过其他已登记检查捕获注册缺陷，甚至可能出现：

```text
F(E) = ∅
```

继而存在错误到达 `VALID_RUN` 的风险。

我没有断言你的实际代码一定存在这一行为。当前规范文本尚不能排除该实现。

### 4.4 问题为什么不能仅靠已有测试关闭

T310-02 和 T310-02b 都使用：

```text
gate_invocation = established_not_invoked
```

T310-01 和 T310-01b 都使用：

```text
gate_invocation = unverifiable
```

四个新用例没有一个覆盖：

```text
gate_invocation = established
∧ P2 = absent
∧ registration_evidence defective
```

因此 150/150 与上面的反例可以同时成立。

这和你本轮发现的“只测新用例会漏掉旧状态回归”属于同一类覆盖问题。

---

## 5. C311-1 的最小关闭条件

我建议维持你已经登记的四行阶段表，明确注册证据表的作用域。这样对现有设计改动最小。

### 5.1 建议直接加入 §6.1.2 Step 0 的规范文字

可以采用以下英文：

> **Scope of the P2 registration-evidence rule.** Where gate invocation has been established, the P2 observation record is required under the `GATE_INVOCATION` and `POST_GATE` stage rules. Its absence establishes fact 19 independently of the availability or verification state of the handler-registration evidence.
>
> Where gate invocation has not been established, including both verified non-invocation and unverifiable invocation following a confirmed launch, P2 applicability is determined from the registered handler-registration evidence when the P2 record is absent.
>
> A verified non-registration does not waive an observation requirement already established independently by the applicable stage. A registration-evidence defect contributes fact 33a only where that registration field is independently required and no more specific fact covers the defect.
>
> These registration-evidence rules concern P2 only. They do not establish or remove the applicability of P1.

这段文字落实了三个优先关系：

1. 已独立建立的 P2 记录义务继续有效。
2. 只有需要通过注册证据确定 P2 义务时，才使用四种注册证据状态。
3. P2 的注册状态没有权限决定 P1 的适用性。

### 5.2 注册证据表中的事实号同步

当前表中：

```text
an absent record is facts 18/19
```

建议改成：

```text
an absent P2 record establishes fact 19
```

其余两处：

```text
no 18/19
```

同步改成：

```text
no fact 19 from P2 absence alone
```

原因很直接，P1 是 `run_path` 返回后的观察点，没有 P2 handler registration 这一前置条件。

这项修改属于 C311-1 内部同步，不另立编号。

### 5.3 关于 33a 是否与 19 共存

这里还需要做一个很小的决定。

按你本轮已经披露的实现意图，注册状态只在判断缺失记录的适用性时查询。因此，我建议采用最小规则：

> Where P2 applicability is independently established by verified gate invocation, registration evidence is not additionally required solely to establish that applicability.

在不存在其他独立注册字段义务时，T311-01 的目标事实集就是：

```text
{19}
```

如果你确实已经登记了无条件独立保存该字段的义务，则应为：

```text
{19, 33a}
```

两种设计都可以成立，但必须在冻结前确定其中一种。按目前全文和你描述的实现，我推荐第一种，它不额外引入字段义务。

无论选择哪一种，都不能让缺失的注册证据消除已经建立的事实 19。

### 5.4 最小合成回证

按上述推荐方案，登记以下三行即可。

| 编号 | 调用 | P2 | 注册证据 | 必须验证 |
|---|---|---|---|---|
| T311-01 | established | absent | unverifiable | 19 必须成立，primary fact 19 |
| T311-01b | established | absent | verified `not_registered` | 19 必须成立，不能 `VALID_RUN` |
| T311-01c | established | absent | absent | 19 必须成立，primary fact 19 |

三行均假定其余证据合法且完整，且没有其他独立注册字段义务或另行建立的检查失败。

统一预期：

```text
facts          = {19}
failure_set    = {F11}
primary        = F11
primary_fact   = 19
primary_reason = OBSERVATION_MISSING
verdict        = INVALID_RUN
```

继续沿用你现在已经建立的完整测试路径：

```text
synthetic evidence
→ applicability
→ infer_facts
→ composition
→ report metadata
```

便利包装函数也应到达同一结果。

这只是三个准备期合成证据状态。**资格运行次数仍然是 16。**

---

## 6. 对两个自查实现缺陷的裁定

### 6.1 `33a < 33b` 的实现

**接受。**

你发现的错误确实会破坏已登记的确定性条件。

比较基础编号：

```text
33a → 33
33b → 33
```

无法实现规范中的细号全序。输入顺序变化可能改变 `primary_fact`。

`T310-SUBORDER` 从两个输入顺序分别验证，是本轮所需的直接回证。

同时维持以下规则：

```text
primary F
    → registered fact order within that F
        → dedicated reason or F fallback
```

报告中的 `named_check`、`incomplete_checks`、`uncovered_fields` 均不得进入这个比较键。

现有 `2a/2b`、`21a/21b`、`25a/25b` 的细号顺序继续按 §6.1.2 已登记规则处理，不要求重新设计。

### 6.2 只在记录缺失时查询适用性

**接受修复方向。**

你取消对完整在场记录的无条件注册状态查询，符合本轮证据适用性原则。

在目前的设计范围内，应区分：

| 记录状态 | 处理 |
|---|---|
| present and verified | 使用已核实的观察证据 |
| present but unusable | fact 23 |
| absent | 判断记录义务是否已成立 |
| 已成立且 absent | fact 18 或 19，按观察点分别判定 |

C311-1 只要求把第三行内部的判定顺序写清楚。

因此不要求撤回这个实现修复。

### 6.3 回归数量有一处非阻断文字不一致

正文开头和变更表均出现：

> Seven previously closed evidence states changed verdict under it.

随后又写：

> silently regressed eight closed rows.

如果指的是七个不同证据状态、八个测试表行，应直接写成：

> Seven distinct evidence states, represented by eight previously closed test rows, regressed under that implementation.

如果实际数量相同，则按实际测试记录统一。

**非阻断，不新增关闭条件。**

---

## 7. v3.10 第 10 节的六处文字同步

| 序号 | 项目 | 本轮裁定 |
|---|---|---|
| 1 | C39-2 五状态表位置 | 接受，规范表确实位于 §6.1.2 Step 1 boundary 3 |
| 2 | boundary 3 前三行及后两行的解释 | **CLOSED** |
| 3 | §6.4.1 前三步产生调用前证据，第四步为调用 | **CLOSED** |
| 4 | §6.4.2 四条推论 | **CLOSED** |
| 5 | 八个非 per-run 测试例外，明确 T39-05 | **CLOSED** |
| 6 | 执行状态限定，披露准备期执行 | **CLOSED** |

第 1 项涉及上一版变更表的实际文件修改，我能确认你本次给出的目标位置正确，未独立读取旧文件核实修改落盘。

八个例外的计数也成立：

```text
T36-15 / T36-16 / T36-17    3
T37-10 / T37-11             2
T38-02                      1
T38-10                      1
T39-05                      1
─────────────────────────────
total                       8
```

其中：

- 3 个 Stage II 状态。
- 2 个数学论证。
- 1 个冻结期身份排序检查。
- 1 个批级状态。
- 1 个冻结期一致性检查。

没有必要将它们全部改写成 per-run 判决测试。

---

## 8. 本轮测试与来源记录

按你提交的回证记录如下。

| 项目 | 作者报告 | 审查处理 |
|---|---|---|
| decide synthetic | 150/150 | 接受为提交回证 |
| canonicalise synthetic | 33/33 | 接受 |
| observer synthetic | full pass | 接受 |
| extract synthetic | full pass | 接受 |
| crossrefs | CLEAN，34 处节号引用 | 接受 |
| 历史 canonical SHA-256 | 三件 MATCH | 接受 |
| canonicalise.py | git diff empty | 接受 |
| decide 候选身份 | `030ff047…` | 记录来源 |
| `FROZEN_INPUTS.json` | 未重写 | 正确 |

交叉引用审计扩展到 T310 标签是必要的维护修复。

不过，交叉引用 CLEAN 只能支持引用完整性。C311-1 涉及两张均存在、引用均正确的规范表对同一证据状态给出不同结果，超出了该审计工具的证明范围。

如果下一版加入 T311 标签，沿用同一审计覆盖规则即可。

---

## 9. 明确保留、不再讨论的事项

以下全部维持既有裁定。

### 实验设计

- 四臂 A0、A1、A2、B。
- annex A 原文。
- `ON_P`。
- 两个 gate 分别资格判定。
- 每臂两个独立进程重复。
- 共 16 次资格运行。
- P1、P2 两个观察点。
- 不增加 gate 内部探针。
- 不新增运行时属性修改检测器。

### 判决结构

- S1、S2、S3。
- 九列原子事实结构。
- 事实 1–33 及现有细号。
- 已登记的 F 编号全序。
- 同码最低事实号规则。
- 局部归因之后合成。
- 单观察对象作用域的 incoherence 检查。
- `VALID_RUN` 完整合取条件。

### Canonical 与比较

- binary64 数值等价域。
- signed zero 区分。
- `.v2` schema。
- 完整 canonical payload 判等。
- 四对跨臂组合。
- F09 优先。
- `INCOMPLETE`、`NON_REPRODUCIBLE` 的既有边界。

### 冻结与来源

- C39-1、C39-2、C39-5、C39-6 维持关闭。
- 不因候选 `decide.py` 哈希再次变化重开 C39-6。
- 不要求本轮修改冻结清单。
- 最终批准版本完成一次冻结期对账。
- 不允许通过覆盖既有冻结记录制造一致性。

这些均不构成下一版的重新审查议题。

---

## 10. 下一版的最小提交范围

下一版只需要解决 C311-1。

| 项目 | 要求 |
|---|---|
| §6.1.2 Step 0 | 明确阶段已建立 P2 义务时，注册证据表不能撤销该义务 |
| P2 注册证据表 | 删除对事实 18 的交叉控制 |
| fact 33a | 明确该状态下注册字段是否存在独立要求 |
| T311-01 / 01b / 01c | 合成证据完整链路验证 |
| 旧用例 | 原有回归套件维持通过 |
| 非阻断文字 | 七个状态与八个表行按实际情况说明 |
| 冻结清单 | 保持不动 |

不需要重新写前面的历史修订说明，也不要求增加覆盖范围之外的新检测机制。

若实际代码已经按上述作用域处理，C311-1 甚至可以只涉及规范文字和回证补齐。

---

## 11. 最终执行状态裁定

| 动作 | 当前状态 |
|---|---|
| 继续准备期规范修改 | 允许 |
| 继续合成证据验证 | 允许 |
| 既有批准范围内的历史件回证 | 允许 |
| 最终冻结 | **PENDING — C311-1** |
| 复制 gate | 未授权 |
| 启动 gate | 未授权 |
| 调用 `query_marker` | 未授权 |
| 评分 | 未授权 |
| 16 次资格运行 | 未授权 |
| 正式 baseline | 不在本轮范围 |

---

## 12. 收口意见

你对上一轮共同原则的归纳成立，但还缺少它的反向约束：

> **证据不足以建立某项前置条件时，不得凭空施加依赖于该条件的证据义务。已经通过独立证据建立的义务，也不得因另一项前置条件无法核实而被撤销。**

C310-1 解决了前半句。

C310-2 已经解决了注册证据缺失时不能猜测注册状态的问题。

C311-1 只需要把后半句落实到 P2 的阶段表与注册表之间。

**本轮结论为一项关闭、一项部分关闭、一个剩余阻断编号。没有其他新增阻断条件。**