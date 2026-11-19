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
#
# DEFAULT POINTER (2026-11-20, card t_e64c61ca): v2.7 -> v2.9. Read the file actually
# loaded through _v2_pointer(), which reports file, version and sha256.
# ROLLBACK IS UNCHANGED AND DELIBERATE: set EYEKB_STATES_V2_FILE to any other version, e.g.
#     EYEKB_STATES_V2_FILE=.../kb/markers/markers_states_v2.7_disease.json
# and the whole module (inventory + queries + two-layer annotation) reads that file instead.
# No code edit is needed to roll back, and no version is ever deleted.
STATES_FILE_V2 = os.environ.get(
    'EYEKB_STATES_V2_FILE',
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 '..', 'kb', 'markers', 'markers_states_v2.9_disease.json'))

# Rollback default (self-description only, changes no behaviour): v2.7 = 34 entries / 9 diseases / 244 genes
STATES_V2_ROLLBACK_HINT = {
    'env_var': 'EYEKB_STATES_V2_FILE',
    'previous_default': 'markers_states_v2.7_disease.json',
    'previous_default_version': 'v2.7-disease-states-20261118',
}


def _load():
    with open(STATES_FILE) as f:
        return json.load(f)


def _load_v2():
    with open(STATES_FILE_V2) as f:
        return json.load(f)


# =====================================================================================
# v2.9 production wiring — three layers, never summed (2026-11-20, card t_e64c61ca)
# -------------------------------------------------------------------------------------
# WHY THIS SECTION EXISTS
#   The v2.9 library carries three kinds of rows and the whole point of shipping them is
#   that they stay distinguishable at the query surface:
#       load_bearing  core_status in {enriched, enriched_cautioned, enriched_needs_review,
#                                    tier_a_only}          -> may carry a state call
#       pointer_layer single-paper pointers                  -> may NOT carry a state call
#       inference_layer paper-level identity inference       -> may NOT carry a state call
#   Any "total entries" number that adds them is wrong. The three counts are reported
#   separately and LAYER_ACCOUNTING_RULE is attached anywhere a count is returned.
# =====================================================================================
CORE_STATUSES = ('enriched', 'enriched_cautioned', 'enriched_needs_review', 'tier_a_only')
POINTER_STATUSES = ('single_paper_only',)

LAYER_ACCOUNTING_RULE = (
    'Three numbers, never one: load-bearing entries / single-paper pointer entries / '
    'inference-layer genes. Do not add them into a "total entry count" — the library '
    'forbids it (coverage_v29.no_total_column = true).')

LOAD_BEARING_WARNING = (
    'Load-bearing means "passed the enrichment test inside this library", not "validated '
    'in an independent cohort". evidence_type stays '
    'literature_curated_not_independently_validated for every row.')

POINTER_LAYER_WARNING = (
    'Single-paper pointer: one primary paper, NOT independently replicated. Quote it only '
    'as a pointer with that wording. It is not a state marker, not a direction claim, '
    'never load-bearing, never input to the identity scorer.')

INFERENCE_LAYER_WARNING = (
    'Inference layer: two independent papers report the gene, but the cell identity comes '
    'from paper-level binding / unique-identity inference rather than an in-sentence naming. '
    'Not tier A, not mergeable with the pointer layer, never load-bearing.')


COVERAGE_CONTRADICTION_NOTE = (
    'This library file carries a legacy "coverage" block inherited verbatim from an earlier '
    'build (it still says 34 entries over 9 diseases / 243 genes). Once coverage_v29 exists it '
    'is the authoritative description of what this file actually holds, and the legacy block is '
    'surfaced only as coverage_legacy_do_not_quote so that no caller can mistake it for the '
    'current counts. The 2026-11-20 fix exists because the two blocks were returned side by '
    'side and contradicted each other in the same response.')


def coverage_block(d):
    """Coverage as the loaded file actually is, never a stale inherited block.

    v2.9 files carry both `coverage` (inherited, stale) and `coverage_v29` (authoritative).
    Older files carry only `coverage`, which is then authoritative by definition.
    """
    legacy = d.get('coverage')
    v29 = d.get('coverage_v29')
    if not v29:
        return legacy
    entries = d.get('disease_states') or []
    block = dict(v29)
    block['source'] = 'coverage_v29'
    block['load_bearing_entry_count'] = sum(
        1 for e in entries if str(e.get('core_status') or '') in CORE_STATUSES)
    block['n_entries_total_fence'] = (
        'Deliberately absent. Load-bearing / pointer / inference counts are reported on '
        'separate keys and must never be added into a single "total entries".')
    if legacy is not None:
        block['legacy_block_present'] = True
    return block


def _v2_pointer():
    """What is actually loaded right now (file / version / sha256). Never guess."""
    import hashlib
    h = hashlib.sha256()
    with open(STATES_FILE_V2, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    d = _load_v2()
    return {
        'file': os.path.basename(STATES_FILE_V2),
        'path': os.path.abspath(STATES_FILE_V2),
        'version': d.get('version'),
        'sha256': h.hexdigest(),
        'env_override': os.environ.get('EYEKB_STATES_V2_FILE'),
        'rollback': STATES_V2_ROLLBACK_HINT,
    }


def _entry_tier(entry):
    """core -> may carry a state call; pointer -> single-paper pointer; none -> nothing."""
    cs = str(entry.get('core_status') or '')
    if cs in CORE_STATUSES:
        return 'core'
    if cs in POINTER_STATUSES:
        return 'pointer'
    return 'none'


def _core_entries(d):
    return [e for e in (d.get('disease_states') or []) if _entry_tier(e) == 'core']


def diseases_with_core_entries(d):
    n = {}
    for e in _core_entries(d):
        n[e.get('disease')] = n.get(e.get('disease'), 0) + 1
    return n


def _pointer_layer_summary(d):
    pl = d.get('pointer_layer') or {}
    entries = pl.get('entries') or []
    counts = pl.get('counts') or {}
    return {
        'what_this_is': pl.get('what_this_is'),
        'evidence_tier_definition': pl.get('evidence_tier_definition'),
        'usage_warning': pl.get('usage_warning') or POINTER_LAYER_WARNING,
        'load_bearing': False,
        'counted_as_load_bearing': False,
        'n_entries': counts.get('n_entries', len(entries)),
        'n_gene_rows': counts.get('n_gene_rows'),
        'n_gene_rows_peer_reviewed': counts.get('n_gene_rows_peer_reviewed'),
        'n_gene_rows_preprint_only': counts.get('n_gene_rows_preprint_only'),
        'n_unique_genes': counts.get('n_unique_genes'),
        'n_diseases_named': counts.get('n_diseases_named'),
        'counts_full': counts or None,
        'entries': [{
            'entry_id': e.get('entry_id'),
            'disease': e.get('disease'),
            'state_program': e.get('state_program'),
            'parent_identity': e.get('parent_identity'),
            'evidence_tier': e.get('evidence_tier'),
            'n_genes': e.get('n_genes'),
            'not_independently_validated': True,
            'load_bearing': False,
        } for e in entries],
    }


def _inference_layer_summary(d):
    il = d.get('inference_layer') or {}
    genes = il.get('genes') or []
    return {
        'what_this_is': il.get('what_this_is'),
        'why_not_tier_a': il.get('why_not_tier_a'),
        'usage_warning': il.get('usage_warning') or INFERENCE_LAYER_WARNING,
        'n_genes': il.get('n_genes', len(genes)),
        'counted_in_tier_a': False,
        'counted_in_p1_total': False,
        'cautioned_genes': il.get('cautioned_genes') or [],
        'genes': [{
            'symbol': g.get('symbol'),
            'disease': g.get('disease'),
            'state_program': g.get('state_program'),
            'parent_identity': g.get('parent_identity'),
            'n_independent_papers': g.get('n_independent_papers'),
            'pmids': g.get('pmids') or ([g.get('p1_pmid')] if g.get('p1_pmid') else []),
            'not_tier_a_reason': g.get('not_tier_a_reason'),
            'not_independently_validated': True,
            'load_bearing': False,
        } for g in genes],
    }


def no_core_diseases(d):
    """Diseases the library speaks about but has no load-bearing entry for.

    Denominator = the library's own registered disease list (coverage_v29.diseases when
    present, else the disease_states vocabulary). Names that exist only in the pointer
    layer and were never registered (DME / MH / CORNEOVASC) are reported separately in
    pointer_layer_only_outside_library — they are not counted as covered diseases either.
    """
    dsv = d.get('disease_states') or []
    registered = list((d.get('coverage_v29') or {}).get('diseases') or
                      sorted({e.get('disease') for e in dsv if e.get('disease')}))
    with_core = set(diseases_with_core_entries(d))
    return sorted(set(registered) - with_core)


def pointer_layer_only_outside_library(d):
    """Pointer-layer disease names that are not part of the registered disease list."""
    dsv = d.get('disease_states') or []
    registered = set((d.get('coverage_v29') or {}).get('diseases') or
                     {e.get('disease') for e in dsv if e.get('disease')})
    named = {e.get('disease') for e in
             ((d.get('pointer_layer') or {}).get('entries') or []) if e.get('disease')}
    return sorted(named - registered)


# ---------------------------------------------------------------- parent identity (state side only)
# Frozen mapping: library-side parent-identity string -> canonical concept. State layer only, never enters identity decisions.
PARENT_CONCEPTS = {
    'RPE': {'literal': ['RPE'],
            'synonym': ['RETINAL PIGMENT EPITHELIUM', 'RPE CELL', 'RPECELL']},
    'Micro': {'literal': ['Micro'],
              'synonym': ['MICROGLIA', 'MICROGLIAL CELL']},
    'MG': {'literal': ['MG'],
           'synonym': ['MULLER', 'MULLER GLIA', 'MULLERGLIA', 'MULLER CELL',
                       'MÜLLER', 'MUELLER']},
    'Endo': {'literal': ['Endo'],
             'synonym': ['ENDOTHELIAL', 'ENDOTHELIUM', 'ENDOTHELIAL CELL', 'ENDO_PATHO',
                         'VASCULAR ENDOTHELIUM']},
    'Choriocapillaris': {'literal': ['Choriocapillaris'],
                         'synonym': ['CHORIOCAPILLARY', 'CHORIOCAPILLARY ENDOTHELIUM']},
    'CiliaryEpithelial': {'literal': ['CiliaryEpithelial', 'ciliary_epithelium'],
                          'synonym': ['CILIARY EPITHELIUM', 'CILIARY EPITHELIAL CELL',
                                      'CILIARY BODY EPITHELIUM',
                                      'NON-PIGMENTED CILIARY EPITHELIAL CELL',
                                      'PIGMENTED CILIARY EPITHELIAL CELL']},
    'LensEpithelial': {'literal': ['LensEpithelial', 'lens_epithelium'],
                       'synonym': ['LENS EPITHELIUM', 'LENS EPITHELIAL CELL', 'LEC']},
    'CornealEpithelial': {'literal': ['CornealEpithelial', 'corneal_epithelium'],
                          'synonym': ['CORNEAL EPITHELIUM', 'CORNEAL EPITHELIAL CELL']},
    'CornealEndothelial': {'literal': ['CornealEndothelial', 'corneal_endothelium'],
                           'synonym': ['CORNEAL ENDOTHELIUM', 'CORNEAL ENDOTHELIAL CELL']},
    'Fibroblast': {'literal': ['Fibroblast'],
                   'synonym': ['FIBROBLASTS', 'STROMAL FIBROBLAST']},
    'Pericyte': {'literal': ['Pericyte'], 'synonym': ['PERICYTES']},
    'Astro': {'literal': ['Astro'], 'synonym': ['ASTROCYTE', 'ASTROCYTES']},
    'Macrophage': {'literal': ['Macrophage'],
                   'synonym': ['MAC_TISSUE', 'MAC_DAM_LAM', 'MACROPHAGES']},
    'T cell': {'literal': ['T cell'], 'synonym': ['TCELL', 'T-CELL', 'T CELLS']},
    'B cell': {'literal': ['B cell'], 'synonym': ['BCELL', 'B-CELL', 'B CELLS']},
}
_PARENT_LOOKUP = {}
for _p, _v in PARENT_CONCEPTS.items():
    for _x in _v['literal']:
        _PARENT_LOOKUP[str(_x).upper().replace(' ', '').replace('_', '')] = (_p, 'literal')
for _p, _v in PARENT_CONCEPTS.items():
    for _x in _v['synonym']:
        _PARENT_LOOKUP.setdefault(str(_x).upper().replace(' ', '').replace('_', ''),
                                  (_p, 'synonym'))


def _parent_key(s):
    return str(s or '').upper().replace(' ', '').replace('_', '').replace('-', '')


def resolve_parent_identity(identity):
    """Identity name -> (parent concept, match grade). Frozen table only, no fuzzy match."""
    if not identity:
        return None
    tok = str(identity).split('::')[-1]
    hit = _PARENT_LOOKUP.get(_parent_key(tok))
    if hit:
        return hit
    # exact canonical concept name (library side vocabulary, e.g. 'lens_epithelium')
    for p in PARENT_CONCEPTS:
        if _parent_key(p) == _parent_key(tok):
            return (p, 'literal')
    return None


def parent_canonical(raw_parent):
    """Library-side parent string -> canonical concept (two passes; literal+synonym first)."""
    k = _parent_key(raw_parent)
    for p, v in PARENT_CONCEPTS.items():
        if _parent_key(p) == k:
            return p
        for x in v['literal'] + v['synonym']:
            if _parent_key(x) == k:
                return p
    return raw_parent


# ---------------------------------------------------------------- state-layer records
def _entry_pmids(entry):
    s = set()
    for g in (entry.get('genes') or []):
        for p in (g.get('pmids') or ([g.get('pmid')] if g.get('pmid') else [])):
            if p:
                s.add(str(p))
    return sorted(s)


_ORTHOLOG_CACHE = {}
_ORTHOLOG_MARKERS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 '..', 'kb', 'markers', 'ortholog_human_mouse_v1.tsv')


def _ortholog_mouse_to_human():
    """mouse_symbol -> tuple(human symbols), from the MGI-derived ortholog table.

    Fail-open: if the table is missing or unreadable, return {} and every caller
    behaves exactly as if the bridge did not exist. This is a resolution aid,
    never a dependency.
    """
    if 'map' in _ORTHOLOG_CACHE:
        return _ORTHOLOG_CACHE['map']
    m = {}
    path = _ORTHOLOG_CACHE.get('path') or _ORTHOLOG_MARKERS
    try:
        with open(path, 'r', encoding='utf-8') as f:
            header = f.readline().rstrip('\n').split('\t')
            try:
                hi, mi = header.index('human_symbol'), header.index('mouse_symbol')
            except ValueError:
                hi, mi = 0, 1
            for line in f:
                p = line.rstrip('\n').split('\t')
                if len(p) <= max(hi, mi):
                    continue
                h, mo = p[hi].strip(), p[mi].strip()
                if not h or not mo:
                    continue
                m.setdefault(mo, []).append(h)
                m.setdefault(mo.lower(), []).append(h)
    except Exception:
        m = {}
    _ORTHOLOG_CACHE['map'] = {k: tuple(dict.fromkeys(v)) for k, v in m.items()}
    return _ORTHOLOG_CACHE['map']


def _is_mouse_input(species):
    s = str(species or '').strip().lower()
    if not s:
        return False
    return ('mouse' in s) or s in ('mm', 'mmusculus', 'mus', 'mus musculus') \
        or s.startswith('mm') or 'musculus' in s


def _expand_mouse_state_genes(genes):
    """Resolve mouse-side symbols to their human counterparts for panel matching.

    Why this exists: panel genes are human HGNC symbols. The previous behaviour was a
    bare case-insensitive comparison, which is right for one-to-one orthologs and
    silently WRONG for the ones where the capitalised form belongs to a different gene.
    21 human symbols collide this way. Both directions of the same trap, for example:
      * human GBP4 -> mouse Gbp3 / Gbp7 (NOT mouse Gbp4)
      * mouse Gbp4 -> human GBP6         (NOT human GBP4)
    No error is raised in the collision case -- the caller just gets a plausible number
    for the wrong gene, which is worse than a missing value.

    Returns (resolved_genes, stats). Unresolvable symbols are passed through unchanged
    so nothing silently disappears.
    """
    om = _ortholog_mouse_to_human()
    out, bridged, unchanged, ambiguous = [], [], [], []
    for g in (genes or []):
        gs = str(g).strip()
        if not gs:
            continue
        hit = om.get(gs) or om.get(gs.lower())
        if hit:
            out.extend(hit)
            (ambiguous if len(hit) > 1 else bridged).append(gs)
        else:
            out.append(gs)
            unchanged.append(gs)
    seen, dedup = set(), []
    for g in out:
        u = g.upper()
        if u not in seen:
            seen.add(u)
            dedup.append(g)
    stats = {
        'bridge': 'MGI_HOM_MouseHumanSequence (ortholog_human_mouse_v1)',
        'applied': bool(genes),
        'genes_in': len([g for g in (genes or []) if str(g).strip()]),
        'genes_out': len(dedup),
        'resolved_one_to_one': len(bridged),
        'resolved_one_to_many': len(ambiguous),
        'passed_through_unresolved': len(unchanged),
    }
    return dedup, stats


def _gene_rows(entry, query_genes=None, cap=40):
    qg = {str(g).upper() for g in (query_genes or [])}
    rows = []
    for g in (entry.get('genes') or [])[:cap]:
        en = g.get('enrichment') or {}
        rows.append({
            'symbol': g.get('symbol'),
            'tier': g.get('tier'),
            'supporting_papers': g.get('supporting_papers'),
            'specificity': g.get('specificity'),
            'pmids': [str(x) for x in (g.get('pmids') or
                                       ([g.get('pmid')] if g.get('pmid') else [])) if x],
            'enrichment_q': en.get('q'),
            'in_query': str(g.get('symbol', '')).upper() in qg,
        })
    return rows


_SPEC_ANN_CACHE = {}


def _specificity_annotations():
    """Measured identity-specificity register (read-only; returns None when absent and never affects the main path).

    The register records what was measured on one particular dataset, not whether a panel is
    fit for purpose or not.
    If it cannot be read it is treated as absent and no error is raised -- it is a disclosure
    artefact, not a dependency.
    """
    if 'data' in _SPEC_ANN_CACHE:
        return _SPEC_ANN_CACHE['data']
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     'kb', 'states', 'PANEL_SPECIFICITY_ANNOTATIONS_v1.json')
    try:
        with open(p) as f:
            _SPEC_ANN_CACHE['data'] = json.load(f)
    except (OSError, ValueError):
        _SPEC_ANN_CACHE['data'] = None
    return _SPEC_ANN_CACHE['data']


def _specificity_evidence(entry_id):
    ann = _specificity_annotations()
    if not ann:
        return None
    rec = (ann.get('entries') or {}).get(entry_id)
    if not rec:
        return None
    out = dict(rec)
    out['register'] = 'PANEL_SPECIFICITY_ANNOTATIONS_v1'
    out['does_not_judge_panel_validity'] = True
    return out


def _core_annotation(entry, parent_hit, query_genes=None):
    raw_parents = entry.get('parent_identities') or []
    matched = [rp for rp in raw_parents
               if parent_hit and parent_canonical(rp) == parent_hit[0]]
    rec = {
        'disease': entry.get('disease'),
        'disease_cn': entry.get('disease_cn'),
        'state_program': entry.get('state_program'),
        'state_cn': entry.get('state_cn'),
        'parent_identity': '; '.join(matched) if matched else None,
        'parent_identity_declared_all': raw_parents,
        'parent_identity_canonical': parent_hit[0] if parent_hit else None,
        'parent_match': parent_hit[1] if parent_hit else None,
        'evidence_tier': 'core',
        'core_status': entry.get('core_status'),
        'n_supporting_papers': entry.get('n_supporting_papers'),
        'n_tier_a_genes': entry.get('n_tier_a'),
        'n_genes': entry.get('n_genes'),
        'pmids': _entry_pmids(entry),
        'not_independently_validated': True,
        'validation_status': entry.get('validation_status'),
        'usage_warning': entry.get('usage') or '',
        'source_entry_id': entry.get('entry_id'),
        'source_layer': 'disease_states',
        'load_bearing': True,
        'genes': _gene_rows(entry, query_genes),
    }
    # Summary counts (added 2026-11-21): a caller should not have to count a run of booleans
    # to answer "how many panel genes were detected in this cluster". The cap of 40 means long
    # panels list only the first 40, hence the separate capped flag.
    _rows = rec['genes']
    rec['n_genes_listed'] = len(_rows)
    rec['n_genes_in_query'] = sum(1 for g in _rows if g.get('in_query'))
    rec['gene_list_capped'] = bool((entry.get('n_genes') or len(_rows)) > len(_rows))
    # Measured identity specificity (added 2026-11-21, disclosure only): how well this panel
    # separated its declared identity on a real dataset. It records readings and never judges a
    # panel in or out; entries with no measurement are None, never guessed.
    rec['specificity_evidence'] = _specificity_evidence(entry.get('entry_id'))
    rec['pmid_count'] = len(rec['pmids'])
    return rec


def _pointer_record(entry, source_layer):
    genes = entry.get('genes') or []
    pm = set()
    for g in genes:
        for p in (g.get('pmids') or ([g.get('pmid')] if g.get('pmid') else [])):
            if p:
                pm.add(str(p))
    return {
        'disease': entry.get('disease'),
        'state_program': entry.get('state_program'),
        'parent_identity': entry.get('parent_identity') or
                           '; '.join(entry.get('parent_identities') or []),
        'evidence_tier': entry.get('evidence_tier') or 'single_paper_pointer',
        'core_status': entry.get('core_status'),
        'n_genes': len(genes),
        'pmids': sorted(pm),
        'not_independently_validated': True,
        'usage_warning': entry.get('usage_warning') or POINTER_LAYER_WARNING,
        'source_entry_id': entry.get('entry_id') or entry.get('candidate_id'),
        'source_layer': source_layer,
        'load_bearing': False,
    }


def _inference_records(d, disease, parent_set):
    raw = d.get('inference_layer') or {}
    rows = []
    for g in (raw.get('genes') or []):
        if disease and g.get('disease') != disease:
            continue
        if parent_set and parent_canonical(g.get('parent_identity')) not in parent_set:
            continue
        rows.append({
            'disease': g.get('disease'),
            'state_program': g.get('state_program'),
            'symbol': g.get('symbol'),
            'parent_identity': g.get('parent_identity'),
            'parent_identity_canonical': parent_canonical(g.get('parent_identity')),
            'evidence_tier': g.get('evidence_tier') or 'inference',
            'n_independent_papers': g.get('n_independent_papers'),
            'pmids': [str(x) for x in (g.get('pmids') or []) if x],
            'not_tier_a_reason': g.get('not_tier_a_reason'),
            'not_independently_validated': True,
            'usage_warning': raw.get('usage_warning') or INFERENCE_LAYER_WARNING,
            'cautioned_gene': g.get('symbol') in (raw.get('cautioned_genes') or []),
            'source_layer': 'inference_layer',
            'load_bearing': False,
        })
    return rows


def state_layer_for_identity(identity, disease, d=None, query_genes=None):
    """Single-layer state query: given a decided identity plus a disease, return state programs that attach to it.

    status takes exactly five values and none of them may be read as "empty":
        OK                     the disease has load-bearing entries, and at least one names this identity
        NO_ENTRY_FOR_IDENTITY  the disease has load-bearing entries, but none names this identity
        NO_CORE_ENTRY          the disease has no load-bearing entry at all (the 7 empty diseases)
        UNKNOWN_DISEASE        the disease name did not resolve (fail-closed)
        NO_IDENTITY            no identity given: a state cannot hang on nothing
    Single-paper pointers (pointer_layer / single_paper_only entries) and the inference layer are
    always listed separately under
    pointer_entries_not_load_bearing / inference_records_not_load_bearing, with load_bearing=False.
    """
    d = d or _load_v2()
    prov = _v2_pointer()
    if not identity:
        return {'status': 'NO_IDENTITY', 'disease': disease, 'identity': None,
                'message': '状态修饰一个身份，永不替代身份；没给身份就不出状态标注。',
                'annotations': [], 'pointer_entries_not_load_bearing': [],
                'inference_records_not_load_bearing': [], 'library': prov}
    dis = _resolve_disease(disease) if disease else None
    if disease and not dis:
        return {'status': 'UNKNOWN_DISEASE', 'disease': disease, 'identity': identity,
                'message': '疾病名不在状态层别名表内；这不是「没有状态」，是查询没被解析。',
                'known_diseases': sorted({e.get('disease') for e in
                                          (d.get('disease_states') or [])}),
                'annotations': [], 'pointer_entries_not_load_bearing': [],
                'inference_records_not_load_bearing': [], 'library': prov}
    parent_hit = resolve_parent_identity(identity)
    parent_set = {parent_hit[0]} if parent_hit else set()

    core_all = [e for e in _core_entries(d) if not dis or e.get('disease') == dis]
    matched, declared = [], set()
    for e in core_all:
        for rp in (e.get('parent_identities') or []):
            declared.add(parent_canonical(rp))
        if parent_hit and any(parent_canonical(rp) == parent_hit[0]
                              for rp in (e.get('parent_identities') or [])):
            matched.append(_core_annotation(e, parent_hit, query_genes))

    pointer_rows = []
    for e in (d.get('disease_states') or []):
        if _entry_tier(e) != 'pointer' or (dis and e.get('disease') != dis):
            continue
        if parent_hit and not any(parent_canonical(rp) == parent_hit[0]
                                  for rp in (e.get('parent_identities') or [])):
            continue
        pointer_rows.append(_pointer_record(e, 'disease_states(single_paper_only)'))
    for e in ((d.get('pointer_layer') or {}).get('entries') or []):
        if dis and e.get('disease') != dis:
            continue
        if parent_hit and parent_canonical(e.get('parent_identity')) != parent_hit[0]:
            continue
        pointer_rows.append(_pointer_record(e, 'pointer_layer'))
    infer = _inference_records(d, dis, parent_set)

    out = {
        'disease': dis, 'disease_input': disease, 'identity': identity,
        'identity_parent_concept': parent_hit[0] if parent_hit else None,
        'identity_parent_match': parent_hit[1] if parent_hit else None,
        'identity_parent_resolved': bool(parent_hit),
        'identity_parent_resolved_note': (
            None if parent_hit else
            'This identity is not in the state layer\'s frozen parent table, so no entry can '
            'match it. That is "the library declares nothing for this identity", not "the '
            'query failed".'),
        'library': prov,
        'core_entries_for_disease': len(core_all),
        'core_entries_matched': len(matched),
        'load_bearing_entry_count': len(matched),
        'pointer_entry_count_not_load_bearing': len(pointer_rows),
        'inference_gene_count_not_load_bearing': len(infer),
        'annotations': matched,
        'pointer_entries_not_load_bearing': pointer_rows,
        'inference_records_not_load_bearing': infer,
        'layer_accounting': LAYER_ACCOUNTING_RULE,
        'disclosures': [
            'A state annotates an identity; it never replaces one.',
            'Literature support is not validation: every row is not_independently_validated.',
            'Pointer layer and inference layer are listed separately and are never load-bearing.',
        ],
    }
    if not core_all:
        out['status'] = 'NO_CORE_ENTRY'
        out['sub_status'] = 'pointer_only' if pointer_rows else 'absent'
        out['message'] = (
            '%s has no enrichment-tested load-bearing entry (core=0). %d single-paper pointer '
            'row(s) exist and none of them may carry a state call. This is the answer, not an '
            'empty result.' % (dis or disease, len(pointer_rows)))
        return out
    if not matched:
        out['status'] = 'NO_ENTRY_FOR_IDENTITY'
        out['core_entries_all_parent_identities'] = sorted(declared)
        out['message'] = (
            '%s has %d load-bearing entries, but none declares %r as parent identity. '
            'Parent identities the disease declares: %s'
            % (dis, len(core_all), identity, sorted(declared)))
        return out
    out['status'] = 'OK'
    out['message'] = ('%s x %s: %d load-bearing state program(s); %d pointer row(s) and %d '
                      'inference gene(s) are listed separately and are not load-bearing.'
                      % (dis, identity, len(matched), len(pointer_rows), len(infer)))
    return out


JUDGED_TIER_LABEL = {
    'dual_paper_judged': 'Two independent primary papers. Direction may still be '
                         'single-sourced - check direction_status before quoting.',
    'single_paper_unreplicated': 'ONE paper only. Not independently replicated. '
                                 'Pointer to the literature, never a finding.',
}

# The judged layer was mined over a wider disease vocabulary than the 34 registered
# entries (optic neuritis, RP, myopia, dry eye, keratitis, graft, corneal
# neovascularisation ...). Those names must resolve, otherwise the layer is
# unreachable through the public query surface.
JUDGED_DISEASE_ALIASES = {
    'optic neuritis': 'OPTICNEURITIS',
    'opticneuritis': 'OPTICNEURITIS',
    'rp': 'RP',
    'retinitis pigmentosa': 'RP',
    'myopia': 'MYOPIA',
    'myopic': 'MYOPIA',
    'dry eye': 'DRYEYE',
    'dry eye disease': 'DRYEYE',
    'keratitis': 'KERATITIS',
    'corneal graft': 'GRAFT',
    'graft': 'GRAFT',
    'corneal neovascularization': 'CORNEOVASC',
    'corneal neovascularisation': 'CORNEOVASC',
}


def _resolve_judged_disease(v):
    """Resolve a disease token against the judged layer's vocabulary only."""
    if v is None:
        return None
    key = str(v).strip().lower().replace('_', ' ')
    if key.replace(' ', '') in {k.replace(' ', '') for k in JUDGED_DISEASE_ALIASES}:
        for k, val in JUDGED_DISEASE_ALIASES.items():
            if k.replace(' ', '') == key.replace(' ', ''):
                return val
    d = _load_v2()
    vocab = {c.get('entry_id', '').split('__')[0] for c in (d.get('judged_candidates') or [])}
    for tok in vocab:
        if tok and (tok == str(v).strip().upper() or tok.lower() == key.replace(' ', '_')):
            return tok
    return None


def _judged_matches(d, want_dis, want_state, identity, genes=None):
    """Return the judged evidence layer hits for this query, always with the tier marking.

    This layer sits outside `disease_states` on purpose: it is not part of the published
    denominator and it never reaches the identity scorer.
    """
    cands = d.get('judged_candidates') or []
    if not cands:
        return None
    want_gene = None
    if genes:
        if isinstance(genes, str):
            genes = [g for g in genes.replace(',', ' ').split() if g]
        want_gene = {_sym(g) for g in genes}
    sel = []
    for c in cands:
        if want_dis and c.get('entry_id', '').split('__')[0] != want_dis:
            continue
        if want_state and c.get('entry_id', '').split('__')[-1] != want_state:
            continue
        if identity:
            w = str(identity).strip().upper()
            if w not in {str(p).upper() for p in [c.get('parent_identity')]}:
                continue
        if want_gene is not None:
            keep = [g for g in c.get('genes', []) if _sym(g['symbol']) in want_gene]
            if not keep:
                continue
            c = dict(c, genes=keep)
        sel.append(c)
    if not sel:
        return None
    for c in sel:
        c['tier_label'] = JUDGED_TIER_LABEL.get(c.get('evidence_tier'), c.get('evidence_tier'))
        c['marked_as'] = c.get('evidence_tier')
        c['single_paper_genes'] = [g['symbol'] for g in c.get('genes', [])
                                   if g.get('n_independent_papers') == 1]
        c['dual_paper_genes'] = [g['symbol'] for g in c.get('genes', [])
                                 if g.get('n_independent_papers', 0) >= 2]
    return {
        'layer_role': 'literature_pointer_only',
        'not_part_of_published_denominator': True,
        'not_usable_for_identity_assignment': True,
        'n_candidates': len(sel),
        'candidates': sel,
        'warning': ('These candidates are NOT among the registered disease_states entries and '
                    'are NOT counted in coverage. Every gene carries evidence_tier. '
                    'single_paper_unreplicated means exactly one paper: report it as '
                    '"one paper reports this", never as "shown" or "consistent". '
                    'direction_status=not_reported means the paper proved the transcript was '
                    'detected, not that it changed.'),
    }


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
    core = _core_entries(d)
    with_core = diseases_with_core_entries(d)
    no_core = no_core_diseases(d)
    ptr = _pointer_layer_summary(d)
    inf = _inference_layer_summary(d)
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
        'coverage': coverage_block(d),
        'coverage_legacy_do_not_quote': d.get('coverage') if d.get('coverage_v29') else None,
        'coverage_note': COVERAGE_CONTRADICTION_NOTE if d.get('coverage_v29') else
                         ('the library-embedded coverage block is the only coverage this '
                          'version carries, so it is authoritative here.'),
        'provenance': d.get('provenance'),
        'validation': d.get('validation'),
        'n_contamination_flags': len(d.get('contamination_flags', [])),
        'specificity_method': d.get('specificity_method'),
        # ---- v2.9 wiring (2026-11-20): what is actually loaded + three-layer accounting ----
        'pointer_file': _v2_pointer(),
        'pointer_layer': ptr,
        'inference_layer': inf,
        'coverage_v29': d.get('coverage_v29'),
        'layer_accounting': LAYER_ACCOUNTING_RULE,
        'load_bearing_entry_count': len(core),
        'no_core_diseases': no_core,
        'diseases_with_core_entries': dict(sorted(with_core.items())),
        'n_diseases_with_core_entries': len(with_core),
        'n_diseases_in_library': len(d.get('coverage_v29', {}).get('diseases') or
                                    sorted({e.get('disease') for e in
                                            (d.get('disease_states') or [])})),
        'coverage_claim': (
            'The library speaks about %d registered diseases; %d of them carry '
            'enrichment-tested load-bearing entries (%d entries in total); the remaining %d '
            'return NO_CORE_ENTRY. Never say "covers all %d diseases".'
            % (len(d.get('coverage_v29', {}).get('diseases') or
                    sorted({e.get('disease') for e in (d.get('disease_states') or [])})),
               len(with_core), len(core), len(no_core),
               len(d.get('coverage_v29', {}).get('diseases') or []))),
        'pointer_layer_only_outside_library': pointer_layer_only_outside_library(d),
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
        # Judged-evidence layer: reported separately, never folded into the 34-entry figure above
        'judged_evidence_layer': _judged_inventory(d),
    }


def _judged_inventory(d):
    j = d.get('judged_evidence') or {}
    if not j:
        return None
    return {
        'what_this_is': j.get('what_this_is'),
        'why_separate': j.get('why_separate'),
        'tier_definitions': j.get('tier_definitions'),
        'direction_rule': j.get('direction_rule'),
        'counts': j.get('counts'),
        'coverage_limit': j.get('coverage_limit'),
        'hard_rules': j.get('hard_rules'),
        'source_files': j.get('source_files'),
        'counted_in_published_denominator': False,
        'usable_for_identity_assignment': False,
    }


def query_disease_state(disease=None, state=None, identity=None, genes=None,
                        tier=None, specificity=None, limit=10):
    """Query the mined disease-state marker library.

    disease      : AMD / DR_PDR / GLAUCOMA / UVEITIS / PVR / ERM / RD / MACULAR_HOLE /
                   CATARACT / ROP / KERATOCONUS, or an alias (nAMD, PDR, EMT is a state, ...)
    state        : state_program, or alias (microglia, gliosis, EMT, fibrosis, complement,
                   hypoxia, senescence, inflammation, fibrosis ...)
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
    judged_only_disease = False
    if disease and not want_dis:
        # The registered 34 entries do not cover every disease the judged layer mined.
        # Resolving those here keeps the layer reachable instead of returning "unknown disease".
        alt = _resolve_judged_disease(disease)
        if alt:
            want_dis = alt
            judged_only_disease = True

    if disease and not want_dis:
        return {'status': 'UNKNOWN_DISEASE',
                'error': f'unknown disease {disease!r}',
                'message': ('The disease name is not in this library\'s alias table. This is '
                            '"the query was not resolved", NOT "there is no state".'),
                'available': sorted({e['disease'] for e in entries}),
                'aliases': sorted(DISEASE_ALIASES),
                'aliases_judged_layer_only': sorted(JUDGED_DISEASE_ALIASES)}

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
    # ---- v2.9 wiring (2026-11-20): status + three-layer accounting, additive only ----
    # Counts come from core_status and layer membership, never from "rows that came back":
    # a disease whose only rows are single-paper pointers must answer NO_CORE_ENTRY instead
    # of an empty page. Four separate numbers, never added together.
    pid_hit = resolve_parent_identity(identity) if identity else None
    core_all = [e for e in entries
                if _entry_tier(e) == 'core' and (not want_dis or e['disease'] == want_dis)]
    core_sel = [e for e in sel if _entry_tier(e) == 'core']
    single_rows = []
    for e in (d.get('disease_states') or []):
        if _entry_tier(e) != 'pointer' or (want_dis and e['disease'] != want_dis):
            continue
        if pid_hit and not any(parent_canonical(p) == pid_hit[0]
                               for p in (e.get('parent_identities') or [])):
            continue
        single_rows.append(_pointer_record(e, 'disease_states(single_paper_only)'))
    pointer_rows = []
    for e in ((d.get('pointer_layer') or {}).get('entries') or []):
        if want_dis and e.get('disease') != want_dis:
            continue
        if pid_hit and parent_canonical(e.get('parent_identity')) != pid_hit[0]:
            continue
        pointer_rows.append(_pointer_record(e, 'pointer_layer'))
    infer_rows = _inference_records(d, want_dis, {pid_hit[0]} if pid_hit else set())
    if not (disease or state or identity or genes or tier or specificity):
        out['status'] = 'LIBRARY_INVENTORY'
        out['message'] = ('Library inventory. Read pointer_file.version for the version actually '
                          'loaded; load-bearing entries / pointer-layer entries / '
                          'inference-layer genes are three separate numbers, never one total.')
    elif want_dis and not core_all:
        out['status'] = 'NO_CORE_ENTRY'
        out['sub_status'] = 'pointer_only' if (pointer_rows or single_rows) else 'absent'
        out['message'] = (
            '%s has no enrichment-tested load-bearing entry (core=0). %d pointer-layer row(s) '
            'and %d single-paper row(s) exist and none may carry a state call. This is the '
            'answer, not an empty result.'
            % (want_dis, len(pointer_rows), len(single_rows)))
    elif want_dis and not core_sel:
        out['status'] = 'NO_ENTRY_FOR_IDENTITY'
        out['core_entries_for_disease'] = len(core_all)
        out['core_entries_all_parent_identities'] = sorted({
            p for e in core_all for p in (e.get('parent_identities') or [])})
        out['message'] = ('%s has %d load-bearing entries, but none matches the filters '
                          '(identity=%r, state=%r, tier=%r, specificity=%r).'
                          % (want_dis, len(core_all), identity, state, tier, specificity))
    else:
        out['status'] = 'OK'
        out['message'] = ('%d load-bearing entry/entries matched; %d pointer-layer row(s), '
                          '%d single-paper row(s) and %d inference gene(s) are listed '
                          'separately and are never load-bearing.'
                          % (len(core_sel), len(pointer_rows), len(single_rows), len(infer_rows)))
    out['pointer_file'] = _v2_pointer()
    out['load_bearing_entry_count'] = len(core_sel)
    out['pointer_layer_entry_count_not_load_bearing'] = len(pointer_rows)
    out['single_paper_entry_count_not_load_bearing'] = len(single_rows)
    out['inference_gene_count_not_load_bearing'] = len(infer_rows)
    # Every returned disease_states entry states whether it can carry a claim (adds fields, deletes no keys).
    out['entries'] = [dict(e, load_bearing=(_entry_tier(e) == 'core'),
                           evidence_tier_layer=_entry_tier(e)) for e in out['entries']]
    out['pointer_layer_only_outside_library'] = pointer_layer_only_outside_library(d)
    if pointer_rows or single_rows:
        out['pointer_entries_not_load_bearing'] = pointer_rows + single_rows
    if infer_rows:
        out['inference_records_not_load_bearing'] = infer_rows
    out['layer_accounting'] = LAYER_ACCOUNTING_RULE
    out['no_core_diseases'] = no_core_diseases(d)
    out['coverage_claim'] = (
        'The library speaks about %d diseases; %d carry load-bearing entries; %d return '
        'NO_CORE_ENTRY. Never say "covers all of them".'
        % (len(d.get('coverage_v29', {}).get('diseases') or
                sorted({e['disease'] for e in entries})),
           len(diseases_with_core_entries(d)), len(no_core_diseases(d))))
    if gene_hits is not None:
        out['gene_hits'] = gene_hits
    # A bare call is the "what is in this library" question: answer it with coverage and the
    # provenance the artifact actually carries, so a caller never has to open the JSON.
    if not (disease or state or identity or genes or tier or specificity):
        out['coverage'] = coverage_block(d)
        if d.get('coverage_v29'):
            out['coverage_legacy_do_not_quote'] = d.get('coverage')
            out['coverage_note'] = COVERAGE_CONTRADICTION_NOTE
        # Before 2026-11-20 this key returned the library-embedded `coverage` block verbatim,
        # which still described the 34-entry / 9-disease v2.7 snapshot while the file held 51
        # rows over 15 diseases: two contradictory counts in one response. `coverage` is now
        # derived from coverage_v29 when the loaded file carries it, and the inherited block is
        # set aside under coverage_legacy_do_not_quote.
        if d.get('coverage_v29'):
            out['coverage_note'] = COVERAGE_CONTRADICTION_NOTE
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
        # The two non-load-bearing layers are part of the answer to "what is in this
        # library", so the bare call must expose them without the caller opening the JSON.
        out['pointer_layer'] = _pointer_layer_summary(d)
        out['inference_layer'] = _inference_layer_summary(d)
        out['load_bearing_entry_count'] = len(_core_entries(d))
        out['pointer_layer_entry_count_not_load_bearing'] = out['pointer_layer']['n_entries']
        out['inference_gene_count_not_load_bearing'] = out['inference_layer']['n_genes']
        out['diseases_with_core_entries'] = dict(sorted(diseases_with_core_entries(d).items()))
        out['coverage_v29'] = d.get('coverage_v29')
    judged = _judged_matches(d, want_dis, want_state, identity, genes)
    if judged:
        if judged_only_disease:
            out['resolved_note'] = (
                'This disease has no registered disease_states entry; the answer comes from '
                'the judged evidence layer only.')
        out['judged_evidence'] = judged

    out['warning'] = (
        'Literature curation, not validation. Each gene carries the papers that support it, '
        'but the panels were NOT shown to discriminate disease states in any independent '
        'cohort (own test: three cohorts, all failed or untestable). Genes labelled '
        'pan_disease_generic (TNF, C3, NLRP3 ...) are shared across many entries and cannot '
        'be used to claim disease specificity. Never present these entries as a disease '
        'classifier, and never merge them into the identity panel scorer. '
        'Anything under judged_evidence carries its own evidence_tier: '
        'single_paper_unreplicated must be written as a one-paper pointer, '
        'never as a replicated finding.')
    return out


# =====================================================================================
# Two-layer annotation surface — the annotation path, in production (2026-11-20)
# -------------------------------------------------------------------------------------
# Step 1 identity : call production eyekb_core.query_marker (zero edits, passed through as is)
# Step 2 state    : decided identity + disease context -> state programs (separate channel, never writes back)
# Step 3 response : cell_type and disease_state are two independent keys, never merged
#
# Why state genes must never be folded into the identity panel: they would compete with real
# cell types for the same cells, and the conclusion would slide from "these cells are in some
# state" to "this cluster is a different cell type". The library already pins this down in
# layer_role_note: never registered in MARKER_LIBS, never used to assign identity.
# =====================================================================================
TWO_LAYER_SCHEMA = 'eyekb-two-layer/1.0'

# The abstain rule is copied from the production annotation flow (scripts/k1_eyekb_annotate.py:11,
# MIN_SHARED=2; a tie abstains). Detection fraction MIN_DET=0.20 needs the expression matrix and
# cannot be computed at the library/service surface, so it is labelled not_evaluated, honestly.
ANNOTATION_MIN_SHARED = 2


def _merge_ranking(rows):
    """When one class appears in several libraries (RPE / retina_v6::RPE), take the highest n_shared.

    This matches the merge rule of the production annotation flow k1_eyekb_annotate.py; otherwise
    one identity would appear as several rows and scramble the tie decision.

    Tie ordering **follows the position of the incoming rows** (= query_marker's own ranking)
    and is no longer re-sorted alphabetically by class name: the identity layer forwards the
    production conclusion as is, and inventing an order makes top1 disagree with the query_marker
    ranking the caller sees directly (t_d22d0d3c D2: C_antseg_v10__iris pigment epithelial cell,
    qm ranks SMC(2) first, the old code alphabetised Melanocyte(2) to the front and declared a
    tie abstain).
    """
    best = {}
    first = {}
    for i, e in enumerate(rows):
        name = str(e.get('cell_type') or '').split('::')[-1]
        n = int(e.get('n_shared') or 0)
        first.setdefault(name, i)
        if n > best.get(name, {}).get('n_shared', -1):
            best[name] = {
                'cell_type': name,
                'n_shared': n,
                'shared_genes': list(e.get('shared_genes') or []),
                'library': os.path.basename(str(e.get('library') or '')) or None,
            }
    return sorted(best.values(), key=lambda x: (-x['n_shared'], first[x['cell_type']]))


def _identity_layer(genes, identity=None, species=None, tissue=None):
    """Identity layer: accept a caller-decided identity as is; otherwise call production query_marker and report its ranking.

    No new identity criterion is invented here; query_marker's own naming conclusions are forwarded row by row:
      * naming refused by governance (no_named_ranking_for non-empty) -> candidates as disclosure only, ABSTAIN, label=None;
      * ordering = query_marker's own (including its tie-breaking); no alphabetical re-sort, no extra tie abstain;
      * naming threshold = production MIN_SHARED=2 (top1 n_shared < 2 -> ABSTAIN).
    Detection fraction cannot be computed at the service surface; it is labelled not_evaluated
    and left for the caller's annotation flow to fill in.
    """
    out = {
        'schema': 'eyekb-identity-layer/1.0',
        'source': 'eyekb_core.query_marker (production, unmodified)',
        'mode': None,
        'label': None,
        'label_qualifier': None,
        'verdict': None,
        'abstain_rule': None,
        'tie_n': None,
        'det_frac': 'not_evaluated_at_library_surface',
        'min_shared': ANNOTATION_MIN_SHARED,
        'ranking': [],
        'input_species': None,
        'named_ranking_refused': False,
        'refusal_reason': None,
        'fp_identity': None,
        'fp_response': None,
    }
    if identity:
        out.update({
            'mode': 'caller_supplied_identity',
            'label': str(identity).split('::')[-1],
            'label_qualifier': 'identity decided by the calling annotation flow; not recomputed here',
            'verdict': 'CALLER_DECIDED',
            'abstain_rule': '',
            'fp_identity': 'not_recomputed_caller_supplied_identity',
            'fp_response': 'not_recomputed_caller_supplied_identity',
        })
        return out
    if not genes:
        out.update({'mode': 'no_identity_input', 'abstain_rule': 'no_genes_no_identity',
                    'verdict': 'ABSTAIN'})
        return out
    import eyekb_core as _ec  # lazy: avoids an import cycle, and only the annotation path needs it
    resp = _ec.query_marker(genes=genes, species=species, tissue=tissue)
    named = resp.get('celltype_ranking') or []
    unranked = resp.get('unranked_candidates') or []
    refused = bool(resp.get('no_named_ranking_for'))
    # When naming is refused (no_named_ranking_for non-empty), production query_marker has already
    # moved every candidate into unranked_candidates and cleared the named ranking. The identity
    # layer may only carry them as candidate disclosure (the ranking field); it must never raise
    # them back to a named label or CALL -- otherwise the state layer would attach to an identity
    # whose naming was refused, contradicting named_ranking_refused / label_qualifier in this very
    # block (t_d22d0d3c D1).
    ranking = _merge_ranking(unranked if refused else named)
    top_n = ranking[0]['n_shared'] if ranking else 0
    tie_n = sum(1 for e in ranking if e['n_shared'] == top_n) if ranking else 0
    # Abstain semantics = query_marker's own (naming refused by governance / no candidates /
    # top1 below MIN_SHARED). A tie no longer abstains on its own here: query_marker's ordering is
    # already deterministic (insertion order in the library breaks ties -- see eyekb_core, "the
    # derived insertion order fixes the tie order of the ranking surface"), and stacking another
    # tie->ABSTAIN would mean the identity layer inventing a rule that disagrees with qm's own
    # naming conclusion (t_d22d0d3c D2).
    if refused:
        verdict, rule = 'ABSTAIN', 'named_ranking_refused:%s' % resp.get('no_named_ranking_for')
    elif not ranking:
        verdict, rule = 'ABSTAIN', 'no_candidate'
    elif top_n < ANNOTATION_MIN_SHARED:
        verdict, rule = 'ABSTAIN', 'top1_n_shared=%d<%d' % (top_n, ANNOTATION_MIN_SHARED)
    else:
        verdict, rule = 'CALL', ''
    body = _canon_json(resp)
    out.update({
        'mode': 'production_query_marker',
        'label': ranking[0]['cell_type'] if verdict == 'CALL' else None,
        'label_qualifier': ('mouse/other-species input: candidate on the human panel, '
                           'naming claim refused by the L5 guard') if refused else None,
        'verdict': verdict,
        'abstain_rule': rule,
        'tie_n': tie_n,
        'ranking': ranking[:10],
        'input_species': resp.get('input_species'),
        'named_ranking_refused': refused,
        'refusal_reason': resp.get('no_named_ranking_for'),
        'fp_identity': _sha_obj({'label': out['label'], 'ranking': ranking[:10],
                                 'verdict': verdict, 'abstain_rule': rule}),
        'fp_response': _sha_obj(body),
    })
    return out


def _canon_json(obj):
    body = json.loads(json.dumps(obj))
    try:
        for f in ((body.get('provenance') or {}).get('files') or []):
            if f.get('path'):
                f['path'] = os.path.basename(f['path'])
    except Exception:  # noqa: BLE001
        pass
    return body


def _sha_obj(obj):
    import hashlib
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def _ic_block(ch, genes, sg, ortho):
    """input_channels block. Pure description of what each layer was fed.

    `ortholog_bridge` is emitted ONLY when the bridge actually ran (mouse input).
    Omitting it on the human path keeps that response byte-identical to before the
    bridge existed -- the hard gate checks exactly this.
    """
    blk = {
        'mode': ch,
        'identity_channel_genes': len(genes or []),
        'state_channel_genes': len(sg or []),
        'note': ('One gene list fed both layers. Pass state_genes to give the state layer its '
                 'own input (recommended: the genes actually detected in the cell).'
                 if ch == 'shared' else
                 'Separate gene lists: identity ranking saw one, state detection saw another.'),
    }
    if ortho:
        blk['ortholog_bridge'] = ortho
    return blk


def annotate_two_layer(genes=None, disease=None, identity=None, species=None,
                       tissue=None, limit=10, state_genes=None):
    """Two-layer annotation: the identity layer keeps the production decision as is, the state layer reports under its own key.

    cell_type     : identity-layer conclusion (string or None) -- byte-identical to the existing
                    annotation flow; this function never changes it
    disease_state : state-layer conclusion (dict with status / annotations / the non-load-bearing
                    layers listed separately)

    TWO INPUT CHANNELS (2026-11-21)
      genes        : identity-layer input, used for candidate ranking. Should be genes that
                     represent the identity (e.g. that cluster's markers).
      state_genes  : state-layer input, used for panel detection. Should be the genes actually
                     detected in those cells.

    Why they must be separate: the two jobs do not want the same input. Feeding a cluster's top-N
    markers to the identity layer is right, but querying state panels with that same top-N leaves
    the panels largely absent (detection starved by the sparsity of identity genes). Passing the
    whole expressed set instead lets broadly expressed genes swamp the identity ranking. With a
    single `genes` both layers had to share one input, so one of them was always starved. Separate
    inputs feed each layer what it needs.

    state_genes=None falls back to genes, keeping the behaviour of existing callers byte-identical
    (the hard gate tools/check_two_layer_channel_split.py, G1, checks exactly this).

    Hard rules:
      * when the identity layer abstains, no state layer is produced -- no decided identity means
        nothing for a state to attach to;
      * the state layer never writes back into cell_type, never joins candidate ranking, tie
        breaking or the abstain decision;
      * a disease with no load-bearing entry returns status=NO_CORE_ENTRY, never an empty reply.
    """
    d = _load_v2()
    idl = _identity_layer(genes, identity=identity, species=species, tissue=tissue)
    # The state layer has its own input; fall back to the identity input when absent (old behaviour)
    sg = genes if state_genes is None else state_genes
    ch = 'shared' if state_genes is None else 'separate'
    # Human-mouse symbol bridge (wired 2026-11-21): applies only when species says mouse.
    # Panel genes are human HGNC symbols. A bare case-insensitive comparison is right for 1:1
    # orthologs and silently swaps the gene for the handful of camel-case collisions
    # (human GBP4 vs mouse Gbp4, whose true orthologs are Gbp3/Gbp7) -- no error, just a
    # plausible-looking number for the wrong gene. Human input never passes through here and
    # stays byte-identical (the hard gate check_two_layer_channel_split, G1, checks exactly this).
    ortho = None
    state_genes_raw = sg
    if sg and _is_mouse_input(species):
        sg, ortho = _expand_mouse_state_genes(sg)
    rec = {
        'schema': TWO_LAYER_SCHEMA,
        'library': _v2_pointer(),
        'cell_type': idl['label'],
        'identity': idl,
        'disease_state': None,
        'input_channels': _ic_block(ch, genes, sg, ortho),
        'disclosures': [
            'Two keys, never one: cell_type (identity layer) and disease_state (state layer).',
            'A state annotates an identity; it never replaces one. State rows are never input '
            'to the identity scorer, candidate ranking or abstain rule.',
            'Literature support is not validation: every state row is '
            'not_independently_validated.',
            LAYER_ACCOUNTING_RULE,
        ],
    }
    if idl['verdict'] in ('ABSTAIN',):
        rec['disease_state'] = {
            'status': 'IDENTITY_ABSTAINED',
            'message': ('Identity layer abstained (%s); the state layer does not take over. '
                        'No identity -> no state to attach to.'
                        % (idl['abstain_rule'] or 'abstain')),
            'annotations': [],
            'pointer_entries_not_load_bearing': [],
            'inference_records_not_load_bearing': [],
        }
        return rec
    rec['disease_state'] = state_layer_for_identity(
        idl['label'], disease, d=d, query_genes=sg)
    return rec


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