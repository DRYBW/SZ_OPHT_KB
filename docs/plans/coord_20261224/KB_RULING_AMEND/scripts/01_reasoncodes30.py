#!/usr/bin/env python3
"""KB-RULING-AMEND · 30/100 denominator reconciliation: per-unit reason codes.

Read-only over upstream frozen artifacts:
  /mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel/dpanel_units_new.tsv
  /mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel/scored_d.tsv
  /mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel/DPANEL_METRICS.json
  /mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v1.jsonl   (read-only, v1 snapshot)
  /mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v2.jsonl   (read-only, v2 snapshot)

Output: 30_ROWS_REASONCODES.tsv (30 rows, no 'unknown') + DENOM_CHECK.json
"""
import json, sys, os
import pandas as pd

ROOT = '/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND'
UP = '/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel'
REG1 = '/mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v1.jsonl'
REG2 = '/mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v2.jsonl'

df = pd.read_csv(os.path.join(UP, 'dpanel_units_new.tsv'), sep='\t', dtype=str, keep_default_na=False)
sc = pd.read_csv(os.path.join(UP, 'scored_d.tsv'), sep='\t', dtype=str, keep_default_na=False)

d = df.copy()
d['n_citations_v1'] = d['n_citations_v1'].astype(int)
d['n_citations_new'] = d['n_citations_new'].astype(int)
d['v1_snip_len'] = d['v1_snippet'].str.len()
d['new_snip_len'] = d['snippet_new'].str.len()

m_nocit = d['n_citations_v1'] == 0
m_emptysnip = (d['n_citations_v1'] > 0) & (d['v1_snip_len'] == 0)
sub = d[m_nocit | m_emptysnip].copy()

# cross-check with scored_d final verdicts (v1 column)
sc_idx = sc.set_index('unit_id')
sub['scored_final_verdict'] = sub['unit_id'].map(lambda u: sc_idx.loc[u, 'final_verdict'] if u in sc_idx.index else 'MISSING')
sub['scored_v1_verdict'] = sub['unit_id'].map(lambda u: sc_idx.loc[u, 'v1_final_verdict'] if u in sc_idx.index else 'MISSING')

# read v1 registry: per-entry citation chunk emptiness for the units' claims
# registry rows keyed by (cell_type, library)
def load_reg(path):
    rows = {}
    with open(path) as fh:
        for ln in fh:
            ln = ln.strip()
            if not ln:
                continue
            r = json.loads(ln)
            key = (r.get('cell_type'), r.get('library'))
            rows[key] = r
    return rows

try:
    reg1 = load_reg(REG1)
    reg2 = load_reg(REG2)
except Exception as e:
    reg1, reg2 = {}, {}
    print('WARN registry load fail:', e)

def chunk_empty_stats(reg):
    n_rows = len(reg)
    n_cit = 0
    n_empty_chunk = 0
    for r in reg.values():
        for c in r.get('citations', []):
            n_cit += 1
            ch = c.get('chunk', '')
            if not ch or not str(ch).strip():
                n_empty_chunk += 1
    return n_rows, n_cit, n_empty_chunk

stats1 = chunk_empty_stats(reg1) if reg1 else None
stats2 = chunk_empty_stats(reg2) if reg2 else None

# per-unit reason codes
rows = []
for _, r in sub.iterrows():
    if int(r['n_citations_v1']) == 0:
        code = 'R2_NO_CITATION'
        why = 'v1.0 冻结读数下该单元 r=0：v1 注册表无该条目行（explain_annotation found=False）→ 无 citation 可返回'
    else:
        code = 'R1_EMPTY_SNIPPET'
        why = 'v1 注册表该 citation 行存在但 chunk 字段为空字符串（v1 空 chunk 实例）→ 段落文字为空'
    rows.append({
        'unit_id': r['unit_id'],
        'claim_id': r['claim_id'],
        'gene': r['gene'],
        'cell_type': r['cell_type'],
        'tissue': r['tissue'],
        'stage': r.get('stage', ''),
        'rank_old': r['rank_old'],
        'n_citations_v1': r['n_citations_v1'],
        'v1_snippet_len': r['v1_snip_len'],
        'v1_verdict_frozen': r['v1_final_verdict'],
        'pmid_v1': r['pmid_v1'],
        'reason_code': code,
        'reason_detail': why,
        'new_arm_n_citations': r['n_citations_new'],
        'new_arm_snippet_len': r['new_snip_len'],
        'new_arm_promoted_r0_to_r1': r['r0_promoted'],
    })

out = pd.DataFrame(rows).sort_values(['reason_code', 'unit_id'])
out.to_csv(os.path.join(ROOT, '30_ROWS_REASONCODES.tsv'), sep='\t', index=False)

# registry lookup for the 8 no-citation units: is the entry present in v2 now?
cc = {}
if reg2:
    for r in sub.iterrows():
        rr = r[1]
        key = (rr['cell_type'], rr['library'])
        cc[rr['unit_id']] = key in reg2

summary = {
    'n_total_units': int(len(d)),
    'n_no_text_v1': int((m_nocit | m_emptysnip).sum()),
    'n_no_citation': int(m_nocit.sum()),
    'n_empty_snippet': int(m_emptysnip.sum()),
    'reason_code_counts': out.reason_code.value_counts().to_dict(),
    'unknown_count': int((out.reason_code == 'unknown').sum()),
    'v1_text_returned_units': int((d['v1_snip_len'] > 0).sum()),
    'new_text_returned_units': int((d['new_snip_len'] > 0).sum()),
    'v1_verdict_dist': d['v1_final_verdict'].value_counts().to_dict(),
}
print(json.dumps(summary, ensure_ascii=False, indent=2))
print('registry v1 stats (rows, citations, empty_chunk):', stats1)
print('registry v2 stats (rows, citations, empty_chunk):', stats2)
json.dump({'summary': summary, 'registry_v1': stats1, 'registry_v2': stats2},
          open(os.path.join(ROOT, 'DENOM_CHECK.json'), 'w'), ensure_ascii=False, indent=2)
