# Wave 2-A v4 冻结前复审裁定（A18–A25）

**总裁定：实验设计维持通过，干预身份接受，装置适用性尚未通过。批准方案①的有限实施，暂不批准正式冻结，不放行八次评分运行。**

这轮材料已经把剩余问题定位到了执行装置及其登记关系。无需重新讨论特性包是否值得测量，也无需推倒重做两棵目标树。

以下裁定基于你附来的四份材料。我没有直接访问盘上的完整 manifest、源码、补丁和历史行集，因此区分附件足以支持的裁定与仍需文件级复核的事项。

---

## A18 — 本轮总体状态与四项直接裁定

| 请裁事项 | 裁定 | 冻结前要求 |
|---|---|---|
| C2 每臂独立注册 `repository` 作用域 | **批准，有条件闭合** | 固定角色语义，证明两臂绑定关系及保护范围对称 |
| APPARATUS-1 三条解决路线 | **选①，批准新版本控制器的有限实施** | 独立文件、独立身份、独立登记，保存原控制器 |
| APPARATUS-2 登记不修 | **允许旧工具保持原状，不允许新批次继承该阻断缺口** | 新执行路径须对相关身份失配实施实际阻断 |
| FREEZE-05 PARTIAL，C5 OPEN | **不批准正式冻结** | C5 是硬前置，须用非评分执行证据闭合 |

正式状态建议登记为：

```text
WAVE2A_DESIGN                  ACCEPTED
WAVE2A_INTERVENTION            ACCEPTED
WAVE2A_APPARATUS               REVISION_REQUIRED
WAVE2A_PREREGISTRATION         DRAFT
WAVE2A_FORMAL_FREEZE           NOT_RELEASED
WAVE2A_SCORING_EXECUTION       NOT_RELEASED
WAVE2A_PRODUCTION_CHANGE       NOT_RELEASED
WAVE2A_PERMANENT_INTEGRATION   NOT_RELEASED
```

本轮新增放行范围限于装置候选版本的制作、非评分验证及登记材料补全，具体见 A25。

---

## A19 — C2 合规，`repository` 角色允许按臂绑定

### A19.1 单因子比较成立

批准 §15 对本批次 `repository` 的定义。

本实验比较的是同源仓侧目标在两种特性状态下的行为。两棵隔离树承担同一种实验角色，使用不同物理路径是正常的实验实现方式。

可以将设计形式化为：

\[
T_0=S,\qquad T_1=S\oplus B
\]

其中：

- \(S\) 为冻结的仓侧源快照。
- \(B\) 为登记的完整特性包。
- \(T_0,T_1\) 为两棵被测目标树。

两臂的 manifest 分别为：

\[
M_i=\operatorname{Register}(M_{\mathrm{parent}},T_i)
\]

只要 `Register` 使用同一个预先固定的替换规则，manifest 的必要变化就属于目标身份登记的一部分。

你给出的证据支持这项判断：

- `R0` 与源快照摘要相同。
- 两棵树仅有两个预期文件不同。
- 两个补丁可以通过独立的 `patch(1)` 路径重建 `R1`。
- 两臂 S1 都是 21 项。
- `name_overlap` 相同。
- 两次 observer 启动均找到各自的目标 core。
- 父 manifest 反例确实产生了 F04。

特别是最后一项，使 C2 的通过具有实际判别意义。

### A19.2 批准所附的三个条件

**条件一，角色与物理来源同时留存。**

本批次允许继续使用 observer 原有的 `target_side=repository`。报告中必须同时保留以下信息。

| 字段语义 | R0 | R1 |
|---|---|---|
| 实验角色 | repository | repository |
| 来源 | 同一仓侧快照 | 同一仓侧快照 |
| 特性状态 | original | bundle introduced |
| 实际目标 | 隔离树 R0 | 隔离树 R1 |
| 生产树作为运行目标 | 否 | 否 |

不得单独使用 `target_side=repository` 证明实际运行对象是生产仓。

**条件二，臂与 manifest 必须固定绑定。**

正式执行时只承认以下组合。

| 请求臂 | 目标树 | manifest |
|---|---|---|
| R0 | R0 | R0 manifest |
| R1 | R1 | R1 manifest |

错误绑定必须在正式运行被接受前得到阻断。已有的父 manifest 反例很有价值，还需要覆盖两份子 manifest 彼此错配的情况，由新控制器的非评分适用性检查完成。

**条件三，保护范围必须对称。**

两臂 S1 项数相同是必要证据，但仍需确认对象的逻辑成员集合相同，允许的内容差异仅来自已经登记的干预与相应身份派生字段。

`clients/` 和 `kb/` 已经进入目标树身份。新版本登记时要明确它们中哪些对象由 S1 单独覆盖，哪些由 assembled-tree identity 或其他已有的保护机制覆盖。

### A19.3 状态

```text
C2 = CLOSED — PASS UNDER REGISTERED ARM-SCOPED ROLE
```

C2 在 observer 层面可以关闭。新控制器的臂绑定检查归入 A20 的执行装置验收。

---

## A20 — APPARATUS-1 选择方案①，正式扩展 §9A 的准备权限

我同意你倾向的路线。

### A20.1 三条路线的取舍

| 路线 | 控制器继承程度 | 封印与事件链连续性 | 新增验证负担 | 裁定 |
|---|---|---|---|---|
| ① 新版本控制器 | 高 | 高 | 较小 | **采用** |
| ② 专用驱动 | 部分 | 需要重新建立 | 较大 | 本轮不采用 |
| ③ observer 加独立封印步骤 | 低 | 生命周期发生变化 | 较大 | 本轮不采用 |

方案①能够最大限度继承已有的单次运行管理、记录格式和封印生命周期。这样后续批次之间的测量差异更容易解释。

这里需要准确处理权限问题。原 §9A 已经允许装置适用性验证，但没有明确授权制作替代注册控制器。**A20 现明确补充这一权限。**

### A20.2 新版本的身份

建议使用独立名称，例如：

```text
tools/controller_wave2a_v1.py
```

登记时保留：

- 原控制器路径与完整 SHA-256。
- 新控制器路径与完整 SHA-256。
- 原件到新件的可审阅 diff。
- 每一类变更的理由。
- 新版本适用的批次。
- 新版本依赖的冻结工具及各自身份。

原 `tools/controller.py` 及父 manifest 中对它的登记均保持逐字节不变。

### A20.3 允许的功能变化

| 编号 | 允许变化 |
|---|---|
| CTL-01 | 支持本批次的 `R0`、`R1` 运行身份 |
| CTL-02 | 支持明确选择并核对本臂登记的 manifest |
| CTL-03 | 保持单次运行、事件追加和封印功能，适配本批次身份 |
| CTL-04 | 确保 Wave 2-A 不发出 §9.4 class |
| CTL-05 | 按 A21 补足本批次必须执行的身份失配阻断 |
| CTL-06 | 为 §9A 已批准的非评分适用性验证提供隔离执行条件 |

其中有一个实现层面的重要限制。

**运行允许的臂集合与 §9.4 分类器使用的臂集合必须保持独立。**

不批准仅仅把全局 `ARMS` 从四个成员扩展为六个成员，然后让所有使用该常量的逻辑一起变化。

如果 `ARMS` 同时控制参数解析、矩阵完整性及 §9.4 分类，那么直接扩展它会改变原分类规则。Wave 2-A 本身只需要自己的两臂运行矩阵。

允许并建议将本批次正式运行身份限定为 `R0/R1`，保留冻结的 §9.4 分类定义与实现。

### A20.4 不在本次许可内的变化

- 修改 observer。
- 修改 canonicaliser。
- 修改冻结的 `decide.py`。
- 修改评分门原件或 annex A 门拷贝。
- 改写既有封印记录或事件链。
- 放宽 `VALID_RUN` 的条件。
- 修改评分输入、评价口径或正确性判定。
- 将任何装置失败按预期实验结果处理。
- 为两臂分别实现不同的控制器逻辑。

两臂必须使用同一份新控制器字节。

---

## A21 — APPARATUS-2 确认为装置缺陷，旧批次与新批次分别裁定

这是本轮需要修正你判断的一项。

### A21.1 C3 的原问题可以关闭

根据附件中的对象和探针结果，F02 所指对象是门拷贝。它与 R0、R1 的有意 core 字节差异没有直接对应关系。

因此原 C3 可以登记为：

```text
C3 = CLOSED — PREMISE REJECTED
```

同时保留发现的独立问题。

```text
APPARATUS-2 = CONFIRMED DEFECT IN LEGACY LAUNCH PATH
```

C3 关闭不代表 APPARATUS-2 已经处理完成。

### A21.2 不接受“这两个事实都不管本实验”的理由

本实验 §2 已经对门身份作出承诺。

> 两臂使用同一份已登记的 annex A 门拷贝，门不是实验变量。

§6.1 也已经把受保护对象完整性列入批次有效性。

这两个承诺使门身份直接关系到本实验的解释能力。即便 F02 从不负责检查 core，它仍然承担确保测量工具身份符合登记的职责。

如果门拷贝发生未登记变化，两个重复完全可能仍然生成相同 canonical payload。重复一致性本身无法证明门字节符合登记。

因此：

**旧控制器允许维持原状。Wave 2-A 的正式执行路径必须补足这项阻断能力。**

既然 A20 已经允许制作新版本控制器，这项变化可以作为明确列举、单独审阅的装置修正进入新版本。

### A21.3 本批次需要的最小验收证据

在隔离的非评分验证环境中，至少记录下列条件对应的结果。

| 登记对象状态 | 要求 |
|---|---|
| 所有适用身份一致 | 允许进入相应的后续非评分检查 |
| 被选用的 annex A 门拷贝身份失配 | 阻断，有可追溯的 F02 依据 |
| 受保护门原件身份失配 | 阻断，有相应 F01 依据 |
| 本臂 core 身份失配 | 阻断 |
| 本臂 crosswalk 身份失配 | 阻断 |
| 臂与 manifest 绑定失配 | 阻断 |
| governing document 身份失配 | 原有阻断能力保持 |

这些检查可以使用隔离的测试登记对象完成。不得改写冻结对象来制造测试条件，也不得启动评分门。

另有一个附件证据范围需要明确。现有 C3 门拷贝探针使用的是 `copy:GATE153:a1`，正式矩阵使用的是 `a2`。因此现有结果足以支持装置缺陷登记，但对于正式选用对象的具体适用性，还需要在新版本中覆盖 `a2`。

### A21.4 对 WAVE15 历史结论的影响

**本轮不要求撤回历史结果，也不要求重跑 WAVE15。**

但 §14.2 中关于历史结论完全不受影响的论证需要收窄。

历史批次可以保留的依据包括：

1. 据报登记的 38 个对象均为 `MATCH`。
2. 现存逐格 canonical 相等证据仍然成立。
3. 当前附件没有显示历史批次出现实际门身份失配。

建议把历史影响声明改为：

> No historical result is revised on the evidence currently available. The recorded preflight inventory reported no mismatches across the 38 registered objects. The newly identified defect limits the enforcement assurance attributable to the legacy controller. Existing canonical-equality findings remain as recorded.

这能同时保留历史结果和装置缺陷的真实影响。

---

## A22 — C5 是冻结硬前置，必须实际闭合

这一项维持原裁定，不降级为可延期事项。

依据已经存在于你自己的预注册中：

- §5 要求适用性检查在正式运行前闭合。
- §6.1 把事件链与封印义务列入批次有效性。
- §9 的 `FREEZE-05` 明确要求 C1–C5 在冻结前由实际证据闭合。
- §9A 已经允许使用独立测试日志完成这项工作。

目前 `C5 = OPEN — NOT REACHABLE` 的登记是正确的。没有模拟成功结果，这项处理保留。

### A22.1 C5 的闭合范围

新控制器制作完成后，使用非评分桩对象和独立测试日志，证明以下性质。

| 检查 | 所需证据 |
|---|---|
| C5.1 | R0、R1 均能进入新控制器的单次运行生命周期 |
| C5.2 | 两臂均能形成对应的测试记录与封印 |
| C5.3 | 封印可以追溯到实际使用的目标身份、manifest 和工具版本 |
| C5.4 | 多次追加后，早期记录仍保持原内容，既有事件链规则成立 |
| C5.5 | 封印及事件链能够依原有验证规则独立复核 |
| C5.6 | 失配或无效运行无法形成被接受的有效运行记录 |
| C5.7 | 测试过程中正式批次链、历史链及冻结对象均未改变 |

测试身份可以沿用 `WAVE2A_LAUNCHTEST` 的命名方式，确保其不能与正式实验格混淆。

这里没有要求模拟八次评分，也没有要求产生任何正式分数。需要验证的是控制器的记录生命周期。

### A22.2 C1–C4 如何继承

| 检查 | 本轮状态 | 新版本完成后的处理 |
|---|---|---|
| C1 | CLOSED | 保留 observer 证据，确认控制器传递正确 |
| C2 | CLOSED WITH REGISTERED CONDITIONS | 增补新控制器的臂绑定证据 |
| C3 | CLOSED — PREMISE REJECTED | APPARATUS-2 独立验收 |
| C4 | CLOSED FOR LEGACY APPARATUS | 新版本须有无 §9.4 class 的回归证据 |
| C5 | OPEN | 完成实际非评分封印与事件链验证 |

C4 需要再验证的原因很明确。新控制器将改变臂接受逻辑，而旧控制器拒绝 R0 的证据不能直接代表新版本的分类行为。

---

## A23 — 干预身份、机制分解和历史行集的复核

### A23.1 FREEZE-02 接受

当前报告的身份链足以接受干预候选。

| 对象 | 登记摘要前缀 |
|---|---|
| Source snapshot | `d8a2f22d…` |
| R0 | `d8a2f22d…` |
| R1 | `195c95a3…` |
| Code patch | `97816d30…` |
| Crosswalk patch | `b30f6aab…` |
| Core before | `f6e19925…` |
| Core after | `41f404da…` |
| Crosswalk before | `8e0702c9…` |
| Crosswalk after | `d0f2aeaf…` |

特别接受以下两项证据的组合。

- 文件级差异限定为两个登记对象。
- 独立工具从干净快照重新应用补丁能够逐字节复现 R1。

本轮不要求重建目标树或重新设计补丁。后续仅需核实既有目标树在装置准备期间没有漂移。

### A23.2 FREEZE-01 接受，但 §13.1 存在一处推断过度

机制分解维持：

| 机制 | GATE153 | GATE82 |
|---|---:|---:|
| Code only | 88 | 0 |
| Data only | 40 | 29 |
| Code and data | 2 | 0 |
| 合计 | 130 | 29 |

算术及 §3.2 静态依赖描述相符。

但下面这句话应修改：

> The switch-off arm is what turns `88 / 40 / 2` from a static classification into a measured separation.

根据所附结果，关闭 alias 开关后的实际观察能够独立证明：

\[
D_{\text{switch-off resolved}}
=
D_{\text{data-only}}
\]

以及在 GATE153 上：

\[
|D_{\text{switch-off unresolved}}|
=
88+2=90
\]

它没有依靠开关实验本身独立区分 88 和 2。两类行在开关关闭后都失去解析能力。

因此可以写出更准确的结论：

> The switch-off check independently confirms the data-only subset and the combined code-dependent subset. The separation of the 88 code-only rows from the 2 code-and-data rows additionally relies on the registered static dependency analysis.

这个修正不影响 `88/40/2` 的接受。

也不需要为此增加正式 code×data 2×2 评分矩阵。

### A23.3 `P_15C = 4 / 4` 接受为修正值

接受你对旧数字的撤回和变更记录方式。

然而 v4 的 **§6.3 仍然残留旧值**：

> the 5 GATE153 and 29 GATE82 `pred`-changing-but-not-correctness-changing rows

这与 §6.4、§12、§16 已经发生直接冲突。

必须在下一版统一改成 `4 / 4`。建议同时统一符号定义。

\[
P^{\mathrm{all}}_{2A}
=
\{i:\operatorname{pred}_{R0,i}\neq\operatorname{pred}_{R1,i}\}
\]

\[
P^{\mathrm{stable\text{-}ok}}_{2A}
=
\{i\in P^{\mathrm{all}}_{2A}:
\operatorname{ok}_{R0,i}=\operatorname{ok}_{R1,i}\}
\]

历史 `P_15C` 对应的是第二种定义。

现有 §6.4 的 `P_2A ∩ P_15C` 仍然有报告价值，可以保留。但需要把它解释为历史预测变化行在新批次中是否再次发生预测变化。

如果报告声称历史的“正确性不变型预测变化”得到复现，则需要比较定义相同的集合。

### A23.4 历史集合数量还有一处不一致

你在本轮概述中写了 13 个集合，但附件 §6.4 实际列出了 **12 个逻辑集合**。

| 类别 | 集合数 |
|---|---:|
| D、E | 2 |
| D∩E、E\D | 2 |
| H00、H01、H10、H11 | 4 |
| P_15C | 1 |
| 三个 D 机制子集 | 3 |
| **合计** | **12** |

如果盘上的 `ROWSETS_WAVE2A.json` 确实还有第十三个集合，需要直接把名称、定义和用途补进 §6.4。

如果只是概述计数写错，修正为 12 即可。无需为了满足“13”额外创造一个集合。

### A23.5 已能从附件内部复核的恒等关系

| 恒等式 | GATE153 | GATE82 |
|---|---:|---:|
| `H00+H01+H10+H11=N` | 11+12+0+130=153 | 23+12+0+47=82 |
| `E=H01∪H10` | 12 | 12 |
| `E=(D∩E)∪(E\D)` | 10+2=12 | 7+5=12 |
| `D` 的机制分解 | 88+40+2=130 | 0+29+0=29 |
| 五种静态转移总和 | 130+0+23+0+0=153 | 29+0+29+0+24=82 |

全部通过附件内部的一致性复核。

```text
FREEZE-01 = ACCEPTED
FREEZE-02 = ACCEPTED
FREEZE-03 = ACCEPTED SUBJECT TO ROWSET COUNT RECONCILIATION
FREEZE-04 = ACCEPTED
```

这里对行集的接受依据是你报告的落盘方法与附件中的内部一致性。完整组合键清单及其摘要尚未包含在本次四份附件内，我没有独立重算。

---

## A24 — FREEZE-06 的继承设计通过，最终身份登记需要更新

### A24.1 接受两份子 manifest 的设计

保留现有父子关系。

```text
FROZEN_INPUTS.json
    ├── FROZEN_INPUTS_WAVE2A_R0.json
    └── FROZEN_INPUTS_WAVE2A_R1.json
```

父件摘要为：

```text
cb5e180b18b0f55c70d6fa7b3e019d4003596f35085660da0eb51bce38d8d94d
```

当前两份子件作为 v4 准备阶段候选保留。

| manifest | 当前身份 |
|---|---|
| R0 | `69886fdd…` |
| R1 | `e3ce054d…` |

其顶层差异集合与 §15 的设计相符。

### A24.2 当前两份 manifest 暂时不能作为最终执行身份

原因来自两个已经确定会发生的变化。

第一，新版本控制器尚未形成，因此当前从父件继承的工具身份无法完整描述未来实际使用的装置。

第二，预注册正文仍需修订。摘要文件中登记的：

```text
preregistration_sha256 =
a7d0e85ff3aa085e1acc75ca4d05e42434b60fa39307967ff6d63a0a9b08357f
```

需要明确对应哪个具体文档版本，并在最终登记时核对实际字节。

批准在下一轮生成新的子件版本。保留本轮候选摘要和变更记录，不覆盖父件。

### A24.3 避免预注册与 manifest 的循环哈希依赖

这里有一项必须提前处理的登记问题。

§15 当前把子 manifest 的摘要写入预注册正文，同时子 manifest 又登记预注册文件摘要。如果两边都要求登记对方最终完整字节，就会形成循环依赖。

建议采用单向登记顺序。

```text
既有冻结对象、目标树、补丁、新控制器
                 │
                 ▼
        最终预注册正文
                 │
                 ▼
          两份最终子 manifest
                 │
                 ▼
         独立冻结验收记录
```

最终预注册正文可以指定子 manifest 的名称、结构、生成规则及身份约束。

两份最终子 manifest 记录最终预注册正文的实际摘要。

独立冻结验收记录再登记：

- 最终预注册正文摘要。
- 两份最终子 manifest 摘要。
- 新控制器摘要。
- 两棵目标树摘要。
- 两个补丁摘要。
- 历史行集索引摘要。
- 装置适用性报告摘要。
- APPARATUS-2 处置结果。

这样既保留完整可追溯性，也避免文档相互引用最终摘要所产生的循环。

下一版 §15 如需保留本轮的 `69886fdd…` 和 `e3ce054d…`，应明确标为 v4 preparation candidates。

### A24.4 另外四处正文修订

| 位置 | 问题 | 下一版处理 |
|---|---|---|
| 文首 Status | 仍声称目标树尚未组装 | 更新为已组装、评分未执行 |
| §3 开头 | 干预清单仍写成待由 diff 最终确定的草案 | 对应 §13 已完成的身份状态 |
| §3.2 exclusions | 声称排除整个 16/11 increment breadth 差异，但前文已纳入五键 `added` 扩展 | 明确仅纳入登记的五键扩展，排除其余未登记变化 |
| §10 | 仍以 v3 身份重新声明 | 更新到下一版实际状态 |

上述正文修订和 A23 的计数修订均不改变研究问题、比较矩阵或干预内容。

### A24.5 FREEZE-06 状态

建议区分登记设计和最终产物。

```text
FREEZE-06 / inheritance design      ACCEPTED
FREEZE-06 / v4 candidates           RECORDED
FREEZE-06 / execution identities    PENDING FINAL REBINDING
```

这项重新登记由本轮批准的新控制器及预注册修订引起，不否定现有两份子件已经完成的准备工作。

---

## A25 — 下一轮执行范围与冻结验收条件

### A25.1 六项冻结状态总表

| 编号 | 本轮裁定 | 剩余工作 |
|---|---|---|
| FREEZE-01 | **ACCEPTED** | 校正 §13.1 的证据强度表述 |
| FREEZE-02 | **ACCEPTED** | 保持目标树及补丁身份 |
| FREEZE-03 | **ACCEPTED WITH CORRECTIONS** | 修正残留 `5/29`，核对 12/13 集合数量 |
| FREEZE-04 | **ACCEPTED** | 无新增实验要求 |
| FREEZE-05 | **BLOCKING** | 新控制器、APPARATUS-2 处置、C5 闭合、适用性回归 |
| FREEZE-06 | **FINAL REGISTRATION PENDING** | 登记新控制器及最终文档身份，消除循环依赖 |

### A25.2 本轮明确放行的工作

在原 §9A 范围基础上，增加以下授权：

1. 制作独立的 Wave 2-A 控制器候选版本。
2. 生成原控制器与候选版本之间的 diff、摘要及变更说明。
3. 用同一候选控制器测试 R0、R1 的非评分启动路径。
4. 验证臂、目标树和 manifest 的固定绑定关系。
5. 验证 A21 要求的身份失配阻断。
6. 使用非评分桩对象和独立事件链完成 C5。
7. 对新执行路径重新确认不会产生 §9.4 class。
8. 修订预注册至 v5，保留 v4 原件。
9. 核对现有历史行集索引及已落盘摘要，完成定义与计数修订。
10. 生成新版本子 manifest 及独立冻结验收记录候选。
11. 对全部准备阶段产物执行身份一致性复核。

不需要重新计算历史评分，不需要重新读取正式评分输入来完成本轮装置验证。

### A25.3 仍然没有放行的工作

以下边界全部继续有效。

- **八次正式评分运行。**
- 启动任何真实评分门，包括为测试控制器而调用真实门。
- 为本轮装置验证读取正式评分输入。
- 将测试记录写入正式实验格或正式事件链。
- 修改原 `controller.py`。
- 修改冻结的 observer、canonicaliser、decision procedure。
- 修改父 `FROZEN_INPUTS.json`。
- 修改既有 WAVE15 系列冻结产物。
- 修改生产仓侧目标树。
- 扩展特性包内容。
- 增加 serving 臂或 code×data 正式评分矩阵。
- 永久集成、合并或推广本次特性包。

### A25.4 下一轮提交材料

建议下一轮提交以下六组材料，文件名可以按现有目录习惯调整。

| 材料 | 审查目的 |
|---|---|
| `PREREG_WAVE2A_ALIAS_v5.md` | 最终候选预注册 |
| `CHANGES_v4_to_v5.md` | 修订范围与裁定逐条对应 |
| 新控制器身份、完整 diff 及变更说明 | 确认变更边界 |
| 更新后的 `APPARATUS_CHECKS_WAVE2A.json` | C1–C5、APPARATUS-1/2 的实际结果 |
| 两份最终候选 manifest 及 summary | 对象、工具和文档身份绑定 |
| 独立冻结验收记录候选及行集索引摘要 | 最终冻结所需身份关系 |

无需再次贴出全部历史 `raw.json` 或全部评分输入。现阶段审查重点已经集中在装置执行与登记的完整性。

---

## 最终裁定记录

```text
ADJUDICATION              A18–A25
SUBJECT                   WAVE2A_ALIAS_V4

C1                        CLOSED
C2                        CLOSED_WITH_REGISTERED_CONDITIONS
C3                        CLOSED_PREMISE_REJECTED
C4                        CLOSED_LEGACY_REVERIFY_NEW_CONTROLLER
C5                        OPEN_HARD_FREEZE_PREREQUISITE

APPARATUS_1               OPTION_1_SELECTED
APPARATUS_1_BUILD         RELEASED_FOR_NONSCORING_PREPARATION

APPARATUS_2_LEGACY        PRESERVE_AND_DOCUMENT
APPARATUS_2_WAVE2A        ENFORCEMENT_REQUIRED

INTERVENTION_IDENTITY     ACCEPTED
MECHANISM_PARTITION       ACCEPTED_88_40_2
HISTORICAL_P15C           ACCEPT_CORRECTION_4_4
HISTORICAL_ROWSET_COUNT   RECONCILE_12_VS_13

PREPARATION               RELEASED_WITHIN_A25
FORMAL_FREEZE             NOT_RELEASED
SCORING_EXECUTION         NOT_RELEASED
PRODUCTION_MODIFICATION   NOT_RELEASED
PERMANENT_INTEGRATION     NOT_RELEASED
```

**下一轮的目标是形成一套可以正式冻结、能够实际履行既有测量承诺的执行装置。** 现有研究问题、两臂八进程矩阵、特性包身份、静态机制预测和效果验收口径全部维持。只要装置及最终登记关系闭合，就可以进入冻结裁定，无须再开启一轮科学设计讨论。