你是一位独立的单细胞注释方法学审稿人。请对下面这份"改动方案"给出独立评审意见，重点在三处（文末 §5），每处都要明确「同意 / 有条件同意 / 不同意」并写理由；并回答两个直接问题：
(a) A4 外部眼表卷现在 KB 路径簇级宽口径 38.89%、树 CN-v2 77.78%、公平 marker 基线 27.78%——按这份方案改完之后，对外还能不能报「改进后读数」，该怎么表述才不构成循环/事后调参？
(b) 外审此前建议「第 1 个月禁扩库、禁重建树」；PI 现在要求修。这个边界该怎么落？

【已冻结的事实（全部盘上可复算）】
- 外部卷 A4 = GSE299152（人眼表，成人，3 供者，22,042 有逐细胞作者标签的细胞，作者 10 粗类）。
- 评估单位：我们的 pipeline 默认 Leiden → N=18 簇（簇级真值=簇内作者标签众数；4/18 簇 modal_frac<0.80）。
- 闸：A4×CN-v2 COMPATIBLE（C1 0.924/C2 0.038）；CN-v3 OUT_OF_DOMAIN（只诊断，72.22% 不得称准确率）；KB 臂 gate=NOT_APPLICABLE（marker-only）。
- KB 臂 18 簇：same_cl 7 / mismatch 4 / abstain 3 / unmappable 4（宽=严格=38.89%，覆盖 61.11%）。
- 4 个 unmappable 里 2 簇（簇 4=3343 细胞、簇 9=4541 细胞，真值 CL:1000432 Conj. ep.）首候选名字与真值同名
  （conjunctival epithelial cell），但 kb/markers/markers_cl_alignment_v2_unified.json 把它标为 kept_separate
  （reason：CL:1000432 是生产层标签 Conj_epithelium_basal/suprabasal 的父术语，映射到同 key 会压掉分层），
  cl_id=null → 按预注册 §3.1 判 unmappable。另 2 簇（cluster 10=LPC、12=Limb.supra）真值类本身无 CL 术语。
- 4 个 mismatch 里 2 簇最扎眼：簇 0（2261 细胞，真值 corneal epithelial cell CL:0000575）判 Granulocyte；
  簇 3（1127 细胞，同真值）判 Pericyte。盘上证据：annotation_evidence_report.json 的
  antseg_guard.best_incumbent_n_shared=1（在位者是 markers_membrane_v1.json 的 Granulocyte，共享基因 TGFBI），
  antseg_guard_demoted 含 {"cell_type":"corneal epithelial cell","n_shared":2,
  "reason":"below_increment_eligibility","best_incumbent_n_shared":1,"needs_n_shared":3}；
  即 antseg_v10 的角膜上皮 marker（KRT12、MAL2）共享 2 个基因，因在位者+margin 2 门槛抬到 3 被降级。
  全卷 6 簇（0/3/6/7/8/13）真值类被该规则降级过。core: eyekb_core.py ANTSEG_MIN_SHARED=2, ANTSEG_MARGIN=2。
- 树臂 CN-v2：19 叶 / 9 major / 22,869 参考细胞（每叶 1500 均衡）。19 叶里**没有 corneal epithelial cell，
  没有 goblet cell**（有 epithelial cell 与 conjunctival epithelial cell）。后果：簇 0/3 → 泛叶 epithelial cell
  (subsumed)，簇 1 → conjunctival epithelial cell，簇 17（goblet）→ conjunctival epithelial cell。
- 参考数据源都在盘上：chen_limbus 11,664 / chen_sclera 5,850 / chen_cornea 3,697 / chen_snrna 1,240 /
  sanes_cornea 202 / chen_pub 158 / sanes_csw 58。
- 公平 marker 基线（同输入、同簇 marker top10、91 类候选，n_shared argmax）27.78%。

【方案全文】
# 方案：A4 外部眼表卷之后，KB 侧与树侧各改什么（设计稿 v0.1）

## 0. 三句
1. 不重新训模型。KB 无可训参数（marker 表 + 检索/守卫规则）；树是 marker-bootstrap 分类器，改的是「叶表+参考 label」。
2. 两眼病灶不同：KB 侧 = 机制 bug + 对齐口径；树侧 = 叶表缺两类。
3. 纪律：改完后的 A4 读数只作 post-hoc 单列，不得替换冻结主表；干净证据等下一份未用过的外部眼表卷
   （候选 GSE199013 中央角膜层，仅 Pt14 干净）；所有改动过 28 卷回归门不降。

## 1. KB 侧
K1（bug 级）antseg_guard 在位者按各库声明的组织作用域过滤；在位者 n_shared<2 不设门槛。
   预期：簇 0/3 回 corneal epithelial cell → 簇级 38.89→50%；须 28 卷回归不降。
K2（口径，PI 裁）对齐件给父术语一个 subsumed_we_coarser 状态（簇 4/9 从 unmappable → subsumed）。
   宽口径 +2 簇；严格不动；写进 v2 对齐件 + errata，不动 v1 冻结件。
K3（知识补，小幅）眼表免疫类 marker（cluster 16 现属应激/低质量）；abstain 理由字段化
   （cluster 14 的 top gene 全是 MT-，低质量，拒答是对的）。不做：LPC / Limb.supra 无 CL 术语，永为 unmappable，
   不自造词条。不为好看调 min_shared/margin 数值。
K4（可选）EYEKB_SPECIFICITY_RANK 开关不顺手开，须预注册+回归门。

## 2. 树侧
T1 去源数据核：chen_* / sanes_* 本来有没有 cornea ep / goblet 注释；有 → 重算 marker 表 19→21 叶（CN-v4）；
   无 → 要新公开眼表参考卷（>1GB 走 PI 批）。
T2 加叶后跑 28 卷回归 + CN 系既有读数（不降）。
T3 预期：3 簇（0/3/17，3467 细胞）回正 → 簇级 77.78→94.4%、严格 61.11→77.78%（设计目标，非承诺）。
T4 LPC / Limb.supra 无 CL，树侧同样给不出。

## 3. 评测/口径侧
E1 分辨率并列敏感性（默认 18 簇 vs 作者 22 簇，N≈22 重跑一臂，只作并列）；
E2 保持簇级+细胞级双单位；
E3 post-hoc 分列；E4 下一份干净外部卷。

## 4. 执行顺序
W-KB-1（K1，1–2 天，无前置）｜W-ALIGN（K2，等 PI 一句话）｜W-TREE（T1 只读核 2–4 天）｜W-KB-2（K3）｜W-E（E1 1 天）。

## 5. 要评审的三个点
1. K1 的修法会不会在别的组织把已有的正确类打乱（28 卷回归门够不够）。
2. K2 父术语算 subsumed_we_coarser 有没有"名字像就误判对"的风险（要不要要求 CL 前缀一致）。
3. T1 若源数据没有那两类 label，是否值得另开参考卷（与"禁重建树/扩库"的边界怎么划）。

请给出：
一、对 §5 三点的逐条裁决（同意/有条件同意/不同意 + 理由）。
二、最可能被你否掉的一条，以及为什么。
三、如果只让你做一件，你会先做哪件（并给出理由）。
四、必须写进对外文本的措辞要求（特别是 (a)(b) 两问）。
五、你认为是「没必要的」或「会增加风险」的项。
