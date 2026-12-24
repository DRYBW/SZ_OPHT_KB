#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KB_RULING_Q1Q3 / build_v3_tables.py
在 v2 原件一字不动的前提下，生成 CLAIMS_v3.tsv 与 BANNED_PHRASES_v3.tsv。

- 读：/mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY/{CLAIMS_v2.tsv,BANNED_PHRASES.tsv}（只读）
- 写：本目录 CLAIMS_v3.tsv、BANNED_PHRASES_v3.tsv
- 零重算：新增行的数字全部逐字引自既有报告；本脚本不做任何统计。
幂等：重复运行输出字节一致。
"""
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V2DIR = "/mnt/D/EyeKB/plans/coord_20261223/CLAIM_BOUNDARY"
CLAIMS_V2 = os.path.join(V2DIR, "CLAIMS_v2.tsv")
BANNED_V2 = os.path.join(V2DIR, "BANNED_PHRASES.tsv")
CLAIMS_V3 = os.path.join(ROOT, "CLAIMS_v3.tsv")
BANNED_V3 = os.path.join(ROOT, "BANNED_PHRASES_v3.tsv")

# v2 原件登记 sha（2026-12-24 实测）
SHA_V2 = {
    CLAIMS_V2: "edf64d517eaec48cabe27864853d85fbc93f5f33dfb4c5c07938b91a3fc6af2f",
    BANNED_V2: "a3e21f126d882430cc74c3c6b8cd88080b2266b0d3de50ec09ea3372c2c8d743",
}

CLAIMS_SRC = "DECISION_RECORD_20261224_qwen_kb_decisions.md"
BANNED_SRC = "DECISION_RECORD_20261224_qwen_kb_decisions.md"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def read_tsv(path):
    raw = open(path, "rb").read().decode("utf-8")
    lines = [l for l in raw.replace("\r\n", "\n").split("\n") if l != ""]
    hdr = lines[0].split("\t")
    rows = [l.split("\t") for l in lines[1:]]
    for i, r in enumerate(rows):
        assert len(r) == len(hdr), (path, i, len(r), len(hdr))
    return hdr, rows


def write_tsv(path, hdr, rows):
    seen = set()
    for r in rows:
        assert len(r) == len(hdr), (path, r[0], len(r), len(hdr))
        for c in r:
            assert "\t" not in c and "\n" not in c and "\r" not in c, (path, r[0])
        assert r[0] not in seen, (path, r[0])
        seen.add(r[0])
    body = "\t".join(hdr) + "\n" + "\n".join("\t".join(r) for r in rows) + "\n"
    open(path, "wb").write(body.encode("utf-8"))
    return len(rows)


# ----------------------------------------------------------------------------
# 新增 / 修订 CLAIMS 行（v3）
# 列：v2 七列 + source, v3_action, supersedes, superseded_by
# ----------------------------------------------------------------------------
NEW_CLAIMS = [
    dict(
        claim_id="C55", topic="段落证据（Q1 定位定死）", verdict="可写",
        claim_zh="段落级证据面对外定位定死为「来源追溯与证据导航资源（source-traceability and evidence-navigation resource）」：返回的语料片段可在冻结文献语料中逐字定位，但不断言对注释主张的语义支持；该面板保留在论文主线，但以审计/边界结果出现（不必整体撤出）。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1 必用英文措辞；coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md 正文 Q1【裁定】",
        english_wording="The literature panel is a source-traceability and evidence-navigation resource: it returns corpus spans that can be located in the frozen literature corpus, but it does not assert semantic support for annotation claims. In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; upper-bound diagnosis found direct support in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and 1/70 scanned units (1.4%, 95% CP 0.04–7.70).",
        boundary_note="qwen 原句逐字，不得改数字或删上限诊断；A 案为 Q1 定死口径；B 案（保留较高定位+限定）不成立（加限定仍会形成「证据支持」暗示）；不得改写为语义/文献验证类表述（字面见 BANNED_PHRASES_v3 B01–B06/B25–B28/B36–B40）。",
        source="DECISION_RECORD_20261224 §Q1（必用英文措辞）", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C56", topic="段落证据（Q1 披露数字）", verdict="可写",
        claim_zh="Q1 必须披露数字清单（逐字引自既有报告）：①修后 100/100 请求返回可定位片段（空白归一化口径；raw 88/100）；②修前/修后 Direct 均 0/100；③原抽样 30/100 未返回段落文字（v1.0 为 70/100 返回文字）；④上限诊断 1/25 = 4.0%（95% CP 0.10–20.35）、1/70 = 1.4%（95% CP 0.04–7.70）；⑤若提工程修复须给回归一致性 41/41、86/86；⑥C-16 上界案例须注明是检索漏检、不作当前通道支持证据。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1 必须披露数字；coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md §2.1/§2.2/§3.1/§3.2/§4.3；coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md §0",
        english_wording="(omit — 英文措辞用 C55 的 qwen 原句；披露数字以 claim_zh 为准)",
        boundary_note="数字只能逐字引用，不得自算或改写区间；1/70 是补充扫描（非预注册主指标）；1/25 的目标总体 = v1.0 返回了段落文字的 70 个单元（条件于返回文字，非全部请求的端到端上限）。",
        source="DECISION_RECORD_20261224 §Q1（必须披露数字）", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C57", topic="段落证据（Q1 禁写）", verdict="不能写",
        claim_zh="不得把文献面板表述为对注释主张的语义支持或经文献验证的注释（Q1 定死）；禁写字面与替代句见 BANNED_PHRASES_v3.tsv（B01–B06、B25–B28、B36–B40）。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1【裁定】；coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md §4.5 禁写清单",
        english_wording="(write instead) The literature panel is a source-traceability and evidence-navigation resource ... (逐字用 C55 原句)",
        boundary_note="qwen Q1：B 不成立（加限定语仍会在摘要/图注中形成「证据支持」暗示）；C 不必全撤（该面板留在主线，但必须以审计/边界结果出现，而不是能力证明）。",
        source="DECISION_RECORD_20261224 §Q1【裁定】", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C58", topic="段落证据（工程修复口径）", verdict="需限定",
        claim_zh="若提及工程修复（P-3/P-1/P-2），须给回归一致性 41/41、86/86（默认臂逐位不变：41 golden 查询 top5 逐位一致；R4 86 条全等），并写清修复只解决「能否返回文字/能否定位」，不改变 Direct 读数（0/100 修前修后相同，配对 McNemar 精确双侧 p = 1.0）。",
        evidence_anchor="coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md §0；coord_20261223/EVIDCH_FIX/post/run_gates_POST.log:14（REPRO PASS: 41/41 cases with position-by-position identical top5）；coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md §1（86/86）、§4.3（McNemar p = 1.0）",
        english_wording="The engineering fixes restored text return and locatability (regression-identical on the 41-case golden set and the 86-item R4 set) but did not change the direct-support reading (0/100 before and after remediation; paired McNemar exact two-sided p = 1.0).",
        boundary_note="W: 数字必须与报告逐字一致；可并列 H-panel 旧版文字返回率 51/100 → 新版 100/100、空段落率 23.9% → 0，但不得写成 Direct 改善。",
        source="DECISION_RECORD_20261224 §Q1 第 5 条（若提工程修复须给 41/41、86/86）", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C59", topic="段落证据（不再投入）", verdict="可写",
        claim_zh="不为当前投稿继续投入该证据面；「改主张粒度后再测」= 新的研究问题，只能作为未来工作并单独预注册。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1 不再投入；coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md 正文 Q1【是否还值得花时间】",
        english_wording="We do not pursue further investment in this evidence panel for the current submission; re-testing after changing the claim granularity is a new research question and is left to future work under a separate preregistration.",
        boundary_note="qwen 原话：当前可接受的动作只是冻结现有审计结果并写入论文；不要把「改粒度重测」写成当前稿的进行中工作。",
        source="DECISION_RECORD_20261224 §Q1（不再投入）", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C60", topic="段落证据（反证条件）", verdict="可写",
        claim_zh="反证条件（qwen 原话）：新预注册 + 独立盲评 + 第三人裁决 + 冻结语料/主张集，且 Direct ≥25% 且 95% CI 下限 ≥15%；仅改判据、放宽 Direct 定义或事后挑更容易支持的粒度不算翻转依据。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1 反证条件；coord_20261224/OUT_QWEN_KB_DECISIONS_20261224.md 正文 Q1【反证条件】",
        english_wording="Flipping this boundary would require a new preregistration, independent blinded review, third-party adjudication, and a frozen corpus and claim set, with direct support ≥25% and a 95% CI lower bound ≥15%; changing the criterion, loosening the direct-support definition, or post hoc selection of easier claim granularities does not qualify.",
        boundary_note="只能作为反证条件/未来工作门槛陈述，不得写成当前结果。",
        source="DECISION_RECORD_20261224 §Q1（反证条件）", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C61", topic="段落证据（C-16 上界案例）", verdict="需限定",
        claim_zh="全 70 个单元里仅 1 条（C-16：MUC4 / conjunctival epithelial cell / PMID 33865984）在原文全 text 扫描下被双评审一致判 Direct，但 v1.0 返回段落为 Unverifiable ⇒ 属检索漏检（B1a「原文有、检索没检出」），不作为当前返回通道的支持证据。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1 第 6 条；coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md §2.1（唯一一条 Direct 上界案例）",
        english_wording="The single case with direct support in the upper-bound scan (C-16: MUC4, conjunctival epithelial cell, PMID 33865984) was a retrieval miss (direct support present in the source paper but not returned by the retrieval channel at audit time) and is not evidence of support for the current channel.",
        boundary_note="W: 必须写「检索漏检 / 不作当前通道支持证据」；不得据此把 Direct 写成大于 0。",
        source="DECISION_RECORD_20261224 §Q1（必须披露数字第 6 条）", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C62", topic="段落证据（上限诊断口径）", verdict="需限定",
        claim_zh="上限诊断口径：预注册 n=25 子集（从 v1.0 的 70 个有段落文字单元按 tissue 分层抽）Direct 1/25 = 4.0%（双侧 95% Clopper–Pearson [0.10%, 20.35%]）；补充扫描其余 45 单元合并 Direct 1/70 = 1.4%（95% CP [0.04%, 7.70%]）；加权仅示意（3.9% / 两阶段 3.2%，n=25 下非设计型估计）。",
        evidence_anchor="coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md §2.1（1/25、CP、目标总体、加权示意）、§2.2（补充扫描 1/70）",
        english_wording="Upper-bound diagnosis: direct support was found in 1/25 sampled claims (4.0%, 95% CP 0.10–20.35) and in 1/70 scanned units (1.4%, 95% CP 0.04–7.70). The 1/70 scan is supplementary (not the preregistered primary endpoint), and the 1/25 target population is the 70 units that returned paragraph text in the v1.0 audit.",
        boundary_note="W: 必须注明 1/70 是补充扫描（非预注册主指标）；区间为双侧 95% Clopper–Pearson；目标总体条件于 v1.0 返回了段落文字，不是全部请求的端到端上限；不得把加权示意当设计型估计。",
        source="DECISION_RECORD_20261224 §Q1（必须披露数字第 4 条）；PARA_RETEST §2.1/§2.2", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C63", topic="段落证据", verdict="可写",
        claim_zh="修订版（P-3/P-1/P-2 上线后）预注册独立复测（H-panel，n=100 单元）：100/100 请求返回可定位段落文字（空白归一化口径；raw 88/100）；按预定义直接支持判据 Direct 0/100 —— 与修复前 0/100 相同（配对 McNemar 精确双侧 p = 1.0）；旧版 H-panel 文字返回率 51/100、条件直接支持率 0/51。",
        evidence_anchor="coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md §4.3 表（NEW 文字返回率 100/100、段落可定位率 100/100 空白归一化 / raw 88/100、端到端直接支持率 0/100）；§4.3 修复贡献段（McNemar p = 1.0）；§4.1（OLD 51/100）",
        english_wording="In the preregistered audit, after remediation 100/100 requests returned traceable spans, but 0/100 met the predefined direct-support criterion; the reading was identical before remediation (0/100; paired McNemar exact two-sided p = 1.0).",
        boundary_note="修订 C35：v2 的 70/70 可定位与 0/70 是 v1.0 冻结读数（仍为真，但不再是投稿用读数）。必须写「未观察到」而非「证明不存在」；raw 88/100 与空白归一化 100/100 两个口径并列（PARA_RETEST §6.6）；不得写 Direct 改善。",
        source="DECISION_RECORD_20261224 §Q1；PARA_RETEST §4.3", v3_action="revised", supersedes="C35", superseded_by="-",
    ),
    dict(
        claim_id="C64", topic="段落证据", verdict="需限定",
        claim_zh="原始抽样（v1.0 冻结）100 个请求中有 30 个未返回段落文字（空段落单元 30：22 空 snippet + 8 无 citation；70/100 返回文字）；修复后 H-panel 文字返回率 100/100（旧版 51/100），空段落率 23.9% → 0；但回填文字不等于直接支持（Direct 仍 0/100）——来源可定位性不等于对主张的语义支持性。",
        evidence_anchor="coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md §3.1（D-panel 返回段落文字 70→100；空段落单元 30→0；空段落率 23.9%→0）；§4.3（H-panel OLD 51/100 → NEW 100/100）；§3.2（原 22 个空段落单元 NEW 判 Unverifiable 20 / Context only 1 / Partial 1）",
        english_wording="Of the 100 originally sampled requests, 30 returned no paragraph text; source locatability is not equivalent to the semantic supportiveness of the evidence.",
        boundary_note="修订 C36：v2 数字保留，新增修后读数。同时说明 617 条空段落是构表脚本把 chunk 写成空串所致（G-1）；回填不等于 Direct 会改善。",
        source="DECISION_RECORD_20261224 §Q1；PARA_RETEST §3.1/§4.3", v3_action="revised", supersedes="C36", superseded_by="-",
    ),
    dict(
        claim_id="C65", topic="段落证据", verdict="不能写",
        claim_zh="Q1 定死禁写：不得写语义支持/文献验证类表述，也不得写引用正确率或证据链正确率为 100% 类说法（英文 B01–B06、B36、B38、B39；中文 B25–B28、B37、B40；逐字字面见 BANNED_PHRASES_v3.tsv）。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q1【裁定】；coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md §4.5",
        english_wording="(write instead) The literature panel is a source-traceability and evidence-navigation resource ... (逐字用 C55 原句)",
        boundary_note="修订 C37：v2 边界注保留（只有独立复测取得相应结果才可报具体条件下的直接支持率）；可写句改为 Q1 定死定位句；只有满足 C60 的反证条件才可重开。",
        source="DECISION_RECORD_20261224 §Q1", v3_action="revised", supersedes="C37", superseded_by="-",
    ),
    dict(
        claim_id="C66", topic="扩搜 No-Go（Q3）", verdict="可写",
        claim_zh="扩搜 No-Go（Q3=A）：截至 2026-12-24 合格候选 = 0（五通道 13 个候选进表，无一同时满足「成人 + 眼表 + 10x 3′/sc·snRNA + 公开可得的作者逐细胞标签 + 供者号 + 未用过」；C08 = CONDITIONAL_WEAK / BORDERLINE，不计合格）；期限 2026-12-30 23:59；到期仍无合格候选 → 落 STOP_EXPANSION 标记件并转收束版，不拿不匹配的数据凑第二份正向验证。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q3；coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md §0、§3 候选表、§7；coord_20261223/REVIEWER_LLM/OUT_CNV4_RULING_20261223.md §6.4 Go/No-Go；KB_RULING_Q1Q3/STOP_EXPANSION_RULE_20261224.md",
        english_wording="Under the preregistered expansion stop rule, no qualifying independent external cohort was identified as of 2026-12-24 (13 candidates screened across five channels; none qualified), and the deadline is 2026-12-30 23:59; if no qualifying cohort appears by then, expansion stops and the resource/methodology paper is closed out with the existing A4 and evidence audit.",
        boundary_note="「合格候选 = 0」以 EXTCOHORT_SCOUT 的 verdict/qualifies 列为准；C08 不得计为合格（多器官整卷、混合平台、4 个眼供者、无角膜缘专属类、须亚集）；不得写「已找到合格外部验证卷」。",
        source="DECISION_RECORD_20261224 §Q3", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C67", topic="扩搜 No-Go（Q3）", verdict="不能写",
        claim_zh="不得把 C08 Tabula Sapiens - Eye 亚集（或任何无公开逐细胞标签的候选）写成合格外部验证或第二份正向验证；截止前不得启动 C08 Tabula Sapiens Eye 亚集（含亚集试探/下载/评分）。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q3【裁定】；coord_20261223/EXTCOHORT_SCOUT/REPORT_EXTCOHORT_SCOUT_20261223.md §0 与 §4（C08 弱候选理由）",
        english_wording="(omit) C08 is a weak/conditional candidate, not a qualifying external validation cohort (multi-organ whole-eye atlas, mixed platforms 10x 3′ v3 + Smart-seq2, 4 eye donors only, no limbus-specific class); no C08 subset work will be started before the deadline.",
        boundary_note="qwen Q3：C08 亚集试探会变成事后找数据凑验证；B 案（亚集试探）不成立。",
        source="DECISION_RECORD_20261224 §Q3", v3_action="new", supersedes="-", superseded_by="-",
    ),
    dict(
        claim_id="C68", topic="扩搜 No-Go（Q3）", verdict="需限定",
        claim_zh="截止前任何扩搜新任务（新通道 / 新候选筛查 / C08 亚集试探 / 下载 / 新算力）需项目负责人书面豁免；扩搜只保留最低限度候选表更新与 12-30 终审，不投入新算力。",
        evidence_anchor="coord_20261224/DECISION_RECORD_20261224_qwen_kb_decisions.md §Q3（12-24 到 12-30 的顺序与算力分配）；KB_RULING_Q1Q3/STOP_EXPANSION_RULE_20261224.md",
        english_wording="(omit) Any new expansion task before the deadline requires a written waiver from the project lead; only minimal candidate-table maintenance and the 2026-12-30 final review are kept, with no new compute.",
        boundary_note="W: 书面豁免 = 落盘 comment 或文件，口头不算；未获豁免不得开新任务。",
        source="DECISION_RECORD_20261224 §Q3", v3_action="new", supersedes="-", superseded_by="-",
    ),
]

# ----------------------------------------------------------------------------
# 新增 BANNED / QUALIFY 行（v3）
# 列：v2 八列 + source, v3_action, supersedes
# ----------------------------------------------------------------------------
NEW_PHRASES = [
    dict(phrase_id="B36", verdict="BANNED", lang="en", pattern="literature-supported annotation", match="literal",
         reason="同义改写绕过 B01；Q1 定死：不得把证据面写成语义支持/文献验证类主张",
         allowed_alternative="source-traceability and evidence-navigation resource",
         anchor="DECISION_RECORD §Q1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="B37", verdict="BANNED", lang="zh", pattern="已验证的文献支持注释", match="literal",
         reason="Q1 定死禁写（原 v2 C37 清单的中文项，v2 未入表）",
         allowed_alternative="来源追溯与证据导航资源（source-traceability and evidence-navigation resource）",
         anchor="DECISION_RECORD §Q1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="B38", verdict="BANNED", lang="en", pattern="literature panel provides semantic support", match="literal",
         reason="Q1：不得把文献面板表述为对注释主张的语义支持",
         allowed_alternative="the literature panel returns corpus spans that can be located in the frozen literature corpus and does not assert semantic support for annotation claims",
         anchor="DECISION_RECORD §Q1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="B39", verdict="BANNED", lang="en", pattern="semantic validation of annotations", match="literal",
         reason="Q1：证据面只作来源追溯与证据导航，不作语义验证",
         allowed_alternative="source-traceability and evidence-navigation resource",
         anchor="DECISION_RECORD §Q1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="B40", verdict="BANNED", lang="zh", pattern="文献支持注释", match="literal",
         reason="Q1 定死：中文同义改写兜底（覆盖 B37 之外的写法）",
         allowed_alternative="来源追溯与证据导航资源；返回可逐字定位的语料片段",
         anchor="DECISION_RECORD §Q1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="B41", verdict="BANNED", lang="en", pattern="C08 qualifies as an external validation cohort", match="literal",
         reason="Q3：C08 为 CONDITIONAL_WEAK / BORDERLINE，不计合格；截止前不得启动亚集",
         allowed_alternative="no qualifying external cohort as of 2026-12-24; C08 is a weak/conditional candidate and not qualifying",
         anchor="DECISION_RECORD §Q3; EXTCOHORT_SCOUT §0/§3", source="DECISION_RECORD_20261224 §Q3", v3_action="new", supersedes="-"),
    dict(phrase_id="B42", verdict="BANNED", lang="zh", pattern="C08 可作为合格外部验证", match="literal",
         reason="Q3：同上（中文）",
         allowed_alternative="C08 为弱/条件候选（不计合格），截止前不启动其亚集",
         anchor="DECISION_RECORD §Q3; EXTCOHORT_SCOUT §0/§3", source="DECISION_RECORD_20261224 §Q3", v3_action="new", supersedes="-"),
    # QUALIFY（只提示，不影响 rc）
    dict(phrase_id="Q19", verdict="QUALIFY", lang="en", pattern="100/100", match="literal",
         reason="Q1 修后文字返回/可定位读数，须与 0/100 direct 并列",
         allowed_alternative="100/100 requests returned traceable spans (blank-normalised; raw 88/100), but 0/100 met the predefined direct-support criterion",
         anchor="PARA_RETEST §4.3", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q20", verdict="QUALIFY", lang="en", pattern="0/100", match="literal",
         reason="预定义 direct-support 判据下读数（修前修后均 0/100）",
         allowed_alternative="0/100 met the predefined direct-support criterion (identical before and after remediation; McNemar p = 1.0)",
         anchor="PARA_RETEST §3.2/§4.3", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q21", verdict="QUALIFY", lang="en", pattern="1/25", match="literal",
         reason="上限诊断主估计，须给 4.0% 与 95% CP 0.10–20.35，并注明目标总体",
         allowed_alternative="1/25 sampled claims (4.0%, 95% CP 0.10–20.35), target population = the 70 units returning text in v1.0",
         anchor="PARA_RETEST §2.1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q22", verdict="QUALIFY", lang="en", pattern="1/70", match="literal",
         reason="补充扫描（非预注册主指标），须给 1.4% 与 95% CP 0.04–7.70",
         allowed_alternative="1/70 scanned units (1.4%, 95% CP 0.04–7.70; supplementary scan, not the preregistered primary endpoint)",
         anchor="PARA_RETEST §2.2", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q23", verdict="QUALIFY", lang="zh", pattern="30/100", match="literal",
         reason="原抽样 100 个请求中未返回段落文字的 30 个（v1.0）",
         allowed_alternative="原始抽样 100 个请求中另有 30 个未返回段落文字（v1.0：70/100 返回文字）",
         anchor="PARA_RETEST §3.1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q24", verdict="QUALIFY", lang="zh", pattern="41/41", match="literal",
         reason="工程修复回归一致性（41 golden 查询 top5 逐位一致），须与 86/86 并列",
         allowed_alternative="默认臂回归一致 41/41、86/86",
         anchor="EVIDCH_FIX §0; post/run_gates_POST.log:14", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q25", verdict="QUALIFY", lang="zh", pattern="86/86", match="literal",
         reason="R4 86 条目回归全等 / OLD 复现 86/86",
         allowed_alternative="回归一致 41/41、86/86",
         anchor="PARA_RETEST §1; EVIDCH_FIX §0", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q26", verdict="QUALIFY", lang="zh", pattern="C-16", match="literal",
         reason="上界扫描中单条 Direct 案例，须注明检索漏检、不作当前通道支持证据",
         allowed_alternative="C-16（MUC4 / conjunctival epithelial cell / PMID 33865984）属检索漏检（B1a），不作当前返回通道的支持证据",
         anchor="PARA_RETEST §2.1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q27", verdict="QUALIFY", lang="zh", pattern="来源追溯与证据导航资源", match="literal",
         reason="Q1 定死定位术语（中文），须与英文 source-traceability and evidence-navigation resource 并用",
         allowed_alternative="来源追溯与证据导航资源（source-traceability and evidence-navigation resource）",
         anchor="DECISION_RECORD §Q1", source="DECISION_RECORD_20261224 §Q1", v3_action="new", supersedes="-"),
    dict(phrase_id="Q28", verdict="QUALIFY", lang="zh", pattern="合格候选", match="literal",
         reason="Q3 读数（合格候选 = 0），须注明截至日期与判定口径",
         allowed_alternative="截至 2026-12-24 合格候选 = 0（EXTCOHORT_SCOUT 13 候选，无一合格）",
         anchor="EXTCOHORT_SCOUT §0; DECISION_RECORD §Q3", source="DECISION_RECORD_20261224 §Q3", v3_action="new", supersedes="-"),
]


def main():
    for p, exp in SHA_V2.items():
        got = sha(p)
        assert got == exp, ("v2 sha mismatch", p, got, exp)

    hdr, rows = read_tsv(CLAIMS_V2)
    assert len(rows) == 54, len(rows)
    hdr3 = hdr + ["source", "v3_action", "supersedes", "superseded_by"]
    sup_by = {"C35": "C63", "C36": "C64", "C37": "C65"}
    out = []
    for r in rows:
        cid = r[0]
        out.append(r + ["CLAIMS_v2.tsv (carried verbatim)" + " | " + V2DIR + "/CLAIMS_v2.tsv",
                        "carried_unchanged", "-", sup_by.get(cid, "-")])
    for d in NEW_CLAIMS:
        out.append([d["claim_id"], d["topic"], d["verdict"], d["claim_zh"], d["evidence_anchor"],
                    d["english_wording"], d["boundary_note"], d["source"], d["v3_action"],
                    d["supersedes"], d["superseded_by"]])
    n = write_tsv(CLAIMS_V3, hdr3, out)
    print("CLAIMS_v3.tsv rows=%d (v2 carried=%d + new/revised=%d)" % (n, len(rows), len(NEW_CLAIMS)))

    hdrb, rowsb = read_tsv(BANNED_V2)
    assert len(rowsb) == 51, len(rowsb)
    hdrb3 = hdrb + ["source", "v3_action", "supersedes"]
    outb = []
    for r in rowsb:
        outb.append(r + ["BANNED_PHRASES.tsv (carried verbatim)" + " | " + V2DIR + "/BANNED_PHRASES.tsv",
                         "carried_unchanged", "-"])
    for d in NEW_PHRASES:
        outb.append([d["phrase_id"], d["verdict"], d["lang"], d["pattern"], d["match"], d["reason"],
                     d["allowed_alternative"], d["anchor"], d["source"], d["v3_action"], d["supersedes"]])
    nb = write_tsv(BANNED_V3, hdrb3, outb)
    print("BANNED_PHRASES_v3.tsv rows=%d (v2 carried=%d + new=%d)" % (nb, len(rowsb), len(NEW_PHRASES)))

    # 自证：v3 前 54/51 行的原 7/8 列与 v2 逐字节一致
    h3, r3 = read_tsv(CLAIMS_V3)
    h2, r2 = read_tsv(CLAIMS_V2)
    for a, b in zip(r2, r3[:len(r2)]):
        assert a == b[:7], ("carried claim row altered", a[0])
    h3b, r3b = read_tsv(BANNED_V3)
    h2b, r2b = read_tsv(BANNED_V2)
    for a, b in zip(r2b, r3b[:len(r2b)]):
        assert a == b[:8], ("carried phrase row altered", a[0])
    print("ASSERT carried rows byte-identical: OK")
    from collections import Counter
    print("claims verdict dist:", Counter(r[2] for r in r3))
    print("phrases verdict dist:", Counter(r[1] for r in r3b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
