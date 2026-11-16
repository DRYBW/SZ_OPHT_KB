"""Query surface for the EyeKB disease-state layer.

WHAT THIS IS FOR
----------------
Identity libraries answer "what cell is this". This module answers a different question:
"what state is this cell in". Off-the-shelf annotators (CellTypist, scType) cannot answer it at
all because their reference atlases are healthy tissue. That is the whole point of the layer.

WHY IT IS A SEPARATE SURFACE, NOT MORE CLASSES
----------------------------------------------
A state is not a cell type. `macrophage_lipid_laden` is a macrophage in a state; if it were
loaded into the identity marker dict it would compete with `Macrophage` for the same cells and
the plausible-looking outcome would be "this cluster is a different cell type" instead of
"these macrophages are lipid-laden". So this module reads its own file, never touches
`MARKER_LIBS`, and returns results under a separate key that no identity scorer reads.

WHAT EVERY ANSWER CARRIES
-------------------------
  claim          what the evidence supports, under which condition, against which comparator,
                 where it is written down, and what it cannot support
  specificity    disease_specific / disease_enriched / disease_associated, assigned from that
                 claim's own limits -- never from how convincing the panel looks
  applies_to     the parent identity concept(s); a state with no parent cannot be used alone
"""
import json
import os

STATES_FILE = os.environ.get(
    'EYEKB_STATES_FILE',
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'kb', 'markers', 'markers_states_v1_disease.json'))

# v2: disease x state x identity entries mined from the literature corpus, each gene
# carrying the papers that support it. Same never-in-MARKER_LIBS rule as v1.
STATES_FILE_V2 = os.environ.get(
    'EYEKB_STATES_V2_FILE',
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'kb', 'markers', 'markers_states_v2.5_disease.json'))


def _load():
    with open(STATES_FILE) as f:
        return json.load(f)


def _load_v2():
    with open(STATES_FILE_V2) as f:
        return json.load(f)


def _sym(g):
    return str(g).upper().replace('-', '').replace('_', '')


def inventory():
    d = _load()
    return {
        'layer': 'state',
        'layer_role': d.get('layer_role', 'evidence_layer'),
        'layer_role_note': d.get('layer_role_note'),
        'validation': d.get('validation'),
        'version': d.get('version'),
        'schema': d.get('schema'),
        'hard_rule': d.get('hard_rule'),
        'tiers_defined': d.get('tiers_defined'),
        'tier_count': d.get('tier_count'),
        'n_states': d.get('n_states'),
        'n_contamination_flags': d.get('n_flags'),
        'states': [{'state_id': s['state_id'], 'canonical': s['canonical'],
                    'display_cn': s['display_cn'], 'level': s['level'],
                    'n_markers': s['n_markers'], 'applies_to': s['applies_to'],
                    'specificity_tier': s['specificity_tier'],
                    'validation_status': s.get('validation_status'),
                    'evidence_layer_only': s.get('evidence_layer_only')}
                   for s in d.get('states', [])],
        'contamination_flags': [{'flag_id': f['flag_id'], 'canonical': f['canonical'],
                                 'markers': f['markers']}
                                for f in d.get('contamination_flags', [])],
        'gaps_exposed': d.get('gaps_exposed'),
    }


def query_state(state=None, applies_to=None, genes=None, disease=None, tissue=None,
                species=None, tier=None):
    """Query state programs.

    state       : state_id (EYEKBC-0004), canonical name, synonym, or display substring
    applies_to  : identity concept id or canonical name; returns the states that can annotate it
    genes       : gene list; reverse lookup, returns states whose panels contain them
    disease/tissue/species/tier : scope filters (substring, case-insensitive)
    """
    d = _load()
    states = d.get('states', [])

    if applies_to:
        want = str(applies_to).strip().upper()
        states = [s for s in states
                  if any(want == p.upper() for p in s.get('applies_to', []))]

    if tier:
        states = [s for s in states if s.get('specificity_tier') == tier]

    if disease:
        w = str(disease).lower()
        states = [s for s in states if w in str(s['scope'].get('disease', '')).lower()]
    if tissue:
        w = str(tissue).lower()
        states = [s for s in states if w in str(s['scope'].get('tissue', '')).lower()]
    if species:
        w = str(species).lower()
        states = [s for s in states if w in str(s['scope'].get('species', '')).lower()]

    if state:
        w = str(state).strip().lower()
        hit = []
        for s in states:
            names = [s['state_id'].lower(), s['canonical'].lower(),
                     s['display_cn'].lower()] + [x.lower() for x in s.get('synonyms', [])]
            if any(w == n or w in n for n in names):
                hit.append(s)
        states = hit

    gene_hits = None
    if genes:
        if isinstance(genes, str):
            genes = [g for g in genes.replace(',', ' ').split() if g]
        q = {_sym(g) for g in genes}
        gene_hits = []
        for s in states:
            panel = s.get('markers', [])
            mouse = s.get('mouse_symbols', {}) or {}
            lookup = {_sym(g): g for g in panel}
            for h, m in mouse.items():
                lookup.setdefault(_sym(m), h)
            matched = sorted({lookup[g] for g in q if g in lookup})
            if matched:
                gene_hits.append({'state_id': s['state_id'], 'canonical': s['canonical'],
                                  'matched_genes': matched,
                                  'n_panel': len(panel),
                                  'applies_to': s.get('applies_to'),
                                  'specificity_tier': s.get('specificity_tier')})
        gene_hits.sort(key=lambda x: -len(x['matched_genes']))

    out = {
        'layer': 'state',
        'layer_role': d.get('layer_role', 'evidence_layer'),
        'version': d.get('version'),
        'validation_status': (d.get('validation') or {}).get('status'),
        'warning': ('state annotation only. A state annotates a parent identity and is never a '
                    'cell-type call; these results must not enter any identity score, ranking or '
                    'label decision. This layer is an EVIDENCE layer: as of 2026-11-16 no state '
                    'program in it is validated as a disease discriminator on any cohort '
                    '(drsc: 4 DR vs 6 nonDM donors, p floor 0.0095, ambient drives the score). '
                    'Do not present it as "disease-specific" or as a disease classifier.'),
        'not_a_standalone_identity': True,
        'n_results': len(states),
        'states': states,
    }
    if gene_hits is not None:
        out['gene_hits'] = gene_hits
    return out


DISEASE_ALIASES = {
    'amd': 'AMD', 'namd': 'AMD', 'age-related macular degeneration': 'AMD',
    'geographic atrophy': 'AMD', 'ga': 'AMD',
    'dr': 'DR_PDR', 'pdr': 'DR_PDR', 'diabetic retinopathy': 'DR_PDR', 'npdr': 'DR_PDR',
    'dme': 'DR_PDR',
    'glaucoma': 'GLAUCOMA', 'poag': 'GLAUCOMA',
    'uveitis': 'UVEITIS',
    'pvr': 'PVR', 'proliferative vitreoretinopathy': 'PVR',
    'erm': 'ERM', 'epiretinal membrane': 'ERM',
    'rd': 'RD', 'rrd': 'RD', 'retinal detachment': 'RD',
    'macular hole': 'MACULAR_HOLE', 'mh': 'MACULAR_HOLE',
    'cataract': 'CATARACT',
    'rop': 'ROP', 'retinopathy of prematurity': 'ROP',
    'keratoconus': 'KERATOCONUS', 'kc': 'KERATOCONUS',
}

STATE_ALIASES = {
    'microglia': 'microglia_activation', 'microglial': 'microglia_activation',
    'microglia_activation': 'microglia_activation', '炎症': 'microglia_activation',
    'gliosis': 'muller_gliosis', 'muller': 'muller_gliosis', 'müller': 'muller_gliosis',
    'muller_gliosis': 'muller_gliosis', '胶质增生': 'muller_gliosis',
    'emt': 'rpe_mesenchymal', 'rpe_emt': 'rpe_mesenchymal', '间质化': 'rpe_mesenchymal',
    'rpe_mesenchymal': 'rpe_mesenchymal',
    'endo': 'endothelial_activation', 'endothelial': 'endothelial_activation',
    'endothelial_activation': 'endothelial_activation', '内皮': 'endothelial_activation',
    'fibrosis': 'myofibroblast', 'myofibroblast': 'myofibroblast', '纤维化': 'myofibroblast',
    'pericyte': 'pericyte_change', 'pericyte_change': 'pericyte_change', '周细胞': 'pericyte_change',
    'astrocyte': 'astrocyte_reactivity', 'astrocyte_reactivity': 'astrocyte_reactivity',
    'tcell': 'tcell_activation', 't cell': 'tcell_activation', 'tcell_activation': 'tcell_activation',
    'macrophage': 'macrophage_polarization', 'macrophage_polarization': 'macrophage_polarization',
    'complement': 'complement_activation', 'complement_activation': 'complement_activation',
    '补体': 'complement_activation',
    'senescence': 'senescence', 'senescent': 'senescence', '衰老': 'senescence',
    'hypoxia': 'hypoxia_response', 'hypoxia_response': 'hypoxia_response', '缺氧': 'hypoxia_response',
    'er stress': 'epithelial_stress', 'upr': 'epithelial_stress',
    'epithelial_stress': 'epithelial_stress', '应激': 'epithelial_stress',
}


# Chinese disease names: derived from the library's own disease_cn field (auto-updates when
# entries are added) plus a small table of common alternative Chinese/English spellings.
# Deriving from data avoids a second hand-kept list drifting away from the library.
DISEASE_CN_ALT = {
    'AMD': ['年龄相关性黄斑变性', '老年性黄斑变性', '黄斑变性', '干性amd', '湿性amd'],
    'DR_PDR': ['糖尿病视网膜病变', '糖尿病性视网膜病变', '增殖性糖尿病视网膜病变', '糖网'],
    'GLAUCOMA': ['青光眼', '开角型青光眼'],
    'UVEITIS': ['葡萄膜炎'],
    'PVR': ['增殖性玻璃体视网膜病变', '增生性玻璃体视网膜病变'],
    'ERM': ['视网膜前膜', '黄斑前膜'],
    'RD': ['视网膜脱离', '孔源性视网膜脱离'],
    'MACULAR_HOLE': ['黄斑裂孔'],
    'CATARACT': ['白内障'],
    'ROP': ['早产儿视网膜病变'],
    'KERATOCONUS': ['圆锥角膜'],
}


def _disease_cn_aliases():
    m = {}
    try:
        for e in _load_v2().get('disease_states', []):
            cn = str(e.get('disease_cn') or '').strip()
            if cn:
                m[cn.lower()] = e['disease']
    except Exception:
        pass
    for canon, names in DISEASE_CN_ALT.items():
        for n in names:
            m.setdefault(n.lower(), canon)
    return m


def _resolve_disease(v):
    s = str(v).strip()
    if s.upper() in {e['disease'] for e in _load_v2().get('disease_states', [])}:
        return s.upper()
    hit = DISEASE_ALIASES.get(s.lower())
    if hit:
        return hit
    return _disease_cn_aliases().get(s.lower())


def _resolve_state(v):
    s = str(v).strip()
    key = s.lower()
    return STATE_ALIASES.get(key, s if s.count('_') else None)


def inventory_disease_states():
    """Coverage of the mined disease-state library: entries, genes, provenance, limits."""
    d = _load_v2()
    return {
        'layer': 'state',
        'library': os.path.basename(STATES_FILE_V2)[:-5],
        'version': d.get('version'),
        'schema': d.get('schema'),
        'layer_role': d.get('layer_role'),
        'layer_role_note': d.get('layer_role_note'),
        'hard_rule': d.get('hard_rule'),
        'evidence_tiers': d.get('evidence_tiers'),
        'specificity_classes': d.get('specificity_classes'),
        'coverage': d.get('coverage'),
        'provenance': d.get('provenance'),
        'validation': d.get('validation'),
        'n_contamination_flags': len(d.get('contamination_flags', [])),
        'specificity_method': d.get('specificity_method'),
        'core_status_counts': {v: sum(1 for e in d.get('disease_states', [])
                                      if e.get('core_status') == v)
                               for v in ('enriched', 'enriched_cautioned',
                                         'enriched_needs_review', 'tier_a_only', 'none')},
        'core_status_legend': {
            'enriched': 'has >=1 tier-A gene whose support passes the enrichment test (q<0.05)',
            'enriched_cautioned': 'the only passing gene is a symbol the library marks as ambiguous',
            'enriched_needs_review': 'the only passing gene is a mutation-listing gene; do not use it',
            'tier_a_only': 'tier-A genes exist but none passes the enrichment test',
            'none': 'no tier-A gene at all - treat as a weak entry',
        },
        'pool_note': ('core_status is graded on the faithful eligible pool (every paper naming '
                      'disease + state + parent identity counts, whether or not it names a '
                      'gene). core_status_counts_gene_gated repeats the grading on the older '
                      'pool that also required a named gene, so the two are never separated.'),
        'core_status_counts_gene_gated': {v: sum(1 for e in d.get('disease_states', [])
                                                 if e.get('core_status_gene_gated') == v)
                                          for v in ('enriched', 'enriched_cautioned',
                                                    'enriched_needs_review', 'tier_a_only',
                                                    'none')},
    }


def query_disease_state(disease=None, state=None, identity=None, genes=None,
                        tier=None, specificity=None, limit=10):
    """Query the mined disease-state marker library.

    disease      : AMD / DR_PDR / GLAUCOMA / UVEITIS / PVR / ERM / RD / MACULAR_HOLE /
                   CATARACT / ROP / KERATOCONUS, or an alias (nAMD, PDR, EMT is a state, ...)
    state        : state_program, or alias (microglia, gliosis, EMT, fibrosis, complement,
                   hypoxia, senescence, 炎症, 纤维化 ...)
    identity     : parent identity filter (RPE, MG, Micro, Endo, Fibroblast, Pericyte, ...)
    genes        : gene symbols; reverse lookup -> which disease-state entries use them
    tier         : 'A' or 'B' minimum evidence tier
    specificity  : state_restricted / state_shared / pan_disease_generic
    limit        : max entries returned (default 10)

    Every answer carries evidence type and the standing warning: literature curation is not
    validation. This library never assigns identity and is never read by the identity scorer.
    """
    d = _load_v2()
    entries = d.get('disease_states', [])
    gi = d.get('gene_index', {})
    want_dis = _resolve_disease(disease) if disease else None
    want_state = _resolve_state(state) if state else None

    if disease and not want_dis:
        return {'error': f'unknown disease {disease!r}',
                'available': sorted({e['disease'] for e in entries}),
                'aliases': sorted(DISEASE_ALIASES)}

    sel = entries
    if want_dis:
        sel = [e for e in sel if e['disease'] == want_dis]
    if want_state:
        sel = [e for e in sel if e['state_program'] == want_state]
    if identity:
        w = str(identity).strip().upper()
        sel = [e for e in sel
               if any(w == str(p).upper() for p in e.get('parent_identities', []))]

    if tier:
        want = str(tier).upper()
        sel = [e for e in sel if any(g['tier'] == want for g in e['genes'])]

    if specificity:
        w = str(specificity).strip().lower()
        sel = [e for e in sel if any(g['specificity'] == w for g in e['genes'])]
        sel = [dict(e, genes=[g for g in e['genes'] if g['specificity'] == w]) for e in sel]

    gene_hits = None
    if genes:
        if isinstance(genes, str):
            genes = [g for g in genes.replace(',', ' ').split() if g]
        q = [_sym(g) for g in genes]
        gene_hits = []
        for sym in q:
            rec = gi.get(sym)
            if not rec:
                continue
            by_entry = {e['entry_id']: e for e in entries}
            gene_hits.append({
                'gene': sym,
                'specificity': rec['specificity'],
                'best_tier': rec['best_tier'],
                'n_entries': rec['n_entries'],
                'diseases': rec['diseases'],
                'states': rec['states'],
                'hits': [{'entry_id': eid, 'disease': by_entry[eid]['disease'],
                          'state': by_entry[eid]['state_program'],
                          'papers': next((g['supporting_papers'] for g in by_entry[eid]['genes']
                                          if g['symbol'] == sym), None)}
                         for eid in rec['entries'] if eid in by_entry],
            })
        gene_hits.sort(key=lambda x: (x['specificity'] != 'state_restricted', -x['n_entries']))
        # genes-mode is a reverse lookup: unless the caller also filtered by disease/state/
        # identity, report only the entries that actually contain the queried genes.
        # Returning the whole library here made "genes=GPX4" look like 34 hits.
        if not (want_dis or want_state or identity):
            hit_ids = {h['entry_id'] for gh in gene_hits for h in gh['hits']}
            sel = [e for e in entries if e['entry_id'] in hit_ids]

    out = {
        'layer': 'state',
        'library': os.path.basename(STATES_FILE_V2)[:-5],
        'version': d.get('version'),
        'layer_role': d.get('layer_role'),
        'evidence_type': 'literature_curated_not_independently_validated',
        'resolved': {'disease': want_dis, 'state': want_state},
        'entries_scope': ('gene_hits' if (genes and not (want_dis or want_state or identity))
                          else 'disease_state_filter'),
        'n_results': len(sel),
        'entries': sel[:int(limit)],
    }
    if gene_hits is not None:
        out['gene_hits'] = gene_hits
    # A bare call is the "what is in this library" question: answer it with coverage and the
    # provenance the artifact actually carries, so a caller never has to open the JSON.
    if not (disease or state or identity or genes or tier or specificity):
        out['coverage'] = d.get('coverage')
        out['corpus'] = {'version': d.get('provenance', {}).get('corpus_version'),
                         'path': d.get('provenance', {}).get('corpus')}
        out['revisions'] = d.get('revisions', [])
        out['states_defined_here'] = [
            {'state_program': sp, 'entries': n} for sp, n in
            sorted({e['state_program']: sum(1 for x in entries if x['state_program'] == e['state_program'])
                    for e in entries}.items())]
        out['core_status_legend'] = {
            'enriched': 'has >=1 tier-A gene whose support passes the enrichment test (q<0.05)',
            'enriched_cautioned': 'the only passing gene is a symbol the library marks as ambiguous',
            'enriched_needs_review': 'the only passing gene is a mutation-listing gene; do not use it',
            'tier_a_only': 'tier-A genes exist but none passes the enrichment test',
            'none': 'no tier-A gene at all - treat as a weak entry',
        }
        out['core_status_counts'] = {v: sum(1 for e in entries if e.get('core_status') == v)
                                     for v in ('enriched', 'enriched_cautioned',
                                               'enriched_needs_review', 'tier_a_only', 'none')}
        out['core_status_counts_gene_gated'] = {
            v: sum(1 for e in entries if e.get('core_status_gene_gated') == v)
            for v in ('enriched', 'enriched_cautioned', 'enriched_needs_review',
                      'tier_a_only', 'none')}
        out['pool_note'] = ('core_status uses the faithful eligible pool; '
                            'core_status_gene_gated repeats the grading on the older pool that '
                            'also required a named gene. A gene whose support moves between the '
                            'two is labelled gated_only and excluded from core_genes_enriched.')
    out['warning'] = (
        'Literature curation, not validation. Each gene carries the papers that support it, '
        'but the panels were NOT shown to discriminate disease states in any independent '
        'cohort (own test: three cohorts, all failed or untestable). Genes labelled '
        'pan_disease_generic (TNF, C3, NLRP3 ...) are shared across many entries and cannot '
        'be used to claim disease specificity. Never present these entries as a disease '
        'classifier, and never merge them into the identity panel scorer.')
    return out


if __name__ == '__main__':
    import sys
    inv = inventory()
    print(f"state layer {inv['version']}  states={inv['n_states']} "
          f"flags={inv['n_contamination_flags']}")
    print("tiers:", inv['tier_count'])
    for s in inv['states']:
        print(f"  {s['state_id']}  {s['canonical']:<32} n={s['n_markers']:<3} "
              f"{s['specificity_tier']:<20} {s['applies_to'] or 'NO PARENT'}")
    if len(sys.argv) > 1:
        print()
        print(json.dumps(query_state(genes=sys.argv[1:]), ensure_ascii=False, indent=1)[:2500])