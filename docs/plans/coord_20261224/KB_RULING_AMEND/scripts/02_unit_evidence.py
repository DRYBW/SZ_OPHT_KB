#!/usr/bin/env python3
"""KB-RULING-AMEND · per-unit v1/v2 registry evidence for the 30 no-text units.

Read-only over upstream frozen artifacts. Writes 30_ROWS_EVIDENCE.tsv +
returns the exact registry facts used by DENOMINATOR_RECONCILIATION.md.
"""
import json, os
import pandas as pd

ROOT = '/mnt/D/EyeKB/plans/coord_20261224/KB_RULING_AMEND'
UP = '/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST/part2_dpanel'
REG1 = '/mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v1.jsonl'
REG2 = '/mnt/D/EyeKB/kb/link_registry/LINK_REGISTRY_v2.jsonl'

df = pd.read_csv(os.path.join(UP, 'dpanel_units_new.tsv'), sep='\t', dtype=str, keep_default_na=False)
df['n_citations_v1'] = df['n_citations_v1'].astype(int)
df['v1_snip_len'] = df['v1_snippet'].str.len()
sub = df[(df['n_citations_v1'] == 0) | (df['v1_snip_len'] == 0)].copy()

def load_reg(path):
    rows = {}
    with open(path) as fh:
        for ln in fh:
            if ln.strip():
                r = json.loads(ln)
                rows[(r.get('cell_type'), r.get('library'))] = r
    return rows

reg1 = load_reg(REG1)
reg2 = load_reg(REG2)

def find_cit(reg, cell_type, library, pmid, rank):
    r = reg.get((cell_type, library))
    if r is None:
        return None
    cits = r.get('citations', [])
    if pmid:
        for c in cits:
            if str(c.get('pmid')) == str(pmid):
                return c
    i = int(rank) - 1 if str(rank).isdigit() else None
    if i is not None and 0 <= i < len(cits):
        return cits[i]
    return None

rows = []
for _, r in sub.iterrows():
    c1 = find_cit(reg1, r['cell_type'], r['library'], r['pmid_v1'], r['rank_old'])
    c2 = find_cit(reg2, r['cell_type'], r['library'], r['pmid_new'], r['rank_new_used'])
    in_v1 = (r['cell_type'], r['library']) in reg1
    in_v2 = (r['cell_type'], r['library']) in reg2
    ch1 = '' if c1 is None else str(c1.get('chunk', ''))
    rows.append({
        'unit_id': r['unit_id'],
        'claim_id': r['claim_id'],
        'entry_key': f"{r['cell_type']}::{r['library']}",
        'gene': r['gene'],
        'in_registry_v1': int(in_v1),
        'in_registry_v2': int(in_v2),
        'n_citations_v1_row': (len(reg1[(r['cell_type'], r['library'])]['citations']) if in_v1 else 0),
        'v1_pmid_expected': r['pmid_v1'],
        'v1_citation_found': int(c1 is not None),
        'v1_chunk_len': len(ch1.strip()),
        'v1_evidence_locator': (c1 or {}).get('evidence_locator', '')[:80],
        'v1_evidence_source': (c1 or {}).get('evidence_source', ''),
        'new_pmid': r['pmid_new'],
        'new_chunk_len': len(str((c2 or {}).get('chunk', '')).strip()),
        'new_n_citations': r['n_citations_new'],
    })

out = pd.DataFrame(rows)
out.to_csv(os.path.join(ROOT, '30_ROWS_EVIDENCE.tsv'), sep='\t', index=False)

# aggregate facts
nocit = out[out.in_registry_v1 == 0]
emp = out[(out.in_registry_v1 == 1) & (out.v1_chunk_len == 0)]
print('total30:', len(out))
print('no_citation_units (entry absent from v1 registry):', len(nocit), 'present in v2:', int(nocit.in_registry_v2.sum()))
print('empty_chunk_units (entry in v1, citation chunk len==0):', len(emp))
print('  with v1_citation_found==1:', int((emp.v1_citation_found == 1).sum()))
print('  with v1_citation_found==0:', int((emp.v1_citation_found == 0).sum()))
print('all 30 new-arm chunk>0:', int((out.new_chunk_len > 0).sum()))
print('all 30 new-arm has citations:', int((out.new_n_citations.astype(int) > 0).sum()))
