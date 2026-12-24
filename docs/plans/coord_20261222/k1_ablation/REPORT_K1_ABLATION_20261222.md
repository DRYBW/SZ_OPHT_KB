口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 【KB-K1-ABLATION】K1 守卫机制 2×2 消融 + 28 卷配对回归（独立分支影子重放，不改默认）

卡 `t_9e84cab0`（assignee AGENT_ROLE，2026-12-22）｜上游：`PLAN_FIX_A4_BOTH_ARMS_v0.2_20261222.md`、
外审 `OUT_REVIEW_FIX_A4_20261222.md`（§1 K1、§4 措辞）、冻结主读数 `p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md`
（**未改一字**）｜前序归因卡 R8 `t_182914ec`（`coord_20261222/kb_arm_rootcause/`）。

**身份绑定（release identity）**：`mcp_server/eyekb_core.py` sha256 `21418c65f2ce25c5e2df9c49f909da514a7e5e5065187bdb4de158a325f753d8`
（= A4 冻结运行同一版本，repo commit `4c1782eef94e37e8b50f0b600162e7255945eb24`）；对齐件
`kb/markers/markers_cl_alignment_v2_unified.json` sha256 `cd05ad71ae779e24…`（全值见 `work/run_meta.json`）；`EYEKB_*` 开关态
= 出厂默认（`EYEKB_ACT_ANTSEG=1`，`ANTIUNION/CL_KEY/SPECIFICITY_RANK` 未设）；**未改任何生产件、未 commit、未动默认**。

---

## 0. 一句话结论（先看这三行）

1. **K1 在 A4 上没有把 KB 读数抬上去，K1a 反而把它压下去。** 冻结口径下 K0 = 7/18（38.89%）；
   **K1b = 7/18（38.89%，簇 0 修好、簇 8 变坏，净 0）**；**K1a = 5/18（27.78%，3 簇由对变错、1 簇变对）**；
   K1ab = K1a 同值。**v0.1 的「38.89% → 50.00%」条件情景实测没有兑现**（簇 3 修不好，见 §2）。
2. **28 卷 721 簇配对回归**：K0 = 258/721（35.78%）；**K1b +1 簇（+0.14pp，伤 1 簇/840 细胞、益 2 簇/7,913 细胞）**；
   **K1a −2 簇（−0.28pp，伤 4 簇/10,192 细胞、益 2 簇）**；K1ab −2 簇。**规则暴露量极低：仅 10/28 卷、156/721 簇
   （21.6%）真正进了守卫，17 卷结构性零暴露**——按外审 §1.3，这不构成「安全证明」，也不构成「普适性证明」。
3. **K1a 的作用完全来自「库没声明作用域 ⇒ fail-closed 排除」这一条**：把 K1a 读成宽松版（只排除声明了与本组织冲突的库）
   在 A4 与 28 卷上**逐簇零变化**（`T14`，非承重敏感性，不进四臂）。也就是说 K1a 一动，被排除的正是在 A4 上判对的
   membrane/face_v6/k9_ocs 三个生产库（Keratocytes / Conj_epithelium_basal / Melanocyte / goblet cell 全靠它们）。

---

## 1. 四版本定义（外审 §1.2 的两项独立改动，其它一律不变）

| 版本 | 在位者（incumbent）判据 | 增量候选准入门槛 | 相对 K0 改动 |
|---|---|---|---|
| **K0** | 生产库集合内、非本守卫增量库、非 state 条目（出货原样） | `max(2, best_inc + 2)` | — |
| **K1a** | 同上 **且** 该在位者所属库**自己声明**的 `scope_tissues` 覆盖查询组织（**fail-closed**：库未声明作用域 ⇒ 不能当在位者） | 同 K0 | 仅改在位者集合 |
| **K1b** | 同 K0 | `best_inc < 2` 时不加 margin，门槛 = 2（实际 3→2） | 仅改决策边界 |
| **K1ab** | K1a 判据 | K1b 门槛 | 两项叠加 |

- 实现：`scripts/00_common.py::guard_replay` 是 `eyekb_core._antseg_guard_split` 的逐行重放（步骤 1 的增量候选范围过滤、
  status 记录原样照抄），只把 `_is_incumbent`（K1a）与 `needs_n_shared`（K1b）参数化；组织作用域判定**直接调用仓内唯一
  函数** `core._inc_scope_excludes`（外审/仓规「禁止另写一套」），无任何 A4 临时白名单。
- K1a 的 fail-closed 语义说明：`_inc_scope_excludes` 的定义就是「未声明 ⇒ 出界」。要它生效只能这样读；宽松读法
  （只排除声明冲突的库）在 `T14` 里作为**非承重敏感性**给出，证明「K1a 若不放 fail-closed 就等于没做」。
- K1b 的门槛表（外审 §1.2 原表，实测一致）：在位者 n_shared = 0/1/2/3 → 门槛 2/2/4/5（原 2/3/4/5）。
- **K0 身份门**：`01_a4_k1_2x2.py` 对 18 簇逐簇断言 K0 重放的 `celltype_ranking`（名字+ n_shared）、`antseg_guard`、
  `antseg_guard_demoted` 与冻结证据报告**逐项相同**，且 verdict 与 `PER_CLUSTER.tsv` 的 `kb_verdict` 相同（18/18 通过，
  不符即 abort）。所以四版本的差 = 仅有守卫规则的差。

## 2. 因果链核实（任务第 1 项：R8 结论 + 簇 3「中间还有一步」）

**R8（`t_182914ec`）已给结论，照录并与本卡复算一致**：A4 18 簇里 **13 簇**的增量准入线被「无作用域声明的生产库」
单基因命中抬起（13/13 来自 membrane_v1 / face_v6 / k9_ocs，0 来自声明了眼表作用域的库）；**6 簇真值类被
`below_increment_eligibility` 降级（簇 0/3/6/7/8/13）**；机制在 28 卷 5 个眼前节组织共 103 簇发生，视网膜/RPE/视神经 0 簇。
本卡复算同值（A4：守卫实际评估 15 簇 = in_scope 9 + in_scope_partial 6；bar_raised 13，其中在位者≥2 的 7 簇；
K0 下只剩 5 簇有合格增量候选）。

**簇 3 的「中间还有一步」——查清如下（`T02_A4_CANDIDATE_DETAIL.tsv` cluster 3，K0）**：

| 候选 | n_shared | 共享基因 | 库 | K0 资格 |
|---|---|---|---|---|
| basal cell | 2 | ALDH3A1;CXCL14 | antseg_v10 | demoted:below_increment_eligibility |
| transit amplifying cell | 2 | ALDH3A1;CXCL14 | antseg_v10 | demoted 同上 |
| **Pericyte** | 1 | IGFBP7 | membrane_v1 | eligible → **K0 top-1** |
| **Granulocyte** | 1 | TGFBI | membrane_v1 | eligible |
| **Keratocytes** | 1 | ALDH3A1 | membrane_v1 | eligible |
| corneal epithelial cell | 1 | ALDH3A1 | antseg_v10 | demoted |
| progenitor cell | 1 | CXCL14 | antseg_v10 | demoted |

→ 三点更正/补充：
1. **「在位者 Granulocyte」说法不准确**：簇 3 的在位者是 **3 个并列 n_shared=1 的 base 类**（Pericyte / Granulocyte /
   Keratocytes），`best_incumbent_n_shared = 1` 是三者取 max，不是 Granulocyte 单独在位。R8 的 `04_a4_counterfactual_clusters.tsv`
   与本卡 `T01` 的 `baseline_guard_incumbent` 都记成三个。
2. **「中间还有一步」= 守卫之后由稳定排序的平票决定 top-1**：`ranked = sorted(score, key=-n_shared)` 是 Python 稳定排序，
   平票按候选在 marker 字典里的插入顺序（库加载顺序）决定；簇 3 的 n_shared=1 并列里 **Pericyte 排第一** → 输出 Pericyte。
   所以「守卫把人降级」并不等于「守卫造成 Pericyte 这个错」——Penalty 之后落在哪个类，是平票顺序决定的（守卫只是让
   唯一有 2 个共享基因的候选失去资格）。
3. **K1 也修不好簇 3**：门槛降到 2 后，合格的是 basal cell 与 transit amplifying cell（各 2），top-1 = basal cell；
   而真值 corneal epithelial cell 在簇 3 只有 **1** 个共享基因（ALDH3A1），**门槛 2 下仍不合格**。verdict 仍 mismatch
   （mismatch→mismatch，top-1 变了但没变对）。⇒ v0.1 把簇 0 与簇 3 两个错都算进「潜在可修」是**多算了一个**。

## 3. A4 18 簇 2×2 消融（`T01/T02/T03/T15`）

| 版本 | same_cl | subsumed | mismatch | abstain | unmappable | 宽口径 | 严格档(并列) | 覆盖率 | 变错簇 | 变对簇 |
|---|---|---|---|---|---|---|---|---|---|---|
| **K0**（冻结） | 7 | 0 | 4 | 3 | 4 | **7/18 = 38.89%** | 38.89% | 61.11% | — | — |
| K1a | 5 | 0 | 3 | 3 | 7 | 5/18 = 27.78% | 27.78% | 44.44% | 3（6,7,8） | 1（0） |
| **K1b** | 7 | 0 | 3 | 3 | 5 | **7/18 = 38.89%** | 38.89% | 55.56% | 1（8） | 1（0） |
| K1ab | 5 | 0 | 3 | 3 | 7 | 5/18 = 27.78% | 27.78% | 44.44% | 3（6,7,8） | 1（0） |

- 变对的簇只有 **簇 0**（Granulocyte → corneal epithelial cell，KRT12+MAL2 命中 2，真值 CL:0000575）：K1a 与 K1b 都能拿到
  （K1a 是因为在位者清零、门槛也落到 2；K1b 是门槛 3→2）。
- 变坏的簇 6/7/8（K1a）、簇 8（K1b）：原本 same_cl 的 `Conj_epithelium_basal`（n=2/3/1）被 `conjunctival epithelial cell`
  （n=3/4/2）挤掉，而后者在**冻结对齐件**里是 `kept_separate`（cl_id=None）→ 判 `unmappable`。**这是评分层的对齐语义，
  不是预测变错**（详见 §5），但按冻结 A0 口径它就是扣分。
- 簇 3/11/15 的 top-1 在 K1 下都换了（Pericyte→basal cell、Granulocyte→basal cell、Pericyte→progenitor），但 truth 都没变成
  same_cl —— 换了个错法。

## 4. 28 卷 721 簇配对影子回归（`T07–T13`、`T16`）

**先读这条披露**：`retina_deep_20261020/out/JOINT_28VOL.json` 的 A0 臂（same 32.11%，abstain 23.25%）**不是今天的出货态**——
它 2026-10-20 生成，此后 optic_nerve_v12（12-02）、choroid_v16（12-03）、onfibro_v13（10-22）三个增量库激活。
本卡 K0 重放与 A0 有 **77/721 簇**不一致（主要是新库类上到 top-1）。⇒ **回归基线用本卡的 K0 重放（同一代码路径、同一 top-10
query），只报配对差值；绝对率不与冻结 28VOL 表逐位对比**。查询基因 = 各卷 `stage_a/cluster_markers.csv` 按 rank 的 top-10
（与生产 KB 臂一致），tissue 取各卷 evidence report 的 `inputs.tissue`，评分沿用 28 卷冻结约定（统一对齐件 + antseg cl_id 注入、
`SC.relate` on cl-base.obo）。

### 4.1 总览

| 版本 | same_cl | subsumed | mismatch | abstain | unmappable | 严格=same_cl | 宽口径 | 覆盖率 | Δsame_cl | Δ宽口径 | 变错簇/细胞 | 变对簇/细胞 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K0 | 258 | 168 | 150 | 127 | 18 | 35.78% | 59.08% | 79.89% | — | — | — | — |
| K1a | 256 | 163 | 155 | 127 | 20 | 35.51% | 58.11% | 79.61% | −0.28pp | −0.97pp | 4 / 10,192 | 2 / 7,913 |
| K1b | 259 | 165 | 152 | 127 | 18 | 35.92% | 58.81% | 79.89% | +0.14pp | −0.28pp | 1 / 840 | 2 / 7,913 |
| K1ab | 256 | 163 | 155 | 127 | 20 | 35.51% | 58.11% | 79.61% | −0.28pp | −0.97pp | 4 / 10,192 | 2 / 7,913 |
| K1a 宽松读（非承重敏感性） | 258 | 168 | 150 | 127 | 18 | 35.78% | 59.08% | 79.89% | 0.00 | 0.00 | 0 / 0 | 0 / 0 |

- **abstain 三版本完全不变（127 簇 / 17.61%）**：K1 不制造新的弃答，覆盖变化只来自 unmappable（K1a +2 簇）。
- **「原严格对→新宽」= 0 簇**（没有 same_cl → subsumed）；**「原非宽→新 subsumed」= 1 簇**（K1a/K1b 都有）。
- **K1a 与 K1ab 只差 1 簇**（PRE_OA-D004 簇 2）：K1a top-1 = Pericyte，K1ab top-1 = progenitor cell，两者判定都是 mismatch。
  原因：该卷 onfibro_v13 的 Fibroblast 声明的作用域覆盖 trabecular_meshwork、可继续当在位者（best_inc=1），于是 K1a 门槛仍为 3，
  K1ab 的 K1b 条款把门槛降到 2 → n_shared=2 的 progenitor cell 合格。
- 变对/变错逐簇清单见 `T10_CORPUS28_HARM_GAIN.tsv`（每条带 truth / K0 预测 / 新预测 / 前后状态 / 细胞数）：

| 方向 | 版本 | 卷 | 簇 | 细胞 | 真值 | K0 → 新预测 | 状态 |
|---|---|---|---|---|---|---|---|
| 变对 | K1a/K1b/K1ab | CX13_TM_corneal_scleral | 5 | 1,452 | basal cell | Granulocyte → basal cell | mismatch → same_cl |
| 变对 | K1a/K1b/K1ab | CX13_TM_corneal_scleral | 16 | 6,461 | ciliary muscle cell | SMC → ciliary muscle cell | subsumed → same_cl |
| 变错 | K1a/K1ab | CX12_ocular_surface_snRNA | 9 | 2,407 | conjunctival epithelial cell | Conj_epithelium_basal → conjunctival epithelial cell | same_cl → unmappable |
| 变错 | K1a/K1ab | PRE_GSE199013 | 28 | 1,715 | conjunctival epithelial cell | Conj_epithelium_basal → conjunctival epithelial cell | same_cl → unmappable |
| 变错 | K1a/K1ab | PRE_OA-D002 | 1 | 5,230 | conjunctival epithelial cell | Conj_epithelium_basal → corneal epithelial cell | same_cl → mismatch |
| 变错 | K1a/K1b/K1ab | PRE_GSE199013 | 7 | 840 | fibroblast | Fibroblast → trabecular meshwork cell | same_cl → mismatch |

### 4.2 规则暴露量（`T09`，外审 §1.3 最看重的一项）

- **10/28 卷**有守卫暴露（其余 17 卷 `guard_ran=0`：全部 retina / rpe / optic_nerve 卷，**结构性零暴露**，不是「通过了」）；
- 721 簇里守卫实际评估 **156 簇（21.6%）**，其中在位者把门槛抬起 **103 簇（14.3%）**；K0 下被 `below_increment_eligibility`
  降级的候选共 340 个；
- 真正因此改变 top-1 的：K1a 19 簇 / K1b 12 簇 / K1ab 20 簇。

### 4.3 外审逐条要求的其余检查

| 要求 | 结果 | 证据 |
|---|---|---|
| 非眼前节组织新增角膜/结膜类误报 | **0 簇**（结构性的：非眼前节卷全部 `guard_ran=0`，守卫不触发） | `T11`（表头+0 行） |
| 免疫/血管/间质类受影响 | 33 条变更记录，涉及被换下的在位者 Granulocyte / SMC / Keratocytes / Melanocyte / Fibroblast / T 等；**最终判定层面**只有 CX13_TM 16（SMC→ciliary muscle cell，变对）与 PRE_GSE199013 7（Fibroblast→trabecular meshwork cell，变错） | `T12` |
| 本不应受影响样本逐字节不变 | **K1a 631/721、K1b 674/721、K1ab 627/721 为「完全字节相同」**（ranking+demoted+guard 三段 sha 全同）；其余 90/47/94 簇里，58/29/60 簇只差在 audit 字段（demoted 列表 / guard 记录，ranking 名字与 n_shared 逐位相同）；ranking 真变了的是 32/18/34 簇，其中 19/12/20 簇改了 top-1 | `T13_CORPUS28_PAYLOAD_IDENTITY.tsv`（A/B/C 分层） |
| A4 同一检查 | 40/72 行三段全同；差异 32 行中 21 行改了 top-1 或判定，另 11 行只改审计字段（demoted 列表 / guard 记录）而 ranking 名字未变 | `T13_A4_PAYLOAD_IDENTITY.tsv` |

## 5. 评分层的干扰项（必须单列，交 R11）——`conjunctival epithelial cell` 的 kept_separate

本次 4 个「变错」簇里有 **3 个**（A4 的 6/7/8、28 卷的 CX12-9 / PRE_GSE199013-28 / PRE_OA-D002-1 中的 unmappable 两个）
原因是同一个：`markers_cl_alignment_v2_unified.json` 把 antseg_v10 的 **`conjunctival epithelial cell`** 判为
`kept_separate`（`cl_id = null`，理由写「CL:1000432 是生产层标签 Conj_epithelium_basal/superficial/suprabasal 的父术语，
映射过去会抹平层级」，`cl_id_observed = CL:1000432`）。于是：
- 当它的 n_shared 压过 `Conj_epithelium_basal` 并当上 top-1 时，按冻结 §3.1「对齐状态 ≠ mapped ⇒ unmappable」判 unmappable，
  **而真值的 CL 恰好就是它 cl_id_observed 里那一个 CL:1000432**。
- 这**不是预测质量变化**，是评测映射层的口径后果。**本卡不改冻结映射**（外审 §2 已把 K2 拆到 R11 的评测映射解耦）；
  但必须登记：**K1a/K1ab 在 A4 上的 3 簇损失里，2–3 簇其实是这个映射语义造成的**，R11 的 A1 映射建成后要重算这几条。

## 6. 正确上限（外审 §0.1 纠错）与冻结主表

`T04_A4_CORRECTED_UPPER_BOUNDS.tsv`：

| 臂 | 量 | 冻结读数 | 纠正后上限 | 依据 |
|---|---|---|---|---|
| CN-v2 | 宽口径 | 14/18 = 77.78% | **15/18 = 83.33%** | 簇 0/3 当前已是 subsumed（宽口径已命中），不得重复计分；只剩簇 17 一格 |
| CN-v2 | 严格档 | 11/18 = 61.11% | **14/18 = 77.78%** | 严格只认 same_cl：簇 0/3 最多转 same_cl（+2），簇 17 +1 |
| CN-v2 | 宽口径（理论天花板） | 14/18 | **16/18 = 88.89%** | LPC（簇 10）/Limb.supra（簇 12）真值无 CL 术语，留分母 |
| CN-v2 | v0.1 的 94.4% | — | **已删除，不得再出现** | 重复计分的算术错误（外审 §0.1） |
| KB | 宽口径 | 7/18 = 38.89% | 不调整（冻结） | K1 实测 7/18（K1b）/ 5/18（K1a、K1ab） |
| 公平 marker 基线 | 宽口径 | 5/18 = 27.78% | 不受 K1 影响 | 基线臂不使用 antseg 守卫 |

`T05` 把冻结主表（KB 38.89% / CN-v2 77.78% 宽、61.11% 严格 / 基线 27.78%；CN-v3 只诊断）原样登记并标
`FROZEN_KEEP_PERMANENTLY`（外审 §4.1）。`T06` 是 **K×A 2×2 骨架**：A0 列（冻结映射）四格已填，A1 列（解耦评测映射，
R11）四格 `PENDING_R11`；提醒外审 §4.2 的硬要求——**A1 一旦建立，树臂与 marker 基线必须用同一 A1 重算**。

## 7. 措辞纪律（外审 §4，写进所有对外文本）

- 修订版在 A4 上的重算 = **「检查 A4 错误案例后的探索性、事后再分析，不构成独立外部验证」**。
- 允许的表述（照外审 §4.3）：「在保持原冻结评测口径不变的情况下，修订后的守卫规则在 A4 上使簇级命中数由 7/18 变为
  7/18（K1b）/ 5/18（K1a）。该差值描述的是同一数据集上的事后重算结果，尚不能据此推断对未见数据的性能提升。」
- **禁用**（外审 §4.4 逐条照录）：「修复后，KB 外部验证准确率提高至 XX%。」「经过优化，方法的泛化性能提高了 XX 个百分点。」
  「通过重新对齐 CL，模型成功识别了更多细胞。」「28 卷回归不降，证明修复具有普适性。」「本次没有训练模型，因此不存在
  调参或数据泄漏。」
- LPC / Limb.supra 的措辞：**「在当前冻结的 CL 版本与映射规则下无可接受的规范概念映射」**（不写「永为 unmappable」）。
- 本卡**不**把 K1 称为「bug 修复」：K1a 与 K1b 是两个决策边界/在位者集合的改动，本卡给出的是**独立分支影子重放**的实测，
  默认路径一字未改。

## 8. 限制段（必读）

1. **A4 是事后重算**：K1 的任何数字都不能当「修订版的独立外部验证」；A4 也不可用于调参（外审 §4）。
2. **28 卷基线不是冻结 JOINT_28VOL A0**：差 77/721 簇（三个增量库在 10-20 之后激活），本卡只报配对差值；绝对率不可与
   冻结 28VOL 表混用。
3. **暴露量低**：17/28 卷零暴露，156/721 簇进了守卫。低暴露下的「不降」只证明改动没有外溢，不证明「有新竞争时安全」。
4. **K1a 的 fail-closed 语义是承重的**：宽松读法零效果（`T14`）。所以结论「K1a 有害」严格说是「把未声明作用域的生产库
   排除在在位者之外」有害——外审 §1.1 的担忧（错误排除真实存在的免疫/血管/间质细胞）在 A4 上正是通过 `Conj_epithelium_basal`、
   `Keratocytes`、`Melanocyte`、`goblet cell` 这几条被验证。
5. **平票顺序**：`ranked` 是稳定排序，平票按库加载/插入顺序；簇 3 的 top-1 由此产生。本卡未改平票规则（属于「其余一律不变」）。
6. **单簇细胞数口径**：`T01` 的 `n_cells` 继承 `PER_CLUSTER.tsv` 的簇内带作者标签细胞数；28 卷用 `JOINT_28VOL.detail[].n`。
7. **未做**：未跑 GSE199013 Pt14 的任何新数据（仅出计划，见 `NEXT_EXTERNAL_VALIDATION_PLAN_GSE199013_Pt14.md`）；未改
   `min_shared`/`margin` 常量；未新增 marker；未重建树；未改冻结标签映射。

## 9. 文件清单与复算入口（`k1_ablation/`）

| 文件 | 内容 |
|---|---|
| `scripts/00_common.py` | 四版本守卫重放（`guard_replay`）、PatchedGuard、对齐/判定工具 |
| `scripts/01_a4_k1_2x2.py` | A4 18 簇 × 4 版本 + K0 身份门 → `T01/T02/T03/T13_A4` |
| `scripts/02_corpus28_k1_2x2.py` | 28 卷 721 簇 × 4(+1 敏感性) 版本 → `T07–T13` |
| `scripts/03_aux_tables.py` | `T04/T05/T06/T14` + A4 的 K1a 宽松敏感性 |
| `scripts/04_matrices.py` | `T15`（A4 簇×版本矩阵）、`T16`（28 卷变化簇矩阵） |
| `tables/T01_A4_LEDGER_K1_2X2.tsv` | **A4 18 簇判分账本**（四版本长表，含外审 §3 的 13 列） |
| `tables/T02_A4_CANDIDATE_DETAIL.tsv` | 逐候选细节（eligible / demoted 原因 / shared_genes / 库） |
| `tables/T03_A4_2X2_SUMMARY.tsv` | A4 四版本五类计数 + Δ + 变对/变错 |
| `tables/T04_A4_CORRECTED_UPPER_BOUNDS.tsv` | 正确上限（含 94.4% 作废行） |
| `tables/T05_A4_FROZEN_MAIN_TABLE_CLUSTER_REF.tsv` | 冻结主表（cluster 级）引用 + sha |
| `tables/T06_A4_KA_2X2_SKELETON.tsv` | K×A 四格骨架（A1 待 R11） |
| `tables/T07–T13` | 28 卷账本 / 汇总 / 逐卷暴露 / 害益 / 新误报 / 免疫血管间质 / 逐字节不变 |
| `tables/T14_K1A_SCOPE_READING_SENSITIVITY.tsv` | K1a 宽松读敏感性（非承重） |
| `tables/T15/T16` | 簇×版本矩阵 |
| `work/*.json`、`logs/*.log` | 汇总与运行日志 |

**复算**：`cd k1_ablation/scripts && for f in 01_a4_k1_2x2.py 02_corpus28_k1_2x2.py 03_aux_tables.py 04_matrices.py; do /usr/bin/python3 $f; done`
（只读、幂等；总耗时 ~40 s；`01` 内含 K0 身份门断言）。
