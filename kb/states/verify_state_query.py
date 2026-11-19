"""State-library integrity verifier — version-aware.

WHY THIS FILE WAS REWRITTEN (2026-11-20)
    The previous version pinned a single version's constants (v2.5 / 34 entries / 243 genes /
    pool 61-48-499). When the default pointer moved to v2.9 the script reported four FAILs and
    then crashed with KeyError: 'pool' on the newly added pointer rows. It was never part of the
    aggregation gate, so v2.9 shipped behind a broken verifier.

TWO RULES THIS SCRIPT NOW ENFORCES
    1. Expectations are PINNED PER VERSION, not derived from the file. A version with no entry
       in EXPECT fails loudly, so a new library cannot pass by describing itself.
    2. The accounting must RECONCILE to the rows actually in the file. "Three layers, never
       summed" is only honest if the layers are distinguishable and the counts add up to what
       the file holds.

USAGE
    cd /mnt/D/EyeKB && python kb/states/verify_state_query.py
    EYEKB_STATES_V2_FILE=.../markers_states_v2.7_disease.json python kb/states/verify_state_query.py
"""
import sys, json, hashlib, os
from collections import Counter

sys.path.insert(0, 'mcp_server')
import eyekb_states as S

fails = []


def ck(name, cond, detail=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + ('  ' + detail if detail else ''))
    if not cond:
        fails.append(name)


# =====================================================================================
# Pinned expectations. Add a block before moving the default pointer to a new version.
#   n_entries      : rows in disease_states
#   n_diseases     : distinct disease values
#   n_unique_genes : distinct gene symbols across all rows
#   pool           : pool-label distribution over rows that carry the label
#   pool_unlabelled: rows with no pool label (pointer rows added in v2.9 carry none)
#   core           : core_status distribution
#   gene_gated     : core_status_gene_gated distribution
#   pointer_layer  : (n_entries, n_gene_rows) of the separate pointer candidate layer, or None
# =====================================================================================
EXPECT = {
    'v2.5': dict(n_entries=34, n_diseases=9, n_unique_genes=243,
                 pool={'faithful': 61, 'gated_only': 48, 'none': 499}, pool_unlabelled=0,
                 core={'enriched': 16, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                       'tier_a_only': 13, 'none': 3},
                 gene_gated={'enriched': 22, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                             'tier_a_only': 7, 'none': 3},
                 pointer_layer=None),
    'v2.7': dict(n_entries=34, n_diseases=9, n_unique_genes=243,
                 pool={'faithful': 61, 'gated_only': 48, 'none': 499}, pool_unlabelled=0,
                 core={'enriched': 16, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                       'tier_a_only': 13, 'none': 3},
                 gene_gated={'enriched': 22, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                             'tier_a_only': 7, 'none': 3},
                 pointer_layer=None),
    'v2.9': dict(n_entries=51, n_diseases=15, n_unique_genes=267,
                 pool={'faithful': 61, 'gated_only': 48, 'none': 499}, pool_unlabelled=42,
                 core={'enriched': 16, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                       'tier_a_only': 13, 'single_paper_only': 17, 'none': 3},
                 gene_gated={'enriched': 22, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                             'tier_a_only': 7, 'single_paper_only': 17, 'none': 3},
                 pointer_layer=(21, 89)),
    # v2.10 (t_d0c4b2b0): 只重算 coverage 块，三层内容与 v2.9 逐字节相同 →
    # 所有行级 pin 原样沿用；区别在 coverage 块本身现在说的是真的。
    'v2.10': dict(n_entries=51, n_diseases=15, n_unique_genes=267,
                  pool={'faithful': 61, 'gated_only': 48, 'none': 499}, pool_unlabelled=42,
                  core={'enriched': 16, 'enriched_cautioned': 1, 'enriched_needs_review': 1,
                        'tier_a_only': 13, 'single_paper_only': 17, 'none': 3},
                  gene_gated={'enriched': 22, 'enriched_cautioned': 1,
                              'enriched_needs_review': 1, 'tier_a_only': 7,
                              'single_paper_only': 17, 'none': 3},
                  pointer_layer=(21, 89),
                  # v2.10 起 coverage 块自身必须与行数对账（v2.9 的 coverage 是 v2.7 快照）
                  coverage_block=dict(n_entries=51, n_diseases=15, n_unique_genes=267)),
}

CORE_STATUSES = set(S.CORE_STATUSES)

# -------------------------------------------------------------------------------------
# 1-5 unchanged behavioural checks (CN names / EN aliases / state aliases / genes / combined)
# -------------------------------------------------------------------------------------
for cn, canon in [('青光眼', 'GLAUCOMA'), ('黄斑变性', 'AMD'), ('糖尿病视网膜病变', 'DR_PDR'),
                  ('葡萄膜炎', 'UVEITIS'), ('白内障', 'CATARACT'), ('增殖性玻璃体视网膜病变', 'PVR'),
                  ('圆锥角膜', 'KERATOCONUS'), ('视网膜脱离', 'RD')]:
    r = S.query_disease_state(disease=cn)
    ck(f'CN {cn}->{canon}',
       r.get('resolved', {}).get('disease') == canon and r.get('n_results', 0) > 0,
       f"n={r.get('n_results')}")

for en, canon in [('nAMD', 'AMD'), ('PDR', 'DR_PDR'), ('poag', 'GLAUCOMA'), ('KC', 'KERATOCONUS')]:
    r = S.query_disease_state(disease=en)
    ck(f'EN {en}->{canon}', r.get('resolved', {}).get('disease') == canon)

for s_, canon in [('microglia', 'microglia_activation'), ('补体', 'complement_activation'),
                  ('纤维化', 'myofibroblast'), ('缺氧', 'hypoxia_response')]:
    r = S.query_disease_state(state=s_)
    ck(f'STATE {s_}->{canon}', r.get('resolved', {}).get('state') == canon)

r = S.query_disease_state(genes='GPX4,CD59')
ck('genes scope==gene_hits', r['entries_scope'] == 'gene_hits', f"n={r['n_results']}")
ck('gene_hits carries crisp class',
   {g['gene']: g['specificity'] for g in r['gene_hits']}.get('CD59') == 'state_restricted')

r = S.query_disease_state(disease='glaucoma', state='microglia')
ck('combined filter 1 entry',
   r['n_results'] == 1 and r['entries'][0]['entry_id'] == 'GLAUCOMA__microglia_activation')

r = S.query_disease_state(disease='zzz')
ck('unknown disease -> error', 'error' in r and 'available' in r)

# -------------------------------------------------------------------------------------
# 6 loaded artefact: version-pinned expectations
# -------------------------------------------------------------------------------------
LIB = S.STATES_FILE_V2
d = json.load(open(LIB))
ver = str(d.get('version', ''))
short = next((k for k in EXPECT if ver.startswith(k)), None)
ck('version has pinned expectations', short is not None,
   f'{ver} -> {"no EXPECT block, add one" if short is None else short}')
if short is None:
    print('\nFAILED:', fails)
    sys.exit(1)
E = EXPECT[short]

rows = d['disease_states']
ck(f'n_entries == {E["n_entries"]}', len(rows) == E['n_entries'], str(len(rows)))
ck(f'n_diseases == {E["n_diseases"]}',
   len({e['disease'] for e in rows}) == E['n_diseases'],
   str(len({e['disease'] for e in rows})))
n_uniq = len({g['symbol'] for e in rows for g in e['genes']})
ck(f'n_unique_genes == {E["n_unique_genes"]}', n_uniq == E['n_unique_genes'], str(n_uniq))

pool = Counter(g.get('pool') for e in rows for g in e['genes'])
ck('pool distribution matches pin',
   {k: v for k, v in pool.items() if k is not None} == E['pool'], str(dict(pool)))
ck('pool-unlabelled rows match pin', pool.get(None, 0) == E['pool_unlabelled'], str(pool.get(None, 0)))

core = Counter(e['core_status'] for e in rows)
gated = Counter(e['core_status_gene_gated'] for e in rows)
ck('core_status distribution matches pin', dict(core) == E['core'], str(dict(core)))
ck('gene-gated distribution matches pin', dict(gated) == E['gene_gated'], str(dict(gated)))
ck('every entry carries both gradings',
   all('core_status' in e and 'core_status_gene_gated' in e for e in rows))

# v2.10+: when the pin carries coverage_block, the library's own coverage block must
# reconcile to the rows (the inherited v2.7 snapshot failed exactly this).
cb = E.get('coverage_block')
if cb:
    c = d.get('coverage') or {}
    ck('coverage block n_entries == rows', c.get('n_entries') == len(rows),
       f"{c.get('n_entries')} vs {len(rows)}")
    ck('coverage block n_unique_genes == rows', c.get('n_unique_genes') == n_uniq,
       f"{c.get('n_unique_genes')} vs {n_uniq}")
    ck('coverage block disease list == rows',
       sorted(c.get('diseases') or []) == sorted({e['disease'] for e in rows}))

# -------------------------------------------------------------------------------------
# 7 layer accounting must reconcile to the rows in the file
# -------------------------------------------------------------------------------------
n_core = sum(v for k, v in core.items() if k in CORE_STATUSES)
n_pointer_rows = core.get('single_paper_only', 0)
n_none = core.get('none', 0)
ck('row partition: core + pointer + none == n_entries',
   n_core + n_pointer_rows + n_none == len(rows),
   f'{n_core}+{n_pointer_rows}+{n_none} vs {len(rows)}')

if E['pointer_layer']:
    ptr = d.get('pointer_layer') or {}
    pent = ptr.get('entries') or []
    ck(f'pointer_layer.entries == {E["pointer_layer"][0]}', len(pent) == E['pointer_layer'][0],
       str(len(pent)))
    ck(f'pointer_layer.n_gene_rows == {E["pointer_layer"][1]}',
       (ptr.get('counts') or {}).get('n_gene_rows') == E['pointer_layer'][1],
       str((ptr.get('counts') or {}).get('n_gene_rows')))
    # The pointer layer is a CANDIDATE list, not a partition of the library. It must say so.
    ck('pointer_layer declares how many of its entries are already library rows',
       'in_disease_states' in (pent[0] if pent else {}),
       'per-entry flag in_disease_states')
    overlap = sorted({p['entry_id'] for p in pent if p.get('in_disease_states')})
    ck('pointer_layer overlap with library rows is reported, not silently added',
       len(overlap) > 0, f'{len(overlap)} shared entry ids e.g. {overlap[:3]}')
    # No pointer candidate may be counted as load-bearing.
    ck('no pointer candidate carries a load-bearing core_status',
       not any(str(p.get('core_status') or '') in CORE_STATUSES for p in pent))

inf = d.get('inference_layer') or {}
if inf:
    ck('inference layer not counted in tier A',
       inf.get('counted_in_tier_a') is False and inf.get('counted_in_p1_total') is False)
else:
    ck('versions without an inference layer must not advertise one',
       E['pointer_layer'] is None, 'no inference_layer block on a pre-v2.9 file')

# -------------------------------------------------------------------------------------
# 8 coverage block must describe the loaded file, not an inherited snapshot
# -------------------------------------------------------------------------------------
ck('loaded sha == sidecar', hashlib.sha256(open(LIB, 'rb').read()).hexdigest()
   == open(LIB + '.sha256').read().split()[0])

inv = S.inventory_disease_states()
cov = inv.get('coverage') or {}
if d.get('coverage_v29'):
    ck('coverage served is coverage_v29, not the inherited block',
       cov.get('source') == 'coverage_v29', str(cov.get('source')))
    ck('coverage n_entries_core matches pin', cov.get('n_entries_core') == n_core,
       f'{cov.get("n_entries_core")} vs {n_core}')
    ck('coverage n_entries_pointer matches the pointer layer',
       cov.get('n_entries_pointer') == E['pointer_layer'][0], str(cov.get('n_entries_pointer')))
    ck('coverage disease list matches the library',
       len(cov.get('diseases') or []) == E['n_diseases'], str(len(cov.get('diseases') or [])))
    ck('no stale n_entries quoted as current', 'n_entries' not in cov,
       str(cov.get('n_entries')))
    ck('inherited block preserved, not deleted',
       bool(inv.get('coverage_legacy_do_not_quote')))
    ck('coverage_note explains the discrepancy', bool(inv.get('coverage_note')))
else:
    ck('coverage served is the version’s own block', bool(cov))

# -------------------------------------------------------------------------------------
# 9 empty-disease honesty + identity-layer isolation
# -------------------------------------------------------------------------------------
no_core = inv.get('no_core_diseases') or []
ck('no-core disease count is reported', len(no_core) == E['n_diseases'] - len(
    inv.get('diseases_with_core_entries') or {}), f'{len(no_core)}')
if 'MYOPIA' in no_core:
    r = S.query_disease_state(disease='MYOPIA')
    ck('MYOPIA returns NO_CORE_ENTRY, not an empty page', r.get('status') == 'NO_CORE_ENTRY',
       str(r.get('status')))

libsrc = open('mcp_server/server.py').read()
ck('state lib never registered in MARKER_LIBS', 'markers_states' not in libsrc)

q = S.query_disease_state(disease='AMD')
ck('AMD warning present', 'not validation' in str(q.get('warning', '')).lower())
ck('every entry evidence_layer_only',
   all(e.get('evidence_layer_only') for e in q['entries']))
ck('every entry not validated',
   all('not_independently_validated' in str(e.get('validation_status', '')) for e in q['entries']))

print('\nFAILED:', fails if fails else 'none')
sys.exit(1 if fails else 0)