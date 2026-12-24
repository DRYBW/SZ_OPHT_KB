#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-RULING-AMEND · Q1 v2 必须披露数字的机器可读溯源表（数字对账表）.

Writes Q1_V2_NUMBERS_REGISTER.tsv. Each row carries a verbatim quote that MUST be
found in the cited source file (mechanical assert; fail -> SystemExit).
Read-only over upstream frozen artifacts. No recompute of any statistic.
"""
import os, sys

ROOT = '/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND'
PARA = '/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/REPORT_KB_PARA_RETEST_20261223.md'
EVID = '/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/REPORT_KB_EVIDCH_FIX_20261223.md'
QWEN = '/mnt/D/EyeKB/plans/coord_20261224/OUT_QWEN4MAX_KB_DECISIONS_20261224.md'

rows = [
    ('M1a', 'Direct 0/100（修复前）', '端到端直接支持率，分母 100 单元（D-panel v1.0 冻结读数）', 'pre', PARA,
     '§3.2 表', '端到端直接支持率',
     '| **端到端直接支持率** = Direct / 全部 100 | **0/100 = 0%**（CP 上端 3.6%） | **0/100 = 0%**（CP 上端 3.6%） |'),
    ('M1b', 'Direct 0/100（修复后）', '同上，D-panel NEW（同一批 100 单元重放）', 'post', PARA,
     '§3.2 表', '端到端直接支持率',
     '| **端到端直接支持率** = Direct / 全部 100 | **0/100 = 0%**（CP 上端 3.6%） | **0/100 = 0%**（CP 上端 3.6%） |'),
    ('M2', 'McNemar p=1', 'H-panel 同一样本配对（100 单元 × OLD/NEW 两臂），Direct 两臂均 0/100', 'both', PARA,
     '§4.3 修复贡献', 'McNemar 精确双侧',
     '两臂均 0/100。**McNemar 精确双侧 p = 1.0**'),
    ('M3', '五分类分布 0/5/21/0/74 → 0/3/45/0/52', 'Direct/Partial/Context only/Contradictory/Unverifiable；分母 100 单元（D-panel）', 'pre→post', PARA,
     '§3.2 表 终判分布', '终判分布',
     '| 终判分布（Direct/Partial/Context/Contradictory/Unverifiable） | 0 / 5 / 21 / 0 / 74 | **0 / 3 / 45 / 0 / 52** | 37 个单元终判变了 |'),
    ('M4', '70/70 逐字可定位', 'v1.0 冻结：返回段落文字的 70 单元全部可定位回 v3.1 同 PMID', 'pre', PARA,
     '§3.1 表 可定位率', '可定位率',
     '| 可定位率（返回文字逐字定位回 v3.1 同 PMID） | 70/70 = 100% | 100/100 = 100%（空白归一化口径；raw 87/100，见 §6） |'),
    ('M5a', '30/100 未返回段落文字', 'v1.0 冻结 100 单元；30 = 22 空 snippet + 8 无 citation（r=0）', 'pre', PARA,
     '§3.1 表 空段落单元', '空段落单元',
     '| 空段落单元（/100） | 30（22 空 + 8 无 citation） | 0 |'),
    ('M5b', '30/100 逐条原因码：22 R1_EMPTY_SNIPPET + 8 R2_NO_CITATION', '本卡只读核对（0 unknown）', 'pre', None,
     '本目录 30_ROWS_REASONCODES.tsv', '本卡生成',
     None),
    ('M6', '1/25 = 4.0%（95% CP 0.10–20.35）', '预注册 n=25 子集（70 个有段落文字单元分层抽）；目标总体 = 70 单元', 'pre', PARA,
     '§2.1 检索天花板估计', '检索天花板估计',
     '**检索天花板估计**：`P(原文存在满足 Direct 的段落)` = **1/25 = 4.0%**（双侧 95% CP [0.10%, 20.35%]）。'),
    ('M7', '1/70 = 1.4%（CP 0.04–7.70）', '补充扫描其余 45 单元后合并 70（非预注册主指标）', 'pre', PARA,
     '§2.2', '补充扫描',
     '合并 70：**Direct 1/70 = 1.4%**'),
    ('M8', '11/25 结构性缺失', 'Part 1 的 Unverifiable 11 例，全部 = 该 PMID 已入库 chunk 词边界字面命中数 = 0（结构性 B3）', 'pre', PARA,
     '§2.1 终判表', '终判 Unverifiable',
     '| Unverifiable | 11（全部 = 该 PMID 已入库 chunk 的词边界字面命中数 = 0，结构性 B3） |'),
    ('M9', '39/70 = 55.7%', '70 单元中词边界字面不提该基因（11 Part1 + 28 补充扫描）', 'pre', PARA,
     '§0', '瓶颈',
     '或在已入库 chunk 的词边界字面口径下不提该基因（39/70 = 55.7%）'),
    ('M10', '1 例 Direct（C-16）系检索漏检', 'C-16 = MUC4 / conjunctival epithelial cell / PMID 33865984；B1a', 'pre', PARA,
     '§2.1 末段', 'B1a',
     '**C-16（MUC4 / conjunctival epithelial cell / PMID 33865984）**'),
    ('M11a', '注册表 189 行 / 4,690 citation', 'v2 注册表（108 marker + 81 textbook）', 'post', EVID,
     '§0', '注册表 v2',
     '注册表 v2 = 189 行（108 marker + 81 textbook，4,690 条 citation'),
    ('M11b', '空 chunk 2,429 → 0', 'repo v1 注册表（165 行 / 3,993 citation）→ v2', 'pre→post', EVID,
     '§0', '空 chunk',
     '空 chunk 2,429 → 0'),
    ('M12a', '41/41 回归一致', '41 golden 查询 top5 逐位一致', 'post', EVID,
     '§0', '41 golden',
     '41 golden 41/41'),
    ('M12b', '86/86 回归全等', 'R4 86 条全等（默认臂逐位不变）', 'post', EVID,
     '§0', 'R4 86/86',
     'R4 86/86 全等'),
    ('X1', '（并列补充）面板 108 条目空 snippet 328 → 0', '108 条目逐个调 explain_annotation：found 85→108 / citations 790→920 / 空 snippet 328→0', 'pre→post', EVID,
     '§6 真服务探针表', '108 条目',
     '`explain_annotation`（108 条目逐个调） | found 85 / citations 790 / **空 snippet 328** | found **108** / citations **920** / **空 snippet 0** |'),
    ('X2', '（并列补充）H-panel 文字返回 51/100 → 100/100', '独立重抽 100 单元 OLD/NEW 两臂', 'pre→post', PARA,
     '§4.3 表 文字返回率', '文字返回率',
     '| 文字返回率 | 100 单元 | **51/100 = 51.0%** CP [40.8%, 61.1%]（加权 49.5%） | **100/100 = 100%** CP [96.4%, 100%]（加权 100%） |'),
    ('X3', '（并列补充）H-panel NEW 段落可定位 100/100（raw 88/100）', '空白归一化口径', 'post', PARA,
     '§4.3 表 段落可定位率', '可定位率',
     '| 段落可定位率 | 返回文字的单元 | 51/51 = 100% | 100/100 = 100%（空白归一化；raw 88/100） |'),
]

cache = {}
def read(p):
    if p not in cache:
        cache[p] = open(p, encoding='utf-8').read()
    return cache[p]

out_lines = ['num_id\tnumber\tsemantics_zh\tphase\tsource_file\tsource_locator\tmechanically_verified\tquote']
bad = []
for nid, num, sem, phase, src, loc, key, quote in rows:
    ok = 'n/a'
    if src is not None:
        txt = read(src)
        if quote is None:
            ok = 'NO_QUOTE_DEFINED'
            bad.append((nid, 'no quote'))
        elif quote in txt:
            ok = 'PASS'
        else:
            ok = 'FAIL'
            bad.append((nid, quote[:120]))
    out_lines.append('\t'.join([nid, num, sem, phase, src or 'KB_RULING_AMEND/30_ROWS_REASONCODES.tsv', loc, ok, (quote or '').replace('\t', ' ')]))

with open(os.path.join(ROOT, 'Q1_V2_NUMBERS_REGISTER.tsv'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(out_lines) + '\n')

print('rows:', len(rows))
print('PASS:', sum(1 for ln in out_lines[1:] if '\tPASS\t' in ln))
if bad:
    print('FAILED quotes:')
    for nid, q in bad:
        print(' ', nid, '|', q)
    sys.exit(1)
