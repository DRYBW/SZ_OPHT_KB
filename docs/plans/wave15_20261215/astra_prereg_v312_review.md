# Wave 1.5-A — Preregistration v3.12 复审裁定

**审查范围：C311-1 及 v3.11 回稿 §10 的非阻断文字修正。**

## 1. 最终裁定

**C311-1：CLOSED。**

v3.12 已消除 v3.11 中阶段适用性表与 P2 注册证据表之间的判决歧义。在本轮限定范围内，我未能构造出仍允许两个合规实现产生不同事实集、primary reason 或 verdict 的跑前反例。

**预注册的规范设计审查可以结束。没有新增阻断项，不要求提交 v3.13 继续设计。**

| 审查项 | 裁定 |
|---|---|
| C311-1 — P2 注册证据规则作用域 | **CLOSED** |
| `{19}` 与 `{19, 33a}` 共存选择 | **ACCEPTED — `{19}`** |
| 注册证据表对事实 18 的交叉控制 | **CLOSED** |
| v3.11 §10 七个状态／八条测试行 | **CLOSED** |
| C310-1、C310-2 | 保持 CLOSED |
| C38-1、C39-1、C39-2、C39-5、C39-6 | 保持原裁定 |
| 新增规范阻断项 | **0** |
| 冻结一致性对账 | **PENDING，沿用既有要求** |
| gate 复制、执行及资格运行 | **本回稿未授权** |

审查依据为你附上的预注册全文、变更表、实现片段和验证结果。我没有独立读取磁盘上的完整源码、执行测试套件或重算 SHA-256。因此以下裁定区分规范审查结论与实际文件验证结论。

---

## 2. C311-1 为什么可以关闭

v3.11 的缺陷在于同一份证据可以进入两张表，两张表各自都有完整的判决出口，却没有规定哪张表拥有决定权。

v3.12 现在明确登记了三个顺序关系。

1. 已核实的调用独立建立 P2 观察义务。
2. 调用尚未建立时，在适用的启动状态下，缺失 P2 记录的处理才依赖注册证据。
3. 33a 需要独立存在的字段义务，不能仅凭字段不可核实就产生。

这三条合起来足以决定原反例。

特别是第四段规范文字：

> Where P2 applicability is independently established by verified gate invocation, registration evidence is not additionally required solely to establish that applicability.

这一句完成了最后一层约束。它决定了注册证据缺陷是否还能独立贡献事实 33a，因此原来两个都可以接受的设计中，当前版本只剩一个合规结果。

在没有其他独立失败的前提下：

```text
gate_invocation = established
P2_record      = absent

facts          = {19}
failure_set    = {F11}
primary_fact   = 19
primary_reason = OBSERVATION_MISSING
verdict        = INVALID_RUN
```

注册证据的可用性、核实结果以及是否曾经记录，均不能改变这个结果。

**原始阻断条件已经消失。**

---

## 3. 对作用域进行完整状态展开

为确认此次收口没有将歧义转移到另一侧，我按登记规则重新展开了状态空间。

以下固定条件为启动已确认、P2 记录缺失、没有独立拒绝理由、其他适用证据完整。表内列出完整的相关事实集。

| 调用状态 | `registered` | `not_registered` | `unverifiable` | 注册记录缺失 |
|---|---|---|---|---|
| 已核实调用 | `{19}` | `{19}` | `{19}` | `{19}` |
| 已核实未调用 | `{19, 33b}` | `{33b}` | `{33a, 33b}` | `{33a, 33b}` |
| 调用不可核实 | `{19, 33b}` | `{33b}` | `{33a, 33b}` | `{33a, 33b}` |

十二个状态均有确定的结果。

后两行虽然事实编号相同，33b 携带的检查名称仍然不同。

| 调用状态 | 33b 所命名的检查 |
|---|---|
| 已核实未调用 | `GATE_INVOCATION` |
| 调用不可核实 | `GATE_INVOCATION_VERIFICATION` |

因此，后两行保持相同的失败分类，同时保留不同的证据陈述强度。

进一步根据既有 Step 3 合成规则：

| 事实集 | failure set | primary fact | primary reason |
|---|---|---:|---|
| `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| `{19, 33b}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| `{33b}` | `{F11}` | 33b | `F11` |
| `{33a, 33b}` | `{F11}` | 33a | `F11` |

十二个状态均为 `INVALID_RUN`，没有空事实集出口，也没有需要执行者事后选择的 primary reason。

这里的十二格是对已有规范的逻辑展开，不增加资格运行，不要求将它们全部重新登记为新测试编号。

---

## 4. T311 系列逐项裁定

| 编号 | 规范推导 | 裁定 |
|---|---|---|
| T311-01 | 调用已建立，P2 缺失，注册不可核实，`{19}` | **PASS** |
| T311-01b | 调用已建立，P2 缺失，注册核实为未注册，`{19}` | **PASS** |
| T311-01c | 调用已建立，P2 缺失，注册从未记录，`{19}` | **PASS** |
| T311-01d | 调用已建立，P1 缺失，注册状态不干预事实 18，`{18}` | **PASS** |
| T311-SCOPE | 已核实未调用，P2 缺失，注册不可核实，`{33a, 33b}` | **PASS** |

这里的 PASS 表示登记的预期结果符合规范推导。

### 4.1 T311-01b 是决定性的回证

这个状态仍然是本轮最重要的测试。

```text
gate_invocation = established
P2_registration = verified not_registered
P2_record       = absent
```

已核实未注册与已核实调用可以同时成立。它们描述的是两个不同的执行事件，因而无需将该组合拒绝为 incoherent。

v3.12 对这个状态的处理满足三项要求：

- 保留未注册这一实际证据。
- 保留调用已经建立的观察义务。
- P2 缺失产生事实 19，禁止 `VALID_RUN`。

同时没有引入新的失败编号，没有扩充 incoherent pairs，也没有增加推测性的失败原因。

接受。

### 4.2 T311-SCOPE 证明修正没有越界

如果将“只要 P2 缺失就报事实 19”作为修复，T311-01 系列虽然能够通过，T310-02／T310-02b 却会发生回归。

目前的短路条件限定为：

```python
if gate_state == "established":
    f.add(absent_name)
    continue
```

在你展示的缺失记录处理分支中，这个条件与登记的优先关系一致。

T311-SCOPE 保留 `{33a, 33b}`，说明你登记的边界仍允许 C310-2 在自己的适用域内决定结果。

### 4.3 已关闭行的回归核对

| 旧状态 | 预期事实集 | 本轮影响 |
|---|---|---|
| T310-01 | `{33b}` | 无 |
| T310-01b | `{19, 33b}` | 无 |
| T310-02 | `{33a, 33b}` | 无 |
| T310-02b | `{33a, 33b}` | 无 |
| T39-04 | `{19, 33b}` | 无 |
| T39-04b | `{33b}` | 无 |
| T39-03b | 已核实调用，按实际缺失及终止证据决定 | 无 |

没有理由重开 C310-1、C310-2 或此前关于 P2 的裁定。

---

## 5. `{19}` 的共存选择

**接受 `{19}`，不要求同时加入 33a。**

这里有一个需要保持的精确限定。所谓 `{19}` 单独成立，针对的是同一个 P2 缺失及其注册证据问题。其他独立证据缺陷仍然按照 Step 2 进行并集。

例如：

| 状态 | 事实集 |
|---|---|
| 已核实调用，P2 缺失，注册不可核实 | `{19}` |
| 同上，另有独立必需字段不可核实 | `{19, 33a}` |
| 同上，另有 I4 应执行而未执行 | `{19, 33b}` |
| 已核实调用，P1、P2 均缺失，注册不可核实 | `{18, 19}` |
| 已核实调用，P2 缺失，退出记录缺失 | `{19, 21a}` |

这些组合全部可以按照现有规则直接计算。

尤其是第二行，33a 的来源必须能够落实到另外那个独立必需字段。不能用 P2 注册证据再贡献一次。

因此，选择 `{19}` 没有破坏独立事实并集原则，也没有将 33a 变成全局禁止项。

---

## 6. P1 交叉控制与三处非阻断勘误

注册证据表删除事实 18 的交叉控制，**规范上已经完成**。

不过，逐字核对全文后，我发现三处可以直接修正的表述。它们不产生新的判决分支，不构成 C311-1 的残留阻断，也不要求重新设计。

### E312-1 — P1 的时间位置

你的说明中多次称 P1 是“调用前观察点”，§6.1.2 C310-1 的推论中也出现了 `pre-call record`。

按照 §6.1 与 §6.4.1 的正式定义，P1 是 `runpy.run_path` 返回后的观察点。调用前的三个字段属于执行文件身份记录。

建议将相关的：

> a pre-call record or scoring output

改为：

> a P1 observation record or raw scoring output

P1 不依赖 P2 handler registration 的结论完全保留。其依据是两个观察点的适用性规则不同。

T39-03b 也说明了这一点。已经核实发生调用内异常时，即使调用没有正常返回，登记规则仍然可以要求 P1 记录，并对缺失作出事实 18 的判决。

### E312-2 — T311-01d 的字段名称

正文测试表目前写的是：

> the P1 registration state varied over all four registered values

但刚刚通过的作用域规则已经明确，这张注册证据表只治理 P2。

如果实际变动的是 P2 注册证据，建议改为：

> verified invocation, P1 record absent, P2 handler-registration evidence varied over all four registered states

如果实现测试使用的是内部通用 `handlers[point]` 参数，则应将其描述为合成测试的内部参数，避免让读者以为规范另外登记了一个 P1 handler-registration 字段。

这一处不改变 `{18}` 的预期结果。

### E312-3 — T311-01b 对实际到达观察点的陈述

Step 0 的第二条推论当前写道：

> the verified invocation proves the gate ran and the point was reached.

后半句的证据强度超过了当前设计所能支持的范围。

已核实调用建立 P2 的观察义务。它本身不能证明 `atexit` handler 实际运行或观察点实际到达，尤其是在核实为 `not_registered` 的状态下。

建议改为：

> The harness records that the handler was never registered, while the verified invocation independently establishes that the P2 observation record was required.

这样与事实 19 的 strongest claim、§6.1.1 的 absence rule 完全一致。

以上三项均属**非阻断文字勘误**。可以在最终冻结文本整理时一并处理，无须更改事实表、测试预期、观察机制或资格条件。

---

## 7. v3.11 §10 的非阻断项

**CLOSED。**

当前正文已经明确写为：

> Seven distinct evidence states, represented by eight previously closed test rows, changed verdict under that implementation.

后文的：

> silently regressing those eight rows.

引用的是相同的八条测试行。

两个计数的对象已经确定。

- 7 个不同的证据状态。
- 8 条此前关闭的测试行。

不存在计数冲突，也无需补充说明。

---

## 8. 对验证结果的接受范围

你报告的验证状态足以支持本轮规范收口。

| 验证项 | 提交结果 | 审查处理 |
|---|---|---|
| `test_decide_synthetic.py` | 160/160 | 接受为提交方验证记录 |
| `test_canonicalise_synthetic.py` | 33/33 | 保持原裁定 |
| observer synthetic | 全过 | 保持原裁定 |
| extractor synthetic | 全过 | 保持原裁定 |
| 交叉引用审计 | CLEAN | 接受其已披露的覆盖范围，见下文 |
| 三件历史 canonical 重算 | MATCH | 保持原裁定 |
| `canonicalise.py` | 未改动 | 未发现重开理由 |
| `decide.py` | `0ee5ef4e…` | 作为当前候选测量值记录 |

### 8.1 关于交叉引用审计的一处证明范围限定

你披露的正则：

```regex
T3\d+-\d+
```

能够匹配 `T310-01` 和 `T311-01`，但如果这就是完整的识别表达式，则不能完整区分 `T311-01b`、`T311-01c`、`T311-01d`，也不能匹配 `T311-SCOPE`。

例如，未附加后缀处理时，前三个带字母的标签都可能被提取为 `T311-01`。

如果审计工具另有后缀处理或显式标签处理，则以完整实现为准。

因此，我接受你报告的 CLEAN，同时不会仅凭这一条正则推导出所有完整标签都已经被独立核对。

这是审计覆盖声明的技术限定。你已经在正文和变更表中逐条提供了五个 T311 状态，我也已经逐条核对其规范结果，所以它不影响 C311-1 的关闭。

不由此增加新的预注册阻断项。

---

## 9. 冻结与执行授权边界

C39-6 保持原裁定。

你对当前冻结状态的披露是正确的。

| 对象 | 当前状态 |
|---|---|
| 当前候选预注册 | v3.12 |
| manifest 中登记的预注册 | v3.8 |
| 登记的 `tools.decide` | `e0285eb0…` |
| 当前报告的 `tools.decide` | `0ee5ef4e…` |
| 当前版本冻结身份已核实 | 否 |
| `FROZEN_INPUTS.json` 已重写 | 否 |

当前状态允许结束规范设计审查。

正式冻结之前仍须完成 §11 已登记的身份对账，包括最终文本的完整 SHA-256、执行工具身份以及 extractor 证据链复核。既有 frozen inputs 保持可追溯和不可覆盖。

这里没有增加新的冻结条件。

在当前身份不一致的情况下直接进入资格运行，仍会触发现有注册规则中的执行工具身份问题。此次规范裁定不会豁免该问题。

---

## 10. 最终状态

```text
PREREGISTRATION REVIEW
Wave 1.5-A v3.12

C311-1                         CLOSED
v3.11 §10 textual correction    CLOSED

Previously closed conditions   PRESERVED
New blocking conditions        0

Normative design review         COMPLETE
Freeze reconciliation           PENDING
Frozen identity verified        NO

Gate-copy authorisation         NOT GRANTED BY THIS REVIEW
Gate execution authorisation    NOT GRANTED BY THIS REVIEW
Scoring authorisation           NOT GRANTED BY THIS REVIEW

Qualification runs planned      16
Qualification runs performed    0 (as reported)
```

**最终意见：接受 v3.12 的判决规范，结束本轮预注册设计迭代。**

C310-1 与 C311-1 现在共同完成了上次回稿所要求的证据原则：

> Evidence insufficient to establish a prerequisite must not manufacture an evidence obligation that depends on it, and an obligation already established by independent evidence must not be withdrawn because a different prerequisite cannot be verified.

前半句由 C310-1 保证，后半句由 C311-1 保证。P2 注册证据的独立义务边界也已经明确。

**本轮没有 T312 阻断反例，没有 C312-1。**

下一步可以进入既有规则规定的冻结准备与最终身份对账。无需再扩大实验设计或继续增加资格前判决规则。