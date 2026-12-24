#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EyeKB MCP stdio server — ophthalmic literature second-tier knowledge-base evidence service
(P1 three tools + KB1 interpretation-layer two tools + KB1v2 general-ophthalmology upgrade)

Tool inventory (contract = KB_SPINOUT_MCP_DESIGN_v0 §3 + BRIEF_KB1v2 W1-W3):
  search_literature(cell_type, species?, tissue?, top_k?, query?, db?) → literature snippets + PMID + marker co-occurrence + relevance
      (+KB1v2: evidence_meta three-field join inclusion_reasons/claim_relation/evidence_context/verification_status)
  get_kb_page(scope, name)     → raw VK index page (whitelisted paths, traversal-proof)
  query_marker(genes?, cell_type?) → hits in the local authoritative marker library (local-before-web, mechanized)
  get_tissue_composition(species, tissue, disease?, development_stage?) → composition baselines (KB1v2: kb/baselines/
      donor-level conditional reference distributions take precedence over the v1 composition archive; skeleton rows
      are explicitly marked "interval not estimable";
      KB2c developmental axis: adult master file = adult-only (donor>=18y) + adult_pool contrast file — a dual
      identity; fetal/developing queries return transition-state concept entries — the adult bucket must never
      answer fetal questions by proxy; the unknown stage must be disclosed)
  get_disease_prior(disease, tissue?) → disease entries (KB1v2: disease×tissue matrix thin layer, identity hierarchy +
      status axis T4 skeleton + sampling-material mismatch warnings + unexpected four-sub-queue; v1 entries kept as archive)

═══ Service-level red lines ═══
1. This service provides [EVIDENCE AND CITATIONS] only. Feeding the returned content into any scoring/classification
   pipeline is forbidden (Claude5 frozen ruling + REVIEWER_LLM T3 extension: it must not be converted into module
   score / label weighting / confidence bonus / candidate-ranking score / composite QC score).
2. Transport = local stdio; no network port is opened (SSE is only discussed at P3).
3. During P1 the RAG library / embedding model reference the current OcularKB paths via
   kb/literature_db/EYEKB_DB_POINTER.yaml; everything is read-only; zero modification of OcularKB
   files (copy, never move).
4. Interpretation-layer usage must follow plans/ANNOTATION_PROTOCOL_v1.1.md (freeze first, then contrast; four stages).

Startup (for MCP client configuration):
  /home/ubuntu/training-venv/bin/python /mnt/D/EyeKB/mcp_server/server.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eyekb_core as core  # noqa: E402
import eyekb_states as states  # [STATES-V1 2026-11-16] disease-state layer, separate surface by design: never merged into MARKER_LIBS, never read by the identity scorer. Rollback = remove this import, the query_cell_state tool and mcp_server/eyekb_states.py.
import calllog  # OBS1 t_c754c4fc call-tracing layer (adds logging only, zero behavior change; see header note in mcp_server/calllog.py)
# [TREE-WIRE 2026-12-06] second-judge channel: matrix-in, tree-out. Separate surface by design —
# it never reads or writes query_marker's response, so the two channels cannot contaminate each
# other. Rollback = set EYEKB_ANNOTATE_MATRIX=off (or remove this import + the annotate_matrix
# tool + mcp_server/eyekb_tree_matrix.py + mcp_server/tree_matrix_helper.py).
import eyekb_tree_matrix as treematrix

from mcp.server import MCPServer  # noqa: E402

app = MCPServer(
    name="eyekb",
    title="EyeKB ophthalmic knowledge-base evidence service",
    version="KB1v2-0.14-kb11a-reasonjoin",
    description=("Ophthalmic literature RAG retrieval (v2.0 whole-eye-bank 174,616 chunks / 2,713 papers; "
                 "from KB1v2 onward carries the inclusion_reasons/claim_relation/evidence_context three fields "
                 "+ verification status) + VK index pages + local authoritative marker library + "
                 "interpretation layer: general-ophthalmology composition baselines (kb/baselines "
                 "donor-level conditional reference distributions, anchored D001/D002) + disease×tissue "
                 "matrix thin-layer entries (identity hierarchy + status axis + sampling mismatch warnings). "
                 "Evidence service only, forbidden in scoring (REVIEWER_LLM T3 extended wording). "
                 "From t_d6f2a0a0 query_marker may attach soft_flags review hints (rod-BC/mural). "
                 "From t_38b99a15 query_marker accepts library=retina_v6|face_v6 (KB7 v6 repair panels "
                 "registered; from t_e7ec73ab adds library=lacrimal_v6, KB8 ocular-adnexa entry library). "
                 "t_5d5853c9 activation (USER_DIRECTIVE_20260926 A1/A2, PI approved 2026-09-26): default "
                 "library=all now includes retina_v6+face_v6 (same-named classes merged via "
                 "'<library>::<class>' alias disambiguation); env EYEKB_ACT_V6=0|false|off|no reverts to "
                 "the three active libraries — the off-state canonical serialization is byte-equal to the "
                 "pre baseline (A5 machine-readable acceptance); lacrimal_v6 never enters the default in "
                 "any state (PI A3: not switched yet, explicit queries only). "
                 "kb/baselines red-word corrections take effect via an append-style overlay (the original "
                 "baseline files are untouched byte-wise; auditable through the entry-level marker_repair "
                 "ledger in the response body). "
                 "t_4bb75b26 KB9REG-EXEC (PI D17 registration approval, 2026-09-28 wave): new optional "
                 "library=k9_ocs (KB9 plan-B ocular-surface 4 new entries Melanocyte/Schwann/"
                 "Conj_epithelium_suprabasal/Limbus_Sclera_fibroblast_C1, REGISTERED_DEFAULT_OFF — "
                 "reachable only by explicit query, never in the default all in any state; activation needs "
                 "the mandatory run + separate PI approval; default behavior is byte-identical to before "
                 "this registration, A5-style machine-readable self-proof in plans/kb9_ocs_20260927/exec/out/). "
                 "B5IMPL t_8960c7e0 (USER_DIRECTIVE_20260928 five-queue item ①, PI pre-authorized wiring): "
                 "query_marker genes-mode cross-species governance is ON by default — mouse-derived input "
                 "(G1 confirmed/suspected) has its named ranking cleared into unranked_candidates and is "
                 "marked no_named_ranking_for; AMBIG{GLUL,VIM,CLU} pure co-expression hit entries get a "
                 "no_naming_claim note attached (ordering unchanged); env EYEKB_KBGOV_B5=0|false|off|no "
                 "reverts the whole feature, the reverted state is byte-equal to the pre baseline "
                 "(A5-style machine-readable self-proof, plans/kbgov_b5impl_20260928); frozen criteria "
                 "source KBGOV_CANDIDATE §G1-G3."),
    instructions=("EyeKB five tools: query_marker checks the local marker library first; "
                  "search_literature retrieves literature evidence (everything traceable via PMID); "
                  "get_kb_page reads tissue/topic index pages; before annotating, follow the four stages of "
                  "ANNOTATION_PROTOCOL_v1.1 using get_tissue_composition (against the actual sampling "
                  "material!) / get_disease_prior (call it only in the post-freeze disease-contrast stage). "
                  "Red line: returned content is for human interpretation evidence and QC flags only, and "
                  "must not become input to any score/weighting/ranking/composite QC score. "
                  "soft_flags.notes (t_d6f2a0a0): optional review clues — check them against the original "
                  "evidence; their presence does not imply mis-annotation, they add no naming/abstention/"
                  "candidate-exclusion conditions, and they must not be used as input to any score, "
                  "weighting, confidence, or ranking; notes are attached only after existing results are "
                  "produced and never feed back to change candidates, scores, ordering, or original QC "
                  "fields."),
)


@app.tool()
def search_literature(cell_type: str, top_k: int = 5, species: str = "",
                      tissue: str = "", query: str = "", db: str = "",
                      dev_stage: str = "") -> dict:
    """Search the ophthalmic literature library (RAG v2.0 by default); returns literature
    snippets + PMID + journal year + marker co-occurrence + relevance.

    cell_type: cell type (e.g. "Muller glia"/"corneal endothelium"), used for metadata
    filtering; an empty string is accepted but providing one is recommended.
    species: human|mouse|"" (no filter).
    tissue: v2.0 multi-label tissue filter (retina/cornea/RPE/choroid/...).
    query: explicit search sentence; if empty, a cell_type template sentence is used.
    db: empty = v2.0_2026-09, or give an absolute path.
    dev_stage: "" / "any" (default) = the adult face, which excludes fetal-only and developing-only
    papers. "fetal_developing" | "adult" | "unknown" = ask for that stage explicitly; the gate stands
    down and that stage's own papers come back (fetal / developing work sits on its own shelf and
    stays reachable -- it is not deleted).
    Same-study de-duplication (2026-10-27): when one study is in the library twice -- as a preprint
    and as its published version -- an answer spends one slot on it instead of two: the published copy
    is kept and the preprint is dropped. Only high-confidence same-study pairs are treated this way
    (titles identical, one title a strict prefix of the other, or a common leading run of >= 50
    characters within a short year window); the pair map is built from the library itself and is never
    hand-edited. The library is not modified -- both records stay and no identifier changes -- and the
    freed slot is refilled from the next paper, so an answer never gets shorter. A response that
    actually collapsed something carries a same_study_collapsed key. Switch: EYEKB_PREPRINT_DEDUP
    ("0" / "off" / "false" / "no" disables it; unset = enabled).
    Chinese search sentences are routed through the query-rewrite layer before retrieval, which
    inserts English anchor terms in place (2026-10-03; default ON since 2026-10-05):
    switch = env var EYEKB_CN_REWRITE, read per call — unset = ON; 1/true/on/yes = ON;
    0/off/false/no (and any unrecognised value) = OFF, the escape door, which restores
    byte-identical pre-rewrite behaviour; only queries containing a CJK character enter the layer,
    so English / numeric / symbolic search text is never modified and carries no extra key; with
    the layer ON, a Chinese query's response attaches a rewrite_meta disclosure key (evidence
    disclosure only, forbidden as input to any score/ranking). Tool signature and MCP schema
    unchanged.
    """
    resp = core.search_literature(
        cell_type, species=species or None, tissue=tissue or None,
        top_k=top_k, query=query or None, db=db or None,
        dev_stage=dev_stage or None)
    calllog.trace("search_literature",
                  {"cell_type": cell_type, "species": species, "tissue": tissue,
                   "top_k": top_k, "query": query, "db": db, "dev_stage": dev_stage}, resp)
    return resp


@app.tool()
def get_kb_page(scope: str, name: str = "") -> dict:
    """Read raw VK literature index pages. scope=index → master catalog; scope=topic,
    name=topic (e.g. vascular); scope=tissue, name=tissue (e.g. cornea/RPE/trabecular_meshwork).
    Whitelist: only *.md under kb/vk_literature_index/; illegal paths are rejected and a list
    of available pages is returned."""
    resp = core.get_kb_page(scope, name)
    calllog.trace("get_kb_page", {"scope": scope, "name": name}, resp)
    return resp


@app.tool()
def query_marker(genes: list[str] | None = None, cell_type: str = "",
                 library: str = "all",
                 species: str = "", volume_id: str = "", volume_species: str = "",
                 tissue: str = "") -> dict:
    """Query the local authoritative marker library (multi-library:
    retina=markers_v4.1_clean.json v4.1-clean-P0.4;
    membrane=markers_membrane_v1.json four panels membrane/vascular/stroma/immune, per-gene provenance;
    retina_interneuron=markers_v5_retina_interneuron.json v5.0 (BC/AC/HC generic core+subtype anchors,
    strict superset of v4.1; under library=all, same-named classes are listed alongside v4.1 under the
    "retina_interneuron::<class>" alias);
    retina_v6=markers_v6_retina_repair.json v6.0-retina-repair and face_v6=markers_v6_face_increment.json
    v6.0-face (t_2e5e103a release / t_38b99a15 registration / t_5d5853c9 activation,
    USER_DIRECTIVE_20260926 A1/A2): KB7 red-word repair panels — the default all includes them
    (env EYEKB_ACT_V6=0|false|off|no reverts to the three active libraries, byte-equal to the
    pre-activation baseline; same-named classes listed under the "retina_v6::/face_v6::<class>"
    alias); the v6 release files themselves are read-only;
    lacrimal_v6=markers_v6_lacrimal_increment.json v6.0-lacrimal (t_e7ec73ab KB8 release+registration
    on the same card): the first ocular-adnexa entry library — lacrimal secretion/duct/myoepithelial
    warning entries, 3 in total; PI A3 ruling: not switched for now, never in the default all in any
    state, reachable only via explicit library=lacrimal_v6 queries;
    k9_ocs=markers_k9_ocs_increment.json k9.0-ocs-registered-v1 (t_4bb75b26 KB9REG-EXEC registration,
    PI D17 approval): KB9 plan-B ocular-surface 4 new entries (Melanocyte/Schwann/
    Conj_epithelium_suprabasal/Limbus_Sclera_fibroblast_C1, all ocular_surface_only, each carrying
    CL id + OLS corroboration + per-gene PMID links) — REGISTERED_DEFAULT_OFF: never in the default
    all in any state, reachable only via explicit library=k9_ocs queries;
    [KB9ACT t_abfebe59, PI 2026-09-30] current state ACTIVE_ON_DEFAULT: the default all includes
    k9_ocs (the REGISTERED_DEFAULT_OFF above is the historical registration state); env
    EYEKB_ACT_K9=0|false|off|no reverts to the five libraries.
    Activation requires the §10-6 mandatory run + separate PI approval; the masking/assembly rule v2
    sidecar _k9_ocs_rules_overlay_v1.json is inert data (not read by the MCP runtime)).
    Give genes → which cell types the genes hit + class ranking (n_shared);
    give cell_type → the marker list of that class (Micro/RPE attach detail; membrane classes attach
    provenance);
    give neither → return the class inventory. library=retina exactly reproduces the old P1 behavior.
    First step of the annotation workflow: never go online before checking local.
    Since t_d6f2a0a0: when a soft-review rule hits, the response body may attach soft_flags.notes
    (rod_bc_review / mural_crosstalk) — optional review clues only, no new naming/abstention/exclusion
    conditions, forbidden in scoring; env switch EYEKB_MCP_SOFTFLAGS=0|false|off|no disables the whole
    feature (the key does not appear when off).
    Since B5IMPL t_8960c7e0 (0.6-kbgov5, default ON): genes-mode attaches cross-species governance —
    the response body adds input_species (mouse_confirmed|mouse_suspected|human_assumed, G1 frozen
    threshold T=0.4); for mouse-derived input (confirmed∨suspected) the named ranking is cleared:
    celltype_ranking=[], original entries fully moved to unranked_candidates + top-level
    no_named_ranking_for='mouse_input' + species_evidence; entries with
    shared_genes ⊆ {GLUL,VIM,CLU} attach no_naming_claim=true (ordering unchanged). Interpreters must
    not use no_naming_claim/cross-species entries as the basis for identity naming (carried by
    ANNOTATION_PROTOCOL). Env switch EYEKB_KBGOV_B5=0|false|off|no reverts to the byte-equal pre
    baseline in the full state.
    [SPECROUTE t_b9952795 · USER_DIRECTIVE_20261012 §三③] genes-mode species routing, three-source
    priority: species (explicit param) > volume_species/volume_id (volume registry
    kb/species_route/) > symbol morphology (evidence families E1 Gm/Rik + E2 non-identity
    ortholog mouse-side symbols + E3 quorum gate; the case-convention channel is demoted to an
    auxiliary band). Forced mouse path: celltype_ranking=[] + unranked_candidates +
    no_named_ranking_for='mouse_input'; when no source can decide → species_unresolved=true +
    species_review_required=true (never silently assume human). New keys: species_route /
    species_source / species_evidence_detail (+ the two undetermined flags); existing key
    values and ordering/entries are unchanged. Escape door EYEKB_SPECIES_ROUTE
    ∈{1,true,on,yes}=ON (opt-in, inverted); unset/empty/other = OFF = the byte-exact pre-wiring
    state. Criterion source = W2_SPROUTE/SPEC_SPECIES_ROUTING.md.
    library=retina_v7 (KB10 t_50003494 registration): retina vascular/myeloid increment, 10
    entries, REGISTERED_DEFAULT_OFF (explicit routing only); library=retina_dev (RW2
    t_70f6340a / DEV-ACT t_f7d4985e): the v9.1 dev panel, 14 entries — on this surface it is
    reachable via explicit library=retina_dev only (the dev-axis auto-merge is a D-side DEV-ACT
    wiring, not part of this backflow)."""
    resp = core.query_marker(genes=genes, cell_type=cell_type or None,
                             library=library or "all",
                             species=species or None, volume_id=volume_id or None,
                             volume_species=volume_species or None, tissue=tissue or None)
    _trace_args = {"genes": genes, "cell_type": cell_type, "library": library}
    if species or volume_id or volume_species:
        _trace_args.update({k: v for k, v in (("species", species), ("volume_id", volume_id),
                                              ("volume_species", volume_species)) if v})
    if tissue:
        _trace_args["tissue"] = tissue
    calllog.trace("query_marker", _trace_args, resp)
    return resp


@app.tool()
def get_tissue_composition(species: str, tissue: str, disease: str = "",
                           development_stage: str = "") -> dict:
    """Composition baseline (interpretation layer): cell composition list + proportion
    intervals + per-entry provenance (PMID/dataset + evidence level) for this species and
    tissue.
    species=human|mouse; tissue=retina|fibrovascular_membrane|...; disease optional (e.g.
    'proliferative diabetic'). Call this tool before annotation to contrast "what the tissue
    should contain, and roughly how much"; out-of-interval components → per flags judge
    expected/unexpected/contamination-suspect and raise a flag.
    development_stage (KB2c developmental axis, mind that it is required): empty/adult = the
    adult master file (adult-only, donor>=18y; the donor-level distribution has non-adult
    donors removed, row by row in the returned stage_disclosure/excluded_nonadult_units);
    fetal|developing = returns the transition-state concept entry — the adult bucket must not
    answer fetal questions by proxy (PI red line, even for the same tissue);
    unknown = only entries in disclosure files without an age column (e.g. GSE158629 RPE).
    Red line: contrast and QC flags only; feeding into any scoring is forbidden; the mixed-
    caliber v1.0 old numbers may only carry the adult_pool contrast-file identity."""
    resp = core.get_tissue_composition(species, tissue, disease, development_stage)
    calllog.trace("get_tissue_composition",
                  {"species": species, "tissue": tissue, "disease": disease,
                   "development_stage": development_stage}, resp)
    return resp


@app.tool()
def get_disease_prior(disease: str, tissue: str = "") -> dict:
    """Disease prior (interpretation layer): expected cell×status matrix + unexpected flags +
    contamination flags + marker signature + provenance.
    disease='PDR'/'proliferative diabetic retinopathy'/... (aliases built in); tissue
    optionally filters the tissue side (fibrovascular_membrane/vitreous/retina_adjacent).
    Prior ≠ truth: when it clashes with the data → output the clash list and escalate; do not
    force a fit; feeding into any scoring is forbidden."""
    resp = core.get_disease_prior(disease, tissue)
    calllog.trace("get_disease_prior", {"disease": disease, "tissue": tissue}, resp)
    return resp


@app.tool()
def explain_annotation(cell_type: str, tissue: str = "", top_k: int = 5) -> dict:
    """Evidence trail behind a cell-type label: the markers that identify it, the knowledge-base
    library it comes from, the pages that describe it, any textbook edition+page the definition
    comes from, and the papers that back it.

    cell_type: the label to explain (e.g. "RPE", "Muller glia", "lens fiber cell").
    tissue: optional filter over the attached citations.
    top_k: how many citations to return.

    Each citation carries PMID + journal + year and resolves inside the corpus shipped with this
    server, so a reader can check the trail without network access. This is the tool to call when
    writing up an annotation and the citation has to be shown next to the label.
    Disclosure surface: not an input to any score, weighting, ranking or confidence measure.
    """
    resp = core.explain_annotation(cell_type, tissue=tissue or None, top_k=top_k)
    calllog.trace("explain_annotation",
                  {"cell_type": cell_type, "tissue": tissue, "top_k": top_k}, resp)
    return resp


@app.tool()
def query_cell_state(state: str = "", applies_to: str = "", genes: str = "",
                     disease: str = "", tissue: str = "", species: str = "",
                     tier: str = "") -> dict:
    """Disease / pathological STATE markers. This is the question the healthy-tissue annotators
    (CellTypist, scType and friends) do not answer: not "what cell is this" but "what state is
    this cell in".

    No arguments → the state inventory (7 states + 4 contamination flags, with the parent
    identity each state hangs off).
    state        : an id or name, e.g. "EYEKBC-0004", "heme stress", "lipid_laden",
                   "pathological endothelial", "myofibroblast transition", "reactive glia"
    applies_to   : an identity concept id or name, e.g. "EYEKBC-0001", "macrophage",
                   "endothelial" — returns the states that can annotate that identity
    genes        : gene list (comma or space separated, human or mouse symbols) — reverse
                   lookup of which states those genes hit
    disease / tissue / species / tier : scope filters; tier is one of
                   disease_specific | disease_enriched | disease_associated

    HARD RULE, and it is not a style note: a state annotates an identity and never replaces one.
    Every entry carries not_a_standalone_identity=true; these results must not be used as a
    cell-type call and must not enter any identity score, ranking or label decision.
    Every entry also carries its claim record — what the evidence supports, under which
    condition, against which comparator, and what it explicitly cannot support — plus a
    specificity tier assigned from that claim's own limits. No state in the library reaches
    disease_specific; nothing here may be described as a disease-specific marker.
    """
    genes_list = None
    if genes:
        genes_list = [g for g in genes.replace(",", " ").split() if g]
    if not any([state, applies_to, genes_list, disease, tissue, species, tier]):
        resp = states.inventory()
    else:
        resp = states.query_state(state=state or None, applies_to=applies_to or None,
                                  genes=genes_list, disease=disease or None,
                                  tissue=tissue or None, species=species or None,
                                  tier=tier or None)
    calllog.trace("query_cell_state",
                  {"state": state, "applies_to": applies_to, "genes": genes,
                   "disease": disease, "tissue": tissue, "species": species, "tier": tier},
                  resp)
    return resp


def _disease_state_description():
    """工具描述从库里现算（2026-11-20 卡 t_e64c61ca，方案 A）——不许再写死版本数字。

    旧描述写死「34 entries / 9 diseases / 244 genes」，库升到 v2.9 后每一句都是假的。
    现在所有计数、疾病名单都从当前加载的库文件读；换版本（含 EYEKB_STATES_V2_FILE 回退）
    描述自动跟着变，不会出现「描述与库不一致」。
    """
    inv = states.inventory_disease_states()
    pf = inv['pointer_file']
    ptr = inv['pointer_layer']
    inf = inv['inference_layer']
    no_core = inv['no_core_diseases']
    with_core = inv['diseases_with_core_entries']
    core_pairs = ', '.join('%s %d' % (k, v) for k, v in with_core.items())
    return f"""Disease-state markers mined from the EyeKB literature corpus: disease x state x parent
identity, every gene carrying the papers that support it.

No arguments → library inventory read LIVE from the loaded library file:
    file          : {pf['file']}
    version       : {pf['version']}
    sha256        : {pf['sha256']}
    load-bearing  : {inv['load_bearing_entry_count']} entries over {len(with_core)} diseases ({core_pairs})
    pointer layer : {ptr['n_entries']} entries / {ptr['n_gene_rows']} gene rows (single-paper pointers)
    inference     : {inf['n_genes']} genes (paper-level identity inference)
    no-core       : {len(no_core)} diseases → {' / '.join(no_core)}
    rollback      : env {pf['rollback']['env_var']} points this whole layer at any other version
                    (previous default {pf['rollback']['previous_default']} = {pf['rollback']['previous_default_version']})
The four counts are this version's accounting and are three separate numbers — never add them.
CAVEAT on counting: `coverage` on this response is derived from the loaded file's own
coverage_v29 block when it has one; files that predate that block carry only the embedded
`coverage`, which is then authoritative. Either way the inherited snapshot, when present, is
returned separately as coverage_legacy_do_not_quote for audit and must never be quoted as the
current counts. The pointer-layer total counts CANDIDATES and overlaps the library's own
single-paper rows — it is not a partition of the file, so never add the layers into a "total".

disease      : any registered disease or alias (AMD, nAMD, DR_PDR, PDR, GLAUCOMA, UVEITIS, PVR,
               ERM, RD, CATARACT, ROP, KERATOCONUS, DRYEYE, MYOPIA, RP, OPTICNEURITIS, ...)
state        : state program or alias — microglia, gliosis, EMT, endothelial, fibrosis,
               pericyte, astrocyte, tcell, macrophage, complement, senescence, hypoxia,
               epithelial_stress (also 炎症 / 纤维化 / 补体 / 缺氧 / 衰老)
identity     : parent identity, e.g. RPE, MG, Micro, Endo, Fibroblast, Pericyte
genes        : gene list — reverse lookup: which disease-state programs those genes hit
tier         : A (>=3 supporting papers) or B (exactly 2)
specificity  : state_restricted | state_shared | pan_disease_generic

RESULT STATUS — `status` is always present and answers "is there anything to use here":
    OK                     load-bearing entries exist and match the filters
    NO_CORE_ENTRY          this disease has ZERO enrichment-tested load-bearing entries
                           ({' / '.join(no_core)}). Pointer rows are still listed, but they
                           cannot carry a state call. This is a real answer, not an empty page.
    NO_ENTRY_FOR_IDENTITY  the disease has load-bearing entries but none declares that identity
    UNKNOWN_DISEASE        the disease token was not resolved at all (fail-closed)
    LIBRARY_INVENTORY      bare call

THREE LAYERS, NEVER SUMMED (read this before quoting any number):
  1. load_bearing entries ({inv['load_bearing_entry_count']}): passed the enrichment test inside the
     library. Still literature-curated, still NOT validated in an independent cohort.
  2. pointer_layer ({ptr['n_entries']} entries / {ptr['n_gene_rows']} gene rows): SINGLE-PAPER
     pointers, not independently replicated. Quoting one requires the wording
     "single paper, not independently replicated". Not a state marker, not a direction claim,
     never load-bearing, never input to the identity scorer.
  3. inference_layer ({inf['n_genes']} genes): the cell identity comes from paper-level binding /
     unique-identity inference, not an in-sentence naming → NOT tier A, never load-bearing.
  Pointer and inference rows are returned under *_not_load_bearing keys with load_bearing=false.

HOW TO READ THE RESULT — this matters more than the genes:
  evidence_type is literature_curated_not_independently_validated. Every panel here was
  mined from what papers report; none was shown to discriminate a disease state in an
  independent cohort (our own three-cohort test failed: one cohort untestable, one
  age-confounded, one sign-reversed). Genes labelled pan_disease_generic (TNF, C3, NLRP3
  and friends) appear in dozens of entries and must not be used to claim disease
  specificity — read state_restricted genes for that.
HARD RULE: a state annotates an identity and never replaces one. These results must not be
used as a cell-type call and must not enter any identity score, ranking or label decision.
"""


def query_disease_state(disease: str = "", state: str = "", identity: str = "",
                        genes: str = "", tier: str = "", specificity: str = "",
                        limit: int = 10) -> dict:
    genes_list = None
    if genes:
        genes_list = [g for g in genes.replace(",", " ").split() if g]
    if not any([disease, state, identity, genes_list, tier, specificity]):
        resp = states.inventory_disease_states()
    else:
        resp = states.query_disease_state(
            disease=disease or None, state=state or None, identity=identity or None,
            genes=genes_list, tier=tier or None, specificity=specificity or None,
            limit=limit)
    calllog.trace("query_disease_state",
                  {"disease": disease, "state": state, "identity": identity, "genes": genes,
                   "tier": tier, "specificity": specificity, "limit": limit}, resp)
    return resp


# 描述在注册前从库里现算，注册时 add_tool 读的就是 __doc__（不写死任何数字）。
query_disease_state.__doc__ = _disease_state_description()
app.tool()(query_disease_state)


def _two_layer_description():
    inv = states.inventory_disease_states()
    pf = inv['pointer_file']
    no_core = inv['no_core_diseases']
    with_core = inv['diseases_with_core_entries']
    return f"""Two-layer annotation: cell identity AND disease state, as two separate keys.

WHY THIS TOOL EXISTS: off-the-shelf annotators (CellTypist, scType) answer "what cell is
this" against healthy reference atlases; none of them answer "what state is this cell in"
for a disease. This tool answers the second question WITHOUT touching the first.

    Step 1  identity  : exactly the production identity call (query_marker, unmodified).
                        Its label, ranking and abstain rule are passed through verbatim.
    Step 2  state     : given that decided identity + a disease context, which state
                        programs does the literature layer support for it.
    Step 3  response  : two keys that never merge —
                          cell_type      string or null   (identity layer's answer)
                          disease_state  object           (state layer's answer)

INPUTS — TWO SEPARATE GENE CHANNELS (do not feed the same list to both)
    genes        the identity layer's input. Genes that characterise the cell (e.g. this
                 cluster's top markers). Used for candidate ranking only.
    state_genes  the state layer's input. The genes actually detected in this cell (or
                 this cluster). Used for panel detection only. Omit it and the identity
                 list is reused, which usually starves the state layer — the response
                 then reports input_channels.mode = "shared" so you can see it.

WHAT YOU GET BACK
    cell_type / identity.label   the identity call; null when the identity layer abstains
    identity.mode                production_query_marker | caller_supplied_identity
    identity.verdict             CALL | ABSTAIN | CALLER_DECIDED
    input_channels.mode          shared | separate  (which genes each layer saw)
    disease_state.status         OK | NO_ENTRY_FOR_IDENTITY | NO_CORE_ENTRY |
                                 IDENTITY_ABSTAINED | NO_IDENTITY | UNKNOWN_DISEASE
    disease_state.annotations[]  load-bearing rows only; each carries disease, state_program,
                                 parent_identity, evidence_tier, pmids, not_independently_validated
    disease_state.pointer_entries_not_load_bearing[]     single-paper pointers (never load-bearing)
    disease_state.inference_records_not_load_bearing[]   identity-inferred genes (never load-bearing)

CURRENT COVERAGE (read live from {pf['file']}, version {pf['version']})
    diseases with load-bearing entries : {len(with_core)} ({', '.join('%s %d' % (k, v) for k, v in with_core.items())})
    diseases returning NO_CORE_ENTRY   : {len(no_core)} ({' / '.join(no_core)})
    Never describe this as covering all {len(inv['coverage_v29'].get('diseases') or []) if inv.get('coverage_v29') else 'registered'} diseases.

HARD RULES (not negotiable)
  * state never replaces identity: cell_type comes from step 1 and is never rewritten by step 2
  * state rows never enter any identity score, candidate ranking, tie-break or abstain rule
  * a disease with no load-bearing entry returns NO_CORE_ENTRY — never an empty page, and
    never a single-paper pointer dressed up as a state call
  * every state row is literature_curated_not_independently_validated
"""


def annotate_disease_state(genes: str = "", disease: str = "", identity: str = "",
                           species: str = "", tissue: str = "", state_genes: str = "") -> dict:
    genes_list = [g for g in genes.replace(",", " ").split() if g] if genes else None
    state_list = [g for g in state_genes.replace(",", " ").split() if g] if state_genes else None
    resp = states.annotate_two_layer(
        genes=genes_list, disease=disease or None, identity=identity or None,
        species=species or None, tissue=tissue or None, state_genes=state_list)
    calllog.trace("annotate_disease_state",
                  {"disease": disease, "identity": identity, "genes": genes,
                   "state_genes": state_genes, "species": species, "tissue": tissue}, resp)
    return resp


annotate_disease_state.__doc__ = _two_layer_description()
app.tool()(annotate_disease_state)


_ANNOTATE_MATRIX_DOC = """annotate_matrix — independent second judge for cell-type identity, driven by a reference mapping tree.

WHY THIS IS A SEPARATE TOOL (not a field on query_marker)
    A mapping tree must be run on the expression matrix itself. query_marker only receives a gene
    list, so it cannot produce this channel's answer at all. Keeping the two on separate tools is
    deliberate: the tree's call is a second opinion, never evidence that feeds the marker ranking.

WHAT YOU GIVE IT
    matrix_path   absolute path to a .h5ad matrix on this machine (the tree needs cells, not genes)
    tree_id       optional; if omitted, the tree is resolved from tissue/species/stage with an exact
                  match only. An ambiguous tissue returns "tree_not_covered" instead of guessing.
                  If tree_id is given TOGETHER WITH tissue or species, the combination must agree
                  with the registry (same folding table as the resolver); a disagreement returns
                  "tree_mismatch" with per-field reasons instead of silently running the wrong
                  tree. Measured cost of not checking: a mouse matrix sent through the human
                  retina tree returned status=ok with 35 cluster rows, p_top1 ~0.98, and 0%
                  agreement against the correct mouse tree.
    tissue / species / stage / scope   select the tree when tree_id is empty; when tree_id is
                  given they act as a consistency check on it (see above). tissue is folded onto the
                  registry's tissue keys with a fixed table (iris/lens -> anterior segment,
                  ciliary body/trabecular meshwork -> ciliary body, cornea/ocular surface/sclera ->
                  cornea, RPE/choroid -> RPE+choroid). Anything not in that table returns
                  tree_not_covered rather than guessing. scope accepts the registry's scope_key
                  directly (retina, optic_nerve, ciliary_tm_uvea, cornea_ocularsurface,
                  chorioretinal, mouse_MRCA).
    min_cells     clusters below this size are returned under dropped_clusters and never counted
                  (default 50, matching the pre-registered probe convention)
    with_top_genes  also return per-cluster top markers (slower; they are what you would feed to
                  query_marker if you want the two channels side by side)

WHAT YOU GET BACK
    clusters[]    one row per cluster: tree_top1, tree_cl (Cell Ontology), leaf_layer, p_top1,
                  vote_frac, off_tree_p, leaf_to_cl_confidence, verdict
    verdict       judged | tree_not_covered | unmappable_leaf | below_min_cells
    timings       read / cluster / tree / engine seconds, all measured on this call

CALIBER (do not shortcut these)
  * off_tree_p is a confidence number only. It is NOT a criterion for "outside the tree" — a tree
    can be confident and wrong, and on single-layer trees the value is degenerate.
  * verdict=tree_not_covered and unmappable_leaf mean "cannot be judged", never "the tree was wrong".
  * leaf_layer=absent(single-layer) marks a single-layer tree; do not compare its depth with a
    two-layer tree.
  * Every tree shipped here is trained on internal / mixed hold-outs. None is an external,
    study-level validation. Readings are agreement-with-author-annotation, not clinical accuracy.
"""


def annotate_matrix(matrix_path: str = "", tree_id: str = "", tissue: str = "",
                    species: str = "", stage: str = "", scope: str = "",
                    n_processors: int = 4, min_cells: int = 50,
                    with_top_genes: bool = False) -> dict:
    resp = treematrix.annotate_matrix(
        matrix_path=matrix_path, tree_id=tree_id or "", tissue=tissue or "",
        species=species or "", stage=stage or "", scope=scope or "",
        n_processors=n_processors, min_cells=min_cells,
        with_top_genes=bool(with_top_genes))
    calllog.trace("annotate_matrix",
                  {"matrix_path": matrix_path, "tree_id": tree_id, "tissue": tissue,
                   "species": species, "stage": stage, "scope": scope,
                   "min_cells": min_cells,
                   "with_top_genes": bool(with_top_genes)}, resp)
    return resp


annotate_matrix.__doc__ = _ANNOTATE_MATRIX_DOC
app.tool()(annotate_matrix)


if __name__ == "__main__":
    app.run(transport="stdio")
