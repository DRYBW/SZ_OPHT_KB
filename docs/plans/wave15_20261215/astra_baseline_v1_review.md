# Wave 1.5-C — 正式仓侧参考基线裁定

**裁定：批准以增量预注册方式建立正式基线。批准 8 次运行矩阵，批准 GATE153 不传 `--twin`，批准带日期、带测量条件的绝对分数主张。**

`BASELINE_DELTA_v1.md` 需要在冻结前做几处局部修订。其中有一处涉及判决器适用性，必须在第一次运行前解决。无需重开 Wave 1.5-A，无需重新设计仪器，无需修改 v3.13。

本裁定以你附上的报告、勘误、变更记录、两份 classification JSON 以及所引述的 v3.13 条文为依据。我没有独立检查磁盘上的 16 份 manifest、37 个冻结对象、v3.13 全文及判决器源码，因此涉及这些对象实际行为的部分会明确区分。

| 事项 | 裁定 |
|---|---|
| Wave 1.5-A 资格结论 | 接受现有证据支持的资格结论 |
| 前两个 `INCOMPLETE` 批次 | 接受处置方式，不复用、不追修 |
| Q1 运行矩阵 | **批准 8 次** |
| Q2 `--twin` | **批准不传，前瞻性登记** |
| Q3 注册形式 | **批准 delta，无需完整重新预注册** |
| Q4 主张边界 | **批准，保留日期及完整条件限定** |
| v3.13 | 保持字节不变 |
| `BASELINE_DELTA_v1.md` 原稿 | 有条件批准，按下文修订后冻结 |
| 正式仓侧基线 | **仍不存在** |
| Wave 2 | **继续等待** |

---

## 一、先结清 Wave 1.5-A 的资格问题

这一次的结果足以回答 Wave 1 最初提出的仪器问题。

两份 classification JSON 都明确给出了相同的判决结构。

| 比较 | GATE153 | GATE82 |
|---|---|---|
| 每臂两次重复 | 相同 | 相同 |
| A0 ≡ A1 | 成立 | 成立 |
| A1 ≡ A2 | 成立 | 成立 |
| A0 ≡ A2 | 成立 | 成立 |
| A2 ≡ B | 不成立 | 不成立 |
| Stage II | B4 | B4 |

其中尤其重要的是，A0 ≡ A1 ≡ A2 与 A2 ≠ B 在同一个冻结配置下同时成立。

这支持以下资格结论。

> 在已经执行并记录的 `ON_P` 条件、门文件、评分输入及调用方式下，annex A 参数化没有改变指向相同线上目标时的 canonical 输出。通过该参数化路径切换 core root，两个门均观察到了 canonical 输出差异。

这已经足够让该仪器承担下一步正式测量。

我也接受前两个失败批次的处置。

- **fact 13 修复**有明确的规范依据。冻结条文写的是 P1↔P2，修复后的对称差符合该条文。四个补充用例也覆盖了原实现没有区分的情况。
- **控制器修复**恢复了 observer 正确获取目标侧身份的能力。拒绝发生在正式运行业务被接受之前，保留拒绝记录具有审计价值。
- 两个批次均完整保留，未复用其中任何一次运行，即使第二批存在八次本来有效的运行。

这些事实支持将二者归为实现层面的合规修复。没有必要因为它们再次启动资格运行。

但这个接受范围严格止于已经验证的条件。`E-RUN-1` 仍然需要在正式基线登记中解决。

---

# 二、Q1 — 批准 8 次运行

**保留 §2 的矩阵，不缩减。**

| 目标 | GATE153 | GATE82 | 合计 |
|---|---:|---:|---:|
| repository core | 2 | 2 | 4 |
| serving core | 2 | 2 | 4 |
| 合计 | 4 | 4 | **8** |

统一使用已经通过资格验证的 annex A 参数化门文件。

不重跑 A0、A1。

### 1. §12 本身是否强制要求 8 次？

依据引述的 §12，不能推出这个结论。

> Qualification output is not promoted to the formal repository-side baseline. A separate baseline run under the approved instrument is required.

它明确要求单独建立仓侧正式基线。仅从这句话看，如果测量目标只要求仓侧绝对分数，四次新的仓侧运行原则上可以满足这一目的，前提是其他继承条款允许。

但你的登记还要提供一个同期、同条件的线上侧参考。

在这个目标下，8 次是合适的最小矩阵。

### 2. 为什么不使用现存的线上资格运行作为 comparator？

§12 的字面禁令针对仓侧正式基线。没有必要把它扩大解释为禁止在任何场合引用线上资格结果。

因此，以下用法依然合法。

> 资格阶段曾在相同的已记录调用条件下观察到某线上侧结果。

但正式基线报告如果使用新仓侧运行和旧线上资格运行构成配对，就会混合两个批次的证据。

这样无法直接支持以下更有用的陈述。

> 在本次正式基线批次中，两个目标侧分别产生了各自的输出。

既然现有线上结果全部来自资格阶段，就没有必要为了节省四次运行引入这个限制。

§4 的严格不复用条款保留。它是本次 delta 主动登记的证据隔离规则，比 §12 的最低字面要求更严格，这完全可以接受。

### 3. 两侧结果的身份需要分开

建议在 §2 表后补一句。

> The repository-side runs establish the formal reference baseline. The serving-side runs establish a contemporaneous, same-condition comparator for this baseline batch. They do not replace any historical serving-side regression baseline.

由此得到三个明确的对象。

| 对象 | 身份 |
|---|---|
| 新仓侧测量 | 正式仓侧参考基线 |
| 新线上侧测量 | 本批次同期对照 |
| 历史线上侧回归基线 | 独立保留的历史对象 |

这三个对象之间不发生自动替换。

---

# 三、Q2 — 批准在 delta 中固定 `--twin` 不传

这是本轮裁定里最重要的测量语义问题。

**允许在这里解决 E-RUN-1。无需等待一份全面修正后的 v3.13。**

具体登记如下。

| 项目 | 正式基线条件 |
|---|---|
| 运行模式 | `ON_P` |
| GATE153 `--twin` | **不得传入** |
| GATE153 实际分支 | `twin: false` |
| GATE82 | 保持与 R3 相同的已验证调用方式 |
| 两侧分支 | 相同 |
| 两次重复分支 | 相同 |
| 资格阶段的既有结果 | 不作为数值接受条件 |

不过，我批准这个选择的理由需要比 §3 原稿更精确。

## 3.1 v3.13 的遗漏产生了什么后果？

它留下了调用条件的欠确定性。

`ON_P` 只固定了相应的环境开关状态。仅凭 `ON_P` 这个名称，无法唯一确定 GATE153 的 CLI 分支。

因此，目前有三种不同强度的陈述。

| 陈述 | 裁定 |
|---|---|
| R3 实际执行了 `twin: false` 并观察到相应结果 | 可以成立 |
| 在明确登记 `twin: false` 后，未来正式运行的分数可以归属于该条件 | 可以成立 |
| v3.13 原本已经唯一规定所有 `ON_P` 测量必须使用 `twin: false` | 不成立 |

遗漏没有使全部既有绝对分数失去事实归属。它限制了这些分数能够归属到多宽的条件集合。

已有运行的实际调用记录仍然有证据价值。

正式基线尚未运行，因此完全可以在首次运行前将这个自由度固定下来。

## 3.2 为什么批准 false？

有三个相互独立的依据。

1. 它延续了 R3 实际通过资格验证的调用分支。
2. 它采用门文件随附的无开关调用形式。
3. 它与 §5.6 冻结映射件记录的 `twin_applied = false` 一致。

其中第一项对本次裁定尤其重要。

你现在要做的是在已经批准的仪器条件下取得正式测量。继续使用实际通过验证的分支，能够减少从资格运行到正式运行之间的变化。

不过，§5.6 的证据不能被过度解释。

除非已经检查过两个参数的执行语义，映射提取阶段的 `twin_applied = false` 本身尚不足以证明，评分阶段的 `--twin` 必须取 false。两者可能作用于不同处理环节。

这里允许把映射记录作为一致性依据，不应把它写成已经证明的逻辑必然性。

## 3.3 必须删除 §3 里的两个过强推论

原文第一处。

> `topn` and `twin` are excluded from the canonical payload (§5.3), so this choice affects no comparison this document makes; it affects only the absolute number

这个推论不成立。

从 canonical payload 排除配置字段，只能说明配置字段本身不参与 canonical 判等。

配置仍然可能通过计算过程改变参与判等的字段。

```text
--twin
   ↓
gate computation
   ↓
pred / ok / top3
   ↓
canonical payload
   ↓
canonical SHA-256
```

所以，`twin` 未直接进入 canonical payload，完全不意味着它不会改变 canonical payload。

原文第二处。

> The serving-side runs use the same argv, so any residual doubt about the branch cannot produce a side-versus-side difference.

这也需要收窄。

同一分支能够排除一种直接的配置不对称，即一侧传入 `--twin`、另一侧不传。

但它无法排除分支与 core root 之间的交互作用。

设两个目标侧的输出为：

\[
Y_R(t),\qquad Y_S(t)
\]

本次测量固定 \(t=0\)，观察：

\[
Y_R(0),\qquad Y_S(0)
\]

它不建立：

\[
Y_R(0)-Y_S(0)=Y_R(1)-Y_S(1)
\]

甚至不能保证两个分支下的判等关系相同。

你无需为此额外增加 `twin: true` 运行。只需要把主张限定在已登记分支即可。

## 3.4 推荐直接替换 §3

下面这段可以直接进入冻结前版本。

```markdown
## 3. Invocation — prospective resolution of E-RUN-1

The governing text fixes ON_P and the registered input/output
arguments. It does not uniquely determine whether GATE153 is
invoked with --twin.

For this baseline batch, GATE153 shall be invoked without
--twin, on both target sides and in both repetitions.
The effective gate branch is twin: false.

This choice preserves the invocation branch exercised by the
successful WAVE15A_R3 qualification batch, uses the shipped
no-switch invocation, and is consistent with the frozen
mapping records in §5.6 (twin_applied = false).

The choice is made prospectively for the baseline batch.
It does not retroactively amend the qualification
preregistration or determine the interpretation of historical
scores.

The gate scoring arguments shall be identical across target
sides and repetitions, apart from the registered target
selection and run-specific input/output bookkeeping.

Although twin and topn are excluded as fields from the
canonical payload, invocation choices may affect the computed
fields included in that payload.

All baseline measurements and comparisons are therefore
conditional on the registered invocation. No invariance across
twin branches is claimed.

No qualification score or historical score is an expected
value or acceptance condition for this batch.
```

另在调用模板中明确区分以下三件事。

- observer 的 `--core-root` 选项，位于 `--` 分隔符之前。
- annex A 使用的 `EYEKB_GATE_CORE_ROOT` 目标传递机制。
- GATE153 自己的 CLI 参数，其中不包含 `--twin`。

§2 当前的 “`EYEKB_GATE_CORE_ROOT` passed as an option” 容易把前两件事情混写。按 R3 已验证的真实调用链写清即可，不改变实现。

---

# 四、Q3 — 批准增量注册，但有一处必须解决的判决器适用性问题

## 4.1 delta 的形式成立

这里应区分三个不同对象。

| 对象 | 本次处理 |
|---|---|
| 已冻结的资格条件 | 不追溯修改 |
| 已取得的资格结论 | 保持原判决 |
| 尚未执行的正式基线测量 | 通过 delta 前瞻性登记 |

§9.4 所涉及的“不得改变资格条件”，根据你提供的材料，是为了约束失败资格批次在相同注册下启动替代批次的条件。

Wave 1.5-C 具有独立的测量目的，且已经有 §12 对独立运行的要求。

因此，下列事项本身没有越线。

- 新建正式基线批次。
- 使用已经资格验证过的 A2/B 测量路径。
- 不再检查 A0/A1 已回答的资格问题。
- 将 R3 实际执行的 `--twin` 分支固定为未来条件。
- 登记正式结果可以支持的主张。
- 禁止资格结果进入正式基线。

无需把原有几十页条文重新抄成一份完整预注册。

但你现在的 §1 有一个比 `--twin` 更实际的问题。

## 4.2 四臂判决器是否接受两臂矩阵？

**这是本次唯一需要在执行层面确认的实质性问题。**

你同时提出了以下三个条件。

1. `decide.py` 保持原身份。
2. §4–§9 的接受规则及判决程序全部不变。
3. 每个门只提供 A2、B 两臂，共四次运行。

根据现有报告，资格运行的 Stage I 是每门八次，Stage II 还会检查以下关系。

```text
A0 vs A1
A1 vs A2
A0 vs A2
A2 vs B
```

而正式矩阵只会产生最后一组目标侧比较所需的运行。

如果现有 `decide.py` 要求四臂齐全，那么一个完全成功的正式基线批次，在资格判决器看来仍可能是 `INCOMPLETE`。

这件事不能通过“资格问题已经回答”来自动解决。判决器实际接受的输入结构必须与登记范围一致。

根据附件，我目前只能确认四臂判决器的既有输出，无法确认它是否已经支持独立的 baseline 判决范围。

因此给出明确的分支裁定。

### 情形 A：现有判决器已经支持该两臂范围

直接保留其身份与既有规则。

在 delta 中引用对应入口或适用条文即可。

**批准 8 次，无需其他变更。**

### 情形 B：现有判决器只接受完整四臂资格矩阵

仍然可以保留 8 次，但必须准确描述正式基线采用的接受范围。

可以在 delta 中明确登记正式基线的独立报告条件，继承现有的单次有效性规则、canonical 判等规则和重复一致性规则。

该动作不修改既有资格判决器，也不重新定义资格 Stage I/II。

此时 §1 不应再声称正式两臂批次完整执行了原四臂判决程序。

尤其禁止以下替代办法。

- 用 R3 的 A0/A1 填补新批次的缺臂。
- 根据已有相等关系伪造本批 A0/A1 的 payload。
- 把缺失的资格臂直接记录为通过。
- 为了接受基线批次而静默跳过原判决器要求的检查。
- 把两臂判决包装成一次新的资格 B4。

如果 v3.13 全文另外明确要求正式基线也必须通过完整四臂判决，那么该上位要求优先，8 次矩阵就不能在“完全继承”的名义下执行。这一点不能仅凭目前提供的 §12 引文确定。

## 4.3 建议修改 §1 的继承措辞

建议用以下文字避免两种测量目的之间的混淆。

```markdown
The qualification verdict of WAVE15A_R3 remains the governing
evidence of instrument qualification.

The formal baseline batch inherits the registered measurement
instrument, run-level validity conditions, observation points,
identity requirements, canonicalisation, equality definitions,
integrity checks and sealing obligations without modification.

The baseline matrix is defined in §2 of this document.

Qualification-only arm comparisons are not reasserted as
observations of the baseline batch. No missing qualification
arm is inferred, substituted or populated with prior output.

The applicability of the registered decision procedure to the
baseline matrix shall be stated explicitly before execution.
No qualification verdict shall be manufactured from a partial
qualification matrix.
```

在最终冻结版本中，将最后一段落实为实际确定的适用范围。不要把待确认问题留给运行后的报告解决。

这里需要修改的是继承声明的准确性。没有理由据此推倒整个资格注册体系。

---

# 五、Q4 — 批准带日期的绝对分数主张

**保留日期。我认为日期是正式参考基线的重要组成部分。**

正式基线必须能够回答以下问题。

> 在某个已记录的时间点，使用一组可识别、可复核的测量条件，仓侧实际产生了什么结果？

只要这个句子的条件和证据能够闭合，它就是合法的描述性测量主张。

你提出的 §5 在原则上成立。

建议将正式报告的允许句式固定为：

> Under the registered Wave 1.5-C conditions, during the recorded execution interval, using interpreter `<identity>`, gate `<identity>`, core root `<path>`, scoring inputs `<identities>` and invocation `<registered invocation>`, the repository-side target produced `<n correct>/<total>` on `<gate>`. Both valid repetitions produced canonical payload SHA-256 `<hash>`.

线上侧可以使用相同句式，并明确标为本批次 comparator。

这里有三项小的精度修订。

### 5.1 日期取实际执行日期

使用 launch/exit 事件记录对应的执行日期及时间区间，保留时区。

如果跨日，就按实际执行区间表述。

不得用注册日期、资格完成日期或者报告撰写日期代替。

### 5.2 core root 路径需要和已记录的对象身份一起解释

`/home/ubuntu/EYEKB_REPO/mcp_server` 是位置标识。该路径中的内容未来可能变化。

因此，正式结果应当能够通过既有 manifest 和保护对象记录追溯到测量时的对象身份。

不需要为此新增观察点或扩大 S1/S2/S3 范围，也不能把受保护对象的覆盖范围外推成整个仓库的完整身份证明。

### 5.3 允许绝对分数，同时保留因果边界

本次正式基线可以合法支持：

| 主张 | 是否允许 |
|---|---|
| 仓侧在已登记条件下得到 X/Y | 允许 |
| 线上侧在本批相同条件下得到 U/V | 允许 |
| 同一目标侧的两次有效重复 canonical 相同 | 允许 |
| 本批两侧 canonical 输出存在差异或相同 | 按实际证据允许 |
| 本批两侧正确数相差 N | 按实际证据允许 |
| 仓侧具备条件外的一般准确率 X/Y | 不允许 |
| 差异由知识库造成 | 不允许 |
| 差异由某一个 Python 文件造成 | 不允许 |
| 两侧功能等价 | 不允许 |
| 历史线上回归基线已被替换 | 不允许 |
| Wave 2 自动获准启动 | 不允许 |

另外，§5 中历史分数的表达应当拆开。

附件实际涉及三个不同来源的线上分数。

| 数值 | 来源 |
|---|---|
| 139/153 | §5.7 历史产物，`twin: true` |
| 143/153 | 另行引用的历史 regression baseline |
| 142/153 | R3 资格批次，`twin: false` |

不要把前两者写成同一个历史对象。

建议统一改成：

> No claim is made that the serving-side comparator reproduces or supersedes either the historical §5.7 artefact or the separately cited historical regression baseline.

这也避免在本次正式基线中承担解释历史两个分数为何不同的额外任务。

---

# 六、§6 重复一致性条款需要两处收紧

两次重复的要求批准。

但以下理由建议删除。

> a single run cannot distinguish the core from the machine.

两次在同一机器上的独立进程运行，同样无法分离机器效应和 core 效应。

它们支持的是在规定条件下观察进程间重复一致性。

建议改成：

> Two independent process executions are required for each (side, gate) cell to test observed repeatability under the registered execution conditions.

还有一个接受边界必须写清。

**正式基线的发布不能仅以两次 canonical 相同为充分条件。**

两个运行可能以相同方式失败，也可能在违反受保护模块条件的情况下得到相同输出。

因此，重复判等必须建立在运行有效性已经成立的基础上。

建议 §6 采用以下内容，并与前述判决器适用范围保持一致。

```markdown
## 6. Validity and reproducibility

All eight registered process runs must be present and satisfy
the inherited run-level validity and integrity requirements.

Only valid runs are eligible for repetition comparison.

For every (side, gate) cell, the two repetitions must produce
identical canonical payloads under the inherited equality rule.

If required runs are missing or invalid, the applicable
inherited failure and recovery provisions govern. No formal
baseline is published from that batch.

If the valid repetitions of any cell disagree, the baseline
batch is recorded as NON_REPRODUCIBLE and no formal baseline
number is published. §10 applies as applicable.

The scores and canonical payloads observed in qualification
are not acceptance targets.

Equality or inequality between the repository-side and
serving-side outputs is not, by itself, an acceptance
condition for the formal baseline.
```

最后一句非常重要。

正式基线测量存在以下完全合法的可能性。

- 两侧得分与 R3 相同。
- 两侧得分与 R3 不同。
- 两侧之间的差距缩小或扩大。
- 两侧在本批出现完全相同的 canonical 输出。

只要所有适用的有效性和重复性条件成立，结果本身就应被如实记录。出现与资格阶段意外不同的现象可以触发调查和解释边界审查，但不能仅以数值偏离资格结果为由废弃一个合规批次。

---

# 七、冻结前修改清单

建议将修订版本命名为 `BASELINE_DELTA_v1_1.md`。这是便于区分审阅稿的命名建议，不具有额外的治理含义。

| 编号 | 位置 | 修改 | 必要性 |
|---|---|---|---|
| D01 | §1 | 明确资格判决器对两臂正式矩阵的适用范围 | **必须** |
| D02 | §2 | 明确仓侧 baseline 与线上 comparator 的不同身份 | 应修改 |
| D03 | §2 | 准确区分 observer 选项、core root 传递和 gate CLI | 应修改 |
| D04 | §3 | 前瞻性固定 `--twin` 不传 | **必须** |
| D05 | §3 | 删除 canonical 排除字段即不影响比较的推论 | **必须** |
| D06 | §3 | 删除相同 argv 即排除分支交互影响的推论 | **必须** |
| D07 | §5 | 区分 139 与 143 两个历史对象 | 应修改 |
| D08 | §5 | 保留实际执行日期、条件及身份限定 | 批准原意 |
| D09 | §6 | 明确先判运行有效性，再判重复一致性 | **必须** |
| D10 | §6 | 不以 R3 数值或两侧是否存在差异作为接受条件 | **必须** |
| D11 | §6 | 删除两次重复能够区分机器效应的过强理由 | 应修改 |
| D12 | §8 | 冻结最终 delta，使用完整 SHA-256 绑定 manifest | 批准原意 |

没有要求新增以下任何对象。

- fact
- failure code
- observation point
- canonical column
- qualification arm
- 相似度阈值
- 新的评分指标
- `twin: true` 对照实验
- 新的资格批次

所有修订都限定在正式基线的登记、已有程序的适用范围以及结果主张上。

---

# 八、最终执行授权边界

本轮的裁定可以归档为以下记录。它表达的是我对测量方案的裁定，不代替你们实际的文件冻结与执行授权记录。

```text
ADJUDICATION
Wave 1.5-C — Formal Repository-Side Reference Baseline

Qualification evidence:
    WAVE15A_R3
    GATE153: VALID_DIFFERENCE_OBSERVED
    GATE82:  VALID_DIFFERENCE_OBSERVED

Governing qualification document:
    PREREG_WAVE15A_v3_13.md
    SHA-256: 45494672… (unchanged)

Registration form:
    DELTA APPROVED

Execution matrix:
    APPROVED
    2 target sides
    2 gates
    2 independent repetitions
    8 fresh processes

Invocation:
    ON_P
    GATE153 --twin omitted
    Effective twin branch: false
    Same registered scoring invocation across target sides

Qualification output reuse:
    PROHIBITED within the formal baseline matrix,
    repetitions and contemporaneous comparator

Claim scope:
    DATED, CONDITION-BOUND DESCRIPTIVE MEASUREMENT

Qualification re-opening:
    NOT REQUIRED

Full qualification re-registration:
    NOT REQUIRED

Outstanding pre-execution condition:
    Resolve and document applicability of the inherited
    decision procedure to the two-arm baseline matrix.
    Incorporate the adjudicated registration corrections.
    Freeze the final delta before the first launch.

Formal repository baseline:
    NOT YET ESTABLISHED

Wave 2:
    NOT RELEASED
```

**我的最终判断是，Wave 1.5-A 已经完成它应当承担的资格任务。现在可以进入 Wave 1.5-C 的正式基线登记。**

你目前保持的零次基线运行状态非常有价值，因为 `--twin` 的选择、正式接受范围和主张边界都还能够在观察正式结果之前得到确定。

解决四臂判决器对两臂矩阵的适用性，落实上述文字修订，冻结 delta，然后按批准的 8 次矩阵执行。无需再扩大实验设计。

在那八次新的运行完成并满足登记条件之前，仓侧正式参考基线继续保持为空。R3 中已经观察到的两个仓侧分数继续留在资格证据的位置上。