# 终裁：有条件批准（剩余 5 条，暂不授权执行）

**四臂设计、annex A、`ON_P`、保守结果类、16 次运行全部维持批准，不重开。**

v3 的设计方向已经成立，但当前文本还不能作为不可变的执行规范冻结。剩余问题集中在判定规则、观察器的实际执行语义、规范化载荷和证据链上。其中有两处会直接导致同一批实验得到不同的合法判定，必须在首次评分前消除。

| 编号 | 剩余条件 | 严重程度 |
|---|---|---|
| R07 | 修复 §9.4 批次分类的逻辑冲突，明确 F09 的进入条件以及停止后的分类规则 | 阻断 |
| R08 | 修正 P1/P2 的观察边界，补全观察器、执行文件和输出证据的实际获取方式 | 阻断 |
| R09 | 闭合 §9.1 与 §9.3 的规范化载荷、字段覆盖及身份规则 | 阻断 |
| R10 | 闭合受保护模块的冻结参照与 F01、F03、F04、F05、F08 的检测对应关系 | 阻断 |
| R11 | 修正剩余文本矛盾及跨批次证据保存规则 | 冻结前必改 |

**§14.5 终裁选 P1/P2，不采纳 `sys.meta_path` 记录器。**

**§14.3 维持只读核验权限。** 可以读取评分输入，核验身份键、类型、唯一性及重数，不得调用 gate、评分逻辑或预测逻辑。

本次裁定基于你贴出的变更表和 v3 原文。我没有独立读取 gate、核验源码行号、读取评分输入或执行实验。下文涉及 gate 具体字段和执行结构的判断，以你提交的静态核验结果成立为前提。

---

# 一、R01–R06 逐条验收

## R01 — A1 测量对象

**裁定：完全落实，关闭。**

**依据：** §4、§4.2、§4.3、§6.3、§14.6。

现在的四臂职责清楚。

| 比较 | 可回答的问题 |
|---|---|
| A0 vs A1 | 原位原件与字节相同副本在注册条件下的输出保真度 |
| A1 vs A2 | 显式指定 serving 目标时，参数化改写是否改变注册输出 |
| A0 vs A2 | 从原始执行方式到参数化执行方式的整体保真度 |
| A2 vs B | 通过资格审查后，切换目标是否出现注册输出差异 |

你对原错误的识别正确。A1 根本没有执行 annex A 那一行，不能承担回退路径的测量任务。

§4.2 现在已经把测量对象和证据强度限定正确。

**代价：** 本轮结束后，即使全部通过，也不能宣称 annex A 在环境变量未设置时向后兼容。

**反证条件：**

- A1 实际执行了 annex A。
- A1 副本与原件并非字节相同。
- 最终报告将 A0/A1 相等写成 annex A 默认回退行为已验证。

出现任一项，重新打开 R01。

---

## R02 — 受保护模块、观察边界与观察者效应

**裁定：部分落实。设计问题关闭，执行问题转入 R08、R10。**

| 子项 | 裁定 | 依据 |
|---|---|---|
| 冻结参照与运行实际分离 | 原则通过 | §5.1 |
| 三点改两点 | 通过 | §6.1 |
| 连续无混载的过度主张 | 已基本消除 | §1、§6.2 |
| 观察器影响未量化 | 完全通过 | §6.3 |
| 配置数据与实际读取数据分离 | 完全通过 | §3 |
| finding classes 分离 | 通过 | §6.2 |
| 实际执行文件的身份获取 | 未通过 | §6.4 |
| 受保护模块的冻结与检测闭合 | 未通过 | §5.1、§6.4、§7 |

你对 C05.2 的处理是正确的。既然两份 gate 都在模块顶层评分，原先要求的“导入 gate 完成、评分开始之前”没有可操作的程序事件。

但 §6.1 还有一句技术性错误，§6.4 也有两个实际执行问题。详见 R08。

**代价：** 两点快照保留了瞬时导入盲区，观察器自身影响也无法量化。这两个限制均可接受。

**反证条件：**

- P1/P2 记录中出现受保护模块来自错误一侧。
- 任一必需观察点缺失。
- 报告将快照证据扩写成整个进程生命周期的无混载证明。
- 观察器实际记录的执行文件是 wrapper 自己。

最后一项尤其重要。当前 §6.4 存在这个风险。

---

## R03 — Canonical payload 闭合

**裁定：部分落实，身份进入哈希这一核心问题通过，其余转入 R09。**

**依据：** §5.3、§9.1–§9.3、§14.3。

已经完成的部分：

- 身份进入哈希内容。
- 两份 gate 使用各自独立的 schema。
- GATE153 为 2 个身份字段加 6 个其他字段。
- GATE82 为 2 个身份字段加 9 个其他字段。
- 聚合字段明确进入比较范围。
- 删除 `purity` 的六位小数舍入。
- `top3` 不进行跨 gate 统一。

这里没有必要推翻设计。

但是，§9.1 仍保留已经宣布删除的 `occurrence_index`，§9.3 漏掉了进入哈希的字段，完整 payload 的外层结构也没有定死。

**代价：** 需要进一步固定序列化规则及比较器字段映射。无需新增运行。

**反证条件：** 两个独立实现严格遵循 v3 文本，却能对同一份输入生成不同 canonical SHA-256，或者对相同的 canonical 差异给出不同的资格判定。

当前 v3 尚不能排除这一情况。

---

## R04 — 逐项输出与逐项分数的区别

**裁定：完全落实，关闭。**

**依据：** §5.3、§9.3、§14.4。

根据提交的静态核验结果，两份 gate 都有逐项 `rows`，足以支持以下工作：

- 冻结逐项身份清单。
- 检测遗漏及额外项目。
- 比较逐项判定。
- 比较逐项预测。
- 比较逐项辅助证据。
- 定位聚合结果掩盖的逐项差异。

`per-item supporting evidence` 这个命名准确。

尤其是两份 gate 的 `top3` 第二元素语义不同，继续按各自 gate 的原生语义保存和比较，是正确选择。

**代价：** 放弃跨 gate 的逐项分数比较，也不能构造共同尺度上的分数改善结论。

**反证条件：**

- 实际 `rows` 与 §5.3 静态核验不符。
- 某一 gate 无法生成所注册的逐项字段。
- 报告重新将 `top3` 描述为两份 gate 共用的可比分数。

前两种情况按 F10 或冻结阶段停止处理，不允许观察结果后缩减字段。

---

## R05 — 每 run 与每 gate 每批次分离

**裁定：结构落实，判定逻辑未落实。转入 R07。**

**依据：** §5.2、§9.4、§11。

两级存储结构是正确的。

```text
每个 run
    INVALID_RUN
    VALID_RUN_PENDING_BATCH

每个 gate 的 qualification batch
    NON_REPRODUCIBLE
    HARNESS_QUALIFICATION_FAILED
    VALID_MATCH_OBSERVED
    VALID_DIFFERENCE_OBSERVED

批次不完整状态
    INCOMPLETE
```

问题在于 §9.4 的第一行直接与其后的段落冲突，并且真正的 F09 反而没有正确进入分类表。

这是目前最严重的缺陷。

**代价：** 需要重写批次决策表，无需改变结果类或运行次数。

**反证条件：** 构造一个存在无效 run 的批次，或一个八次 run 全部有效但重复结果不同的批次。若当前规则无法给出唯一分类，R05 就没有完成。

v3 在这两种情形下均不满足唯一性要求。

---

## R06 — 十九处文本一致性

**裁定：大部分落实，未完全关闭。转入 R11，部分问题并入 R09。**

逐项验收结果如下。

| 变更表声称的修正 | 核验 |
|---|---|
| §2 C07 引用 §5.3 | ❌ 当前仍只写 `(C07)` |
| §3 `genes` 引用 §5.3 | ❌ 当前 §3 没有这项引用 |
| §4.2 A1 重写 | ✅ |
| §4.3 四配置映射 | ⚠️ `OFF_A` 单元格写错 |
| §5.1 full set 改 multiset | ✅ |
| §5.1 随机性静态发现与策略分离 | ⚠️ 基本完成，措辞仍偏强 |
| §5.2 每 run 判定 | ✅ |
| §6.4 标题 | ✅ |
| §6.3 删除观察器影响上界 | ✅ |
| §8 标题 | ✅ |
| §9.3 第四层改名 | ✅ |
| §9.3/§9.4 列全 F06/F07 比较对 | ⚠️ §8、§9.4 已列全，§9.3 本身未列 |
| §9.4 分类单位 | ✅ 结构完成，逻辑另审 |
| §11 每 run 文件名 | ✅ |
| §11 输出根带资格批次 ID | ✅ |
| CHANGES C03 | ✅ 本次变更表语义已修正 |
| CHANGES C05 | ✅ |
| CHANGES C07 | ✅ |
| CHANGES scope | ⚠️ 仍需区分 A1 与 A2/B 副本 |

其中 §3 已经没有 `genes` 描述，未必需要重新塞回去。可以直接把相应变更表项写成“旧引用随原段落删除，字段说明统一见 §5.3”。

**代价：** 文本修订和交叉引用复核。

**反证条件：** 变更表与实际冻结正文仍有不一致，或者实现者必须自行判断哪个版本的表述优先。

---

# 二、剩余阻断条件

## R07 — §9.4 批次分类必须成为单值、完备的决策规则

**裁定：阻断。**

你在 §9.4 第一行写的是：

> any arm lacks two valid runs → `NON_REPRODUCIBLE`

而紧随其后的段落写的是：

> `INVALID_RUN` in any required run ... `INCOMPLETE`

这两条不能同时成立。

更严重的是，按照 §9.4 的 per-run 定义，F09 属于跨运行比较，因此两个重复运行完全可能都是 `VALID_RUN_PENDING_BATCH`，同时 canonical payload 不相等。

此时它们确实拥有两个 valid runs。

所以第一行根本捕获不到真正的 F09。

### 反例一：一个无效 run

```text
A0r1  VALID
A0r2  VALID
A1r1  VALID
A1r2  INVALID — F05
A2r1  VALID
A2r2  VALID
Br1   VALID
Br2   VALID
```

按表格第一行，结果为 `NON_REPRODUCIBLE`。

按表格后的段落，结果为 `INCOMPLETE`。

**同一证据产生两个互斥结果。**

### 反例二：真正的 F09

```text
A0r1  VALID  hash = X
A0r2  VALID  hash = Y
X != Y

其余六个 run 全部有效。
```

每臂都有两个有效 run，因此不满足第一行。

但 §9.2 和 F09 已经要求判定该臂不可复现。

**真正的不可复现反而没有进入不可复现分类。**

### 要求替换为以下规则

| 顺序 | 条件 | 分类或状态 |
|---|---|---|
| 0 | 该 gate 缺少任一必需 run，或任一必需 run 为 `INVALID_RUN` | `INCOMPLETE` |
| 1 | 八个 run 全部有效，任一臂两次 canonical payload SHA-256 不相等 | `NON_REPRODUCIBLE` |
| 2 | 八个 run 全部有效、四臂各自可复现，任一 F06/F07 成立 | `HARNESS_QUALIFICATION_FAILED` |
| 3 | 上述资格条件全部通过，A2 与 B canonical payload 相等 | `VALID_MATCH_OBSERVED` |
| 4 | 上述资格条件全部通过，A2 与 B canonical payload 不相等 | `VALID_DIFFERENCE_OBSERVED` |

`INCOMPLETE` 保持为独立状态，不加入四个正式结果类。

### 同时解决提前停止与 F09 的关系

§7 允许停止，§9.4 却说批次分类是在八次运行全部完成后写入。

这会产生另一个实际问题。例如已经获得 A0 的两个有效运行并观察到 F09，此时停止后续运行，批次就永远无法满足“八次全部完成”。

要求补一句：

> A confirmed F09 between two valid repetitions is final for the affected arm and qualification batch, even if subsequent runs are not completed. An incomplete batch retains the confirmed F09 finding and cannot be converted into a passing batch by completing, replacing or retrying runs.

同时要求：

- 批次结束或正式停止时均写批次记录。
- `INCOMPLETE` 可以同时保留已经确认的 F09。
- 已确认的 F09 继续受 §0、§10 的终局性限制。
- 没有有效比较前提的 F06/F07，不得强行判为成立或不成立，记录为未评估。
- 重复一致性通过后，每臂可以选择固定的 r1 作为代表参与跨臂比较，因为 r1、r2 的 canonical hash 已经相同。

这样既保持你原先的四类架构，又不会让提前停止抹掉已经观察到的不可复现事实。

**代价：** 比较器需要一个确定的批次决策顺序和未评估状态。无需新增实验。

**反证条件：** 以下任一情况不能获得唯一、稳定的结果。

| 构造情形 | 必须得到 |
|---|---|
| 一个 run 因 F05 无效 | `INCOMPLETE` |
| 八个 run 有效，B 内部重复不同 | `NON_REPRODUCIBLE` |
| 八个 run 有效，A1 内部重复不同 | `NON_REPRODUCIBLE` |
| 全部可复现，A0/A1 不同 | `HARNESS_QUALIFICATION_FAILED` |
| 全部资格通过，仅 A2/B 不同 | `VALID_DIFFERENCE_OBSERVED` |
| 全部资格通过，A2/B 相同 | `VALID_MATCH_OBSERVED` |
| 已确认 F09，随后批次提前停止 | `INCOMPLETE`，保留终局 F09 |

---

## R08 — P1/P2 可以执行，但 §6.1、§6.4 当前还没有把执行语义写对

**裁定：保留两点设计，修正文义和证据获取机制。**

### R08.1 — `sys.modules` 的累积性表述过强

§6.1 写道：

> `sys.modules` accumulates, so every module imported earlier is present at P1

这句话是错的。

你后半句虽然已经承认替换和移除会造成盲区，但前半句仍是无条件全称命题。

`sys.modules` 是当时的模块缓存映射。它不提供完整的导入历史。

建议直接替换为：

> P1 records protected-module identities that remain observable in `sys.modules` when `runpy.run_path` returns. Earlier imports may remain visible through the module cache. Imports that were removed, replaced or otherwise ceased to be represented before P1 may not be observable. P2 records the identities observable when the registered exit callback executes. Neither observation establishes a complete import history.

这段可以批准。

### R08.2 — P2 必须定义为具体的退出回调事件

`atexit` 不是整个退出过程结束后的观察点。

Python 的退出回调通常按注册顺序的逆序执行。回调之间仍可能加载或改变模块。

因此 P2 应定义为：

> Execution of the observer's registered `atexit` callback, at its actual position in the exit-handler sequence.

还应固定：

- 回调在调用 `runpy.run_path` 前注册。
- P2 对应观察器回调执行时刻。
- 不宣称覆盖回调之后的所有退出行为。
- P2 缺失按 F05 处理。
- 异常退出同时满足 F10 时，两个失败编号均保留。

**不要求再增加第三个观察点。**

### R08.3 — §6.4 的 `sys.argv[0]` 获取方式可能记录错文件

当前表格：

> observer reads `sys.argv[0]`, hashes it

但 `runpy.run_path` 在执行期间会临时调整 `sys.argv[0]`，返回后恢复原值。

所以如果观察器在 P1 或 P2 读取它，很可能拿到 observer/wrapper 自己的路径。

这会直接破坏 gate 执行身份的证据链。

要求固定以下证据：

1. 实际传给 `runpy.run_path` 的 gate 路径。
2. 该参数的绝对路径和 `realpath`。
3. 调用前的文件 SHA-256。
4. 正常返回后，返回 globals 中的 `__file__`。
5. 返回后再次核验 gate 文件身份。
6. 与该 arm 冻结的预期 gate 文件身份比较。

应当明确：

- A0 对照原件。
- A1 对照字节相同副本。
- A2/B 对照 annex A 副本。

`sys.argv[0]` 可以作为补充证据，不再作为 P1/P2 的唯一执行文件证明。

### R08.4 — “observer hashes ... after exit” 主体不明确

§6.4 写道：

> observer hashes raw and canonical payload after exit

同一个已经退出的进程不能继续完成观察、哈希和 manifest 写入。

这里需要明确进程职责。可接受结构如下：

```text
外部 supervisor / controller
    核验冻结输入与运行配置
    创建唯一运行目录
    启动独立评分子进程
        注册 P2
        runpy.run_path(gate)
        P1
        P2 — 正常退出时
    获取退出状态
    收集输出及身份记录
    核验完整性
    生成 raw / canonical hash
    写 per-run manifest
```

这个结构不会增加资格评分运行次数。

它也解决了另一个问题。若评分子进程在 P1 前死亡，仍有外部主体能够写入 `INVALID_RUN` 和对应失败证据。

同时，§11 的每运行目录必须拥有明确的输出归属规则。若 gate 使用固定输出文件名，要预注册其如何产生、收集、归档及避免复用旧文件。不能仅凭运行后某个路径上存在 JSON 就认定它来自当前 run。

**代价：** 观察器和外部控制器职责需要分离，增加少量工程实现和证据文件。

**反证条件：**

- P1 记录的文件是 wrapper。
- P2 缺失但 run 仍被判有效。
- 子进程退出后没有任何主体能写无效 run 记录。
- 当前 run 未生成新 JSON，却读取了上一轮遗留输出。
- P2 被解释为所有退出处理完成后的最终进程状态。

---

## R09 — 身份进哈希已经正确，但 canonical schema 尚未完全闭合

**裁定：阻断，保留现有字段设计。**

### R09.1 — 你说删掉了 `occurrence_index`，正文实际上没有删干净

§9.1：

> `identity` is the full frozen identity, including `occurrence_index` where applicable.

§14.3：

> If a key proves non-unique, I will stop and submit a revised preregistration...

这两句有冲突。

你对原规则循环性的判断正确，我批准彻底删除后备规则。

v3 应明确写死：

```text
GATE153 identity = [study, ct]
GATE82  identity = [probe, cluster]
```

并且：

- 身份必须与冻结输入中提取的身份完全对应。
- 两个分量的数据类型和排序方式固定。
- 身份键不唯一，即停止冻结并回审。
- 当前版本中不存在 `occurrence_index`、输出顺序索引或运行期生成的替代身份。

这里不需要第五臂，也不需要提前运行 gate。

### R09.2 — 明确 identity 的嵌套结构

你现在的 schema 可以成立：

```text
GATE153 [identity, want, n, pred, ok, top3, tissue]
GATE82  [identity, truth, tg, n, purity, pred, ok, top3, genes, tissue]
```

建议直接展开成以下规范形式，消除实现歧义。

```text
GATE153
[
  [study, ct],
  want,
  n,
  pred,
  ok,
  top3,
  tissue
]

GATE82
[
  [probe, cluster],
  truth,
  tg,
  n,
  purity,
  pred,
  ok,
  top3,
  genes,
  tissue
]
```

目前 `2 + 6` 和 `2 + 9` 的计数是正确的。

作为 JSON 结构，两个数组的外层长度分别为 7 和 10，身份为内嵌的二元数组。两种计数不要混用。

### R09.3 — §9.3 漏比较了已进入哈希的字段

这是 v3 的实质性新问题。

| 字段 | §9.1 进入 canonical hash | §9.3 明确比较 |
|---|---|---|
| GATE153 `tissue` | 是 | 否 |
| GATE82 `truth` | 是 | 否 |
| GATE82 `tissue` | 是 | 否 |

例如 A0 和 A1 仅有一个 `tissue` 不同。

根据 §9.1，它们的 canonical hash 不同。

根据 §9.3 当前逐项比较清单，所有列出的字段却可能完全相等。

这就允许一个实现判 F06，另一个实现判通过。

要求将 §9.3 明确改为：

| 层级 | GATE153 | GATE82 |
|---|---|---|
| 1. 身份 | `(study, ct)` multiset | `(probe, cluster)` multiset |
| 2. 数量 | item count | item count |
| 3. 逐项判定及标签 | `want`, `pred`, `ok` | `truth`, `tg`, `pred`, `ok` |
| 4. 逐项辅助证据 | `n`, `top3`, `tissue` | `n`, `purity`, `top3`, `genes`, `tissue` |
| 5. 聚合字段 | `total`, `correct`, `acc` | `total`, `n` |
| 6. 完整性与异常诊断 | 缺失、多余、格式异常 | 同左 |

并增加一条明确的全局规则：

> All canonical payload fields participate in exact equality for F06, F07, F09 and the qualified A2/B comparison. The comparison levels determine diagnostic order only.

这条可以避免今后再次出现“进入哈希但不进入资格判定”的问题。

### R09.4 — 明确 canonical payload 外层结构

§9.1 规定了单条 row 的结构，又规定了聚合字段属于 payload，但没有给出完整 payload 结构。

建议直接采用下面两个结构。

GATE153：

```json
{
  "rows": [],
  "total": 153,
  "correct": 0,
  "acc": 0.0
}
```

GATE82：

```json
{
  "rows": [],
  "total": 82,
  "n": 0
}
```

以上数值仅为结构示意，不构成实际字段类型、取值或计数断言。正式规范应按 gate 实际输出类型填写。

还需列出明确的字段集合：

| gate | 参与 canonical comparison | 仅原始输出留存，不参与 canonical equality |
|---|---|---|
| GATE153 | 全部注册 row 字段、`total/correct/acc` | `topn/twin/by_src/by_study` |
| GATE82 | 全部注册 row 字段、`total/n` | `mode/collapse/sets/acc` |

我维持你已经选择的聚合比较范围，不要求现在重新纳入所有聚合字段。

但排除必须是显式决定。若这些字段包含注册配置要求，另按配置核验处理，不能因排除出 canonical hash 而放弃原有配置检查。

### R09.5 — `repr(float(x))` 的精确性需要限定

§9.1：

> shortest round-trip representation, so the comparison is exact and no rounding rule is introduced

相对于原先的 `.6f`，现在的方案明显更合理。

但其精确性有明确前提：

`repr(float(x))` 保留的是转换后 Python 二进制浮点值的可往返表示。它不能保证任意高精度十进制输入在转成 `float` 时不丢失信息。

因此批准以下定义：

- `purity` 按冻结解析规则得到的有限 Python float 值进行 `repr`。
- `top3` 第二元素保留各自 gate 注册的数值类型及顺序，明确 `repr` 应用于哪个元素。
- `acc` 等参与比较的聚合数字也要规定类型和序列化方式。
- 不允许未经声明的字符串转数字、非整数截断、空值填充。
- 非有限数和不符合注册类型的值按预定异常规则处理，默认作为 F10。
- JSON 序列化明确禁止非标准的 `NaN`、`Infinity` 输出。
- 明确身份排序是按两个身份分量逐分量比较，并固定其类型，防止不同拼接方法产生不同排序。

“exact”可以保留，但应写成 **exact on the registered canonical representation**。

**代价：** 比较器规范增加若干行字段、类型和序列化定义。没有额外评分成本。

**反证条件：**

- 仅交换不同身份项目的载荷，哈希仍相同。
- 仅改变 `truth` 或 `tissue`，资格比较仍然通过。
- 同一 JSON 被两个合规实现规范化为不同字节。
- 身份键重复后实现自行添加序号。
- 被纳入 canonical hash 的字段可以在 F06/F07 比较中被忽略。

---

## R10 — 受保护模块的冻结参照与检测器尚未闭合

**裁定：阻断。**

这是 R02 尚未真正完成的部分。

### R10.1 — “每一个解析到目录下的模块”需要有限的冻结定义

§5.1 写道：

> every module that resolves under either `mcp_server` directory

并且：

> The freeze records, per protected module, the expected path prefix on each side.

但如果没有运行 gate，冻结时不能预先知道所有实际会被导入的模块。

这与前面 `occurrence_index` 的问题有相似之处。不能把运行后才能获得的实际导入集合伪装成运行前已知的冻结集合。

可以采用两部分参照：

| 冻结对象 | 内容 |
|---|---|
| 静态保护清单 | 两侧受保护源码文件的相对路径、解析路径、文件 SHA-256、所属侧 |
| 运行时保护规则 | 对实际出现的模块，以模块名称、解析来源、真实路径及所属侧进行核验 |

运行时实际加载集合仍然单独保存。

不需要预先知道每个 run 必然导入哪些 sibling 模块，也不要求两侧模块集合完全一致。

但需要预先确定：

- 哪些文件处于保护范围。
- 哪些名称或文件属于必须验证的目标入口。
- 新出现且不在冻结参照中的受保护源码如何处理。
- 无法获得可靠文件身份的受保护模块如何处理。

### R10.2 — F01 声称能检测未经授权的 imported scoring code 修改，当前证据不足

§7 F01 的检测器只明确列了：

> pre/post SHA-256 of the four originals and both cores; §6 scan against the allowlist

假设某个同侧 sibling 模块：

- 路径没有变化。
- 模块名称没有变化。
- 内容已经改变。
- 仍然位于允许目录内。

仅有目录前缀和 allowlist，无法检测这种变化。

所以必须二选一：

1. 为受保护的 sibling 源码冻结 SHA-256，并对运行期所见文件进行核验。
2. 收窄 F01 所声称覆盖的修改范围。

**我选择第一项。**

这与原先已批准的“受保护模块身份核验”目标一致，且不增加评分运行。

### R10.3 — F03 不能只验证位于正确目录

§7 F03 当前：

> `realpath(kb.__file__)` vs the arm's declared root

这只能验证所属目录，无法充分断言加载了指定入口对象。

例如同一 `mcp_server` 下存在另一个 Python 文件，目录检查仍可能通过。

F03 应至少要求：

- 预期入口模块明确为冻结的 `eyekb_core.py`。
- 实际解析实体匹配该侧冻结入口的 `realpath`。
- 文件 SHA-256 匹配。
- `__file__`、`__spec__.origin` 以及实际绑定的入口对象之间的关系明确。
- 入口无法取得或身份无法建立时不得通过。

路径归属使用解析后的目录包含关系，不能直接依靠未经边界处理的字符串前缀比较。

### R10.4 — F04 的 `IDENTITY_REPLACED` 需要明确身份含义

§6.2 目前将其定义为：

> a protected module's identity differing between P1 and P2

但 §3 给出的 identity 全部是文件层属性。

如果某个模块对象被替换成从同一文件重新构造的另一个模块对象，文件路径和 SHA-256 仍可能完全一致。

这里需要选择明确的操作定义。

本轮我批准较窄的定义：

> `IDENTITY_REPLACED` means a change in the registered protected-module source identity for a module name observable at both P1 and P2.

即按注册的来源身份进行判断。

不要额外声称能发现同源、同文件、同哈希的 Python 模块对象重建。如果希望覆盖对象级替换，需要另行定义对象身份观察及其有效期，但本轮不要求增加。

另外，比较 P1/P2 时应先按名称做集合关系判断：

- 两点均存在，来源身份改变，归 `IDENTITY_REPLACED`。
- 同侧新增或消失，归 `SAME_SIDE_SET_CHANGED`。
- 任一点发现对侧，归 `OTHER_SIDE_OBSERVED`。
- 必要观察证据不完整，归 `EVIDENCE_MISSING`。

允许多个 finding 同时出现。

### R10.5 — F05 必须覆盖不完整记录

当前：

> a registered observation point produced nothing

这比“identity record incomplete”窄。

存在以下情形：

```text
P1 有记录
P2 有记录
P2 的目标入口 SHA-256 或必须字段缺失
```

按当前字面规则，两个观察点都没有 `produced nothing`，但证据显然不完整。

F05 应覆盖：

- 必需观察点完全缺失。
- 记录无法解析。
- 必需字段缺失。
- 必需来源身份无法验证。
- 观察器在记录过程中失败。

### R10.6 — F08 必须比较运行实际与冻结值

§7 写的是：

> SHA-256 of every §5.1 item before each run

这里要区分两件事：

- 冻结文件本身的 SHA-256 是否不变。
- 被冻结对象的当前实际状态是否仍符合冻结要求。

只验证第一项无法发现 frozen JSON 所指向的源码、依赖、输入或环境发生变化。

尤其是 §3、§6.4 提到的 `kb/` marker files，目前 §5.1 没有明确列出两侧 marker 的冻结路径和预期哈希。

需要明确：

- 哪些配置数据文件参与冻结一致性检查。
- 哪些只用于记录运行时配置所指向的数据。
- 参与冻结的文件必须保存冻结值并进行实际复核。
- 两侧预期不同的值分别按各自 arm 核验。

不要求证明实际读取了全部数据库文件，也不要求新建代码与数据解耦实验。

**代价：** 冻结阶段需要增加静态文件清单和必要的文件哈希工作，运行阶段增加身份核验开销。

**反证条件：**

- 同侧 sibling 内容改变，F01 仍不触发。
- 错误入口文件仅因位于正确目录就通过 F03。
- 缺少必要身份字段的记录通过 F05。
- 冻结 JSON 未变，但引用的输入文件已变，F08 仍通过。
- 同源对象重建被宣称已被当前文件身份机制全面识别。

---

## R11 — 文本与存储的一致性修正

**裁定：冻结前完成，不增加实验条件。**

### R11.1 — `OFF_A` 配置表写错

§4.3：

```text
OFF_A | `0`, `0` | `0`
```

第一个变量单元格多写了一个 `0`。

按你给出的配置映射，应为：

| label | `EYEKB_ACT_OPTIC` | `EYEKB_STATE_GUARD` |
|---|---|---|
| `ON_P` | unset | unset |
| `ON_A` | unset | `0` |
| `OFF_P` | `0` | unset |
| `OFF_A` | `0` | `0` |

该修正不改变本轮 `ON_P` 范围。

### R11.2 — §6.2 仍引用 three snapshots

你写的是：

> Adopted verbatim ...

随后正文仍为：

> The three snapshots establish ...

后面再补：

> With P1/P2 substituted for "three snapshots"

作为历史引用可以理解，但冻结后的执行正文应只有一个有效定义。

直接将其写成适配本轮的正式规则：

> The two registered snapshots establish the observed protected-module source identities at P1 and P2. They do not establish continuous absence of transient mixed loading before, between or after those observations.

原裁定原文可以放进引用说明，不让它与现行规则并存。

### R11.3 — 随机性措辞仍然偏强

§5.1：

> no seed is set and none is needed

静态 grep 不能证明整个调用链没有随机性，也不能证明无需 seed。

建议改成：

> No explicit seed is set under the registered execution conditions. Static inspection found no direct `random` or `np.random` references in the two gates. Determinism is assessed by the registered repetition rule, and any qualifying mismatch is handled under F09 without post-hoc reinterpretation.

维持不设 seed 的原策略，不要求新增随机性实验。

### R11.4 — 副本范围仍有歧义

变更表结尾：

> copies differ from their originals by annex A and nothing else

这句话没有正确覆盖 A1。

改为：

> A1 copies are byte-identical to their originals. A2/B copies differ from their corresponding originals only by the registered annex A substitution. No original is modified.

### R11.5 — §11 跨批次证据路径需要避免覆盖

现有结构：

```text
FROZEN_INPUTS.json
dist/gates/
dist/observer/
REPORT_WAVE15A.md
```

这些文件没有 `qualification_id`。

但是 §0 和 §10 已经允许未来存在独立、关联的新资格批次，并要求旧证据全部保留。

因此至少要明确：

- 每一个资格批次永久绑定自己的冻结输入版本。
- 后续批次不得覆盖旧批次对应的冻结文件、工具源码、gate 副本和报告。
- 所有被引用的 SHA-256 都有可恢复的实际文件对象。
- 每个 run 的 manifest 即使无法正常生成，也必须有外部批次记录记载其缺失及 F11。

可以按批次目录保存，也可以使用不可变的内容寻址存储。这两种方式均可批准。

现有单批次文件布局本身没有问题，问题在于没有规定下一批次创建时旧对象如何保持可审计。

### R11.6 — 修正 §2、§3 与变更表引用

按前面 R06 的核验结果处理即可。

**代价：** 文档校对、明确归档约定。

**反证条件：**

- 冻结正文仍同时存在两点和三点的有效执行定义。
- A1 被归入改写副本。
- 后续批次可以覆盖之前失败批次的冻结输入、工具或报告。
- 变更表声称完成的修正仍未出现在正文中。

---

# 三、§14.5 终裁——保留 P1/P2

**裁定：选 P1/P2。当前 Wave 1.5-A 不采纳 `sys.meta_path` 记录器。**

你的新选项具有实际价值，但你对它的能力也有一处高估。

## 3.1 `sys.meta_path` 记录器并不天然记录每次 find/exec

你在 §6.1 写：

> logs every find/exec with name, origin and monotonic timestamp

仅安装一个 meta-path finder，无法自动保证这个结论。

原因包括：

- 已在 `sys.modules` 中满足的导入可能不会重新经过 finder。
- finder 观察到解析请求，不代表对应模块已经成功执行。
- 要准确记录执行事件，还需要处理 loader 的执行路径。
- `sys.modules` 中的直接替换未必触发普通导入查找。
- 记录器自身加入导入链后，需要进一步验证它没有改变解析结果或加载顺序。

所以它确实能补充一部分 P1/P2 看不到的历史证据，但仍无法无条件建立完整的导入历史。

## 3.2 两种方案的批准依据

| 维度 | P1/P2 | `sys.meta_path` 记录器 |
|---|---|---|
| 已加载且仍在缓存的模块身份 | 可观察 | 取决于记录器安装时点及机制 |
| P1/P2 之间的身份变化 | 可观察净变化 | 可补充部分事件历史 |
| P1 前的瞬时导入 | 存在盲区 | 可改善，覆盖范围取决于实现 |
| 同侧来源身份变化 | 可比较 | 可补充历史 |
| 对 Python 导入机制的介入 | 较低 | 较高 |
| 观察器自身的资格审查成本 | 较低 | 较高 |
| 是否能证明全过程绝无混载 | 不能 | 仍不能无条件证明 |
| 是否满足当前 §1 的收窄主张 | 是 | 是 |

当前 §1 已将最大可支持结论收窄到：

> within the registered observation scope, no evidence of mixed loading, wrong target or fallback was found.

对这个主张，修正后的 P1/P2 已经足够。

引入 import recorder 会扩展可观察范围，也会扩大测量工具本身需要验证的范围。当前实验没有必要承担这部分额外复杂度。

## 3.3 批准的证据上限

本轮通过后，可以写：

> 在已注册的 P1、P2 观察点及冻结身份核验范围内，未发现错误目标、受保护模块混载或隐式回退的证据。两次独立进程运行的注册输出满足规定的重复一致性要求。

同时必须保留以下限制：

1. P1 以前已经消失或被替换的导入可能不可见。
2. 两次观察之间发生且恢复的变化可能不可见。
3. P2 之后的退出活动不在观察范围内。
4. 观察器影响未量化。
5. annex A 环境变量未设置时的默认回退行为未测量。
6. 配置指向的数据文件不能直接证明实际消费的数据文件。

另外，**§1 的 implicit fallback 与 §14.6 的 annex A fallback default 要明确区分。** 前者指注册运行条件下是否观察到非预期目标选择，后者属于本轮没有执行的特定代码分支。

**代价：** 接受瞬时混载和同源对象替换的观察盲区。

**反证条件：**

- 后续目标升级为证明整个评分期间没有任何瞬时混载。
- 已有具体证据表明项目使用了短暂导入、动态替换并恢复模块的机制，足以使 P1/P2 的观察结果失去所需解释力。
- 实际执行无法在 P1/P2 获得必要的身份信息。

满足以上情况才需要重新审查更强的观察机制。本轮不要求预先引入。

---

# 四、§14 其余开放项终裁

| 项目 | 裁定 | 依据 | 代价 | 反证条件 |
|---|---|---|---|---|
| §14.1 `kb/` 差异 | 批准现有边界 | §3 | 放弃数据单独因果归因 | 报告声称差异由知识库单独导致 |
| §14.2 `ON_P` only | 维持批准 | §4.3 | 不能外推到其他配置 | 运行时出现非注册功能开关 |
| §14.3 只读输入核验 | 批准，删除后备索引 | §2、§5.1 | 键重复时必须暂停冻结 | 非唯一键被自行分配运行期序号 |
| §14.4 `top3` | 批准各 gate 原生表示 | §5.3、§9.1 | 无共同分数尺度 | 引入跨 gate 归一化或未注册舍入 |
| §14.5 观察机制 | 批准 P1/P2 | §1、§6 | 保留瞬时导入盲区 | 超出观察范围作全过程无混载结论 |
| §14.6 annex A fallback | 批准列为未测属性 | §4.2 | 没有默认回退兼容性证据 | 报告将该分支描述为已验证 |

关于 §14.3，再明确一个冻结阶段的执行边界。

允许进行：

- 读取真实评分输入。
- 检查输入文件 SHA-256。
- 提取预期身份字段。
- 检查身份字段的数据类型及缺失值。
- 检查身份唯一性。
- 核验重数和项目数量。
- 根据静态确定的身份提取规则建立冻结清单。

如果在这个过程中发现某个输出身份必须经过实际评分结果才能确定，就停止冻结并回审。不能借“核验身份”授权提前运行评分路径。

---

# 五、冻结前的最小验收清单

下一版不需要再扩大实验设计。将以下五条落实到正文即可。

| 条件 | 关闭标准 |
|---|---|
| **R07** | 批次决策表单值且完备，F09 由两个有效重复的 canonical 不一致触发，提前停止不抹除已确认失败 |
| **R08** | P1/P2 的技术边界正确，gate 身份不依赖返回后的 `argv[0]`，明确外部控制器、异常退出及输出归属 |
| **R09** | 删除全部 `occurrence_index`，固定身份结构、完整 payload、类型规则、全部哈希字段的比较职责 |
| **R10** | 冻结保护清单与运行实际分离且可比较，入口身份精确核验，F01/F03/F04/F05/F08 均有能兑现其声明的检测器 |
| **R11** | 文本矛盾消除，跨批次证据可永久复核，不覆盖旧批次对象 |

上述修正不要求：

- 增加第五臂。
- 测量 annex A 未设置环境变量的分支。
- 引入 `ON_A`。
- 模拟 `OFF_*`。
- 增加第三次重复。
- 引入 import recorder。
- 增加观察器对照评分运行。
- 将代码和数据拆为交叉因子。
- 预先执行任何一次真实 gate 评分。

可以使用纯合成记录验证比较器的决策及规范化规则，该工作属于现有 §2 已允许的工具准备，不需要接触真实预测结果。

---

# 六、最终授权状态

| 操作 | 当前裁定 |
|---|---|
| 继续修订预注册 | **批准** |
| 静态读取原件、核验源码及哈希 | **批准** |
| 只读核验实际评分输入身份及重数 | **批准** |
| 编写观察器、提取器、比较器 | **批准** |
| 使用合成数据测试工具逻辑 | **批准** |
| 冻结 v3 为最终执行规范 | **暂不批准** |
| 创建资格运行用 gate 副本 | **暂不批准** |
| 执行 A0/A1/A2/B 资格评分 | **暂不批准** |
| 修改正式原件或核心评分逻辑 | **未授权** |
| 将资格运行结果提升为正式 baseline | **禁止** |

**最终意见：v3 已经解决了主要的实验设计争议，但还没有解决全部执行规范争议。**

其中你主动承认的两处真错，R01 和 C05.2，均已得到正确的设计修复。删除循环定义的 `occurrence_index` 也是正确决定，保留 P1/P2 同样可以批准。

当前最需要纠正的是 §9.4。它在字面上既可能把证据不完整误判为不可复现，又可能漏判真正的不可复现。其次是 §6.4 与 §9.1–§9.3 的执行对应关系。

**下一版只复核 R07–R11。原有四臂、annex A、`ON_P`、保守结果类和 16 次运行继续保持批准，不重新讨论。**