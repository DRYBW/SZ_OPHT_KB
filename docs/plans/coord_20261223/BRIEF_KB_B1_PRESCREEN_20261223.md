口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

# BRIEF【KB-B1-PRESCREEN】B1 胎视网膜 条件性下载 + 六道预筛门（REVIEWER_LLM 12-23 T6；PI 2026-12-23 批「okokok」）

来源：REVIEWER_LLM `OUT_CNV4_RULING_20261223.md` §6.2；预注册 `plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_B1_CXG_c8cba7d2_v1.0.md`；清单 `plans/external_cohort_scout_20261221/DOWNLOAD_APPROVAL_LIST_M1_20261221.tsv`。
对象：CELLxGENE collection `c8cba7d2` 三件 h5ad — `97fc8fab`（2.47 GB）/ `72d789d6`（2.27 GB）/ `02c49c0f`（0.57 GB）；人胎视网膜 snRNA，402,993 核，30 供者，10x 3′ v3，10–18 pcw，10 粗类作者标签（CXG cell_type）。

## 批准范围（PI 已批，逐件写进 00_approval/APPROVAL_CHECK.txt）
- 只下这三件（合计约 5.3 GB；如只下主卷 97fc8fab 2.47 GB 即可判预筛，先只下主卷，另两件等预筛结论再定——不必一次全下）。
- 单流 + `--limit-rate 2M` + 串行 + 卷间冷却 + 断点续传；sha/字节数核对。
- **条件性许可**：首次读取**只限输入与元数据检查**（obs 列名、供者列、样本数≠供者数、标签层级、counts 层、基因标识、预处理记录）；**不做真值评分、不跑注释、不碰准确率**。

## 六道预筛门（逐门 ✅/❌ + 证据，落表）
1. 研究问题匹配：存在明确要验证的胎视网膜 / 跨输入模式（snRNA）系统主张（对应 DEV-RET-v1 / DEV-EYE-v1，不是成人 RET-v1 / CN 眼表）
2. 输入可用：计数层可用、单核计数来源明确、基因标识与预处理记录齐
3. 作者标签可用：能拿到足够粒度的**作者原始标注**，不只是平台统一 CL 标签（核实 CXG cell_type 是不是 author-submitted）
4. 独立性可审计：研究 / 供者 / 参考来源 / 隐性标签转移循环可检查（30 供者 vs 基线供者池 0/603 重叠复核）
5. 评价单位可用：能做供者级 / 研究级归因（不是只有一个巨大细胞级百分比）
6. 域适配规则已冻结：适用于胎期 snRNA 输入的评价协议已预先写死（不得把成人眼表 CN 的兼容性直接移植）

## 产物与收口
`/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/`：下载记录（url/字节/sha/速率）、六门表 TSV、obs 列清点、结论（合格 / 条件合格 / OUT_OF_DOMAIN / UNASSESSABLE）。
结论为不合格也照实登记（REVIEWER_LLM：不得因体量大强行纳入正向汇总）。收口 kanban_complete。
不做：不评分、不改任何判据、不建新树、不动 kb/。
