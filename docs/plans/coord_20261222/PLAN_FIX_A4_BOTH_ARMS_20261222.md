口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 方案：A4 外部眼表卷之后，KB 侧与树侧各改什么（设计稿 v0.1，待 PI 裁 + 外审）

日期 2026-12-22｜上游读数 `/mnt/D/EyeKB/plans/p0_4_external_run/09_report/REPORT_P0_4_A4_20261222.md`（冻结）
＋ R8 归因卡 `t_182914ec`（只读诊断，在跑）

## 0. 先回答三句

1. **不重新训任何模型**。KB 路径没有可训参数（= marker 表 + 检索/守卫规则），树臂是 marker-bootstrap
   分类器，改的是「叶表 + 参考 label」而不是权重。所谓"重训"实际都落在**机制修复**与**参考/知识补件**上。
2. **两眼下的病灶不同**：KB 侧是**机制 bug + 对齐口径**（正确类被自己的守卫踢出局）；树侧是
   **叶表缺两类**（CN-v2 的 19 叶里根本没有 corneal epithelial cell 与 goblet cell）。
3. **纪律**：改完后的 A4 读数只能作 **post-hoc 单列**，不得替换冻结主表；干净证据要等下一份未用过的
   外部眼表卷（候选 GSE199013 中央角膜层，仅 Pt14 干净）。所有改动须过 **28 卷回归门不降**（PI 准确率红线）。

## 1. KB 侧（3 项 + 1 可选）

| # | 改什么 | 依据（盘上） | 预期收益 | 风险/门 |
|---|---|---|---|---|
| K1 | **antseg_guard 在位者按库声明的组织作用域过滤**；在位者 n_shared<2 不设门槛 | report: `antseg_guard.best_incumbent_n_shared=1`，`antseg_guard_demoted: corneal epithelial cell n_shared=2 needs 3`（簇 0、3） | 簇 0/3（真值角膜上皮）回到 corneal epithelial cell → 簇级 38.89→50% | 纯 bug 级；须 28 卷回归不降 |
| K2 | **对齐件 kept_separate 语义**：父术语（CL:1000432 conjunctival epithelial cell）给一个 `subsumed_we_coarser` 状态 | 簇 4/9（7,809 细胞）首候选名与真值同名，被冻结对齐件判 unmappable | 宽口径 +2 簇（→ 若 K1 也落地，9→11/18=61%）；严格不动 | **口径决定，PI 裁**；须写进 v2 对齐件 + errata，不动 v1 冻结件 |
| K3 | **知识补件（只在有 CL 术语的范围内）**：眼表免疫类 marker（cluster 16 现属应激/低质量）、abstain 理由字段化 | abstain 3 簇里 cluster 14 的 top gene 全是 MT-（低质量，拒答是对的）；cluster 5/16 需核 | 小；先把「拒答是否正确」写清楚，不为好看去补 | 28 卷不降 |
| K4（可选） | `EYEKB_SPECIFICITY_RANK` 真开测：KB 通道只看 top10 交集、无特异性分母 | 现默认 OFF（core 开关） | 未量 | 默认 OFF 不得顺手开，须回归门+预注册 |

**不做的**：LPC / Limb.supra 两个真值类没有 CL 术语 → 永远只能是 unmappable；不为了好看自造 CL 词条。
**不建议做的**：为让 KB 好看而调 min_shared/margin 数值 —— 是改判据，禁。

## 2. 树侧（CN-v2 → CN-v4 的叶表）

事实（逐条核对）：
- CN-v2：19 叶 / 9 major / 22,869 参考细胞（**每叶 1500 均衡**），来源 chen_limbus 11,664 / chen_sclera 5,850 /
  chen_cornea 3,697 / chen_snrna 1,240 / sanes_cornea 202 / chen_pub 158 / sanes_csw 58。
- 19 叶是：B / Schwann / capillary endo / **conjunctival epithelial cell** / corneal endothelial cell /
  endo of artery / endo of lymphatic / endo of venule / **epithelial cell** / fibroblast / keratocyte /
  lymphocyte / macrophage / mast cell / melanocyte / monocyte / myelinating Schwann / pericyte / smooth muscle。
  → **没有 corneal epithelial cell，没有 goblet cell**。
- 读数后果：簇 0/3（角膜上皮）落进泛叶 `epithelial cell`（subsumed）；簇 17（goblet）落成一、`conjunctival epithelial cell`；
  簇 1（角膜上皮 550 细胞）落成 conjunctival epithelial cell。

| 步骤 | 内容 | 备注 |
|---|---|---|
| T1 | 去源数据（chen_* / sanes_*，均在盘上）核：它们本来有没有 cornea ep / goblet 的注释？ | 有 → 重算 marker 表，19→21 叶（CN-v4）；无 → 要一份新的公开眼表参考卷（>1GB 走 PI 批） |
| T2 | 加叶后重跑 28 卷回归门 + CN 系内既有读数（不降） | 门 |
| T3 | 预期：3 簇（0/3/17，共 3,467 细胞）回正 → 簇级 77.78→94.4%、严格 61.11→77.78% | **只是设计目标，非承诺** |
| T4 | LPC / Limb.supra 仍无 CL → 给不出（树侧同样受 CL 上限约束） | 如实登记 |

## 3. 评测/口径侧（两边共用）

| # | 项 | 目的 |
|---|---|---|
| E1 | 聚类分辨率**并列敏感性**：默认 Leiden = 18 簇 vs 作者 22 簇；4/18 混合簇（modal_frac<0.8）。按 N≈22 重跑一臂，**只作并列、不动主轨** | 看结论是不是分辨率产物 |
| E2 | 判别力记：报告里 fixed「N=18 等权簇级 + 22,042 细胞级」两单位（已做，保持） | 别只报一个数 |
| E3 | **post-hoc 分列**：K1/K2/T1 落地后 A4 重跑读数标 `post-hoc (after fix)`，与冻结主表并列 | 防循环 |
| E4 | 下一份干净外部卷：GSE199013（中央角膜，仅 Pt14 clean）或同组织新卷 | 干净验证 |

## 4. 执行顺序与代价

| 波 | 内容 | 谁 | 估时 | 前置 |
|---|---|---|---|---|
| W-KB-1 | K1（机制修）+ 28 卷回归门不降 + A4 post-hoc 读数单列 | AGENT_ROLE | 1–2 天 | 无（bug 级） |
| W-ALIGN | K2 口径决议（PI 一句话） | PI 裁 → 卡 | 0.5 天 | **PI** |
| W-TREE | T1 先只读核源数据 label → 有则重建 CN-v4 | AGENT_ROLE | 2–4 天 | 无（只读核） |
| W-KB-2 | K3 眼表免疫/补件（范围待 T1 结果） | AGENT_ROLE | 1–2 天 | T1 |
| W-E | E1 分辨率敏感性 | AGENT_ROLE | 1 天 | 无 |

## 5. 这份方案要 review 的三个点
1. K1 的修法（按库声明作用域过滤 incumbent）会不会在别的组织把已有的正确类打乱（28 卷回归门够不够）。
2. K2 把父术语算 subsumed_we_coarser：有没有把"名字像"误当对的先例风险（该不该要求 CL 前缀一致）。
3. T1 若源数据没有那两类 label，是否值得另开参考卷（外审第 1 月意见是"禁重建树/扩库"，但 PI 要求修）——
   请裁决边界。
