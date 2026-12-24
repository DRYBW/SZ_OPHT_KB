#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-RULING-AMEND · 13 候选处置表（Q3 · C08 -> CLOSED）.

Read-only over:
  /mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv  (13 rows, frozen)
Writes: EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv (13 rows + header)
No network, no data download, no recompute of any model/statistic.
"""
import os
import pandas as pd

ROOT = '/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND'
SRC = '/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_Q1Q3/EXTCOHORT_CANDIDATES_FROZEN_20261224.tsv'

d = pd.read_csv(SRC, sep='\t', dtype=str, keep_default_na=False)

# Reason-code map keyed on the frozen `verdict` prefix (verbatim source tokens).
CODE_MAP = {
    'INSUFFICIENT_NO_PUBLIC_LABELS': ('RC01_NO_PUBLIC_LABELS',
        '元数据层无公开的作者逐细胞标签文件（候选表 verdict 前缀，原样）'),
    'INSUFFICIENT_POOLED': ('RC02_POOLED_NO_DONOR_ID',
        '池化文库、无逐细胞供者号（候选表 verdict 前缀，原样）'),
    'INSUFFICIENT_CONTROLLED_NO_LABELS': ('RC03_CONTROLLED_NO_LABELS',
        '受控访问 + 无公开逐细胞标签表（候选表 verdict 前缀，原样）'),
    'INSUFFICIENT_DISEASE_CONTROLLED': ('RC04_DISEASE_ARM_CONTROLLED',
        '疾病臂（4 正常 + 4 糖尿病）+ 受控访问 + 无标签（候选表 verdict 前缀，原样）'),
    'INSUFFICIENT_MODALITY': ('RC05_MODALITY_SPATIAL',
        '空间模态（scStereo-seq），与 10x 3′ 输入不匹配（候选表 verdict 前缀，原样）'),
    'CONDITIONAL_WEAK': ('RC06_CLOSED_CONDITIONAL_WEAK',
        'CLOSED（qwen4-max Q3=A 指令）：供者 n=4 / 无角膜缘专属类 / 平台混合（10x 3′ v3 + Smart-seq2）'),
    'INSUFFICIENT_RAW_ONLY': ('RC07_RAW_ONLY',
        '仅 SRA raw FASTQ、无处理后矩阵与注释（候选表 verdict 前缀，原样）'),
    'INSUFFICIENT_SORTED_SUBSET': ('RC08_SORTED_SUBSET',
        '分选亚群文库（非组织图谱）（候选表 verdict 前缀，原样）'),
    'INSUFFICIENT_POOLED_TINY': ('RC09_POOLED_TINY',
        '804 个分选免疫细胞、3 供者池化于 1 个文库（候选表 verdict 前缀，原样）'),
}

rows = []
for _, r in d.iterrows():
    v = r['verdict']
    prefix = v.split(':', 1)[0].strip()
    if prefix not in CODE_MAP:
        raise SystemExit('UNMAPPED verdict prefix for %s: %r' % (r['cand_id'], prefix))
    code, detail = CODE_MAP[prefix]
    is_c08 = r['cand_id'] == 'C08'
    disposition = 'CLOSED' if is_c08 else 'NOT_QUALIFIED_NO_GO'
    rows.append({
        'cand_id': r['cand_id'],
        'source_db': r['source_db'],
        'accession': r['accession'],
        'paper_pmid': r['paper_pmid'],
        'paper_doi': r['paper_doi'],
        'tissue': r['tissue'],
        'stage': r['stage'],
        'modality': r['modality'],
        'capture_tech': r['capture_tech'],
        'n_donors': r['n_donors'],
        'n_cells': r['n_cells'],
        'eyekb_used': r['eyekb_used'],
        'knowledge_exposure_litdb': r['knowledge_exposure_litdb'],
        'verdict_frozen': v,
        'qualifies_frozen': r['qualifies'],
        'disposition': disposition,
        'reason_code': code,
        'reason_detail': detail,
        'c08_closure': ('CLOSED; 理由码: n=4 供者 / 无角膜缘专属类 / 平台混合 (10x 3\' v3 + Smart-seq2)' if is_c08 else ''),
        'evidence_pointer': r['evidence_pointer'],
    })

out = pd.DataFrame(rows)
out.to_csv(os.path.join(ROOT, 'EXTCOHORT_13_CANDIDATES_DISPOSITION.tsv'), sep='\t', index=False)

print('rows:', len(out))
print('disposition counts:', out.disposition.value_counts().to_dict())
print('reason_code counts:', out.reason_code.value_counts().to_dict())
print('C08 row:')
print(out[out.cand_id == 'C08'][['cand_id','accession','disposition','reason_code','reason_detail']].to_string())
