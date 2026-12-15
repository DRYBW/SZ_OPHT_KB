## 可执行结论

**有条件批准。**

批准范围：

- 四臂、16 次 qualifying runs、annex A、`ON_P`、保守结果类、两点快照方向、删除 `occurrence_index` 循环后备、C07 收窄为 per-item supporting evidence —— **不重开、不新增臂、不新增 run**。
- 允许继续做静态核验、只读核验评分输入身份/重数、准备 observer / extractor / canonicaliser。
- 允许在 v3.1 修完下列 C1–C5 后，直接冻结并执行；若 v3.1 只修这些条件且不改变设计，无需再回审。

不批准范围：

- **不得把当前 v3 直接作为冻结版执行。**
- 在完成 C1–C5 前，不得复制 gate、不得写 `FROZEN_INPUTS.json`、不得执行任何 qualifying run。
- `sys.meta_path` 记录器**不采纳为本轮资格判定机制**；只能作为另立身份的 diagnostic，不能改变 16 次 qualifying runs 的判定。

---

## 一、R01–R06 逐条裁定

### R01 — A1 不测 annex A fallback

| 项 | 内容 |
|---|---|
| 裁定 | **落实。** |
| 依据 | v3 §4.2 明确 A1 只测 copy fidelity；§4.3 明确 A0/A1 不读 `EYEKB_GATE_CORE_ROOT`；§14.6 将 annex A fallback default 列为未测属性。 |
| 代价 | 本轮不证明 annex A 在变量未设时仍复现原件行为；因此不能声称 annex A 向后兼容。 |
| 反证条件 | 如果 v3.1 或后续文本仍有任何地方声称 A1 测 fallback、或声称 annex A 参数化向后兼容，则 R01 重新失败。 |

你这条改对了。A1 执行 shipped line，确实不可能测 annex A fallback。

---

### R02 — protected-module reference、观察边界、observer influence

| 项 | 内容 |
|---|---|
| 裁定 | **基本落实，但有残留文本风险。** |
| 依据 | v3 §5.1 冻结 protected module set 与 pre-frozen/runtime-actual；§6.1 改为 P1/P2 两点；§6.2 采用 ruling R02-B 并限定“registered observation scope”；§6.3 删除 A0→A1 界定 observer influence；§6.4 改为 evidence source and verification method；§3 区分 configured data 与 actually read data。 |
| 代价 | 只能支持弱结论：在 P1/P2 观察点未发现 mixed loading / wrong target / fallback evidence；不能支持“任意瞬间无 transient mixed loading”。observer effect 仍为 unquantified。 |
| 反证条件 | 如果 §6.1 仍保留“every module imported earlier is present at P1”这种过强表述，或 §6.2 仍让读者误以为三点快照仍成立，或 A0/A1 被重新解释为 observer influence bound，则 R02 未完全落实。 |

C05.2 你改对了：gate 顶层执行评分时，“import 完成后、评分前”确实不存在。两点快照是诚实的。

---

### R03 — canonical payload closed

| 项 | 内容 |
|---|---|
| 裁定 | **基本落实，但未完全闭合。** |
| 依据 | v3 §9.1 把 identity 放入 hashed content；区分 GATE153 / GATE82 两个 schema；aggregate 在 per-item 后比较；`purity` 改 `repr(float(x))`；`top3` 不跨 gate 归一。 |
| 代价 | 当前 §9.1 仍不足以让 canonicaliser 无歧义实现：top-level payload schema、未列字段处理、identity 排序键、`occurrence_index` 残留、数值/NaN/非 JSON primitive 规则还不够闭合。 |
| 反证条件 | 如果 v3.1 不补齐 top-level allowlist、identity serialization、sort key、tie-breaker、unexpected field 规则，则 R03 仍不能算 closed。 |

你这条方向对，但“closed”还差最后一段。

---

### R04 — comparison level renamed, C07 claim narrowed

| 项 | 内容 |
|---|---|
| 裁定 | **落实。** |
| 依据 | v3 §5.3 明确 per-item output 可得，但 per-item output 不等于 per-item score；§9.3 第 4 层改名为 per-item supporting evidence；`top3` 第二元素不同量纲不被强行统一。 |
| 代价 | 不能把 GATE153 / GATE82 的 `top3` 解释为同一分数体系；只能做同 gate 内的逐项证据比较。 |
| 反证条件 | 如果后续报告把 per-item supporting evidence 写成 per-item score，或跨 gate 对齐 `top3` 分数含义，则 R04 重新失败。 |

你这条改对了。

---

### R05 — per-run verdict separated from per-batch classification

| 项 | 内容 |
|---|---|
| 裁定 | **未完全落实。** |
| 依据 | v3 §9.4 先写 per-run verdict 与 per-batch class；但 batch class 第 1 条写 “any arm lacks two valid runs → `NON_REPRODUCIBLE`”，同节后面又写 “`INVALID_RUN` in any required run prevents a batch class from being issued at all — the batch is reported as `INCOMPLETE`”。这两句冲突。 |
| 代价 | 如果按现文执行，同一个失败可能被分类为 `NON_REPRODUCIBLE`，也可能被分类为 `INCOMPLETE`。这会直接影响 §0 / §10 的最终性、是否允许新 batch、是否算 harness failure。 |
| 反证条件 | 如果 v3.1 给出唯一决策树，明确 `NON_REPRODUCIBLE` 只用于何种情况，`INCOMPLETE` 用于何种情况，`HARNESS_QUALIFICATION_FAILED` 用于何种情况，则 R05 可关闭。 |

你这条写了，但没做到。这是 v3 最硬的残留问题。

---

### R06 — nineteen textual inconsistencies

| 项 | 内容 |
|---|---|
| 裁定 | **部分落实。** |
| 依据 | 多数 R06 项已修：§4.2、§4.3、§5.1 multiset、§5.2 per-run verdict、§6.3、§6.4、§8 title、§9.3 level 4、§9.4 pairs、§11 storage model。 |
| 代价 | 仍有文本残留：§9.1 仍写 `occurrence_index` where applicable，而 §14.3 已删除该后备；§6.1 “every module imported earlier is present at P1” 过强；变更表称 §3 `genes` 引 §5.3，但 §3 原文未见 `genes`。 |
| 反证条件 | 如果 v3.1 不清理这些残留，R06 不能算完全落实。 |

你 R06 大方向做了，但还有几处会误导执行。

---

## 二、v3 新引入 / 残留问题

### N1 — §9.4 分类冲突：`NON_REPRODUCIBLE` 与 `INCOMPLETE` 打架

| 项 | 内容 |
|---|---|
| 裁定 | **阻断性问题。** |
| 依据 | §9.4 batch class 表第 1 行：any arm lacks two valid runs → `NON_REPRODUCIBLE`。§9.4 后文：`INVALID_RUN` in any required run prevents batch class → `INCOMPLETE`。但 §9.4 per-run 表又把所有 F01–F05、F08、F10、F11、F12 都归为 `INVALID_RUN`。 |
| 代价 | 执行时无法唯一判定 batch class。尤其 F01 unauthorized modification、F03 wrong target、F05 evidence missing、F10 process died before P1，到底算 `NON_REPRODUCIBLE`、`INCOMPLETE`，还是 `HARNESS_QUALIFICATION_FAILED`，现文不一致。 |
| 反证条件 | 如果 v3.1 重写为唯一优先级，并且不再把 missing/invalid run 同时定义为 `NON_REPRODUCIBLE` 和 `INCOMPLETE`，则可关闭。 |

这是 R05 没完全落实的核心原因。

---

### N2 — canonical payload 仍未完全闭合

| 项 | 内容 |
|---|---|
| 裁定 | **阻断性问题。** |
| 依据 | §5.3 列出 GATE153 payload 有 `topn`, `twin`, `by_src`, `by_study`；GATE82 payload 有 `mode`, `collapse`, `sets`, `acc`。但 §9.1 只明确 rows schema 和 selected aggregate：GATE153 `total/correct/acc`，GATE82 `total/n`。未说明其他 aggregate 是否进入 canonical payload、如何排序、如何处理 unexpected fields。 |
| 代价 | canonicaliser 无法唯一实现。不同实现可能把 `by_study`、`sets`、`topn`、`twin` 纳入或排除，导致同一 raw output 产生不同 SHA-256。 |
| 反证条件 | 如果 v3.1 给出完整 top-level allowlist / exclude list / unexpected field rule，并明确所有 nested 结构如何 canonicalise，则可关闭。 |

你说 R03 closed，但现在还不能叫 closed。

---

### N3 — identity 排序与 `occurrence_index` 残留

| 项 | 内容 |
|---|---|
| 裁定 | **阻断性问题。** |
| 依据 | §14.3 已删除 `occurrence_index` 后备，改为 key 不唯一则停止冻结。但 §9.1 仍写 identity “including `occurrence_index` where applicable”。同时 §9.1 只说 rows sorted by identity “string form”，未定义 identity 的 canonical string form。 |
| 代价 | 如果 identity 是 tuple/list/dict，`string form` 可能不唯一；如果 `occurrence_index` 不再存在，文本仍保留会误导实现者。 |
| 反证条件 | 如果 v3.1 删除或明确“v3 永不使用 occurrence_index”，并定义 identity serialization 与 sort key，则可关闭。 |

你删后备是对的，但 §9.1 没删干净。

---

### N4 — §6.1 两点快照边界表述过强，且缺 observer baseline

| 项 | 内容 |
|---|---|
| 裁定 | **必须修。** |
| 依据 | §6.1 说 “every module imported earlier is present at P1”，但同一句又承认 imported and then replaced/removed before P1 不能被 P1 identity 区分。若模块被移除，它不会 present。该句过强。另 §6.4 在 P1/P2 scan protected modules，但没有 pre-runpy baseline，无法区分 observer 自身/`sitecustomize`/`PYTHONPATH` 预加载与 gate 加载。 |
| 代价 | 可能误判：observer 或环境提前加载 protected module，会让 P1 出现 `OTHER_SIDE_OBSERVED` 或 `SAME_SIDE_SET_CHANGED`；也可能让读者误以为 P1 能看到所有历史 import。 |
| 反证条件 | 如果 v3.1 改成“modules imported earlier and still present in `sys.modules` at P1 are visible”，并加入 pre-runpy `sys.modules` / `sys.path` / environment baseline，且要求 observer 不得预加载 protected modules，则可关闭。 |

你 C05.2 改对了，但这句话要再收口。

---

### N5 — A1 copy fidelity 仍可能被文件位置 / `__file__` 副作用破坏

| 项 | 内容 |
|---|---|
| 裁定 | **必须补静态核验或补控制。** |
| 依据 | §4.2 说 A1 是 byte-identical copy，in-place original vs copy，同 target、同条件。但 A1 位于 `dist/gates/`，原件位于 `/mnt/D/EyeKB/plans/panel_ops_20261203/`。如果 gate 使用 `__file__`、script directory、相对输入路径、相对输出路径、相对日志路径、`sys.argv[0]`、`__name__` 或 subprocess/threading，A0 vs A1 的差异可能不是 copy fidelity，而是路径副作用。 |
| 代价 | F06 可能误报。若 gate 写固定输出文件，A0/A1 还可能互相覆盖，破坏 §11 evidence chain。 |
| 反证条件 | 如果 v3.1 静态核验并记录：gate 不依赖 `__file__` / script dir 影响评分或输出；或 copy 放在同目录且非覆盖命名；或 observer 对输入/输出路径做注册化隔离；且确认无 subprocess 导致 protected module 在观察进程外加载，则可关闭。 |

这是 v3 新暴露出的执行风险。

---

### N6 — 环境控制不足：`PYTHONPATH`、`PYTHONHASHSEED`、unset vs empty、cwd、sitecustomize

| 项 | 内容 |
|---|---|
| 裁定 | **必须修。** |
| 依据 | §4.3 只说清空 `EYEKB_*`，未说 `PYTHONPATH`、`PYTHONHOME`、`PYTHONHASHSEED`、`PATH`、`sitecustomize`、`usercustomize`、cwd 内容。§5.1 randomness 只 grep `random` / `np.random`，但 Python hash randomization 可影响 set iteration；若 gate 输出含 `sets` 或内部用 set 生成 top-k，可能非确定。§4.3 也未区分 `EYEKB_GATE_CORE_ROOT` unset 与 empty string。 |
| 代价 | 可能导致 mixed loading、非确定性、fallback 路径歧义、或 protected module 从非预期路径加载。 |
| 反证条件 | 如果 v3.1 明确 unset vs empty；记录并规范化 `PYTHONPATH` / `PYTHONHOME` / `PYTHONHASHSEED` / `sys.path` / cwd；要求 baseline 无 protected modules；并对 scoring input / named dbs 做 pre/post hash，则可关闭。 |

这不影响设计骨架，但影响资格判定可信度。

---

## 三、§14.5 裁定：两点快照 vs `sys.meta_path` 记录器

### 裁定

**选两点快照 P1/P2。不采纳 `sys.meta_path` 记录器作为本轮 qualification 机制。**

### 依据

- v3 §6.1 已正确承认：gate 顶层执行评分，所以不存在“import 后、评分前”的 P0。
- v3 §1 已把结论限定为：within registered observation scope, no evidence of mixed loading / wrong target / fallback。
- P1/P2 足以支持这个弱结论。
- `sys.meta_path` 记录器能抓 transient/replaced imports，但它把 observer 插入 import machinery，本身引入新的观察者效应、新的失败模式、新的冻结对象、新的证据解释规则。
- 当前 v3 已经承认 observer effect unquantified。再引入 meta_path 会让“instrument qualification”本身变成需要被 qualification 的对象。

### 代价

选择 P1/P2 后，本轮不能声称：

- 没有 transient mixed loading；
- 没有 import 后被替换/移除；
- 没有所有 implicit fallback；
- observer 对 import 机制无影响。

只能声称：在 P1/P2 两个注册观察点，未发现 protected module identity 异常或目标错误。

### 反证条件

如果未来你要支持更强句子，例如“任意瞬间无 mixed loading”，则必须另立 preregistration，把 `sys.meta_path` recorder 作为正式观察机制，并重新定义：

- recorder 安装位置；
- recorder 自身身份；
- recorder 对 import 行为的影响；
- recorder 失败时的 F 类；
- 是否仍算 16 次 qualifying runs，还是另设 diagnostic runs。

本轮不批准 meta_path 进入 16 次 qualifying runs。

---

## 四、剩余条件：v3.1 必改

### C1 — 重写 §9.4 batch classification 决策树

| 项 | 内容 |
|---|---|
| 裁定 | **必改，阻断执行。** |
| 依据 | §9.4 现文把 “any arm lacks two valid runs” 归为 `NON_REPRODUCIBLE`，又把 `INVALID_RUN` 导致 batch `INCOMPLETE`。二者冲突。 |
| 代价 | 不改则最终 batch class 不可唯一判定，且可能把 harness integrity failure 误写成 non-reproducibility，或把 missing evidence 误写成 final `NON_REPRODUCIBLE`。 |
| 反证条件 | v3.1 给出唯一优先级。建议至少区分：`INCOMPLETE` = required run missing / invalid / evidence missing；`NON_REPRODUCIBLE` = 每臂均有两个 valid runs 但同臂 canonical payload 不等；`HARNESS_QUALIFICATION_FAILED` = valid runs 下 F06/F07 失败，或你明确指定某些 F01/F02/F03/F08/F11/F12 直接归此类。所有 `INCOMPLETE` 的后续处理也要写清。 |

---

### C2 — 闭合 canonical payload 全 schema、排序、identity serialization、unexpected field 规则

| 项 | 内容 |
|---|---|
| 裁定 | **必改，阻断执行。** |
| 依据 | §9.1 只给 rows schema 和 selected aggregates；§5.3 还有其他 aggregate fields；§14.3 删除 `occurrence_index` 后备但 §9.1 仍保留 `where applicable`。 |
| 代价 | canonical SHA-256 不可唯一实现，可能导致同 raw output 不同 canonical digest，或不同实现不可比。 |
| 反证条件 | v3.1 必须写清：top-level payload 包含哪些字段；哪些字段排除；unexpected field 是 F10 还是显式排除；所有 nested dict/list 如何排序；identity 的 canonical serialization 是什么；sort key 是什么；同 identity 时如何 tie-break；`occurrence_index` 在 v3 中是否永不使用；`NaN`/`inf`/numpy scalar/Decimal 如何处理。 |

---

### C3 — 修 §6.1 观察边界，并加 observer control baseline

| 项 | 内容 |
|---|---|
| 裁定 | **必改，阻断执行。** |
| 依据 | §6.1 “every module imported earlier is present at P1” 过强；§6.4 P1/P2 scan protected modules，但没有 pre-runpy baseline；atexit 注册顺序未定义。 |
| 代价 | observer 或环境预加载 protected module 会污染 P1/P2；gate 自身 atexit 与 observer atexit 顺序不明，可能错过 gate cleanup 后的状态。 |
| 反证条件 | v3.1 改为：P1 只能看到 P1 时仍在 `sys.modules` 中的模块；replaced/removed 的 transient import 不可由 P1 identity 区分。加入 pre-runpy baseline：`sys.modules`、`sys.path`、environment、`PYTHONPATH`、cwd；要求 baseline 不含 protected modules；observer 不得 import protected modules。明确 observer `atexit` 在 `runpy.run_path` 前注册，并定义 `SystemExit` / `os._exit` / crash 时 P1/P2 缺失如何触发 F05/F10。 |

---

### C4 — 证明 A1 copy fidelity 不受目录/路径副作用影响，或修改 copy 设计

| 项 | 内容 |
|---|---|
| 裁定 | **必改或补静态证据，阻断执行。** |
| 依据 | §4.2 A1 是 byte-identical copy，但位于 `dist/gates/`，与原件目录不同。F06 比较 A0 vs A1。 |
| 代价 | 若 gate 使用 `__file__`、script dir、相对路径、固定输出路径、subprocess、`sys.argv`、`__name__` 等，A0 vs A1 差异可能不是 annex A / copy fidelity 问题，而是路径副作用。 |
| 反证条件 | v3.1 加入静态核验记录：两份 gate 不通过 `__file__` 或 script directory 决定 scoring input、output path、core path、logging path；或说明 copy 放在同目录且不会覆盖原件；或说明 observer 如何隔离输出；或说明这些路径差异如何被 canonical payload 排除且不影响 F06。另需确认无 subprocess / multiprocessing 导致 protected module 在观察进程外加载。 |

---

### C5 — 收紧环境、路径、哈希种子、输入写保护

| 项 | 内容 |
|---|---|
| 裁定 | **必改，阻断执行。** |
| 依据 | §4.3 只处理 `EYEKB_*`；§5.1 randomness 只 grep `random` / `np.random`；§9.2 要求 deterministic repeat；§6.4 只说 environment captured before first import。 |
| 代价 | `PYTHONPATH`、`PYTHONHOME`、`PYTHONHASHSEED`、`sitecustomize`、`usercustomize`、cwd 内容、empty vs unset、scoring input/DB 被写入，都可能造成 mixed loading、非确定性、或证据污染。 |
| 反证条件 | v3.1 必须明确：`EYEKB_GATE_CORE_ROOT` unset 与 empty string 的语义；清空/记录 `PYTHONPATH`、`PYTHONHOME`、`PYTHONHASHSEED`；记录 `sys.path` before/after annex A insert；记录 cwd 并确认 cwd 不含 protected modules；pre/post hash scoring input 和 named dbs；如使用 SQLite，还要记录 WAL/journal 等 sidecar 文件状态。 |

---

### C6 — 文本残留清理，避免不可变文档歧义

| 项 | 内容 |
|---|---|
| 裁定 | **非阻断，但冻结前应修。** |
| 依据 | §6.2 仍引用 “three snapshots” 并说 substituted；§9.1 仍有 `occurrence_index` where applicable；变更表称 §3 `genes` 引 §5.3，但 §3 原文未见 `genes`。 |
| 代价 | 文档冻结后容易被断章取义，尤其“three snapshots”字样可能让后来者误以为仍采用三点观察。 |
| 反证条件 | v3.1 将现行证据表述改为 “registered observation points P1/P2 establish…”；删除或限定历史引用；清理 `occurrence_index`；修正 §3/§5.3 引用。 |

---

## 直接指出你哪条错

1. **R05 没完全落实。**  
   你写了 per-run / per-batch 分离，但 §9.4 仍把 “lacks two valid runs” 归入 `NON_REPRODUCIBLE`，又写 `INVALID_RUN` 导致 `INCOMPLETE`。这是实质冲突。

2. **`occurrence_index` 删除不彻底。**  
   §14.3 删后备是对的，但 §9.1 还保留 `including occurrence_index where applicable`。这会让 canonicaliser 实现者不知道 v3 到底有没有这个字段。

3. **§6.1 的“every module imported earlier is present at P1”过强。**  
   你后面已经承认 removed/replaced 不能被 P1 区分，所以这句必须改成“仍在 `sys.modules` 中的模块才可见”。

4. **canonical payload 还没有真正 closed。**  
   rows schema 有了，但 top-level aggregate 全量、nested 字段、unexpected fields、sort key、tie-breaker、numpy/NaN/Decimal 规则还没闭合。

5. **A1 copy fidelity 仍可能被目录副作用破坏。**  
   你把它定义为 byte-identical copy，但 copy 在不同目录。如果 gate 依赖 `__file__` 或相对路径，A0/A1 差异不是 copy fidelity。必须静态核验或补控制。

6. **环境控制还不够。**  
   只清 `EYEKB_*` 不足以排除 `PYTHONPATH`、`PYTHONHASHSEED`、`sitecustomize`、cwd shadowing、empty vs unset 等问题。

---

## 最终裁定

**有条件批准 v3 的设计骨架。**

但当前 v3 不能直接冻结执行。必须先出 v3.1，完成 C1–C5。C6 建议一并修。

完成以下事项后，可自核冻结：

1. §9.4 分类决策树唯一化；
2. canonical payload 全 schema、identity serialization、sort key、unexpected field 规则闭合；
3. §6.1 观察边界修正，并加 observer baseline；
4. A1 copy fidelity 的路径副作用静态核验或控制补齐；
5. `PYTHONPATH` / `PYTHONHASHSEED` / unset vs empty / input pre/post hash 等环境控制补齐。

`sys.meta_path` 记录器本轮不进入资格判定。若未来要支持更强“无 transient mixed loading”结论，必须另立 preregistration。