口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF【KB-EXTCOHORT-SCOUT】新独立外部卷筛查（REVIEWER_LLM 12-23 T3 第三件）

来源：REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` §6.4：优先级 = **新的、未参与开发的成人眼表匹配研究**（最好同时含角膜、结膜、角膜缘类别，能区分细分收益与邻近类别损失）> 过门 B1 > Pt14。

## 只读筛查（不下载、不评分）
1. 继续在 GEO / CELLxGENE / ArrayExpress / HRA / SRA 元数据层搜：**成人**（≥18y）眼表（cornea / conjunctiva / limbus / ocular surface）单细胞或单核，3′ 或 10x 均可，**有作者逐细胞标签 + 供者号**，且**不在** EyeKB registry / evalset / 参考树建造语料 / baseline 供者池里。
2. 每个候选填**七维独立性 + 隐性循环**表（沿用 `plans/coord_20261221/p0_4_prereg_20261221/INDEPENDENCE_REGISTRY_A4_filled.tsv` 的列）。
3. 输出：候选表 TSV（来源号、细胞数、供者数、平台/计数模式、标签粒度、体积、独立性七维、是否已用过）+ 结论：有合格候选 / 无。
4. 若一个都不合格，按 REVIEWER_LLM 的 No-Go 写清楚「第一周仍无合格研究 ⇒ 停止扩搜」的建议，不硬凑。

## 边界
- 只读元数据；**不下载任何数据文件**；不改 kb/、不改树、不碰 A4（A4 对后续版本已被消耗）。
- 产物落 `/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/`；收口 kanban_complete。
