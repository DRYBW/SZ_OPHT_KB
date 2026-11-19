#!/usr/bin/env python3
"""t_d0c4b2b0 — v2.10 构建：coverage 块重算，三层内容一字不动"""
import json, hashlib

SRC = '/mnt/D/EyeKB/kb/markers/markers_states_v2.9_disease.json'
OUT = '/mnt/D/EyeKB/kb/markers/markers_states_v2.10_disease.json'
CORE = ('enriched', 'enriched_cautioned', 'enriched_needs_review', 'tier_a_only')

raw = open(SRC, 'rb').read()
base_sha = hashlib.sha256(raw).hexdigest()
d = json.loads(raw.decode('utf-8'))
rows = d['disease_states']

diseases = sorted({e['disease'] for e in rows})
states = sorted({e['state_program'] for e in rows})
uniq = sorted({g['symbol'] for e in rows for g in e['genes']})
sp = [g.get('supporting_papers', 0) for e in rows for g in e['genes']]
from collections import Counter
spec = Counter(g.get('specificity') for e in rows for g in e['genes'])
tiers = Counter(g.get('tier') for e in rows for g in e['genes'])
n_core = sum(1 for e in rows if e['core_status'] in CORE)
n_ptr = len(d['pointer_layer']['entries'])
n_ptr_rows = d['pointer_layer']['counts']['n_gene_rows']
n_inf = len(d['inference_layer']['genes'])

cov = {
    "n_entries": len(rows),
    "diseases": diseases,
    "states": states,
    "n_unique_genes": len(uniq),
    "n_restricted_genes": len({g['symbol'] for e in rows for g in e['genes'] if g.get('specificity') == 'state_restricted'}),
    "n_tier_a_genes": len({g['symbol'] for e in rows for g in e['genes'] if g.get('tier') == 'A'}),
    "n_pan_generic_genes": len({g['symbol'] for e in rows for g in e['genes'] if g.get('specificity') == 'pan_disease_generic'}),
    "support_range": [min(sp), max(sp)],
    "diseases_with_core_entries": sorted({e['disease'] for e in rows if e['core_status'] in CORE}),
    "diseases_pointer_only": sorted({e['disease'] for e in rows if e['core_status'] not in CORE and e['core_status'] != 'none'}),
    "diseases_absent": sorted(set(diseases) - set(with_core := sorted({e['disease'] for e in rows if e['core_status'] in CORE})) - set(ptr_only := sorted({e['disease'] for e in rows if e['core_status'] not in CORE and e['core_status'] != 'none'}))),
    "n_entries_core": n_core,
    "n_entries_pointer": n_ptr,
    "n_gene_rows_pointer": n_ptr_rows,
    "n_entries_inference": n_inf,
    "no_total_column": True,
    "three_numbers_rule": "承重条目 / 乙档指针条目 / 推断层基因三个数分开报，禁止相加成一个「总条目」数。",
    "counted_from": {
        "n_entries": "本文件 disease_states 行数",
        "n_unique_genes": "disease_states 各条 genes 去重后的基因符号数",
        "n_entries_core": "disease_states 里 core_status ∈ {enriched*, tier_a_only} 的条目数",
        "n_entries_pointer": "本文件 pointer_layer.entries 条数",
        "n_entries_inference": "本文件 inference_layer.genes 个数",
    },
    "rebuilt": {
        "task": "t_d0c4b2b0",
        "base": {"path": SRC, "sha256": base_sha},
        "why": "v2.9 的 coverage 块是 v2.7 时代快照（n_entries=34），随建库原样继承；本次由当前三层重算，不再继承。",
    },
}

d['version'] = 'v2.10-disease-states-20261119'
d['created'] = '2026-11-19'
d['supersedes'] = {"version": "v2.9-disease-states-20261119", "sha256": base_sha,
                   "relation": "coverage-block-only rebuild: disease_states / pointer_layer / inference_layer byte-identical to v2.9"}
d['coverage'] = cov
d['revisions'] = d.get('revisions', []) + [{
    "from": "v2.9-disease-states-20261119",
    "to": d['version'],
    "date": "2026-11-19",
    "change": "rebuilt stale coverage block (was v2.7-era snapshot n_entries=34) from current disease_states/pointer_layer/inference_layer; three layers untouched",
    "task": "t_d0c4b2b0",
    "assembly_script": "kb/states/nb40_build_library_v210.py",
}]

# 三层内容与 v2.9 逐条 diff 必须为 0
v29 = json.loads(raw.decode('utf-8'))
assert d['disease_states'] == v29['disease_states']
assert d['pointer_layer'] == v29['pointer_layer']
assert d['inference_layer'] == v29['inference_layer']
assert d['coverage_v29'] == v29['coverage_v29']

text = json.dumps(d, ensure_ascii=False, indent=1)
open(OUT, 'w', encoding='utf-8').write(text)
out_sha = hashlib.sha256(open(OUT, 'rb').read()).hexdigest()
open(OUT + '.sha256', 'w').write(out_sha + '  markers_states_v2.10_disease.json\n')
print('WROTE', OUT)
print('sha256', out_sha)
print('coverage scalars:', json.dumps({k: v for k, v in cov.items() if not isinstance(v, list)}, ensure_ascii=False))
