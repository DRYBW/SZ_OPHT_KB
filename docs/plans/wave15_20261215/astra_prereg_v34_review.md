# v3.4 评审裁决

**R09a 暂不关闭。原有的三处定义冲突已经解决，但 FC1 仍有一个可以具体构造的反例。**

这个反例只涉及 canonical 数值表示与字段类型约束，不需要重新讨论四臂、annex A、`ON_P`、P1/P2、保守结果类或 16 次运行。

另外，R10b、R11a、R12 的修改方向现在就可以确定，不必等 R09a 再提交一轮才开始。

本次评审依据你贴出的预注册全文、变更表及自测记录。我没有独立读取或执行 `canonicalise.py`、`extract.py` 和测试套件，因此以下区分规范审查与实现验证。

---

# 一、R09a — 原有问题的逐项裁决

## 1.1 已经解决的部分

| 审查项 | 裁决 | 理由 |
|---|---|---|
| §5.4 与 §9.1 重复定义 | **关闭** | raw whitelist 与 canonical construction 的规范责任已经分离 |
| GATE153 aggregate 成员 | **关闭** | `by_src`、`by_study` 纳入，`topn`、`twin` 排除 |
| GATE82 envelope 布局 | **关闭** | 两个 gate 统一为三个顶层字段 |
| 行级表示 | **关闭** | 定位置数组、identity 位置与 evidence 顺序均明确 |
| identity multiplicity | **关闭** | I1 与 I4 分离 |
| identity 与 sort-key collision | **关闭** | 身份列表与派生排序键分离，诊断含义明确 |
| identity coercion | **关闭** | 明确要求原生非空 JSON 字符串 |
| `top3[1]` 数值例外 | **关闭** | 撤销逐字段强制浮点转换 |
| `mode` / `collapse` 强转 | **关闭** | 明确原生类型要求 |
| 非有限数值 | **关闭，规范层面** | 任意深度拒绝，并有序列化兜底 |
| schema version | **关闭** | 使用 `.v2`，旧哈希明确作废 |
| extractor 的 I1–I3 | **接受所报告的验证结果** | 已报告正反例测试，实际源码未独立复核 |

删除第二份规范定义的处理方式我认可。尤其是 identity 与 sort key 的分离，已经解决了原先两个检查在实现中退化为同一次查找的问题。

旧代码反向测试的 11 条失败也有实质价值。它说明这批测试至少能够识别一部分本轮声称修复的缺陷。

以上各项下一版不需要重新设计。

## 1.2 尚未通过的反证条件

| 条件 | v3.4 裁决 |
|---|---|
| FC1 — 纳入比较的实质字段发生变化，canonical hash 必须变化 | **未通过，存在类型碰撞反例** |
| FC2 — 仅排除字段变化不得影响 canonical hash | 通过，限合法输入 |
| FC3 — 同一合法输入只能有一种规范表示 | 原有结构冲突已解决 |
| FC4 — 未登记 raw 字段不得经排除机制静默消失 | 顶层及行级白名单范围内通过 |
| FC5 — 同一数值输入不得存在两种合规编码 | 原有 `int` / `float` 编码歧义已解决 |

---

# 二、R09a 剩余阻塞项 — FC1 的具体反例

## 2.1 浮点数与原生字符串发生表示碰撞

§9.1 当前规定：

> Floats go through `repr` ... and are carried as JSON strings.

因此下面两种不同的 raw 值会产生完全相同的 canonical 字节。

| raw JSON | raw 类型 | canonical JSON |
|---|---|---|
| `1.0` | float | `"1.0"` |
| `"1.0"` | string | `"1.0"` |

考虑两份 GATE153 raw 输出，其余字段全部相同，只改变 `by_study` 内某个叶值。

输入 A 的局部片段：

```json
{
  "by_study": {
    "S": {
      "acc": 1.0
    }
  }
}
```

输入 B 的对应片段：

```json
{
  "by_study": {
    "S": {
      "acc": "1.0"
    }
  }
}
```

这里的 `S` 和内部结构只是说明碰撞的合成示例，不声称真实产物使用这个具体结构。相同反例适用于任何允许浮点数与字符串同时进入规范化的字段位置。

按照当前数值规则，两者都会得到：

```json
{
  "by_study": {
    "S": {
      "acc": "1.0"
    }
  }
}
```

于是：

```text
raw_A != raw_B
canonical_A == canonical_B
SHA256(canonical_A) == SHA256(canonical_B)
```

这甚至不涉及 SHA-256 本身发生碰撞。进入哈希函数以前，两个 payload 已经相同。

**这正是 FC1 的失败。**

## 2.2 为什么现有正文还不能排除这个反例

§5.4 规定的是顶层和行级的字段名称。

§9.1 的相关内容分别是：

- 对真实 artefact 的类型测量；
- 对 identity 的强制类型要求；
- 对 `top3`、`genes` 的形状要求；
- 对 `mode`、`collapse` 的强制类型要求；
- 对数值的统一渲染规则。

但没有完整规定 `by_src`、`by_study`、`sets` 等嵌套结构中允许出现的叶值类型，也没有明确要求所有保留字段的类型漂移均为 F10。

特别需要区分下面三个命题。

| 命题 | v3.4 是否已建立 |
|---|---|
| 当前真实产物的某字段是 float | 部分已测量 |
| 未来 raw 输入的该字段必须是 float | 尚未全面登记 |
| 该字段变成 string 时 canonicaliser 必须拒绝 | 尚未全面建立 |

测量结果本身不能使未来的类型漂移自动成为非法输入。

如果实际代码已经递归执行了完整的字段类型校验，那么这个问题可能只剩正文与代码之间的登记缺口。当前提供的材料不足以确认这一点。

## 2.3 我接受的两种修复方向

两种方向任选一种即可，无须同时实施。

### 方案 A — 封闭保留字段的 raw 类型域

保留现有 `repr(float)` → JSON string 的表示规则，同时规定：

- 所有被保留的字段均有明确的合法类型域；
- 该约束覆盖嵌套 aggregate、数组元素和叶值；
- 任何会与另一合法原生类型发生规范表示碰撞的位置，都必须通过类型约束排除；
- 类型不符合要求时为 F10；
- 类型规则以规范性条款登记，不能仅写成 artefact 测量事实。

如果这套规则已经存在于代码中，优先考虑这个方案。它有可能保持现有 `.v2` 规范字节不变。

### 方案 B — 保留原生 JSON 数值类型

对 finite float 使用确定的 JSON number 表示，使原生字符串与浮点数仍然可区分。

| raw JSON | canonical JSON |
|---|---|
| `1` | `1` |
| `1.0` | `1.0` |
| `"1.0"` | `"1.0"` |
| `true` | `true` |

若采用此方案，须登记具体数值序列化规则、适用的实现环境和 schema 版本变化，并更新相应自测哈希。

**我的偏好是方案 A，前提是能够完整封闭合法类型域。** 如果 aggregate 内部结构使得这个条件难以可靠满足，则选方案 B。

## 2.4 关闭 R09a 所需的最小补充证明

不要求重新证明本轮已经通过的所有项目。补充以下反例即可。

| 测试 | 合格结果 |
|---|---|
| 保留字段 `1.0` → `"1.0"` | 至少一份输入 F10，或两份 canonical bytes 不同 |
| 嵌套 aggregate 内 `1.0` → `"1.0"` | 同上 |
| 保留字段 `true` → `1` | 至少一份输入 F10，或 canonical bytes 不同 |
| 保留字段 `1` → `1.0` | 至少一份输入 F10，或 canonical bytes 不同 |
| 仅合法的 excluded 字段内容变化 | canonical bytes 相同 |
| 修复前后同一真实产物 | 报告字节差异及 schema 版本处理 |

可以把关闭条件写成一句规范性英文：

> For any two admissible raw inputs that differ in a retained value or its registered JSON type, the canonical payloads shall differ, except where an equivalence is explicitly preregistered. A type mismatch outside the admissible domain shall be rejected as F10 before canonicalisation.

这里仍然允许已登记的行顺序规范化和 excluded 字段排除。

**通过这一条，我就接受关闭 R09a，不再要求改动现有 identity 表示或 envelope。**

---

# 三、R10b — 两个边界的准确含义

你对两个边界的理解基本正确。不过第二个边界还涉及 F03 的优先归属。

## 边界一：目录成员比较与运行时模块身份

**涉及 §5.1、§5.5、§7 F01。**

§5.5 已经把目录成员比较限定为：

> `*.py` directly inside each registered directory.

这一条可以接受。

但同一节随后又写：

> F01 if it resolves inside a registered scope but is not in S1 (that is the member-set case above)

这里把两个不同的集合重新混在一起了。

例如，一个位于注册目录内、类型不属于 `*.py` 的对象，按前一条不属于目录成员比较范围，按后一条却可能因为不在 S1 而直接成为 F01。

你需要统一三个集合的适用范围。

| 对象 | 应登记的边界 |
|---|---|
| S1 | 冻结时所选目录直属 `*.py` 文件 |
| 目录成员比较 | 与 S1 完全相同的类型及目录深度范围 |
| S2 | P1/P2 实际观察到的、路径属于保护目录范围的模块 |

对于 S2 中无法归入 S1 的对象，需要单独、明确地规定其证据与判决归属，避免借用目录成员变化这一理由。

当前文本对目录成员范围的限定已经成立，剩下的是消除后续条款对这个限定的扩大。

## 边界二：`NAME_SHADOWING` 与 entry-module 身份失败的归属

**涉及 §5.1 runtime rules、§6.3、§7 F03/F04 及 §7 末尾。**

当前存在一个可直接代入的交集：

```text
module name = eyekb_core
name ∈ S3
resolved path outside both protected scopes
module is the arm's target entry
```

按 §5.1 和 §6.3，满足 `NAME_SHADOWING`，归 F04。

按 §7 F03，该入口对象也没有满足预期绝对路径，归 F03。

§7 末尾又试图让入口模块的情况归 F03。

请明确采用以下语义：

- 观察事实可以同时满足多个已登记谓词；
- 主失败归属必须确定；
- 如果保留次级 F 编号，必须统一登记其并存规则；
- `NAME_SHADOWING` 的证据标签不得因主失败归属而消失；
- 无法取得身份的情况不得自动推断为一个已经证实的错误来源。

**R10b 的方向裁决：按目录成员的类型与深度边界、入口模块与名称遮蔽的失败归属边界分别统一。无需扩大 S3，无需新增观察点。**

由于这次没有提供上一轮评审文件全文，我无法核对我上一轮原文的物理行号。上述章节和引用句均来自你本次贴出的 v3.4 正文。

---

# 四、R11a — 同意单一判决表，但合并范围要调整

**方向正确。每个完整的观察情形必须只有一个确定的判决结果。**

不过，我不建议只合并 §6.4 与 §8。当前真正互相冲突的条款分布在六个位置。

| 位置 | 当前负责的内容 |
|---|---|
| §5.2 | controller、缺失记录、退出状态 |
| §6.1 | termination 与 P1/P2 可用性 |
| §6.3 | 身份证据类别 |
| §6.4 / §6.4.1 | 证据来源与采集时刻 |
| §7 | F 编号归属 |
| §9.4 | run verdict 与 reason code |

§8 可以继续负责比较对象关系，避免把批次比较和单次取证混入同一张表。

## 4.1 当前仍存在的四处直接冲突

### 冲突一：观察点缺失同时被分配给 F05、F10、F11

| 场景 | §6.1 | §5.2 |
|---|---|---|
| `SystemExit(0)`，P1 缺失 | F05 | F11 |
| `SystemExit(non-zero)`，P1 缺失 | F10 | F11 |
| uncaught exception，P1 缺失 | F10 | F11 |
| `os._exit()`，P1/P2 缺失 | F05 | F11 |
| SIGKILL，P1/P2 缺失 | F05 | F11 |

这里需要把进程终止事实、观察记录缺失和身份不可取得分开登记，再由唯一判决规则导出结果。

### 冲突二：F10 被过度归入 `ITEM_SET_MISMATCH`

§7 的 F10 包括：

- gate abort；
- item missing or extra；
- unexpected payload field；
- non-finite number；
- parse failure；
- output incomplete。

§9.4 却把没有 scoring exception 的 F10 统一归为 `ITEM_SET_MISMATCH`。

一份身份多重集完全正确、但含非法数值的输出，也会因此被描述为身份集合不一致。

这个归类必须收窄到真正的 item-set 比较失败。

### 冲突三：`gate_path_passed` 的时刻不一致

§6.4 表格写的是：

> captured **before** `run_path`

§6.4.1 表格写的是：

> immediately before `run_path` returns control

两者在正常执行时已经是不同事件，在 `run_path` 没有正常返回时差异更明显。

需要统一为调用发生前取得的证据，并明确每份证据能够支持的陈述范围。

### 冲突四：`sys.path` 的取证承诺超过登记时刻

§4.3 要求：

> before the annex A line and again after the insert

§6.4.1 实际登记的是：

> immediately before `run_path` and again at P1 and P2

这些时刻无法证明 annex A 语句前后的即时状态。

既然 P1/P2 已经确定且不增加检测器，处理方向就是收窄正文的取证声明，使其与已有证据时刻一致。

## 4.2 推荐的唯一判决表结构

建议以**完整证据状态为行**，将失败类别作为判决结果列。

| 列 | 内容 |
|---|---|
| 事件或条件 | 实际观察到的事实 |
| 证据来源 | controller / observer / raw output / manifest |
| 取证时刻 | 对应的已登记时刻 |
| 必要证据是否存在 | present / absent / unavailable |
| 主失败编号 | 唯一确定的主归属 |
| 可并存失败编号 | 明确列举或明确为空 |
| reason code | 与实际失败事实一致 |
| per-run verdict | `VALID_RUN` / `INVALID_RUN` |
| 允许报告的结论 | 该证据支持的最强陈述 |

我要求的唯一性可以形式化为：

```text
registered evidence state
    → deterministic set of triggered conditions
    → deterministic primary reason
    → deterministic run verdict
```

允许多个失败同时成立。这与 §7 已经采用的“所有已触发条件都保留”的原则一致。

**R11a 的方向裁决：建立唯一规范性判决表，统一 §5.2、§6.1、§6.3、§6.4、§7、§9.4 的取证和分类语义。§8 保留比较关系。不得增加检测器或资格运行。**

---

# 五、R12 — 独立提取与历史出处

你的方向正确。建议将“可复现 ≠ 可归因”具体展开为三个独立命题，避免两个不同意义的独立性再次混淆。

## 5.1 三个命题分别登记

| 命题 | 所需证据 | 能支持的结论 |
|---|---|---|
| 独立提取 | 注册输入、提取规则、提取器身份及验证记录 | expected inventory 可以独立重建 |
| 历史一致性 | 历史产物与批准字段的有界比较 | 在所比较字段范围内一致 |
| 历史出处 | 历史输入、生成程序、版本及产物之间的可核实关联 | 历史产物可以归属于相应生成条件 |

前两个命题成立时，第三个仍可能未知。

特别是当前文件 SHA-256、当前输入与历史结果吻合，以及当前能够重建相同身份集合，都不能单独证明历史产物当时使用了当前所见的那份程序和输入。

## 5.2 `exec` 提取边界仍需明确

§2 规定：

> without executing either gate

§5.6 同时规定：

> Its truth-mapping literals are taken by `exec`-ing `GATE153.py:34-117`

这两句目前存在解释空间。

即使被执行的片段只有映射字面量，执行 gate 来源的 Python 语句和静态读取 gate 来源的声明，仍需在授权语义上明确区分。

下一版需要清楚登记：

- 提取器究竟依赖哪些注册输入及声明；
- 哪些字段属于独立提取范围；
- 哪些 gate 来源的定义被使用；
- 独立性的具体含义是独立于评分结果、独立于 gate 执行，还是独立于 gate 源码；
- 当前实现与 §2 所批准的准备行为是否一致。

不能同时声称完全独立于 gate 源码，又依赖 gate 中的映射定义。

## 5.3 两个 gate 的历史交叉验证范围都要列全

GATE153 已有：

```text
study, ct, n, want, tissue
```

但在本次贴出的 §5.6 中，我没有看到 GATE82 与之对应的完整批准字段清单。

§5.3 中列出的 available fields 也不能直接等同于 approved cross-validation fields。

建议每个 gate 分别登记：

| 登记项 | 要求 |
|---|---|
| 独立身份字段 | 精确枚举 |
| 允许交叉验证的附加字段 | 精确枚举 |
| 字段独立性的依据 | 逐字段说明 |
| 历史产物标识 | 路径、SHA-256、可核实版本 |
| 历史出处状态 | 已建立、部分建立或未知 |
| 不一致处理 | 暂停冻结，保留未解决状态 |

现有 §2 关于历史产物不得补充、消歧、选择成员或覆盖独立 inventory 的规定可以原样保留。

**R12 的方向裁决：认可“可复现 ≠ 可归因”，分别登记独立提取、历史一致性和历史出处。独立提取及交叉验证的范围都要逐 gate、逐字段明确，另行消除 §2 与 §5.6 对源码执行边界的歧义。**

---

# 六、本轮发现的四个文档一致性问题

这些属于文档修订，不另开评审编号，也不要求新增测试运行。

## 6.1 编号仍未真正统一

你的中文汇报已经采用 R09a，但附件仍然大量使用：

```text
R09b
R07b
R10c
R11b
R12a
R12b
```

包括变更表标题、Scope、Still open、预注册头部、§5.4.1、§5.6、§9.1。

下一版统一使用：

```text
R07a
R09a
R10a
R10b
R11a
R12
R13
```

不要让附件和提交说明形成两套 issue ledger。

## 6.2 变更范围声明互相矛盾

本轮汇报明确表示只处理 R09a，然而变更表开头写：

> Scope: R09b in full, plus the parts of R07b, R10c, R11b, R12a and R12b ...

预注册头部也有同样的 `Closes` 声明。

请按照实际修改范围登记。未经评审的关闭状态不得预先写入正文。

## 6.3 §11 仍指向旧版本

现在列出的仍然是：

```text
PREREG_WAVE15A_v3_3.md
CHANGES_v3_2_to_v3_3.md
```

但其下方又声称：

> Both references are corrected above

这句话在 v3.4 中为假。

由于 §0 依赖 governing document 的 SHA-256，必须保证 §11 引用的版本与实际冻结对象完全一致。

## 6.4 测试结论有一处过度陈述

变更表写：

> The suite proves the construction is total, deterministic and that the five registered falsification conditions cannot be met by a legal input under the current code.

这个结论需要撤回。

28 个合成测试通过、旧代码 11 个失败、两份真实产物重复哈希一致，能够建立相应测试范围内的验证结果。它们尚不足以证明任意合法输入上的全域性质。

同理，§9.1 的：

> Two runs over the same raw file give the same hash (§9.2); that establishes a pure function

也应收窄。两次重复结果一致不能证明函数纯性。

建议统一改为：

> The registered synthetic cases passed, and repeated canonicalisation of the two inspected historical artefacts produced identical hashes. These observations establish consistency within the tested scope. They do not establish correctness, purity, totality or collision freedom over the entire admissible input domain.

另外，§5.4.1 的例子 `{A:2, B:1}` 中，`B` 的 multiplicity 是 1，所以 “no identity is unique” 应改为 “the uniqueness requirement is violated”。

---

# 七、下一版的工作范围裁决

可以直接进入 v3.5。四项一起处理，无需为 R09a 的这个剩余反例单独再提交一个版本。

| 编号 | 当前状态 | 下一版允许的修改 |
|---|---|---|
| R07a | **关闭** | 保留 |
| R09a | **部分关闭** | 仅处理 FC1 类型碰撞和对应证明 |
| R10a | **关闭** | 保留 S1/S2/S3 分离 |
| R10b | **部分关闭** | 统一两个边界 |
| R11a | **未关闭** | 唯一取证与判决规则 |
| R12 | **部分关闭** | 独立提取、历史一致性、出处及授权边界 |
| R13 | **关闭** | 保留 runtime mutation boundary |

下列设计决定继续维持：

- 四臂 A0/A1/A2/B；
- annex A 原文；
- `ON_P` 适用域；
- P1/P2 两个观察点；
- 16 次资格运行；
- 不增加检测器；
- 不改变评分规则或容差；
- 保守结果类；
- Stage I / Stage II 的分离；
- 不将资格结果提升为正式 baseline。

**本轮未批准冻结，未批准复制 gate，未批准启动 gate，未批准调用 `query_marker`，未批准评分。**

最后直接回答你要求的裁决：**R09a 尚未关闭，唯一剩余的 canonical 构造阻塞项是 FC1 的 float/string 表示碰撞。R10b、R11a、R12 的方向已确定，可以与这项修复同时进入 v3.5。**