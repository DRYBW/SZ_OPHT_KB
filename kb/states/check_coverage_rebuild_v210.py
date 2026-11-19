#!/usr/bin/env python3
"""t_d0c4b2b0 自检：v2.10 coverage 块 vs 实际行数 + 三层 diff + 禁合计键"""
import json, hashlib, re, sys

V10 = '/mnt/D/EyeKB/kb/markers/markers_states_v2.10_disease.json'
V29 = '/mnt/D/EyeKB/kb/markers/markers_states_v2.9_disease.json'
CORE = ('enriched', 'enriched_cautioned', 'enriched_needs_review', 'tier_a_only')
FORBIDDEN = re.compile(r'(n_entries_total|total_entries|总条目)', re.I)

fails = []
def ck(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f'  {detail}' if detail else ''))
    if not cond: fails.append(name)

d10 = json.load(open(V10, encoding='utf-8'))
d29 = json.load(open(V29, encoding='utf-8'))
rows = d10['disease_states']
cov = d10['coverage']
cv29 = d10['coverage_v29']

# 1. coverage 逐项对账
uniq = {g['symbol'] for e in rows for g in e['genes']}
diseases = sorted({e['disease'] for e in rows})
with_core = sorted({e['disease'] for e in rows if e['core_status'] in CORE})
ptr_only = sorted({e['disease'] for e in rows if e['core_status'] not in CORE and e['core_status'] != 'none'})
absent = sorted(set(diseases) - set(with_core) - set(ptr_only))

ck('coverage.n_entries == len(disease_states)', cov['n_entries'] == len(rows), f"{cov['n_entries']} vs {len(rows)}")
ck('coverage.diseases == distinct diseases', sorted(cov['diseases']) == diseases, str(diseases))
ck('coverage.states == distinct state_programs', sorted(cov['states']) == sorted({e['state_program'] for e in rows}))
ck('coverage.n_unique_genes == distinct gene symbols', cov['n_unique_genes'] == len(uniq), f"{cov['n_unique_genes']} vs {len(uniq)}")
ck('n_unique_genes == len(gene_index)', cov['n_unique_genes'] == len(d10.get('gene_index', {})),
   f"{cov['n_unique_genes']} vs {len(d10.get('gene_index', {}))}")
ck('n_restricted_genes == unique state_restricted symbols',
   cov['n_restricted_genes'] == len({g['symbol'] for e in rows for g in e['genes'] if g.get('specificity') == 'state_restricted'}))
ck('n_tier_a_genes == unique tier-A symbols',
   cov['n_tier_a_genes'] == len({g['symbol'] for e in rows for g in e['genes'] if g.get('tier') == 'A'}))
ck('n_pan_generic_genes == unique pan_disease_generic symbols',
   cov['n_pan_generic_genes'] == len({g['symbol'] for e in rows for g in e['genes'] if g.get('specificity') == 'pan_disease_generic'}))
ck('support_range == min/max supporting_papers',
   cov['support_range'] == [min(g.get('supporting_papers', 0) for e in rows for g in e['genes']),
                            max(g.get('supporting_papers', 0) for e in rows for g in e['genes'])])
ck('diseases_with_core_entries == recomputed', sorted(cov['diseases_with_core_entries']) == with_core, str(with_core))
ck('diseases_pointer_only == recomputed', sorted(cov['diseases_pointer_only']) == ptr_only, str(ptr_only))
ck('diseases_absent == recomputed', sorted(cov['diseases_absent']) == absent, str(absent))

# 2. 与 coverage_v29 三个数一致
ck('n_entries_core == coverage_v29 (31)', cov['n_entries_core'] == cv29['n_entries_core'], str(cov['n_entries_core']))
ck('n_entries_pointer == coverage_v29 (21)', cov['n_entries_pointer'] == cv29['n_entries_pointer'], str(cov['n_entries_pointer']))
ck('n_gene_rows_pointer == coverage_v29 (89)', cov['n_gene_rows_pointer'] == cv29['n_gene_rows_pointer'], str(cov['n_gene_rows_pointer']))
ck('n_entries_inference == coverage_v29 (5)', cov['n_entries_inference'] == cv29['n_entries_inference'], str(cov['n_entries_inference']))

# 3. 不许出现合计键
keys = list(d10['coverage'].keys()) + list(d10['coverage'].get('counted_from', {}).keys())
ck('no total-entries key in coverage', not any(FORBIDDEN.search(k) for k in keys), str(keys))

# 4. 三层内容与 v2.9 逐条 diff = 0
ck('disease_states diff == 0', d10['disease_states'] == d29['disease_states'])
ck('pointer_layer diff == 0', d10['pointer_layer'] == d29['pointer_layer'])
ck('inference_layer diff == 0', d10['inference_layer'] == d29['inference_layer'])
ck('coverage_v29 passthrough unchanged', d10['coverage_v29'] == d29['coverage_v29'])

# 5. sha sidecar
expect = hashlib.sha256(open(V10, 'rb').read()).hexdigest()
side = open(V10 + '.sha256').read().split()[0]
ck('sha256 sidecar matches', side == expect, side)

# 6. 版本指针
ck('version is v2.10', d10['version'].startswith('v2.10'), d10['version'])
ck('supersedes points at v2.9 sha', d10['supersedes']['sha256'] == hashlib.sha256(open(V29,'rb').read()).hexdigest())

print(f'\n{len(fails)} failure(s)')
sys.exit(1 if fails else 0)
