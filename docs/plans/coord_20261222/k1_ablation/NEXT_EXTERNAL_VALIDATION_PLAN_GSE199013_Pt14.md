口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 下一份外部验证计划 · GSE199013 / Pt14（仅限「特定机制复现」）

卡 `t_9e84cab0`（R9）产物之一｜外审 `OUT_REVIEW_FIX_A4_20261222.md` §4.5｜上游卷档
`external_cohort_scout_20261221/EXTERNAL_CANDIDATES_M1_20261221.tsv`（cand A3）

## 0. 定位（先把边界钉死）

GSE199013（Sanes 前节 snRNA，38 样本 / 13 个 donor 值 / 191,992 核；PMID 35858321）**已经在册**
（registry OA-D016，且在 literature DB v3.1 里，C 臂候选裁定曾用过）。其**中央角膜层 5 个供者**
（Hu0216 / Hu0218 / Hu0220 / Hu0235 / Pt14）里，**4 个作者标签已进 CN-v2 参考**（泄漏审计：类型配对泄漏 288/1,692 = 17.0%），
**只有 Pt14 在参考中 0 细胞**（`sanes2022_Pt14`）。

⇒ 本卷**不能**当研究级外部验证卷；**Pt14 单供者 + 中央角膜层**只能做**特定机制的独立复现**与**中央角膜的适用性检查**。
外审 §4.5 允许的两条，与不允许的四条，逐条照录为验收禁令：

| 可支持 | 不可支持 |
|---|---|
| 特定角膜上皮注释机制的独立复现 | 完整眼表细胞谱系的泛化 |
| 中央角膜组织上的适用性检查 | goblet cell 的识别能力 |
| （无） | 多供者稳定性 |
| （无） | 所有组织中守卫机制的安全性 |

## 1. 本次要复现的「特定机制」——预先写死，不许事后改

来自 A4 的 K1 消融（`REPORT_K1_ABLATION_20261222.md` §3、§4）：

- **机制 M-K1b**：一个「角膜上皮占优」的簇里，K0 的在位者是一个**单基因命中的 base 库类**（A4 簇 0：Granulocyte，
  仅 TGFBI），把 antseg 候选 `corneal epithelial cell`（KRT12 + MAL2，n_shared=2）抬到门槛 3 而**降级**；
  **K1b 把门槛降到 2 后该候选合格并成为 top-1**，判定 mismatch → same_cl（A4 簇 0，2,261 细胞）。
- **同时预注册的反面机制 M-K1a-harm**：K1a（在位者按声明作用域 fail-closed 过滤）会把生产库
  `Conj_epithelium_basal / Keratocytes / Melanocyte / goblet cell` 的在位者身份取消 → 已在 A4 上造成 3 簇
  same_cl → unmappable；**在 Pt14 上如果复现出同类损失，也要如实报告**（两条都要报，不许只报有利的那条）。

## 2. 冻结清单（**接触数据前**必须落盘并签，sha 写进本计划）

1. **代码**：`mcp_server/eyekb_core.py` 当前 `21418c65…`（出货态，只读 import）；四个守卫版本由
   `k1_ablation/scripts/00_common.py::guard_replay` 提供（只 monkey-patch 内存，不写出货件）。
2. **参考/库**：默认 10 库 + 增量库清单 sha（`07_baseline/BASELINE_META.json` 同源），`markers_v10_antseg_increment.json`
   sha `47fa566e18ef361780169faeb813160547a55ede2eb7257e5eb1bdd17e5efe89`（对齐件 `cd05ad71ae779e24…`，全值见 `work/run_meta.json`）。**不得新增/改 marker**。
3. **映射**：`markers_cl_alignment_v2_unified.json`（冻结 A0 口径：不注入 antseg cl_id），`LABEL_MAP` 版口径按 A4 的
   `LABEL_MAP_A4_v1.tsv` 同程序重生成后冻结（`resolve_label` 同一 sha）。
4. **聚类**：与 A4 同一条 pipeline 默认 Leiden 参数（`run_pipeline.py` 默认值，不传 `--top-genes-n`、不传 `--llm-assist`），
   QC 门与 `n_cells` 口径照 A4 预注册 §4.1；簇级真值 = 簇内作者标签众数（模态占比 <0.80 标 mixed）。
5. **闸**：`gate_comparability.py`（同一 sha）对 **CN-v2** 出 C1/C2/C3 —— 注意现有 prelim 读数是对 CN-v3 做的
   （C1=0.9233、C2=0.152 PASS）；**主树是 CN-v2，必须补 CN-v2 的闸读数**；C3（核糖体正则把假基因纳入）只记录不作判据。
6. **指标**：簇级五类（same_cl / subsumed / mismatch / abstain / unmappable；宽口径承重、严格档并列）；
   **不设显著性检验、不报 MDE/功效**（沿用 A4 预注册 §0.4）。
7. **接受标准（预注册）**：
   - 主结局：Pt14 中央角膜层里是否存在至少 1 个「 corneal epithelial cell 占优」的簇，且在该簇上
     **K0 top-1 ≠ corneal epithelial cell 且 antseg 守卫以 `below_increment_eligibility` 降级了 corneal epithelial cell**；
     若存在，报该簇在 K0 / K1a / K1b / K1ab 下的 top-1 与判定（四格都报）。
   - 次结局：Pt14 上四版本的簇级五类计数（描述性）。
   - **阴性也是结果**：若 Pt14 没有这种守卫事件（`guard_ran=0` 或没有角膜上皮簇），如实报「机制在本卷未被触发」，
     不得改判据、不得去别处找簇凑数。
8. **独立性复核（接触结果前）**：重算 `LEAK_AUDIT`——Pt14 在 CN-v2 参考里的细胞数必须 = 0；
   顺便复核 Hu0216/18/20/35 的泄漏量（288/1,692）以确认「为什么只有 Pt14 能用」。
9. **不改默认、不 commit 到 main、不动 `/mnt/D/EyeKB` 冻结件**（A4 报告、PER_CLUSTER、FIVE_CATEGORY、主表 zip）。

## 3. 一旦看到结果，只允许这样写

- 允许：「在 GSE199013 唯一未进入参考的供者 Pt14（中央角膜层，单供者）上，机制 M-K1b ……（如实：复现/未复现）。」
- 允许：「该卷为**单供者、仅中央角膜层**，只支持特定角膜上皮注释机制的复现与中央角膜适用性检查。」
- 禁止：把它写成「修订版的独立外部验证」「完整眼表谱系泛化」「goblet cell 识别能力」「多供者稳定性」
  「所有组织上守卫机制的安全性」；禁止把 Pt14 的结果与 A4 的探索性重算**相加**成任何「综合准确率」。
- 禁止：因 Pt14 未复现而回头改 K1 的定义/门槛/样本纳入（= 事后调参）。

## 4. 执行前置（还没做，等 PI 批准再动手）

- 本卡**未**跑 Pt14 任何数据（只读元数据与档位文件，见上）。
- 需要的输入已在盘：`/mnt/D/OcularKB/data/GSE199013`（6 张组织 count 矩阵；中央角膜层的作者逐细胞标签需按
  `external_cohort_scout_20261221/work/GSM5962*_self.txt` 的样本→供者映射抽 Pt14）。
- 需要先做的三件：①Pt14 子集提取 + 供者身份核验（barcode/作者标签列可得性）；②闸读数（CN-v2）；③冻结清单落盘
  并写 sha。三件齐了才允许看结果。

## 5. 与 GSE199013 相关的既有口径提醒（照录，避免重犯）

- 该卷已被 C 臂用过（`evalset/RULING_C_ARM_GSE199013_t_be247578_20260925.md`）→ **在册/已用**，不是干净外部卷。
- CN-v3 leaf 在构建时**排除了 Sanes**，但 **CN-v2 的角膜内皮叶用了 Hu0216/18/20/35 的作者标签** → 泄漏正是从这里来。
- Pt14 单供者无法估计研究间/供者间方差；A4 的 donor bootstrap（3 供者）已经说明 3 个供者的 CI 近似极差（EVAL_PROTOCOL §7.3），
  单供者连这个都做不了。
