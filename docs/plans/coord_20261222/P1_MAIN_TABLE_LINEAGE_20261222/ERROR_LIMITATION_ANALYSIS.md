口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# 误差与限制分析 · A4 = GSE299152（KB 默认路径，簇级主口径 N = 18）

卡 `t_f846504b`（AGENT_ROLE，2026-12-22）｜主结果表 `MAIN_RESULT_TABLE.tsv`｜敏感性 `SENSITIVITY_KEPT_SEPARATE.tsv`｜
上游报告 `09_report/REPORT_P0_4_A4_20261222.md`（读数已冻结，不改）。

本节只做**逐簇归因**与**能与不能改的清单**；不改任何判据、不改主轨 38.89%。

## 0. 总览（KB 臂）

| weight | N | same_cl | subsumed | mismatch | abstain | unmappable | wide_pct | strict_pct | coverage_pct |
|---|---|---|---|---|---|---|---|---|---|
| cluster | 18 | 7 | 0 | 4 | 3 | 4 | 38.89 | 38.89 | 61.11 |
| cell | 22042 | 7615 | 0 | 3673 | 8532 | 2222 | 34.55 | 34.55 | 51.21 |

非 same_cl 的 11 个簇（簇级判定，逐簇列出）：

| cluster | n_cells(labelled) | modal_frac | mixed | truth(label → CL) | KB top1 | n_shared | shared_genes | align_status | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 2261 | 0.9023 | no | Cornea ep. → CL:0000575 | Granulocyte | 1 | TGFBI | mapped | **mismatch** |
| 3 | 1127 | 0.8811 | no | Cornea ep. → CL:0000575 | Pericyte | 1 | IGFBP7 | mapped | **mismatch** |
| 4 | 3343 | 0.9988 | no | Conj. ep. → CL:1000432 | conjunctival epithelial cell | 5 | WFDC2;LCN2;CXCL17;KRT7;AQP5 | kept_separate | **unmappable** |
| 5 | 499 | 0.98 | no | Conj. ep. → CL:1000432 | — | — | — | no_candidate | **abstain** |
| 9 | 4541 | 0.9844 | no | Conj. ep. → CL:1000432 | conjunctival epithelial cell | 3 | KRT13;IGFBP3;SFN | kept_separate | **unmappable** |
| 10 | 1541 | 0.7229 | yes | LPC → — | Conj_epithelium_suprabasal | 2 | KRT15;KRT14 | mapped | **unmappable** |
| 11 | 312 | 0.3782 | yes | Conj. ep. → CL:1000432 | Granulocyte | 1 | TGFBI | mapped | **mismatch** |
| 12 | 772 | 0.8588 | no | Limb.supra → — | progenitor cell | 4 | KRT15;KRT5;CLU;CXCL14 | mapped | **unmappable** |
| 14 | 45 | 0.7111 | yes | Conj. ep. → CL:1000432 | — | — | — | no_candidate | **abstain** |
| 15 | 154 | 0.513 | yes | Fibro → CL:0000057 | Pericyte | 1 | IGFBP7 | mapped | **mismatch** |
| 16 | 104 | 0.9904 | no | Immune → CL:0000738 | — | — | — | no_candidate | **abstain** |

## 1. 4 个 mismatch：都是「n_shared = 1 的最低证据 + 候选错配」，不是缺类

| cluster | n_cells | truth | KB top1 | n_shared | shared gene(s) | 同分候选数 | 候选 tie | mixed |
|---|---|---|---|---|---|---|---|---|
| 0 | 2261 | Cornea ep. (CL:0000575) | Granulocyte | 1 | TGFBI | 1 | Granulocyte(TGFBI) | no |
| 3 | 1127 | Cornea ep. (CL:0000575) | Pericyte | 1 | IGFBP7 | 3 | Pericyte(IGFBP7), Granulocyte(TGFBI), Keratocytes(ALDH3A1) | no |
| 11 | 312 | Conj. ep. (CL:1000432) | Granulocyte | 1 | TGFBI | 1 | Granulocyte(TGFBI) | yes |
| 15 | 154 | Fibro (CL:0000057) | Pericyte | 1 | IGFBP7 | 2 | Pericyte(IGFBP7), pDC(TCF4) | yes |

机制（逐条从盘上读出）：

- **4/4 的 `n_shared` 都是最小值 1**：候选类与簇 top-10 marker 之间只共享 1 个基因。
- 该唯一的共享基因是 **TGFBI**（c0/c11 → Granulocyte）或 **IGFBP7**（c3/c15 → Pericyte）；其中 c3 是 3 类并列（Pericyte/Granulocyte/Keratocytes 各 1 基因）、c15 是 2 类并列（Pericyte/pDC 各 1 基因），KB 的 `celltype_ranking` 顺序把 Pericyte 排在了第一位。
- `n_kb_lacks_class = 0`（4 个 mismatch 的真值支系在 KB 默认 10 库中都有类）→ 不是「库里没有这个类」，是**候选在最低证据层的排序/平票**。
- 混合度的影响：c11（modal_frac 0.3782，7 个作者标签）与 c15（0.513）的簇众数本身不稳定；c0（0.9023）与 c3（0.8811）是干净簇。

## 2. 3 个 abstain：候选取值全零（无任何类与 top-10 marker 共享基因）

| cluster | n_cells(labelled) | n_total | unlabelled | modal_frac | truth | top-10 markers | KB ranking |
|---|---|---|---|---|---|---|---|
| 5 | 499 | 914 | 415 | 0.98 | Conj. ep. | MYO5B, AKAP13, IKZF2, PDLIM5, B4GALT5, LMO7, PTPN13, ITGB8, DENND1B, JMJD1C | empty |
| 14 | 45 | 1220 | 1175 | 0.7111 | Conj. ep. | MT-CO1, MT-CO2, MT-CO3, MT-ATP6, MT-CYB, MT-ND4, MALAT1, MT-ND2, MTRNR2L12, MT-ND1 | empty |
| 16 | 104 | 125 | 21 | 0.9904 | Immune | VIM, SRGN, FTL, HSPA1A, HSP90AA1, HSPH1, HSPD1, LAPTM5, CD83, LCP1 | empty |

- c5（499 个有标签细胞）：top-10 是通用/结构基因（MYO5B、AKAP13、IKZF2…），与 91 个候选类零交集 → 空 ranking。
- c16（104 个有标签细胞，真值 Immune）：top-10 是 VIM/SRGN/FTL/HSPA1A…，同样零交集；公平基线在此簇用 1 基因并列（6 类并列、字典序最小）选了 Astro → mismatch，说明这类簇的 top-10 信号本身弱。
- c14（45 个有标签细胞 / 簇总 1220，**1175 个（96.3%）细胞无作者标签**）：top-10 全是线粒体基因（MT-CO1…），是低质量/环境 RNA 型簇；它同时也是混合簇（modal_frac 0.7111）。

## 3. 4 个 unmappable：两条完全不同的机制（预测侧 2 + 真值侧 2）

| cluster | n_cells(labelled) | truth | truth CL | KB top1 | align_status | cl_id | verdict | 机制 |
|---|---|---|---|---|---|---|---|---|
| 4 | 3343 | Conj. ep. | CL:1000432 | conjunctival epithelial cell | kept_separate | — | unmappable | P: 预测侧 kept_separate（cl_id=None） |
| 9 | 4541 | Conj. ep. | CL:1000432 | conjunctival epithelial cell | kept_separate | — | unmappable | P: 预测侧 kept_separate（cl_id=None） |
| 10 | 1541 | LPC | — | Conj_epithelium_suprabasal | mapped | CL:1000432 | unmappable | T: 真值侧无 CL 术语 |
| 12 | 772 | Limb.supra | — | progenitor cell | mapped | CL:0011026 | unmappable | T: 真值侧无 CL 术语 |

- **预测侧（c4、c9，合计 7884 个有标签细胞 = 35.77% 的细胞分母）**：KB 首候选 `conjunctival epithelial cell` 的 `cl_id_observed` = CL:1000432，与真值 CL 相同；但冻结对齐件把该名记为 `kept_separate`（`cl_id=None`，理由：它是三个 production layer 描述符的父术语），按预注册 §3.1「对齐状态 ≠ mapped → unmappable」判。**不是 KB 猜错簇，是映射层判下不来**。量化见 `SENSITIVITY_KEPT_SEPARATE.tsv`：两种并排读法下簇级宽口径 9/18 = 50.0%（R1 严格同 50.0%，R2 严格维持 38.89%）；主轨 38.89% 不变。
- **真值侧（c10、c12）**：`LPC`（limbal progenitor cells）与 `Limb.supra`（limbal suprabasal epithelial cells）在冻结 `resolve_label` 里无 CL 命中（`LABEL_MAP_A4_v1.tsv` status=unmappable）→ 真值 CL 为空 → 任何预测都记 unmappable。这两个簇的预测侧其实有候选（c10 Conj_epithelium_suprabasal、c12 progenitor cell），**但在现行判据下不可能得分**。
- **口径披露（不改主轨）**：细胞级 `rel(t,p,present=bool(p))` 与簇级 `rel(t,p,present=bool(kb_raw))` 的 `present` 判法不同，使 kept_separate 的 c4/c9 在**簇级记 unmappable、细胞级记 abstain**：细胞级 abstain 8,532 = 7884（两簇 4/9）+ 648（簇级 abstain 三簇）。这条只影响细胞级 abstain/unmappable 的拆分，**不影响簇级主读数**；R1 读法顺带消除该拆分（abstain 回到 648）。

## 4. 4/18 混合簇（modal_frac < 0.80）的影响

| cluster | n_cells | modal_frac | n_author_labels | tie_labels | truth mode | KB verdict |
|---|---|---|---|---|---|---|
| 10 | 1541 | 0.7229 | 7 | LPC | LPC | unmappable |
| 11 | 312 | 0.3782 | 7 | Conj. ep. | Conj. ep. | mismatch |
| 14 | 45 | 0.7111 | 3 | Conj. ep. | Conj. ep. | abstain |
| 15 | 154 | 0.513 | 2 | Fibro | Fibro | mismatch |

- **4 个混合簇全部落在非 same_cl**（mismatch 2：c11/c15；abstain 1：c14；unmappable 1：c10）；**7 个 same_cl 簇全部是干净簇**，modal_frac 最低 0.8909（c1）。本样本里「干净 vs 混合」与「对 vs 不对」完全分离。
- 11 个非 same_cl 簇里 4 个是混合簇；混合簇合计 2052 个有标签细胞（9.31% 的细胞分母）。
- **只作描述、不得替代主读**：干净簇 14 个子集上 KB 宽口径 7/14 = 50.0%、覆盖率 9/14 = 64.29%；这是事后子集（按 modal_frac 切），**不能**用作主口径，也不能据此剔除混合簇。

## 5. 逐供者梯度可由 kept_separate 簇占比解释（不是供者生物学）

| donor | n_cells | cells in kept_separate clusters (c4/c9) | share | abstain | wide_pct | strict_pct |
|---|---|---|---|---|---|---|
| Donor2046 | 5692 | 1005 | 17.7% | 1173 | 37.4 | 37.4 |
| Donor2206 | 10037 | 4670 | 46.5% | 5044 | 28.26 | 28.26 |
| Donor3748 | 6313 | 2209 | 35.0% | 2315 | 41.98 | 41.98 |

细胞级 wide 的供者极差 [28.26, 41.98] 与 kept_separate 簇占比（17.7% / 46.5% / 35.0%）同序；仅 3 个供者，bootstrap CI 近似极差（见 `TABLE_D_per_donor.tsv`），不足以谈研究间泛化。

## 6. 下一步：能改的 与 不能改的

### 可以改（每项都要另立卡 + 预注册；本卡只登记，不动判据）

1. **对齐件的 `kept_separate` 决定**（c4/c9）：可以做一个新版本对齐件（把 `conjunctival epithelial cell` 作为 CL 键，或为评分器加「父术语承认」规则）——须独立预注册 + 重跑对齐；敏感性读数（簇级 50.0%，细胞级 69.98%）已备好，**不得在本卡内直接换主轨**。
2. **KB 候选平票排序**（c3/c15 并列 1 基因；现由 `celltype_ranking` 顺序决定）：可明确「平票 → abstain」或写死 tie-break；这是标注器行为变更，须另卡 + 重跑 05_kb。
3. **真值侧两个无 CL 类别**（LPC / Limb.supra，c10/c12）：需本体映射裁决（或新 CL 术语）；非评分器能修。
4. **abstain 三簇的 marker 覆盖**（c5/c16 top-10 与 91 类零交集；c14 为线粒体基因簇）：需新 marker 库或簇方案变更（另卡）。
5. **c14 低质量簇**：作者 QC 已剔除该簇 96.3% 细胞 → 属数据层，不在评分层修。

### 不能改（改了就是看结果改判据；一律禁止）

- 把 abstain / unmappable 从分母剔除后再报「条件一致率」当主读（覆盖率 61.11% 已并列给出，不可替代主读）；
- 改 N=18（换分辨率、并簇、剔除混合簇）；
- 把严格档当主口径 / 用严格档判阴性（口径令）；
- 把 CN-v3 诊断臂读数（闸 OUT_OF_DOMAIN）当主证据；
- 把敏感性 R1/R2 当主轨（主轨维持 7/18 = 38.89%）；
- 把 4/18 混合簇剔除后报 50.0% 作主读；
- 把单研究 3 供者的读数写成研究间泛化结论。

## 7. 其余限制（与上游报告 §15 一致，不重复展开）

单一研究（3 供者、22,042 个有标签细胞）；D2 counting definition = unknown（h5 无 exon/intron 层）；作者 10 个粗类，簇级真值取众数；无显著性检验（预注册 §0.4）；B1（CXG）未批未下载，本卷不含 B1 任何读数；对外说法仍为 LIMITED_INDEPENDENT_WITH_DISCLOSURE。

---

生成脚本：`scripts/03_build_error_analysis.py`（逐簇归因从 `PER_CLUSTER.tsv` + `annotation_evidence_report.json` 现读）。
