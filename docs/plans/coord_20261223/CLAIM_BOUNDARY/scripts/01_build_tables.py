#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLAIM_BOUNDARY / 01_build_tables.py
生成 CLAIMS_v2.tsv + BANNED_PHRASES.tsv（幂等、只写本目录）。

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。

只读汇总件：本脚本不含任何新计算，所有数字与判词均来自下列盘上文档的原文/原表：
  - plans/coord_20261221/review_20261221/OUT_KB_STATUS_GUIDANCE_20261221.md   (gpt-6.3-REVIEWER_LLM 12-21 回稿)
  - plans/coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md                (gpt-6.3-REVIEWER_LLM 12-23 回稿)
  - plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md   (A4 冻结主表三臂)
  - plans/coord_20261222/evalmap_land/REPORT_EVALMAP_LAND_20261222.md          (EVAL_MAPPING_v1)
  - plans/coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/REPORT_CN_V4_DEV_20261222.md (CN-v4 开发件)
  - plans/coord_20261223/EVALCALIB/REPORT_EVALCALIB_20261223.md + 05_VOL8_PROVENANCE.md
  - plans/coord_20261221/evidence_channel_gap_20261221/REPORT_EVIDENCE_CHANNEL_GAP_20261221.md
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

CALIBER = ("口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；"
           "严格档只作并列，不得用于承重或判阴性。")

# ---------------------------------------------------------------- CLAIMS_v2
# verdict ∈ {可写, 需限定, 不能写}
C = []
def add(cid, topic, verdict, claim_zh, anchor, english, note):
    assert verdict in ("可写", "需限定", "不能写"), verdict
    C.append(dict(claim_id=cid, topic=topic, verdict=verdict, claim_zh=claim_zh,
                  evidence_anchor=anchor, english_wording=english, boundary_note=note))

A4T = "coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.md §1"
A4TSV = "coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222/MAIN_RESULT_TABLE.tsv"
R21 = "coord_20261221/review_20261221/OUT_KB_STATUS_GUIDANCE_20261221.md"
R23 = "coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md"
EV = "coord_20261222/evalmap_land/REPORT_EVALMAP_LAND_20261222.md"
EVTSV = "coord_20261222/evalmap_land/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv"
CN4 = "coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/REPORT_CN_V4_DEV_20261222.md"
CAL = "coord_20261223/EVALCALIB/REPORT_EVALCALIB_20261223.md"
VOL8 = "coord_20261223/EVALCALIB/05_VOL8_PROVENANCE.md §4"
GAP = "coord_20261221/evidence_channel_gap_20261221/REPORT_EVIDENCE_CHANNEL_GAP_20261221.md"
PEA = "coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221/metrics.json"
WRD = "coord_20261222/cl_eval_mapping/06_WORDING_AND_BOUNDARY.md"

# --- A4 冻结主表三臂 -------------------------------------------------------
add("C01", "A4 冻结主表", "可写",
    "A4 冻结主表三臂簇级宽口径一致率：KB 默认注释器 38.89%（7/18）、CN-v2 参考树 77.78%（14/18）、公平 marker 重叠基线 27.78%（5/18）；N=18 个冻结 Leiden 簇。",
    f"{A4T} 行 kb/tree_cnv2/baseline（weight=cluster）；{A4TSV}",
    "On the frozen external study A4 (N = 18 frozen Leiden clusters), agreement with author annotations under the wide criterion (exact + ancestor/descendant) was 38.89% (7/18) for the default KB annotator, 77.78% (14/18) for the CN-v2 reference tree, and 27.78% (5/18) for the fair marker-overlap baseline.",
    "宽口径 = same_cl + subsumed；abstain 与 unmappable 一律留在分母（KB: abstain 3 / unmappable 4）。这是主表，不得改成 EVAL_MAPPING_v1 后的数字。")
add("C02", "A4 冻结主表", "需限定",
    "细胞级读数（附注）：KB 34.55%（7,615/22,042）、CN-v2 85.64%（18,877/22,042）、基线 14.07%（3,102/22,042）。",
    f"{A4T} weight=cell 三行；{A4TSV}",
    "As a context-only footnote, cell-level agreement was 34.55% (KB), 85.64% (CN-v2) and 14.07% (baseline) over 22,042 author-labelled cells; cells are not independent replicates and the cluster remains the reporting unit.",
    "W: 必须写明「细胞级是附注、细胞不是独立重复、最小报告单位是簇」；不可只报细胞级。")
add("C03", "A4 冻结主表", "需限定",
    "严格档并列（簇级，same_cl 口径）：KB 38.89%、CN-v2 61.11%（11/18）、基线 27.78%。",
    f"{A4T} strict_pct 三行；{CAL} §2 原子六分类；{CAL} tables/02_METRIC_CATALOG.tsv",
    "Under strict_exact_only_v1 (exact CL identity only) the cluster-level figures are 38.89% / 61.11% / 27.78%.",
    "W: 严格档只能并列呈现并带机器可读定义名（strict_exact_only_v1 或 strict_same_plus_pred_ancestor_v1）；三处历史「严」定义不同（8 卷 = same+anc、A4 = same、28 卷 = same_cl），不得无修饰统称 strict accuracy。")
add("C04", "A4 冻结主表", "需限定",
    "覆盖率（留分母）：KB 61.11%、CN-v2 88.89%、基线 50.0%；abstain / unmappable 不做排除法。",
    f"{A4T} 表 coverage_pct 列；{CAL} §1 字段 8 denominator_policy",
    "Coverage (retained in the denominator) was 61.11% / 88.89% / 50.0%; abstain and unmappable outcomes were kept in the denominator throughout.",
    "W: 不得事后剔除 abstain/unmappable 把 7/18 改分母成更好看的比例；条件一致率只可并报。")
add("C05", "A4 冻结主表", "需限定",
    "闸状态：tree_cnv2 臂 COMPATIBLE（C1=0.924、C2=0.038、C3=0.828）；KB 与基线臂 NOT_APPLICABLE（marker-only，无查询矩阵）。",
    f"{A4T} §2 闸状态表；{R21} §3.2/§3.3",
    "The reference-transfer arm satisfied the pre-defined count-profile comparability rule (C1 = 0.924, C2 = 0.038); the marker-only arms (KB, baseline) have no query matrix and are therefore NOT_APPLICABLE rather than 'passed'.",
    "W: 「NOT_APPLICABLE」不得写成「通过闸」；C1/C2 只作预定义可比性规则，不得写成「已验证的适用域预测器」或「超阈值必然失效」。")
add("C06", "A4 冻结主表", "不能写",
    "把 CN-v3 诊断臂（72.22% 簇级 / 87.25% 细胞级）当准确率或第四臂写进主表。",
    f"{A4T} §4b 诊断臂；{R21} §5.3",
    "(omit) CN-v3 is an OUT_OF_DOMAIN diagnostic arm and must not be reported as accuracy.",
    "CN-v3 闸 OUT_OF_DOMAIN（C1 0.837 / C2 0.712 / C3 0.155），只能进补充材料作诊断。")
add("C07", "A4 冻结主表", "不能写",
    "把 GSE142449 的 70.0%（20 查询簇中 14 个严格一致）写成 EyeKB 的外部准确率或主结果。",
    f"{R21} §5.3；{R21} §3.3",
    "As pre-defined, GSE142449 failed the comparability rule and is reported only as an out-of-domain descriptive result (14 exact / 3 discordant / 2 abstain / 1 unmappable out of 20 query clusters); it is not an accuracy estimate.",
    "域外数据只能作描述性披露；不得写「EyeKB 外部准确率为 70%」「即使计数模式不一致也能稳定达到 93%」。")
add("C08", "A4 冻结主表", "不能写",
    "把「默认 KB 注释器稳健优于简单 marker 重叠基线」作为主要结论。",
    f"{R23} §T3 第一件 Go/No-Go；{CAL} §6 Go/No-Go 自查",
    "Because the comparison reverses with the evaluation mapping, we do not claim that the default KB annotator outperforms the simple marker-overlap baseline; the point estimate of the CN-v2 tree arm remains the highest under both mappings on A4, and that observation is restricted to this single study.",
    "No-Go 条件命中：排名随未解决的映射选择反转 ⇒ 该主张不得承重。EVALCALIB §6 原句：「⇒ 论文不得把「KB 相对基线的优势」作为主要结论。」")

# --- A4 独立身份与消耗 ------------------------------------------------------
add("C09", "A4 身份", "可写",
    "A4 原冻结三臂（KB 默认注释器 / CN-v2 / marker 基线）保留其原独立外部评价身份。",
    f"{R23} §6.1 表「被评价对象 → A4 的证据身份」三行前 3 行；{R23} 最终裁决清单",
    "The three originally frozen arms (default KB annotator, CN-v2, marker-overlap baseline) retain their original status as an independent external evaluation.",
    "前提：原始时间线、冻结事实与独立性审查成立（七维独立性检查未在送审件中逐项展示，不得代替其认证）。")
add("C10", "A4 身份", "可写",
    "A4 的外部来源身份未消失，但对后续版本（EVAL_MAPPING_v1、CN-v4、R2、按 A4 归因改过的注释器）的独立检验资格已被消耗。",
    f"{R23} §6.1；{R23} 最终裁决清单",
    "A4 has not lost its identity as an external source, but its eligibility as an independent test for any subsequent version has been consumed; results from EVAL_MAPPING_v1, CN-v4, R2 or a later annotator revised in response to A4 error analysis are development or sensitivity evidence.",
    "不得因为换盲评人员、重跑一次或暂时隐藏真值就恢复新版本的独立资格。")
add("C11", "A4 身份", "需限定",
    "A4 = 1 项研究、3 个供者（18 簇 / 22,042 有作者逐细胞标签的细胞）。",
    f"{R23} §6.1 末段；{A4T} §0 N 与分母；{A4T} §3 盲件 3/3 供者对齐",
    "A4 is a single study with three donors (18 clusters; 22,042 author-labelled cells); it is a valuable external reference but not an error-free ground truth and not a multi-study validation.",
    "W: 必须写明「1 研究 3 供者」，不得称多中心/多研究外部验证。")
add("C12", "A4 身份", "不能写",
    "把 A4 的 3 个供者当作 3 个独立外部研究，或用「多中心外部验证」描述 A4。",
    f"{R23} §6.1；{R21} §7.2 统计单位",
    "(write instead) a single study with three donors.",
    "统计单位优先研究级/供者级，不把细胞内数当独立重复。")

# --- EVAL_MAPPING_v1 -------------------------------------------------------
add("C13", "EVAL_MAPPING_v1", "可写",
    "EVAL_MAPPING_v1 = 评测体系修订（evaluation-mapping revision），是检查 A4 错误案例后的事后（post-hoc）修订与敏感性分析，不构成修订版的独立外部验证。",
    f"{EV} §5；{WRD}；{EVTSV} reading_id=POSTHOC_EVALMAP_V1 行（is_main_track=NO, post_hoc=YES）",
    "EVAL_MAPPING_v1 is a post hoc revision of the evaluation mapping, derived after inspecting the A4 error cases; its readings are reported separately as a sensitivity analysis and do not constitute an independent external validation of the revised mapping.",
    "必须同时说明修订内容：91 行 label 底册的评测侧 CL 映射（79 same / 7 resolved_by_review / 5 no_acceptable_cl_mapping）。")
add("C14", "EVAL_MAPPING_v1", "不能写",
    "把 EVAL_MAPPING_v1 称作 errata、bug fix、「修复」或「修复后」。",
    f"{EV} §5；{WRD}；{R23} §2.1",
    "(write instead) evaluation-mapping revision / post hoc sensitivity analysis.",
    "这是评价体系修订，不是数据或代码 bug 修复。")
add("C15", "EVAL_MAPPING_v1", "不能写",
    "「修复后 KB 准确率提高至 50%」（或 69.98%）、「泛化性能提高 11.11 个百分点」、「重新对齐 CL 后模型识别了更多细胞」。",
    f"{EV} §5 禁写清单；{R23} §T3 第一件",
    "(write instead) the post hoc reading under the revised evaluation mapping is 9/18 = 50.00% at cluster level; this is a property of the scoring rule, not an improvement of the annotator.",
    "冻结主表永久保留（KB 38.89 / CN-v2 77.78 / 基线 27.78），未改一字。")
add("C16", "EVAL_MAPPING_v1", "可写",
    "方法学发现：评测映射政策足以反转 KB 与简单基线的相对排名 —— A4 簇级由 +11.11 pp（38.89 vs 27.78）变为 −5.56 pp（50.00 vs 55.56），细胞级由 +20.48 pp（34.55 vs 14.07）变为 −7.46 pp（69.98 vs 77.44）。",
    f"{R23} §T3 第一件表格；{EV} §4 表格（KB/基线行）；{EVTSV}",
    "A change in the evaluation mapping policy alone reverses the comparison between the KB annotator and the simple marker baseline on A4 (cluster level: +11.11 pp to -5.56 pp; cell level: +20.48 pp to -7.46 pp); this is a comparison reversal, not a numerical perturbation.",
    "这是 REVIEWER_LLM 点名的「主要方法学发现」，可进主文敏感性分析（§5.1 落位）。不得反过来说成「所以原来的 38.89% 是错的」。")
add("C17", "EVAL_MAPPING_v1", "需限定",
    "EVAL_MAPPING_v1 下的 A4 单列读数：KB 9/18 = 50.00%（细胞级 69.98%）、基线 10/18 = 55.56%（细胞级 77.44%）、CN-v2 臂不变（14/18 = 77.78%，细胞级 85.64%）。",
    f"{EV} §4 表格；{EVTSV} POSTHOC_EVALMAP_V1 8 行",
    "Under EVAL_MAPPING_v1 the post hoc cluster-level agreement is 50.00% (9/18) for KB, 55.56% (10/18) for the baseline, and unchanged at 77.78% (14/18) for the CN-v2 tree arm.",
    "W: 只能标 post-hoc、单列、is_main_track=NO；三臂套同一规则（同一关系函数 + 同一守卫 + 同一分母）。")
add("C18", "EVAL_MAPPING_v1", "需限定",
    "CN-v2 在 A4 两种映射下均具有最高的一致率点估计（77.78%）。",
    f"{R23} §T3 第一件末段",
    "The CN-v2 tree arm has the highest agreement point estimate under both mappings on A4; this observation is restricted to this single study and is not a general claim.",
    "W: 必须带「仅限该研究」。")
add("C19", "EVAL_MAPPING_v1", "需限定",
    "EVAL_MAPPING_v1（评测侧 label→CL）与 CN-v4 的 R1/R2（预测侧 leaf→CL）是两次不同的评价干预，不得混为一项；二者组合（EVAL_MAPPING_v1 × CN-v4）未算过，是已登记缺口。",
    f"{CAL} §1 两干预对照表 + §3.4 缺口登记；{R23} §T3 ①",
    "EVAL_MAPPING_v1 (evaluation-side label-to-CL alignment) and the CN-v4 R1/R2 leaf-to-CL readings (prediction-side) are distinct evaluation interventions and are never combined; the combined cell was not computed and is registered as a gap.",
    "W: 不得假称已叠加；每个数字必须绑完整 8-元组（predictor × tree × pred map × truth map × CL × relation × unit × denominator）。")
add("C20", "EVAL_MAPPING_v1", "不能写",
    "「没有训练模型，所以不存在调参或数据泄漏」。",
    f"{CN4} §7 措辞纪律；{EV} §5",
    "(write instead) the revision was derived after inspecting the A4 error cases and is therefore post hoc.",
    "事后看 A4 错误做修订本身就是暴露，不能以「未训练」消解。")
add("C21", "EVAL_MAPPING_v1", "可写",
    "94.44% 是外审判定的算术错（重复计分），论文不复述该数字。",
    f"{EV} §4 末；{R23} §T3 第一件",
    "(omit) The 94.44% figure was judged an arithmetic double-count and is not reproduced.",
    "如遇审稿人问，照此答；不得拿它当另一套读数。")

# --- CN-v4 -----------------------------------------------------------------
CN_WORD = ("在探索性的参考树细分实验中，CN-v4 将原泛上皮参考分支重组为三个角膜上皮局部亚型及一个剩余上皮参考组。"
           "8 个数据集的 150 个簇中，宽口径一致数由 54 增至 55。28 个数据集的逐细胞评价显示，结果方向依赖于局部标签的本体映射策略："
           "采用原名称解析程序时，宽口径一致率由 30.35% 降至 29.29%；允许将新增局部标签投影至共同的角膜上皮 CL 类型时，"
           "则升至 30.89%。后者仍有 11 个数据集出现宽口径净下降。这些结果表明，参考粒度、预测标签表示与本体评价政策共同影响观测性能。")
add("C22", "CN-v4", "可写",
    "CN-v4 定位 = 探索性参考粒度与评价敏感性实验（不是正式备选参考树，也不是第四个同等地位的验证臂）。",
    f"{R23} §T5 裁决与 §5.1 论文位置表；{R23} §T1 裁决 (a)",
    "CN-v4 is reported as an exploratory reference-granularity and evaluation-sensitivity experiment; it is not a formally registered alternative reference tree.",
    "T1 裁决 (a)：本轮不登记正式 ALT；不回滚、不继续改树。")
add("C23", "CN-v4", "可写",
    "REVIEWER_LLM §5.3 结果段可直接采用（英文见右栏），逐字照抄时须保留 R1/R2 并列与 11/28 下降。",
    f"{R23} §5.3 原文；{CN4} §4–§6 支撑数字",
    CN_WORD,
    "可直接采用；不得删掉「11 个数据集仍净下降」或把方向归为单向提升。补注：本文「8 卷 150 簇」= 7 个人卷 150 簇（第 8 卷 CX17 小鼠从未被 tree 臂评分，见 C45）。")
add("C24", "CN-v4", "需限定",
    "CN-v4 参考树：22 叶 / 27,040 细胞 / 45 供者（CN-v2 为 19 叶 / 22,869 细胞）；只重组 epithelial cell 一叶，其余 18 叶逐细胞照搬。",
    f"{CN4} §0 条 1、§1 表",
    "CN-v4 reorganises a single reference leaf into three corneal-epithelial sub-leaves plus one residual epithelial group (22 leaves, 27,040 cells, 45 donors); the other 18 leaves are carried over cell-for-cell from CN-v2.",
    "W: 必须同时披露这不是「只改粒度的干净实验」：被重组分支参考细胞 1,500→5,671、占树全部细胞 6.56%→20.97%，同时改了粒度/细胞数/分支占比/叶间竞争（R23 §T1(2)）。")
add("C25", "CN-v4", "需限定",
    "A4 上 CN-v4 两套叶→CL 读法：R1 名称解析 = 宽 12/18（66.67%）/ 严 11/18（61.11%）；R2 概念回退（dev，声明）= 宽 15/18（83.33%）/ 严 14/18（77.78%）；CN-v2 冻结列 14/18（77.78%）/ 11/18（61.11%）。",
    f"{CN4} §4 表；{R23} §2.1 固定呈现表；{CN4} §4 必照写措辞",
    "In the exploratory experiment on A4 the wide agreement of CN-v4 is 12/18 (66.67%) under name parsing (R1) and 15/18 (83.33%) under the post hoc conceptual projection (R2); these are development-time sensitivity readings and do not constitute a new independent validation.",
    "W: R1 与 R2 必须并列（禁只用 R2）；必须写「检查 A4 错误案例后开展的探索性、事后再分析，不构成独立外部验证」；不得当成改进后准确率。")
add("C26", "CN-v4", "需限定",
    "8 卷面 150 簇 tree 臂配对：CN-v2 重放 54/150 宽（36.00%）→ CN-v4(R2) 55/150 宽（36.67%）；R1 下 54/150；逐簇配对原对→新错 0、原错→新对 1。",
    f"{CN4} §5 表；{CN4} tables/T05；{CAL} §5",
    "On the 7 human volumes (150 re-clustered clusters) the paired tree-arm replay gives 54/150 wide agreement for CN-v2 and 55/150 for CN-v4 under R2 (54/150 under R1); the paired change is 0 correct-to-incorrect and 1 incorrect-to-correct cluster.",
    "W: 写「7 个人卷 150 簇」（第 8 卷 CX17 小鼠未被 tree 臂评分）；「0 损 1 益」不是非劣效证明（见 C47）。")
add("C27", "CN-v4", "需限定",
    "28 卷 1,511,831 细胞逐细胞配对：R1 宽 30.35%→29.29%（−16,126 细胞）；R2 宽 30.35%→30.89%（+8,111 细胞）；R2 下 11/28 卷宽口径净下降、3/28 卷严口径净下降。",
    f"{CN4} §6 表；{CN4} tables/T06；{CAL} §4 逐卷归因",
    "At cell level across 28 datasets (1,511,831 cells) the direction of change depends on the mapping policy: 30.35% -> 29.29% under R1 and 30.35% -> 30.89% under R2, with net decreases in 11 of 28 datasets under R2.",
    "W: 必须并列 R1/R2 与 11/28 下降；细胞级不是独立重复；721 簇单位对 tree 臂不可复算（无细胞→簇表），改为逐细胞配对。")
add("C28", "CN-v4", "可写",
    "映射敏感性大于净收益：同一批 CN-v4 预测仅改映射读法，28 卷宽口径细胞计数差 24,237（≈1.60 pp），约 R2 净收益（+8,111）的三倍；A4 上 R1/R2 差 3/18。",
    f"{R23} §2.1「映射敏感性比实际净收益还大」；{CN4} §6 表",
    "For the same CN-v4 predictions, changing only the mapping reading shifts the 28-dataset wide cell count by 24,237 cells (about 1.60 percentage points), roughly three times the net gain observed under R2; the direction of the gain is therefore governed by the evaluation representation.",
    "可写且应写；但不得反过来说「改善全部来自映射」——簇 1 确有有意义的预测输出变化（R23 §2.1 末）。")
add("C29", "CN-v4", "需限定",
    "非眼表暴露量：19 个非眼表卷中 16 卷出现「换到角膜叶但真值不是角膜上皮」的细胞，合计 45,257 细胞；其中 37,743 个在 CN-v2 下已是 off-branch 误判，7,514 个原判宽对（1,923 掉出宽、5,684 原 same_cl 全部掉出严格）。",
    f"{CN4} §6 末段；{CN4} tables/T10；{CN4} work/reg28_newcorneal_breakdown.json",
    "Sixteen of 19 non-ocular datasets contain cells newly assigned to corneal leaves although the author label is not corneal epithelium (45,257 cells in total); 37,743 of these were already off-branch errors under CN-v2, while 7,514 were previously scored correct at the wide criterion.",
    "W: 必须把「新发生的正确性损失」与「既有错误的去向变化」分开统计，不得把 45,257 全称新增错误、也不得因 37,743 原已错就说无关紧要。")
add("C30", "CN-v4", "不能写",
    "CN-v4 相对 CN-v2 普遍增益 / 跨域无退化 / 三个新角膜亚型已获独立验证。",
    f"{R23} §T1 限定句与最终裁决清单；{CN4} §7",
    "(write instead) on the fixed replay sets we observed no loss of the binary verdict and one gain, and 11 of 28 datasets showed a net decrease in wide agreement under R2; the biological validity of the three new local sub-leaves has not been independently validated.",
    "REVIEWER_LLM 限定句原文：「不代表三个独立且已经外部验证的 CL 类别…亦不得据此声称相对 CN-v2 普遍增益、跨域无退化或角膜亚型识别能力已获独立验证」。")
add("C31", "CN-v4", "不能写",
    "把 CN-v4 登记为正式 ALT、放进生产注册表，或当作冻结主表的第四个同等地位验证臂。",
    f"{R23} §T1 裁决 (a)、§5.1 末句；最终裁决清单",
    "(write instead) CN-v4 is an immutable, citable research candidate archived separately and explicitly opt-in only.",
    "登记前置三门（语义门/路由门/用途门）均未通过；R1/R2 独立映射件盘上原本不存在，已登记为缺口。")
add("C32", "CN-v4", "需限定",
    "数据与代码可得性：CN-v4 不可变候选归档（cn_ref_v4.h5ad sha256 5545ae1c9660cb7ccd10e41fbf78ee32bbc971e6c5c980fd13916f0e299faea3；22 叶 / 27,040 细胞）。",
    "coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/ARCHIVE_README.md；coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/MANIFEST.sha256；coord_20261223/CN_V4_CANDIDATE_ARCHIVE_20261223/ARCHIVE_FREEZE.sha256；coord_20261223/REVIEWER_LLM/DECISION_RECORD_20261223_REVIEWER_LLM.md §三",
    "The CN-v4 development candidate is archived as an immutable, citable artifact with full version identity (reference file SHA-256 5545ae1c...faea3; 22 leaves, 27,040 cells).",
    "W: 只能称「研究候选件 / 可引用不可自动路由」；已归档，未登记 ALT。")
add("C33", "CN-v4", "不能写",
    "「C1/C2/C3 全部通过，证明角膜亚型生物学正确或域外安全」。",
    f"{R23} §T1(3) 末段；{CN4} §3",
    "(write instead) C1/C2/C3 passing confirms the pre-defined compatibility conditions were met; it does not validate biological correctness of the corneal sub-leaves nor safety outside the domain.",
    "兼容性 = 工程证据，不等于生物学准确性。")
add("C34", "CN-v4", "不能写",
    "把「宽口径上限 15/18（或 16/18）」写成已成立的数学上限或独立预注册的性能预测。",
    f"{R23} §5.2；{CN4} §4 必照写措辞",
    "The pre-development expectation was a conditional development judgement based on the error spectrum at that time, not a mathematical upper bound after full reclassification and not an independently preregistered prediction.",
    "原文照留 + 加这一条方法学限定；实际 R2 达 15/18、R1 只有 12/18，两者必须同时保留。")

# --- 段落证据 --------------------------------------------------------------
add("C35", "段落证据", "可写",
    "预注册分层抽样审计：70 个返回段落文字的请求均可逐字定位至冻结语料相应 PMID 的文本片段；按预定义直接支持判据，未观察到直接支持完整注释主张的返回段落（Direct 0/70）。",
    f"{R23} §4.5 可写句；{PEA}（n_returned_paragraph_text=70, Direct=0.0）；{R21} §7.2",
    "In a pre-registered stratified audit, all 70 requests that returned paragraph text could be located verbatim in the frozen corpus at the corresponding PMID; under the pre-defined direct-support criterion, no returned passage was observed to directly support the complete annotation claim.",
    "必须写「未观察到」而非「证明不存在」；Direct 0/70 的分母是返回文字的 70 个请求。")
add("C36", "段落证据", "可写",
    "原始抽样的 100 个请求中另有 30 个未返回段落文字；来源可定位性与证据对主张的语义支持性是两件事。",
    f"{R23} §4.5 补充句；{GAP} §0 缺口影响段",
    "Of the 100 originally sampled requests, 30 returned no paragraph text; source locatability is not equivalent to the semantic supportiveness of the evidence.",
    "可写且应写；同时说明 617 条空段落是构表脚本把 chunk 写成空串所致（G-1），回填不等于 Direct 会改善。")
add("C37", "段落证据", "不能写",
    "evidence-backed annotation / 已验证的文献支持注释 / 引用正确率 100% / 证据链正确率 100% / 文献证明了系统给出的 marker 注释。",
    f"{R23} §4.5 禁写清单；{R21} §1.1 四条区分",
    "(write instead) candidate annotations carry traceable literature provenance and the system supports paragraph retrieval; whether a retrieved passage directly supports the specific claim remains to be audited.",
    "修复后也只有「在独立复测中取得相应结果」才可报具体条件下的直接支持率；不得检出 1–2 个 Direct 就升级主张（R23 §4.5 末）。")
add("C38", "段落证据", "需限定",
    "0/70 的 95% 精确上界 5.1% 是双侧 Clopper–Pearson 区间的上端（单侧 95% 约 4.19%）；且分层加权抽样与同 PMID/同主张相关性使该二项区间不能直接当加权总体的设计型区间。",
    f"{R23} §4.4「当前置信区间有一个技术性勘误」",
    "The 5.1% figure is the upper endpoint of a two-sided 95% Clopper-Pearson interval (one-sided 95% bound 4.19%); with stratified weighted sampling and clustering by PMID and claim, it is not a design-based interval for the weighted population rate.",
    "W: 必须注明双侧/单侧与抽样设计限制；加权总体不确定性需按实际抽样设计另算。")
add("C39", "段落证据", "需限定",
    "P-2 gene 参数的提基因率 3.2% → 17.0%（约 5.3 倍）是检索过程指标，不是直接支持率提高。",
    f"{R23} §4.1 P-2、§4.4 指标表；{GAP} G-2（13→69 / 406 条主张）",
    "Adding a gene parameter to the retrieval query raised the gene-mention rate from 3.2% to 17.0% in an offline simulation; this is a retrieval-process metric and does not establish an increase in direct support.",
    "W: 必须当检索干预做配对对照（同主张/语料/候选预算/返回条数），不得同时加其他模板与排序调整。")
add("C40", "段落证据", "需限定",
    "161/161 PASS 只能限定为「已注册检查项通过」；注册表本身缺失 25/105 条目（对应 107/406 条主张），现有门看不见这些缺失。",
    f"{R23} §4.1 P-3；{GAP} G-3；{GAP} §0",
    "The 161/161 PASS result is conditional on items already present in the registry; 25 of 105 registry entries (covering 107 of 406 claims) were missing, so the gate cannot serve as an end-to-end completeness proof.",
    "W: 不得把 161/161 当端到端完整性；107 条受影响主张与 161 个检查项是否同统计单位材料不足，不得相加构造新分母（R23 §4.1）。")
add("C41", "段落证据", "需限定",
    "617/617 可唯一反查只证明「能回填、可重复执行」，不能推出抽样中 30 个无文字请求都会恢复，更不能推出 Direct 会改善。",
    f"{R23} §4.1 P-1；{GAP} G-1",
    "All 617 empty-chunk citations resolved uniquely to the frozen corpus (100%), which supports field back-filling as an engineering fix; it does not imply that the 30 text-free requests in the audit sample will recover, nor that direct support will improve.",
    "W: P-1/P-3/P-2 的影响面与 R4 抽样的交集尚未提供。")

# --- 一致性与统计单位 -------------------------------------------------------
add("C42", "一致性措辞", "可写",
    "对外统一用「与作者标注的一致性」（agreement with author annotations），不无条件称「真实生物学准确率」。",
    f"{R23} §6.1 末段；{R21} §5.2",
    "We report agreement with author annotations rather than true biological accuracy; author labels are a valuable external reference but not an error-free ground truth.",
    "全书统一；A4 是 1 研究 3 供者。")
add("C43", "一致性措辞", "需限定",
    "任何「严格口径」必须带机器可读定义名：strict_exact_only_v1（exact）或 strict_same_plus_pred_ancestor_v1（exact + predicted ancestor）。",
    f"{CAL} §2 原子六分类 + tables/02_METRIC_CATALOG.tsv；{R23} §T3 ②",
    "We report the atomic relation distribution (exact / predicted_ancestor / predicted_descendant / incompatible_branch / abstain / unmappable) and derive each named metric from it.",
    "W: 三处历史「严」定义不同，不得无修饰统称 strict accuracy；8/28/A4 的宽口径恰好同一判据（exact+anc+desc）。")
add("C44", "一致性措辞", "需限定",
    "A4 的 4 个 subsumed 对全部恰好处在 is_a ≤2 跳边界；须披露 hop cap 与并列的 0/1/2 跳描述性敏感性表。",
    f"{CAL} §3；{EV} §4（06_GUARD_HOP_CHECK_V1.tsv）；{R23} §T3 ③",
    "All four subsumed pairs in A4 sit exactly on the 2-hop boundary; a fixed descriptive sensitivity table for hop caps 0, 1 and 2 is reported alongside, and no optimal hop count is searched.",
    "W: 不得只给一个跳数阈值；CL 图中跳数不是等距生物学粒度。")
add("C45", "统计单位", "需限定",
    "「8 卷 150 簇」= 7 个人卷 150 簇；第 8 卷 CX17_mouse_retina_all（小鼠，35 簇 / 5,906 细胞）按物种规则从未被 CN-v2 的 tree 臂评分。",
    f"{VOL8} §4（可直接抄的对外措辞）；{CAL} §5",
    "On the 8-volume / 185-cluster evaluation surface, CN-v2 was scored only on its same-species (human) 7 volumes / 150 clusters; the mouse retina volume CX17 (35 clusters) is scored only by mouse trees, and its M-RET-v1 arm is a self-evaluation. All statements about '8 volumes, 150 clusters' refer to the 7 human volumes.",
    "W: 不得把 8 卷 150 簇写成 8 个卷都参与；7/7 卷逐字节重放只指「逐簇判分载荷一致（唯一差异是墙钟列 seconds）」，不得写成整文件 sha 相同。")
add("C46", "统计单位", "需限定",
    "28 卷 1,511,831 个细胞不是 1,511,831 个独立重复；须并报细胞加权、逐研究分布、改善/持平/下降研究数，供者信息允许时给供者级配对。",
    f"{R23} §5.4 ②；{CN4} §6",
    "The 1,511,831 cells are not 1,511,831 independent replicates; cell-weighted totals are accompanied by per-study differences and the number of datasets improving, unchanged or declining, with donor-level paired results where donor information permits.",
    "W: 还必须核对 8 卷 / 28 卷 / A4 的包含与重叠关系，不得相加成相互独立的证据量（CAL §5：8 卷面是重建簇，28 卷是逐细胞全量，不是同一份细胞）。")
add("C47", "统计单位", "不能写",
    "用「150 簇中 0 损 1 益」推出总体无退化、CN-v4 非劣、或新增分支不会影响非目标簇。",
    f"{R23} §5.4 ①",
    "(write instead) on this fixed replay set no loss of the binary verdict and one gain were observed; a non-inferiority conclusion would require a pre-specified tolerance margin and a corresponding design.",
    "非劣效结论需要预先定义的容忍界值。")
add("C48", "统计单位", "不能写",
    "把 8 卷、28 卷、A4 相加成相互独立的证据量，或把 7/7 卷逐字节重放写成全部 8 卷逐字节复现。",
    f"{R23} §5.4 ②；{CAL} §5；{VOL8} §4",
    "(write instead) the 8-volume replay face and the 28-volume cell-level face overlap and are not additive independent evidence.",
    "7 个人卷也都在 28 卷里；8 卷面是重建簇（31,101 细胞），28 卷是逐细胞全量。")
add("C49", "资源规模", "需限定",
    "登记 17 个 marker 库、当前默认装载 10 个；文献索引含 256,495 块 / 3,931 篇文献。",
    f"{R21} §5.1「可写」列前两行",
    "The system registers 17 marker libraries (10 loaded by default) and indexes 256,495 text chunks from 3,931 publications.",
    "W: 必须分别说明各库的适用组织/版本/默认路由，并区分总索引、成人默认可检索范围与同研究去重口径；不得写「17 个库全部参与默认注释」「3,931 个独立研究均参与每次查询」。")
add("C50", "定位与对比", "不能写",
    "声称「首个」「唯一」「SOTA」「全面优于现有方法」，或「已验证跨组织泛化 / 疾病状态准确识别 / 临床有效性」。",
    f"{R21} §5.1「不能写」列；{R21} §最终建议末段",
    "(write instead) we integrate knowledge identity, traceable annotation and applicability management into an ophthalmology-specific workflow, and compare each specific function against existing systems.",
    "文献首创性未逐篇核对（材料不足，不判）。")
add("C51", "跨研究转移", "需限定",
    "两项人视网膜研究之间的双向跨研究转移：正向 92.86%（780/840）、反向 89.59%（809/903）；限七叶粗粒度标签空间与同一对研究。",
    f"{R21} §5.2 最推荐主结果表述；{R21} §5.1 表",
    "Between two human retinal datasets that satisfy the pre-defined count-profile comparability rule, bidirectional cross-study label transfer achieved 92.86% (780/840) and 89.59% (809/903) agreement in the specified seven-leaf coarse label space; these results are restricted to the corresponding reference, evaluable label space and pair of studies.",
    "W: 分母 840/903 的计分单位与 63.6%/100% 的覆盖口径必须先补清；不得把 92.86% 与 63.6% 相乘推出整体正确率。")
add("C52", "跨研究转移", "需限定",
    "不得称「两次独立研究复现均成功」或「生产版 RET-v1 的独立准确率为 92.86%」。",
    f"{R21} §5.1「不能写」列；§1.1 末段",
    "(write instead) one pair of studies evaluated in both directions, not two independent replications.",
    "同一对研究的两个方向 ≠ 两次独立外部复现。")
add("C53", "回归/变更验证", "需限定",
    "GATE153 四配置 143/142/139/138、GATE82 为 59/82×4；940 条 findings=0 的参照物是新基线；onfibro 激活后 0 判定翻面但有 4 簇 top-1 改变。",
    f"{R21} §5.1 表；§1.3 表末两行",
    "Fixed regression sets showed 143/142/139/138 (GATE153) and 59/82 x4 (GATE82); findings = 0 is relative to the new baseline only, and after onfibro activation 4 clusters changed their top-1 candidate although no final verdict flipped.",
    "W: 披露开发暴露；「最终判定」与「首位候选」是两个终点，必须分别定义；不得写「独立测试准确率 93.46%」或「本次迁移提高了准确率」。")
add("C54", "跨供者", "需限定",
    "留一供者三折 91.19% / 92.98% / 93.21%（同研究来源，不是三个独立队列）；若指极差应为 93.21−91.19 = 2.02 pp，不是 ≤1.67 pp。",
    f"{R21} §1.3 表首行；{R21} §5.1 表「跨供者结果」行",
    "Leave-one-donor-out results were 91.19%, 92.98% and 93.21% within the same study (range 2.02 pp); these three folds are not three independent cohorts.",
    "W: 送审前必须改掉「摆动 ≤1.67 pp」这一数字（REVIEWER_LLM 12-21 §1.3 已点名为需纠正的数字）。")

# -------------------------------------------------------------- BANNED_PHRASES
# verdict ∈ {BANNED, QUALIFY}
B = []
def bad(pid, verdict, lang, pattern, match, reason, alt, anchor):
    assert verdict in ("BANNED", "QUALIFY"), verdict
    assert match in ("literal", "regex")
    B.append(dict(phrase_id=pid, verdict=verdict, lang=lang, pattern=pattern,
                  match=match, reason=reason, allowed_alternative=alt, anchor=anchor))

# --- BANNED (English) ---
bad("B01", "BANNED", "en", "evidence-backed annotation", "literal",
    "R4 审计 Direct 0/70，尚无直接支持证据", "candidate annotations with traceable literature provenance; no directly supporting passage observed", "R23 §4.5")
bad("B02", "BANNED", "en", "literature-validated annotation", "literal",
    "同上；文献支持未验证", "literature provenance is attached; semantic support remains to be audited", "R23 §4.5")
bad("B03", "BANNED", "en", "citation accuracy of 100%", "literal",
    "可定位率 70/70 是定位，不是引用正确率", "all 70 returned passages were located verbatim in the frozen corpus", "R23 §4.5")
bad("B04", "BANNED", "en", "100% citation accuracy", "literal",
    "同上", "verbatim locatability (70/70), not citation correctness", "R23 §4.5")
bad("B05", "BANNED", "en", "100% evidence-chain accuracy", "literal",
    "证据链正确性未评估", "no direct support observed under the pre-defined criterion (0/70)", "R23 §4.5")
bad("B06", "BANNED", "en", "literature proves the marker annotation", "literal",
    "文献只提供上下文/表达观察，不证明完整主张", "the retrieved literature mentions the gene in a related context", "R23 §4.5")
bad("B07", "BANNED", "en", "true biological accuracy", "literal",
    "真值本身是作者标注，非无误差真值", "agreement with author annotations", "R23 §6.1; R21 §5.2")
bad("B08", "BANNED", "en", "real biological accuracy", "literal",
    "同上", "agreement with author annotations", "R23 §6.1")
bad("B09", "BANNED", "en", "errata", "literal",
    "EVAL_MAPPING_v1 是评测体系修订，不是勘误", "evaluation-mapping revision; post hoc sensitivity analysis", "EV §5; R23 §2.1")
bad("B10", "BANNED", "en", "bug fix", "literal",
    "同上", "evaluation-mapping revision", "EV §5; R23 §2.1")
bad("B11", "BANNED", "en", "universally improved", "literal",
    "11/28 卷宽降、16/19 非眼表卷受影响", "mixed and mapping-dependent; 11 of 28 datasets decline under R2", "R23 §T1; CN4 §6")
bad("B12", "BANNED", "en", "no degradation across domains", "literal",
    "跨域副作用已明确", "classification boundaries shift also outside the target tissue", "R23 §T1(3)")
bad("B13", "BANNED", "en", "independently validated subtypes", "literal",
    "三新叶无独立验证，且无 CL 规范词条", "three local sub-leaves representing a reference-data stratification, not independently validated CL classes", "R23 §T1 限定句")
bad("B14", "BANNED", "en", "state-of-the-art", "literal",
    "无逐功能对照，首创性未核", "compare each specific function against existing systems", "R21 §5.1")
bad("B15", "BANNED", "en", "first and only", "literal",
    "同上", "to our knowledge, an integrated workflow (avoid priority claims)", "R21 §5.1")
bad("B16", "BANNED", "en", "CN-v4 is registered as an alternative reference tree", "literal",
    "T1 裁决 (a)：暂缓登记，仅归档候选件", "CN-v4 is an archived research candidate, explicitly opt-in only", "R23 §T1 最终裁决清单")
bad("B17", "BANNED", "en", "cross-study generalization has been established", "literal",
    "只有一对研究双向转移 + 有限跨供者", "bidirectional transfer between one pair of human retinal studies", "R21 §5.1")

# --- BANNED (Chinese) ---
bad("B20", "BANNED", "zh", "修复后准确率提高", "literal",
    "EVAL_MAPPING_v1 不是能力提高", "修订评测映射后的事后读数（post hoc）", "EV §5")
bad("B21", "BANNED", "zh", "泛化性能提高", "literal",
    "同一原因", "评测映射政策改变导致比较结论变化", "EV §5; R23 §T3")
bad("B22", "BANNED", "zh", "重新对齐 CL 后模型识别了更多细胞", "literal",
    "同一原因", "同一批预测在新评分规则下得到不同计分", "EV §5")
bad("B23", "BANNED", "zh", "28 卷回归不降证明普适", "literal",
    "11/28 卷宽降，且 721 簇单位不可复算", "12 个数据集未见净下降，但方向依赖映射读法", "CN4 §7; R23 §T1(3)")
bad("B24", "BANNED", "zh", "没有训练模型所以不存在调参", "literal",
    "事后看 A4 错误做修订即暴露", "该修订是在检查 A4 错误案例之后做出的（post hoc）", "CN4 §7")
bad("B25", "BANNED", "zh", "已证明解释真实可靠", "literal",
    "Direct 0/70", "候选注释带可追溯文献出处，系统支持段落检索", "R21 §5.1")
bad("B26", "BANNED", "zh", "文献证明了系统给出的 marker 注释", "literal",
    "直接支持未观察到", "未观察到直接支持完整主张的返回段落", "R23 §4.5")
bad("B27", "BANNED", "zh", "引用正确率 100%", "literal",
    "可定位率 ≠ 引用正确率", "70/70 可逐字定位至冻结语料", "R23 §4.5")
bad("B28", "BANNED", "zh", "证据链正确率 100%", "literal",
    "未评估", "按预定义判据未观察到直接支持", "R23 §4.5")
bad("B29", "BANNED", "zh", "已证明跨研究", "literal",
    "一对研究双向评价，非两次独立复现", "在两项人视网膜研究之间完成双向评估", "R21 §5.1")
bad("B30", "BANNED", "zh", "首个", "literal",
    "首创性未逐篇核对", "我们将知识身份、可追溯注释与适用性管理整合进眼科专用工作流", "R21 §5.1")
bad("B31", "BANNED", "zh", "非劣效", "literal",
    "无预设容忍界值", "在该固定重放集上未观察到二元判定损失（1 项增益）", "R23 §5.4 ①")
bad("B32", "BANNED", "zh", "EyeKB 的外部准确率为 70", "literal",
    "GSE142449 域外描述性结果", "在预先冻结的 GSE142449 查询中未达可比性条件，仅作域外描述性报告", "R21 §5.3")
bad("B33", "BANNED", "zh", "独立外部验证达到", "literal",
    "A4 对后续版本资格已消耗", "开发性/敏感性证据，不构成独立外部验证", "R23 §6.1")
bad("B34", "BANNED", "zh", "跨组织泛化已验证", "literal",
    "跨组织仅功能覆盖与有限内部验证", "覆盖多组织、发育阶段与疾病相关查询能力（功能覆盖）", "R21 §5.1")
bad("B35", "BANNED", "zh", "唯一", "literal",
    "同上（首创性未核）", "逐项对照既有系统的具体功能差异", "R21 §5.1")

# --- QUALIFY (must be accompanied by a qualifier) ---
bad("Q01", "QUALIFY", "en", "strict accuracy", "literal",
    "三处「严」定义不同（same+anc / same / same_cl）",
    "strict_exact_only_v1 or strict_same_plus_pred_ancestor_v1, with the atomic relation counts", "CAL §2; R23 §T3 ②")
bad("Q02", "QUALIFY", "en", "wide accuracy", "literal",
    "宽口径 = exact + predicted_ancestor + predicted_descendant，abstain/unmappable 留分母",
    "wide_v1 agreement (exact + ancestor/descendant; abstain and unmappable retained in the denominator)", "CAL §2")
bad("Q03", "QUALIFY", "en", "8 volumes, 150 clusters", "literal",
    "实为 7 个人卷 150 簇；CX17 小鼠卷未被 tree 臂评分",
    "7 human volumes / 150 clusters (CX17 mouse, 35 clusters, not scored by the tree arm)", "VOL8 §4")
bad("Q04", "QUALIFY", "en", "1,511,831 cells", "literal",
    "细胞不是独立重复", "1,511,831 cells across 28 datasets, reported with per-dataset and donor-level breakdowns", "R23 §5.4 ②")
bad("Q05", "QUALIFY", "en", "no loss and one gain", "literal",
    "非劣效需预设容忍界值",
    "on the fixed replay set no binary-verdict loss and one gain were observed (not a non-inferiority test)", "R23 §5.4 ①")
bad("Q06", "QUALIFY", "en", "100% locatability", "literal",
    "定位 ≠ 语义支持", "verbatim locatability of returned text (70/70), not semantic support", "R23 §4.5")
bad("Q07", "QUALIFY", "en", "5.1%", "literal",
    "双侧 Clopper–Pearson 上端，且分层加权抽样",
    "two-sided 95% exact upper bound 5.1% (one-sided 4.19%), not a design-based interval under stratified sampling", "R23 §4.4")
bad("Q08", "QUALIFY", "en", "83.33%", "literal",
    "CN-v4 R2 post-hoc 开发性读数", "15/18 under R2 (post hoc conceptual projection) in an exploratory experiment on A4", "R23 §2.1; CN4 §4")
bad("Q09", "QUALIFY", "en", "77.78%", "literal",
    "需注明是 CN-v2 冻结主臂簇级宽口径（14/18）", "77.78% (14/18) for the frozen CN-v2 arm, wide criterion, cluster level", "A4T")
bad("Q10", "QUALIFY", "en", "50.00%", "literal",
    "EVAL_MAPPING_v1 后的事后读数，不是能力提高", "9/18 = 50.00% post hoc under EVAL_MAPPING_v1 (is_main_track = NO)", "EV §4")
bad("Q11", "QUALIFY", "en", "accuracy", "regex",
    "全书统一用一致性措辞",
    "agreement with author annotations", "R23 §6.1")
bad("Q12", "QUALIFY", "en", "mutually independent", "literal",
    "8/28/A4 重叠，不得相加",
    "overlapping evaluation surfaces; the three faces are not additive independent evidence", "R23 §5.4 ②")
bad("Q13", "QUALIFY", "zh", "严格口径", "literal",
    "必须给出机器可读定义名",
    "strict_exact_only_v1 / strict_same_plus_pred_ancestor_v1 + 原子六分类计数", "CAL §2")
bad("Q14", "QUALIFY", "zh", "准确率", "regex",
    "与作者标注的一致性", "与作者标注的一致率（agreement with author annotations）", "R23 §6.1")
bad("Q15", "QUALIFY", "zh", "外部验证", "regex",
    "须说明对哪个版本、哪三臂",
    "对原冻结三臂保留独立外部评价身份；对后续版本为开发/敏感性证据", "R23 §6.1")
bad("Q16", "QUALIFY", "zh", "83.33", "literal",
    "CN-v4 R2 事后读数",
    "15/18（R2 概念投影，探索性、事后分析）与 12/18（R1 名称解析）并列", "R23 §2.1; CN4 §4")
bad("Q17", "QUALIFY", "zh", "泛化", "regex",
    "只限一对研究与有限跨供者",
    "在限定的参考、可评估标签空间与研究组合内的跨研究转移", "R21 §5.2")
bad("Q18", "QUALIFY", "zh", "5.1%", "literal",
    "双侧上端 + 分层加权抽样",
    "双侧 95% 精确上端 5.1%（单侧 4.19%），且非设计型区间", "R23 §4.4")

def write_tsv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           extrasaction="raise", lineterminator="\n")
        w.writeheader()
        for r in rows:
            assert all("\t" not in str(r[c]) and "\n" not in str(r[c]) for c in cols), r
            w.writerow(r)

def main():
    cols_c = ["claim_id", "topic", "verdict", "claim_zh", "evidence_anchor", "english_wording", "boundary_note"]
    cols_b = ["phrase_id", "verdict", "lang", "pattern", "match", "reason", "allowed_alternative", "anchor"]
    write_tsv(os.path.join(OUT, "CLAIMS_v2.tsv"), C, cols_c)
    write_tsv(os.path.join(OUT, "BANNED_PHRASES.tsv"), B, cols_b)
    ids = [r["claim_id"] for r in C]
    assert len(ids) == len(set(ids))
    pids = [r["phrase_id"] for r in B]
    assert len(pids) == len(set(pids))
    from collections import Counter
    print("CLAIMS_v2.tsv rows:", len(C), dict(Counter(r["verdict"] for r in C)))
    print("  topics:", dict(Counter(r["topic"] for r in C)))
    print("BANNED_PHRASES.tsv rows:", len(B), dict(Counter(r["verdict"] for r in B)),
          dict(Counter(r["lang"] for r in B)))
    print("CALIBER:", CALIBER)

if __name__ == "__main__":
    sys.exit(main())
