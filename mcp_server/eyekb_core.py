#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EyeKB tool kernel (pure implementation of the three tools, decoupled from the MCP transport layer)

Discipline red lines (inherited from KB_SPINOUT_MCP_DESIGN_v0 §6 + USER_DIRECTIVE_20260923):
1. The evidence service never enters scoring — this module only provides retrieval/page/marker facts;
   no consumer may use the returned content as classification-scoring input (Claude5 frozen ruling,
   service-level red line).
2. Copy, never move — all paths this module reads: on the EyeKB side they are P0/P1a copies; the RAG
   library and embedding model reference the current OcularKB paths during P1 (read-only).
3. Marker-query order mechanized: query_marker is the first step of the annotation workflow; never go
   online before checking local.
"""
import gzip
import json
import os
import re
import sys
from pathlib import Path

EYEKB_ROOT = Path(__file__).resolve().parents[1]          # /mnt/D/EyeKB
CLIENTS = EYEKB_ROOT / "clients"
KB = EYEKB_ROOT / "kb"
VK_DIR = (KB / "vk_literature_index").resolve()
MARKER_JSON = KB / "markers" / "markers_v4.1_clean.json"
POINTER_YAML = KB / "literature_db" / "EYEKB_DB_POINTER.yaml"

# Soft-review hint layer (t_d6f2a0a0 / D4): appends notes only after existing results; changes no
# candidate/ordering/score
import softflags as _sf  # noqa: E402
# [SPECROUTE t_b9952795 · USER_DIRECTIVE_20261012 §三③] L1 species-route resolution layer
# (three-source priority + evidence families + forced mouse path). opt-in escape door
# EYEKB_SPECIES_ROUTE (unset = OFF = the byte-exact pre-wiring state); the sole authoritative
# criterion source = plans/x10_improve_20261012/W2_SPROUTE/SPEC_SPECIES_ROUTING.md.
import species_route as _species_route  # noqa: E402
# Query-rewrite layer (2026-10-03): Chinese query → English search expression; env EYEKB_CN_REWRITE
# default OFF; in the off state rewrite_query passes through with zero touching. Missing file/bridge =
# inert zero-disturbance state, external machines run as usual.
try:
    import rewrite_cn as _rw  # noqa: E402
except Exception:
    _rw = None

# Read-only constants on the OcularKB side (P1 references current paths; after the P2 physical
# migration, repoint to EyeKB-local)
OCULARKB_RAG = Path("/mnt/D/OcularKB/ocularkb/rag")
DEFAULT_DB_DIR = OCULARKB_RAG / "literature_db" / "v2.4.2_2026-09"  # 2026-10-01 audit fix: last fallback aligned with the default library (the old value v2.0 was a pre-switch leftover)

# Import the copied retrieval kernel (verbatim copy of ocularkb/rag/scripts/stage3_retrieve.py)
sys.path.insert(0, str(CLIENTS / "ocularkb" / "rag" / "scripts"))
import stage3_retrieve as _s3  # noqa: E402


# ---------------------------------------------------------------- Tool 1
# Default-DB resolution chain (external-machine usability fix, 2026-09-30, PI "upload it once it
# passes verification" wave):
# 1) env EYEKB_DB_DIR  2) pointer role:default entry (absolute or repo-root relative) if it exists
# 3) the repo's only corpus (auto-discovered right after a Release unpack)  4) production hard-coded
# fallback path (behavior identical to the old version)
def _default_db_dir():
    env = os.environ.get("EYEKB_DB_DIR")
    if env:
        return env
    try:
        txt = POINTER_YAML.read_text(encoding="utf-8")
        cur_path = None
        for ln in txt.splitlines():
            s = ln.strip()
            if s.startswith("path:"):
                cur_path = s.split("path:", 1)[1].strip()
            elif s.startswith("role:") and "default" in s and cur_path:
                p = Path(cur_path)
                if not p.is_absolute():
                    p = KB.parent / cur_path
                if p.is_dir():
                    return str(p)
    except Exception:
        pass
    for base in (KB / "literature_db", KB.parent / "literature_db"):
        if base.is_dir():
            cands = sorted(d for d in base.iterdir()
                           if d.is_dir() and (d / "chunks.parquet").is_file())
            if len(cands) == 1:
                return str(cands[0])
    return str(DEFAULT_DB_DIR)


def search_literature(cell_type, species=None, tissue=None, top_k=5,
                      query=None, db=None, dev_stage=None, gene=None):
    """Literature-snippet retrieval: passes through to stage3_retrieve.retrieve().

    db: None → resolve the library via the _default_db_dir() chain; or an explicit directory path.
    The species/tissue/cell_type three-way filter passes through (landed per Claude5 review request).

    dev_stage: "" / "any" / None → the default adult face (the developmental-axis gate excludes
    fetal-only and developing-only papers there). "fetal_developing" | "adult" | "unknown" → paper-level
    hard filter on that stage; the gate stands down so the stage's own papers stay reachable
    (fetal/developing material is listed separately, never deleted). Without this pass-through the
    gate would be a one-way door: fetal work excluded from the adult face and unreachable by request.

    Same-study de-duplication (2026-10-27): where a study sits in the library as both a preprint and
    its published version, the answer keeps the published copy and drops the preprint, so one study
    uses one slot. Display-only -- the library keeps both records and nothing is re-ranked beyond the
    freed slot. High-confidence pairs only (map built from the library by build_preprint_pairs.py);
    switch EYEKB_PREPRINT_DEDUP=0 restores the pre-feature answer exactly.

    gene: optional marker symbol to steer the query with (card t_05e9bfb0, P-2). None / "" → the
    query is exactly what it was before: byte-identical default, no key added to the response. A
    non-empty symbol is written into the query sentence — the shipped template becomes
    "{cell_type} marker genes {gene} {tissue or 'retina'} single cell RNA sequencing", and an
    explicit `query` gets the symbol appended — so retrieval can reach the passages that actually
    name that gene. It is a retrieval-side hint ONLY: it changes which passages come back, never a
    score, a threshold or a verdict, and the response echoes the query it used under `query` (plus
    `gene`) so the call is auditable. Filling a passage with a gene mention does not make it
    support an annotation claim.
    """
    db_dir = str(db) if db else _default_db_dir()
    gene_hint = (gene or "").strip()
    if gene_hint:
        if query:
            query = f"{query} {gene_hint}"
        else:
            query = (f"{cell_type} marker genes {gene_hint} {tissue or 'retina'} "
                     f"single cell RNA sequencing")
    # Query-rewrite layer wiring point: rewrite only when an explicit query exists and the switch is
    # on; off/empty query → zero touching.
    query_used, rw_meta = (query, None)
    if _rw is not None and query:
        query_used, rw_meta = _rw.rewrite_query(query)
    res = _s3.retrieve(cell_type, species=species or None, top_k=int(top_k),
                       query=query_used or None, tissue=tissue, db_dir=db_dir,
                       dev_stage=(dev_stage or None))
    # K3 additive join-table: attach inclusion_reason (intake-reason categorization) to each hit;
    # retrieval semantics untouched
    try:
        rm = _reason_map()
        for hit in (res or {}).get("results", []):
            tag = rm.get(str(hit.get("pmid")))
            if tag:
                hit.update(tag)
    except Exception:
        pass
    if rw_meta is not None and isinstance(res, dict):
        # auditable disclosure key that exists only when the switch is on (off-state responses gain no keys)
        res["rewrite_meta"] = rw_meta
    if gene_hint and isinstance(res, dict):
        # auditable: only present when the caller asked for a gene (gene=None adds no key at all)
        res["gene"] = gene_hint
    return res


# ---------------------------------------------------------------- Tool 2
_PAGE_RE_OK = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")

def list_kb_pages():
    """Index-page listing inside the whitelisted directory."""
    out = []
    for p in sorted(VK_DIR.glob("*.md")):
        kind = ("index" if p.name == "INDEX.md"
                else "tissue" if p.name.startswith("tissue-")
                else "topic")
        out.append({"page": p.stem, "scope": kind, "file": p.name})
    return out


def _first_heading(path):
    """First markdown heading of a page, used only by the summary view."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                s = line.strip()
                if s.startswith("#"):
                    return s.lstrip("#").strip()
                if s:
                    return s[:80]
    except OSError:
        return None
    return None


def get_kb_page(scope, name="", summary=False):
    """Read raw VK index pages. Whitelist anti-traversal:
    - only *.md inside kb/vk_literature_index/ allowed
    - name allows only [A-Za-z0-9_-]; after resolution the realpath must still be inside the
      whitelisted directory

    summary=True returns the page inventory (one row per page: title, path, size) instead of the
    full text. The catalogue page runs to ~139k characters, which is more than a caller usually
    wants when it only needs to see what exists. summary only reshapes the response; it never
    changes which pages are visible or how they are addressed, and the default path
    (summary=False) is byte-identical to before.
    """
    scope = (scope or "").strip().lower()
    name = (name or "").strip()
    if summary:
        rows = []
        for p in list_kb_pages():
            fname = p["file"] if isinstance(p, dict) else os.path.basename(str(p))
            f = (VK_DIR / fname).resolve()
            ok = f.is_file()
            rows.append({
                "page": p.get("page") if isinstance(p, dict) else fname,
                "scope": p.get("scope") if isinstance(p, dict) else None,
                "exists": ok,
                "chars": f.stat().st_size if ok else None,
                "title": _first_heading(f) if ok else None,
            })
        return {"scope": "summary", "n_pages": len(rows), "pages": rows}
    if scope == "index":
        fname = "INDEX.md"
    elif scope == "topic":
        fname = f"{name}.md"
    elif scope == "tissue":
        fname = f"tissue-{name}.md" if not name.startswith("tissue-") else f"{name}.md"
    else:
        return {"error": f"scope must be index|topic|tissue, got: {scope!r}",
                "available": list_kb_pages()}
    if not all(c in _PAGE_RE_OK for c in name) and scope != "index":
        return {"error": f"name contains illegal characters (whitelist [A-Za-z0-9_-]): {name!r}"}
    target = (VK_DIR / fname).resolve()
    # Double insurance: realpath prefix check (guards against ../ and symlink escapes; the check is
    # kept even on NTFS where symlinks are absent)
    if not str(target).startswith(str(VK_DIR) + os.sep) and target != VK_DIR:
        return {"error": "path traversal rejected (white-list enforcement)"}
    if target.suffix != ".md" or not target.is_file():
        return {"error": f"page not found: scope={scope} name={name}",
                "hint": "use the list view first: the returned available field enumerates all pages",
                "available": list_kb_pages()}
    return {"scope": scope, "name": name, "file": str(target),
            "content": target.read_text(encoding="utf-8")}


# ---------------------------------------------------------------- Tool 3
# Multi-marker-library support (P1opt-O4, closed-v1 pending-confirmation item 5):
#   library="retina"   → markers_v4.1_clean.json (exactly reproduces old P1 behavior)
#   library="membrane" → markers_membrane_v1.json (four panels membrane/vascular/stroma/immune)
#   library="retina_interneuron" → markers_v5_retina_interneuron.json (v5.0, KB5v2 t_9714f560 release;
#       BC/AC/HC generic core+subtype-anchor supplements, strict superset of v4.1; in single-library
#       queries the class names are the canonical names BC/AC/HC) [t_d07ab64f wiring]
#   library="all"      → merge of the active set (provenance listed per file; same-named classes are
#       presented as "<library>::<class>" alias rows per the disambiguation rule, registered-library
#       canonical names / semantics unchanged; v5-over-v4.1 takes exactly this form).
#       [ACT t_5d5853c9 · USER_DIRECTIVE_20260926 A1/A2/A5 activation switch, PI approved 2026-09-26]
#       The active set is controlled by env EYEKB_ACT_V6 (read per call, same style as softflags):
#         unset/non-off value = ON (activated default state): five libraries = the three active ones
#           + retina_v6 + face_v6.
#           retina_v6's 10 classes share names with v4.1 → merged as "retina_v6::<class>" alias rows;
#           face_v6 stromal Keratocytes/Fibroblast/Pericyte/Myofibroblast share names with membrane
#           → "face_v6::<class>" aliases; SMC plus Conj_epithelium_basal/superficial are new canonical
#           classes.
#           micro_detail/rpe_detail for Micro/RPE queries follow last-writer-wins by dbs load order →
#           in the ON state the v6 release-file detail is taken (repair-panel merge semantics, declared
#           done in the closing card).
#         ∈ {0,false,off,no} = OFF (reverted state): the three active libraries; responses are
#           canonical-serialization-equal to the pre_change baseline (A5 machine-readable acceptance,
#           sf13-style self-proof).
#       Hard-coded whitelist {retina_v6, face_v6} — lacrimal_v6 is banned from the default path in any
#       state (PI A3 ruling: not switched yet; only explicit library=lacrimal_v6 routing keeps the
#       t_e7ec73ab registration as-is).
#   —— explicit library routing (registered since t_38b99a15/t_e7ec73ab, reachable before activation;
#      activation changes its semantics not at all) ——
#   library="retina_v6" → markers_v6_retina_repair.json (v6.0-retina-repair: 10 classes' red-word
#       repairs + subtype_anchor_layer + microglia_repair; file read-only, body must not be edited)
#   library="face_v6"   → markers_v6_face_increment.json (v6.0-face: ocular-surface stromal 4 red-word
#       repairs + B1 new entries; no top-level markers key — derived by normalizing
#       stromal_repair/face_increment.core at load time, source file zero-modified;
#       granularity_note_stromal_caution is attached to hit classes)
#   library="lacrimal_v6" → markers_v6_lacrimal_increment.json (v6.0-lacrimal, KB8: lacrimal secretion/
#       duct/myoepithelial warning entries, 3 in total; likewise derived at load; reachable via
#       explicit queries only, never in the default all — PI A3 not switched yet)
#   library="k9_ocs" → markers_k9_ocs_increment.json (k9.0-ocs-registered-v1, KB9 plan-B ocular-surface
#       4 new entries: Melanocyte/Schwann/Conj_epithelium_suprabasal/Limbus_Sclera_fibroblast_C1, all
#       applicability=ocular_surface_only; each carrying CL id + OLS corroboration + per-gene PMID links.
#       [KB9REG-EXEC t_4bb75b26 · PI D17 approved registration, 2026-09-28 wave] REGISTERED_DEFAULT_OFF:
#       reachable via explicit routing only, never in the default all in any state (not in the
#       V6_DEFAULT_LIBS whitelist, same discipline as lacrimal_v6); activation requires the §10-6
#       mandatory run + separate PI approval — this registration contains no activation mechanism.
#       The companion masking/applicability + assembly rule v2 = the same-directory
#       _k9_ocs_rules_overlay_v1.json (inert data file: not read by this loader, not consumed by the
#       MCP runtime; consumption surface = evaluation/interpretation runs reading the file directly).
MARKER_DIR = (KB / "markers")
MARKER_LIBS = {"retina": MARKER_JSON,
               "membrane": MARKER_DIR / "markers_membrane_v1.json",
               "retina_interneuron": MARKER_DIR / "markers_v5_retina_interneuron.json",
               "retina_v6": MARKER_DIR / "markers_v6_retina_repair.json",
               "face_v6": MARKER_DIR / "markers_v6_face_increment.json",
    # lacrimal_v6 = KB8, the first ocular-adnexa entry library (t_e7ec73ab, 2026-09-25): 3 entries
    #   (secretion/duct/myoepithelial warning) + reference_layer; no top-level markers key — derived by
    #   normalizing lacrimal_increment.core at load (body zero-modified)
    #   [t_5d5853c9] PI A3 = not switched yet: banned from the V6_DEFAULT_LIBS whitelist, reachable via
    #   explicit routing only
    "lacrimal_v6": MARKER_DIR / "markers_v6_lacrimal_increment.json",
    # k9_ocs = KB9 plan-B ocular-surface 4 new entries (t_4bb75b26 registered, default OFF; the top-level
    #   markers key was derived and written at registration time, so loading reads it directly with no
    #   runtime derivation; copy-not-move with the build base file, whose sha is inside
    #   registration_provenance)
    "k9_ocs": MARKER_DIR / "markers_k9_ocs_increment.json",
    # retina_v7 = KB10 retina vascular/myeloid increment (t_50003494 registered, 2026-10-01):
    #   10 entries (Endo + arterial/venous/capillary partitions / Pericyte / SMC / Microglia /
    #   Macrophage / DAM_LAM / Endo_Patho), applicability=retina_only, per-gene PMID chains +
    #   OLS corroboration. REGISTERED_DEFAULT_OFF: not in the V6/K9 whitelist, the default all
    #   is zero-disturbance in any state; reachable only via explicit library=retina_v7;
    #   activation requires separate PI approval + the mandatory run + the Lukowski endothelium
    #   re-test (KB9ACT precedent). Rollback = delete this line + revert the server version
    #   pointer (see plans/kb10_retina_vascular_20261001/wire_diff).
    "retina_v7": MARKER_DIR / "markers_v7_panel_increment.json",
    # retina_dev = dev panel (v9.1-dev-panel-20261002; RW2 t_70f6340a double-pass; DEV-ACT
    #   t_f7d4985e registration + wiring): 14 entries = RPC/NRPC lineages + per-lineage
    #   precursors + TAC_proliferating/Retinal_Proliferating. SECTION B-6 scope on this surface =
    #   the library-registration row itself, so explicit library=retina_dev is reachable here;
    #   the dev-axis auto-merge (development_stage routing) is a D-side DEV-ACT wiring and is NOT
    #   part of this backflow. F3's off-domain probe already reads this path via DEV_PANEL_FILE.
    #   Rollback = delete this line (reverts to the pre-backflow dangling reference).
    "retina_dev": MARKER_DIR / "markers_v9_dev_retina.json",
    # antseg_v10 = non-retinal ocular-tissue increment (2026-10-20): 28 entries covering lens
    #   (epithelium/fibre), cornea (epithelium/endothelium/basal/transit-amplifying), conjunctiva
    #   (epithelium/goblet), trabecular meshwork, ciliary body (pigmented/non-pigmented epithelium,
    #   ciliary muscle), iris pigment epithelium, keratocytes, and the generic stromal / immune /
    #   vascular / neural classes that the retinal dictionary never carried.
    #   Candidate genes were harvested from the project literature corpus (3,869 papers) restricted
    #   to symbols present in the assay; the identity segment is ranked by literature support and the
    #   discrimination segment by target-vs-neighbour detection ratio. Every entry carries a CL id.
    #   REGISTERED_DEFAULT_OFF: not part of the default `all` set unless EYEKB_ACT_ANTSEG is set;
    #   activation of the default surface requires separate PI approval. Rollback = delete this line.
    "antseg_v10": MARKER_DIR / "markers_v10_antseg_increment.json",
    # optic_nerve_v12 = optic-nerve / optic-disc glia increment (2026-12-02):
    #   3 entries, each with a CL id — oligodendrocyte (CL:0000128, panel identical to the
    #   antseg_v10 registration, re-registered here because that copy is unreachable on optic nerve:
    #   antseg_guard demotes it with out_of_declared_tissue_scope), oligodendrocyte precursor cell
    #   (CL:0002453, new class), microglial cell (CL:0000129, snRNA-calibrated panel).
    #   Candidate genes harvested from the project literature corpus (3,869 papers) restricted to
    #   symbols in the assay, then validated per gene on CX15_optic_nerve_all with a pre-registered
    #   two-segment rule (anchor: detected in <=5% of the strongest neighbour; support: ratio>=3 and
    #   detection>=0.25). snRNA calibration note: anchor genes are naturally sparse in nuclear data
    #   (TMEM119 0.046, CX3CR1 0.193), so the anchor segment is gated on exclusivity, not absolute
    #   detection.
    #   A/B on the 5,805,655-cell coverage set: 130/153 -> 134/153 (+4, paired bootstrap CI95
    #   [1,8], P(delta>0)=0.985), no source decreasing. Rollback = delete this line.
    "optic_nerve_v12": MARKER_DIR / "markers_v12_optic_nerve_increment.json",
    # choroid_v16 = choroid increment (2026-12-03, card t_08cad4ee STEP-C): 7 classes the retinal /
    #   membrane / antseg dictionaries never carried (fibroblast / pericyte / SMC / choriocapillaris /
    #   artery / vein / melanocyte). Panels built from the pooled chorioretinal volume (612,646 cells /
    #   52 donors / author_cell_type; donor-group-equal CPM log2FC; exclusive-first ranking; top 20;
    #   housekeeping genes excluded). Registered on the default `all` route; rollback = delete this
    #   line + the whitelist row below.
    "choroid_v16": MARKER_DIR / "markers_v16_choroid_increment.json",

    # lensiris_v11 = the lens/iris declared-gap increment (2026-10-21): 3 entries carrying the
    #   author-side class names that `docs/TISSUE_COVERAGE_DECLARATION.md` records as absent from
    #   the vocabulary (anterior lens cell CL:0002223, secondary lens fiber CL:0002225, pigmented
    #   epithelial cell CL:0000529). Candidate genes were harvested from the project literature
    #   corpus; identity segment ranked by paper support, discrimination segment by
    #   target-vs-neighbour detection ratio. REGISTERED_DEFAULT_OFF and NOT in any whitelist, so
    #   the default `all` route is byte-identical in every state; reachable only by naming
    #   library="lensiris_v11". Merging it into `all` needs its own admission guard and separate
    #   PI approval. Rollback = delete this line.
    "lensiris_v11": MARKER_DIR / "markers_v11_lensiris_increment.json",
    # holefill_v12 = the measured-coverage-hole increment (2026-10-21): 17 entries carrying the
    #   Cell Ontology labels of the classes an external 28-volume / 721-cluster run measured as
    #   unanswered -- vascular endothelium in retina/choroid (CL:0000115 and the arterial, venous,
    #   arteriolar, capillary, fenestrated, vein and lymphatic partitions), macrophage and monocyte
    #   separated from microglia (CL:0000235 / CL:0000576 / the two monocyte children), a deepened
    #   retinal rod cell panel (CL:0000604, was 5 genes) and a deepened retinal pigment epithelial
    #   cell panel (CL:0002586). Candidate genes were harvested from the project literature corpus;
    #   identity segment ranked by paper support, discrimination segment by target-vs-neighbour
    #   detection ratio; genes of the shipped entry for the same ontology term are retained so the
    #   deepening does not lose identity genes. Two entries (classical / non-classical monocyte) do
    #   not clear the pre-registered coverage bar and are recorded as FAIL, not claimed.
    #   REGISTERED_DEFAULT_OFF and NOT in any whitelist, so the default `all` route is byte-identical
    #   in every state; reachable only by naming library="holefill_v12". Merging it into `all` needs
    #   its own admission guard and separate PI approval. Rollback = delete this line.
    # [RESTORED t_be11fd4a 2026-10-22] The registration line below was DROPPED by commit
    #   0312016 (card t_0c40c7b1) as a side effect of appending the next entry: the new block
    #   replaced the dictionary closing line, which was this entry. Restored here, with the
    #   default route proven byte-identical -- see
    #   docs/plans/activate_holefill_20261022/PREREG_ACTIVATION_HOLEFILL_20261022.md section 1b.
    "holefill_v12": MARKER_DIR / "markers_v12_holefill_increment.json",
    # onfibro_v13 = the optic-nerve fibroblast carrier (2026-10-22, card t_0c40c7b1): ONE entry,
    #   named by the Cell Ontology label of the generic family term it carries (CL:0000057
    #   `fibroblast`, resolved against the in-repo ontology release), holding the 10 genes of the
    #   shipped generic `Fibroblast` panel plus 2 genes of the motivating cluster's recorded window
    #   (BICC1, EYA2) so the family's coarse carrier can clear the >=2 shared-gene bar.
    #   Why it exists: kb/baselines/_tissue_class_crosswalk_v1.json excludes
    #   `Limbus_Sclera_fibroblast_C1` for optic_nerve, and with EYEKB_TISSUE_SCOPE on (default) that
    #   removal left the family with no reachable carrier at all, so a coarse-but-family-correct
    #   answer degraded to an abstention (measured: CX15_optic_nerve_all cluster 31, 1,822 cells,
    #   -2.53pp cell-weighted on that volume).
    #   REGISTERED_DEFAULT_OFF with an EMPTY whitelist: nothing is merged into `all` in any state,
    #   so the shipped default route is byte-identical; merging it needs its own measured harm line
    #   and separate PI approval. Rollback = delete this line and the file.
    "onfibro_v13": MARKER_DIR / "markers_v13_onfibro_increment.json",
    # subtype_v14 = the second-marker increment for the 26 one-gene-thick subtype panels
    #   (2026-10-22, card t_7509a1a2): 16 entries, one per literature-consensus retinal subtype the
    #   frozen consensus wave measured as having exactly one marker clearing its pre-registered gate,
    #   each named by the Cell Ontology label of the term it carries and holding the frozen panel plus
    #   at most 2 literature-sourced candidates (segment-level attribution against the in-repo
    #   literature corpus; every candidate carries its paper ids and its per-volume measurability in
    #   the file itself).
    #   Why the anchor line above is REPEATED in this replacement: the previous wave's append dropped
    #   that very line from the dictionary (measured: the default route raised KeyError onfibro_v13),
    #   so an append that does not echo its anchor is a known way to break the shipped surface.
    #   REGISTERED_DEFAULT_OFF with an EMPTY whitelist: nothing is merged into `all` in any state, so
    #   the shipped default route is byte-identical; merging it needs its own measured harm line and
    #   separate PI approval. Rollback = delete the subtype_v14 lines and the file.
    "subtype_v14": MARKER_DIR / "markers_v14_subtype_second_increment.json",
    # cl56_v15 = the corpus-supported Cell-Ontology child-term adoption (2026-10-24, card
    #   t_fabddb85): one entry per adopted (our class -> finer author-side CL term) pair, named by
    #   the frozen snapshot's own preferred name for the child term and carrying only that term's
    #   discriminating positive genes (parent-shared genes removed), so the finer name can be
    #   produced without re-stating the parent's identity genes. Scope, floor and acceptance rule:
    #   plans/cl56_adopt_20261022/PREREG_ADOPT_CL56_20261022.md.
    #   REGISTERED_DEFAULT_OFF with an EMPTY whitelist: nothing is merged into `all` in any state,
    #   so the shipped default route is byte-identical; merging it needs the pre-registered
    #   acceptance rule to pass and a separate PI decision. Rollback = delete this line and the file.
    #   The anchor line below is ECHOED because appending to this dictionary without echoing it is
    #   how `holefill_v12` was lost once (see the note above).
    "cl56_v15": MARKER_DIR / "markers_v15_cl56_increment.json"}

# [ACT t_5d5853c9] v6-merge whitelist for the default all — hard-coded; env values can only toggle the
# whole feature, never inject any library
V6_DEFAULT_LIBS = ("retina_v6", "face_v6")


def _v6_act_enabled():
    """env EYEKB_ACT_V6 ∈ {0,false,off,no} (casefold) = OFF revert; unset/any other value = ON activation."""
    v = (os.environ.get("EYEKB_ACT_V6") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


K9_DEFAULT_LIBS = ("k9_ocs",)  # [ACT t_abfebe59 · KB9ACT plan A (PI released 2026-09-30, obligation gates OB-1..5 all cleared; following the ACT-v6 discipline)] hard-coded whitelist — env values can only toggle the whole feature, never inject any library; lacrimal_v6 ban in any state is preserved


def _k9_act_enabled():
    """env EYEKB_ACT_K9 ∈ {0,false,off,no} (casefold) = OFF revert; unset/any other value = ON activation."""
    v = (os.environ.get("EYEKB_ACT_K9") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


# [ANTSEG t_antseg_v10] non-retinal increment whitelist.  Registered on the default `all` route as
# of 2026-10-20 (PI override, see `_antseg_act_enabled`).  Semantics: {0,false,off,no} = OFF;
# unset/empty/any other value = ON.
ANTSEG_DEFAULT_LIBS = ("antseg_v10",)


# [OPTICV12 2026-12-02] optic-nerve glia increment whitelist. On the default `all` route because the
# A/B gate (no source decreasing, +4/153) was met; {0,false,off,no} = OFF and reverts to the exact
# pre-change bytes (verified on 14 fixed queries, see plans/optic_nerve_fill_20261202/bytes_*.json).
OPTIC_V12_DEFAULT_LIBS = ("optic_nerve_v12",)

# [CHOROIDV16 2026-12-03 t_08cad4ee STEP-C] choroid increment whitelist. On the default `all` route
# because the STEP-C regression gates (153 groups / 82 four-probe clusters, both arms) show no source
# and no probe-set decrease; {0,false,off,no} = OFF and reverts to the exact pre-change route.
CHOROID_V16_DEFAULT_LIBS = ("choroid_v16",)


def _optic_v12_act_enabled():
    """env EYEKB_ACT_OPTIC — {0,false,off,no} = OFF; unset/empty/anything else = ON."""
    v = (os.environ.get("EYEKB_ACT_OPTIC") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


def _choroid_v16_act_enabled():
    """env EYEKB_ACT_CHOROID — {0,false,off,no} = OFF; unset/empty/anything else = ON."""
    v = (os.environ.get("EYEKB_ACT_CHOROID") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


# [ONFIBRO t_42df17c2 · W5e-1 registration · W5e-2 activation replay] whitelist for the optic-nerve
# fibroblast carrier.  W5e-1 (card t_706d8f99) registered the library with the whitelist EMPTY.
# W5e-2 (card t_e0034370) replays the 2026-10-22 PI-signed activation as ONE functional line: the
# constant is non-empty again, so ON merges the carrier into the default `all` route (MIGRATION_PLAN
# §3 conflict C1 / D8 -- this moves the shipped default face, hence a NEW-BASELINE PROPOSAL awaiting
# PI approval; branch w5e2-onfibro-20261221 stays local until then). Semantics follow the ACT-v6
# discipline: {0,false,off,no} = OFF (restores the W5e-1 default face byte-for-byte);
# unset/empty/anything else = ON. Rollback = set this back to `()`.
ONFIBRO_DEFAULT_LIBS = ("onfibro_v13",)


def _onfibro_act_enabled():
    """env EYEKB_ACT_ONFIBRO in {0,false,off,no} = OFF; unset/anything else = ON.

    W5e-2 (card t_e0034370): with the whitelist replayed non-empty (PI-signed 2026-10-22), ON means
    the optic-nerve fibroblast carrier joins the default `all` route, and OFF reproduces the W5e-1
    (empty-whitelist) default face byte-for-byte. The predicate is unchanged since W5e-1.
    """
    v = (os.environ.get("EYEKB_ACT_ONFIBRO") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


# [SUBTYPE2 t_7509a1a2] whitelist for the second-marker subtype increment.  EMPTY BY DESIGN: the
# registration is deliberately unreachable from the default `all` set, so this predicate exists to
# make the OFF state explicit and machine-readable rather than to open a route.  Semantics follow the
# ACT-v6 discipline so a future activation wave inherits an obvious shape:
# {0,false,off,no} = OFF; unset/empty/anything else = the value of this switch, which -- with an
# empty whitelist -- still merges nothing.
SUBTYPE_DEFAULT_LIBS = ()


def _subtype_act_enabled():
    """env EYEKB_ACT_SUBTYPE in {0,false,off,no} = OFF; unset/anything else = ON.

    ON still injects nothing: SUBTYPE_DEFAULT_LIBS is empty by design (card t_7509a1a2 red line --
    this registration may not change the default response bytes). The library is reachable by name
    only, and the panel it carries is a measurement artefact, not a shipped route.
    """
    v = (os.environ.get("EYEKB_ACT_SUBTYPE") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


# [CL56 t_fabddb85] whitelist for the corpus-supported child-term naming increment.  EMPTY BY
# DESIGN while the registration is measured: the increment is deliberately unreachable from the
# default `all` set, so this predicate exists to make the OFF state explicit and machine-readable.
# Semantics follow the ACT-v6 discipline so a future adoption step inherits the same shape:
# {0,false,off,no} = OFF; unset/anything else = ON, which with an empty whitelist still merges
# nothing.
CL56_DEFAULT_LIBS = ()


def _cl56_act_enabled():
    """env EYEKB_ACT_CL56 in {0,false,off,no} = OFF; unset/anything else = ON.

    ON still injects nothing while CL56_DEFAULT_LIBS is empty by design (card t_fabddb85: the
    registration may not change the default response bytes). The library is reachable by name only
    until the pre-registered acceptance rule passes on the recorded set and the whitelist is
    flipped in one recorded step, with EYEKB_ACT_CL56=0 remaining the documented kill switch.
    """
    v = (os.environ.get("EYEKB_ACT_CL56") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


def _antseg_act_enabled():
    """env EYEKB_ACT_ANTSEG — {0,false,off,no} = OFF; unset/empty/anything else = ON.

    DEFAULT ON since 2026-10-20 by PI decision after a per-tissue re-measurement of the shipped
    code (plans/retina_deep_20261020/RESULT_PER_TISSUE_ANTSEG_20261020.md). The 2026-10-20 external
    acceptance round closed every engineering item (A-F) but withheld the default-on signature on
    two governance points: (1) the declared `scope_tissues` range is not yet confirmed and frozen by
    a source independent of this round's effect data, and (2) the pre-registered condition for
    activation — an independent anterior-segment author-annotated volume — is still unmet.

    THIS IS A PI-SIGNED OVERRIDE, NOT AN AUDIT PASS. The acceptance verdict on default activation
    remains withheld; what the PI weighed instead is the measured per-tissue effect of the shipped
    path: same_cl 32.11% -> 39.46% (+7.36pp) over 28 volumes / 721 clusters / 1,495,330 cells, with
    posterior tissues byte-unchanged (retina, RPE, optic nerve, iris all +0.00pp, zero harm cells)
    and 2,008 already-correct cells (0.13pp) relabelled in the anterior segment.

    The kill switch is explicit: EYEKB_ACT_ANTSEG=0 restores the 2026-10-20 pre-flip OFF state
    byte-for-byte (740/740 requests, 4,672,539 bytes, measured at the same path). Reverting to a
    default-OFF registration means restoring the `"" in the OFF set` form of this predicate.
    """
    v = (os.environ.get("EYEKB_ACT_ANTSEG") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


# ---------------------------------------------------------------- increment eligibility guard
# [ANTSEGGUARD 2026-10-20 · activation ON by PI override · SOL acceptance round closed A-F,
#  withheld the default-on signature on two governance points · evidence =
#  plans/retina_deep_20261020/RESULT_ANTSEG_GUARD_20261020.md §9 and
#  RESULT_PER_TISSUE_ANTSEG_20261020.md §3]
# Why: switching the v10 anterior-segment increment on raises same_cl +6.98pp, but unguarded it
# answers 10.67pp more cells at coin-flip quality (47.0% correct) and silently relabels 1.64pp of
# already-correct cells. Each condition removes one MEASURED failure mode:
#   * n_shared >= 2            single-gene coincidences      -> new-answer precision 47.0% -> 75.5%
#   * declared tissue scope    posterior volume routed to an anterior library           -> 82.5%
#   * margin >= incumbent + 2  a narrower class displacing a correct generic class on a 1-gene
#                              difference -> harm 1.64pp -> 0.13pp, net same_cl +6.38 -> +7.36
# Scope: classes OWNED by the increment library, on the default composite route (library="all")
# only — a caller that names library="antseg_v10" has already chosen its scope, and production
# classes keep their own admission rule untouched.
#
# These three conditions are an admission POLICY, not a significance or calibrated-reliability
# rule: the score is raw n_shared, so two shared genes are not two independent pieces of evidence.
# The margin is deliberately asymmetric in favour of the incumbents (a tie goes to the class that
# was already answerable); abstention stays legitimate, so the policy trades recall for precision.
#
# Wiring invariants (SOL item C):
#   1. state_program entries never raise the bar — they do not compete for the top-1 slot;
#   2. a failed increment candidate is removed BEFORE any step that could let it delete a
#      production candidate (the CL-key merge), so nothing unrecoverable happens;
#   3. the CL-key merge, which does choose between increment and production candidates, runs
#      only after this filter has passed.
ANTSEG_LIB_BASENAME = "markers_v10_antseg_increment.json"
ANTSEG_MIN_SHARED = 2
ANTSEG_MARGIN = 2
# [CHOROIDV16 2026-12-03 t_08cad4ee STEP-C] 同一套增量准入守卫扩到脉络膜增量：
#   守卫的判定对象从「单一 antseg 库」推广为「带 scope_tissues 声明的增量库集合」，
#   每个候选按**它自己所属库**的声明的组织范围判定；准入线（min_shared/margin）两库相同。
#   单一库在场时 status["library"] 仍是原字符串 → antseg 既有响应字节不变（14 条固定查询自证）。
CHOROID_LIB_BASENAME = "markers_v16_choroid_increment.json"
SCOPED_INC_LIBS = (ANTSEG_LIB_BASENAME, CHOROID_LIB_BASENAME)


# ------------------------------------------------------------------ [Q2 LIBID 2026-12-20 t_06b0d175]
# Stable library identity. Identity = the `library_id` string DECLARED INSIDE the library JSON file
# (travels with the content; independent of filename / directory / path). The file basename is no
# longer an identity key anywhere; the legacy *_LIB_BASENAME constants survive ONLY as response
# display labels (byte-compat). sha256 is provenance/integrity only and is NEVER an identity:
# any legal marker edit changes a file sha (it would churn identity on every data edit and
# institutionalise the G5 drift problem). Design: plans/coord_20261220/Q2_DESIGN.md
SCOPED_INC_LIB_IDS = ("eyekb.markers.antseg_increment", "eyekb.markers.choroid_increment")
SCOPED_INC_LIB_LABELS = {SCOPED_INC_LIB_IDS[0]: ANTSEG_LIB_BASENAME,
                         SCOPED_INC_LIB_IDS[1]: CHOROID_LIB_BASENAME}
ANTSEG_LIB_ID = SCOPED_INC_LIB_IDS[0]
LIB_ID_COMPAT_MAP = MARKER_DIR / "_library_id_compat_map_v1.json"
_lib_id_cache = {"by_path": {}, "compat": None, "warned": set()}


class LibraryIdentityError(RuntimeError):
    """A loaded marker library has no resolvable stable identity, or its sidecar block is missing.
    Fail-loud by design: silent degradation is how a rename erased a whole state_program layer."""


def _lib_id_compat():
    """Legacy basename -> library_id compat map (deprecation window only; removed at the cutoff wave)."""
    st = _lib_id_cache
    if st["compat"] is not None:
        return st["compat"]
    try:
        with open(LIB_ID_COMPAT_MAP, encoding="utf-8") as f:
            d = json.load(f)
        st["compat"] = {str(k): str(v) for k, v in (d.get("basename_to_id") or {}).items()}
    except Exception:  # noqa: BLE001
        st["compat"] = {}
    return st["compat"]


def _lib_id_of(path, db=None):
    """Resolve one library's stable identity: in-file `library_id` -> legacy basename compat
    (one-time deprecation note) -> LibraryIdentityError (fail-loud, never silent)."""
    st = _lib_id_cache
    key = str(path)
    if db is not None:
        v = db.get("library_id") if isinstance(db, dict) else None
        if isinstance(v, str) and v.strip():
            st["by_path"][key] = v.strip()
            return v.strip()
    if key in st["by_path"]:
        return st["by_path"][key]
    if not key:
        raise LibraryIdentityError("library identity requested for an empty path (fail-loud, Q2 LIBID)")
    base = Path(key).name
    lid = _lib_id_compat().get(base)
    if lid:
        if base not in st["warned"]:
            sys.stderr.write("[LIBID-DEPRECATED] library %r declares no library_id; using legacy "
                             "basename compat -> %s (compat map removed at the cutoff wave)\n"
                             % (base, lid))
            st["warned"].add(base)
        st["by_path"][key] = lid
        return lid
    raise LibraryIdentityError(
        "library identity unresolved for %r: no in-file 'library_id' and no legacy compat entry "
        "in %s (fail-loud, Q2 LIBID)" % (base, LIB_ID_COMPAT_MAP.name))



def _declared_scope(db):
    """Normalize one library's `scope_tissues` declaration into a tuple of casefolded tokens.

    Missing / empty / non-list declaration -> () — every caller must read () as "no declared
    scope", never as "applies everywhere" (the increment route fails CLOSED on it).
    """
    v = db.get("scope_tissues")
    return tuple(str(x).strip().casefold() for x in v if str(x).strip()) if isinstance(v, list) else ()


def _scoped_inc_registry(dbs):
    """{library basename: declared scope_tissues} for EVERY loaded library that declares one.

    [GENEEVIDSCOPE 2026-12-03 t_9c77c61e] This is the EVIDENCE-LAYER view of the same declaration:
    it is driven by the file itself, so a newly registered increment library is covered without
    editing any list here (card item 4 — no choroid-only patch). The ranking guard keeps its own
    participation set `_inc_scope_map` (restricted to the activation-registered SCOPED_INC_LIBS,
    unchanged by this card); both layers call the SAME predicate `_inc_scope_excludes`, so they can
    never disagree about WHAT out-of-scope means — only about which libraries they police, which is
    each layer's own registration decision.
    """
    out = {}
    for _n, path, db in dbs:
        s = _declared_scope(db)
        if s:
            out[_lib_id_of(path, db)] = s
    return out


def _inc_scope_excludes(declared_scope, tissue_key):
    """THE single tissue-scope decision, shared by the ranking guard and the evidence layer.

    Out of scope iff (a) the library declares no scope (fail closed), or (b) the caller's tissue
    key matches none of the declared tokens — which includes the no-tissue case (key == "" ⇒
    nothing to match ⇒ out of scope). (b) is the exact semantics the ranking guard has carried
    since 2026-10-20 (`_antseg_guard_split` step 1); publishing it as one function is what keeps
    the two layers from drifting (BRIEF §2.1 — a second copy of this rule is forbidden).

    Substring matching (token in key) is deliberate and unchanged: declaration tokens are stems
    ('conjunctiv', 'ciliary'), not full tissue names. This validates the caller's tissue STRING
    against the declaration; it does not establish that the tissue metadata is itself correct.
    """
    scope = tuple(declared_scope or ())
    if not scope:
        return True
    if not tissue_key:
        return True
    return not any(t in tissue_key for t in scope)


def _production_lib_keys():
    """Config keys of the libraries the SHIPPED default `all` route loads — the incumbents.

    [W5e-1 card t_706d8f99] repo-side semantics (defect fix 2026-10-28, prereg =
    eyekb_indep_validation_20261022/PREREG_ANTSEG_GUARD_FIX_20261028.md):
    the incumbent margin used to be computed as "every candidate that is not owned by this
    increment file", which made **any other increment library's entries count as incumbents**.
    Loading two increments on the same route therefore lifted the admission bar for this one:
    measured on 2026-10-28, adding lensiris_v11 (n_shared=1 entries) to `all` raised the bar from
    2 to 3 shared genes and demoted legitimately-eligible antseg candidates (n_shared=2) on the
    cornea.

    The set is DERIVED from the activation whitelists, never restated: activating a new increment
    only edits its own whitelist and this set follows, so there is no second list to drift. Empty
    whitelists contribute exactly their members: `onfibro_v13` enters the set at W5e-2 (card
    t_e0034370 replays the 2026-10-22 PI-signed activation), while the two still-empty ones
    (subtype_v14 / cl56_v15) contribute nothing. Staging libraries — registered default-OFF and
    reachable by name only — are deliberately absent, so they cannot raise the bar here.
    `retina`/`membrane`/`retina_interneuron` are the three base libraries of the default route and
    are appended explicitly.
    """
    names = ["retina", "membrane", "retina_interneuron"]
    for wl in (V6_DEFAULT_LIBS, K9_DEFAULT_LIBS, ANTSEG_DEFAULT_LIBS,
               OPTIC_V12_DEFAULT_LIBS, CHOROID_V16_DEFAULT_LIBS,
               ONFIBRO_DEFAULT_LIBS, SUBTYPE_DEFAULT_LIBS, CL56_DEFAULT_LIBS):
        names.extend(wl)
    return [n for n in names if n in MARKER_LIBS]


def _production_lib_ids():
    """library_id set of the libraries the SHIPPED default `all` route loads — the incumbents.

    [W5e-1 card t_706d8f99] identity, not path: membership is decided on the in-file
    `library_id` (Q2 identity layer), so a rename/relocation cannot move a library in or out of
    the incumbent set.
    """
    return frozenset(_lib_id_of(MARKER_LIBS[n]) for n in _production_lib_keys())


def _production_lib_basenames():
    """Display/compat view of the same set (file basenames); NOT used for identity decisions.

    Kept because the repo-side regression test `tests/antseg_guard_wiring_check.py` (E1/E2) and
    the W5e-1 C2 probe report the incumbent set as basenames. Identity decisions use
    `_production_lib_ids()`.
    """
    return frozenset(Path(MARKER_LIBS[n]).name for n in _production_lib_keys())


def _antseg_scope_tissues(dbs):
    """Declared anterior-segment scope, read from the increment file itself (never hard-coded).

    Missing/empty declaration -> () and the caller fails CLOSED for increment classes, reporting
    the gap: a library that does not say where it applies may not enter the automatic route.
    This validates the caller's `tissue` STRING against the declaration; it does not establish
    that the tissue metadata is itself correct — that remains the caller's responsibility.
    """
    for _n, path, db in dbs:
        if _lib_id_of(path, db) == ANTSEG_LIB_ID:
            return _declared_scope(db)
    return ()


def _inc_scope_map(dbs):
    """{library basename: declared scope_tissues} for the scoped increment libraries present."""
    reg = _scoped_inc_registry(dbs)
    out = {}
    for _n, path, db in dbs:
        b = _lib_id_of(path, db)
        if b not in SCOPED_INC_LIB_IDS:
            continue
        out[b] = reg.get(b, _declared_scope(db))
    return out


def _gene_evidence_scope_enabled():
    """env EYEKB_GENE_EVIDENCE_SCOPE — {0,false,off,no} = OFF (evidence layer back to the
    pre-change bytes, contradiction included); unset/empty/anything else = ON (default).

    [GENEEVIDSCOPE 2026-12-03 t_9c77c61e] Default ON: the state it repairs is a contradiction
    inside ONE response — `celltype_ranking` already drops out-of-scope increment classes
    (ANTSEGGUARD since 2026-10-20) while `gene_to_celltypes` kept reporting them as evidence
    (measured at tissue='retina': 20 choroid evidence hits with ranking top1 = Myofibroblast;
    plans/gene_evidence_scope_20261203/RESULT.md). This switch moves EVIDENCE only, never a
    score: 153-group / 82-cluster / PROBE production readings are unchanged in both states.
    """
    v = (os.environ.get("EYEKB_GENE_EVIDENCE_SCOPE") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


def _antseg_is_increment(r, owner_map, libs=(ANTSEG_LIB_ID,)):
    """True iff this candidate's owning library is one of the increment libraries (ownership = stable library_id)."""
    _p = owner_map.get(r["cell_type"], "")
    return bool(_p) and _lib_id_of(_p) in libs


def _antseg_guard_split(rank_full, owner_map, tissue, scope_tissues, is_state_entry,
                        libs=(ANTSEG_LIB_ID,), scope_map=None):
    """Return (kept, demoted, status). A hard set filter — it never touches any score.

    `is_state_entry(e)` lets the caller exclude non-competing state_program entries from the
    incumbent margin, so that a state entry cannot raise the admission bar for a real cell type.

    A return of (rank_full, [], None) means "the guard did not apply" (no increment candidate
    present) and the caller must not add any key to the response.
    """
    def _inc_of(r):
        return _antseg_is_increment(r, owner_map, libs)

    def _scopes_of(r):
        """Declared scope of the candidate's own library (falls back to the legacy single-library arg)."""
        if scope_map is not None:
            _p = owner_map.get(r["cell_type"], "")
            return scope_map.get(_lib_id_of(_p), ()) if _p else ()
        return scope_tissues

    inc = [r for r in rank_full if _inc_of(r)]
    if not inc:
        return rank_full, [], None
    _lib_label = ",".join(SCOPED_INC_LIB_LABELS.get(x, x) for x in libs)
    status = {"library": _lib_label, "min_shared": ANTSEG_MIN_SHARED,
              "margin": ANTSEG_MARGIN, "applies_to": "increment_classes_only"}
    _unscoped = [r for r in inc if not _scopes_of(r)]
    if _unscoped:
        kept = [r for r in rank_full if not _inc_of(r)]
        demoted = [{"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                    "reason": "no_declared_scope"} for r in rank_full
                   if _inc_of(r)]
        status["status"] = "no_declared_scope"
        return kept, demoted, status
    key = _tissue_key(tissue)
    # 1) 逐候选按其自身库的组织声明做范围过滤（多库在场时按库分别判定）
    #    判定本体 = _inc_scope_excludes（与证据层共用同一个函数，禁止另写一套）
    _out = [r for r in inc if _inc_scope_excludes(_scopes_of(r), key)]
    _out_ids = {id(r) for r in _out}
    kept0 = [r for r in rank_full if (not _inc_of(r)) or (id(r) not in _out_ids)]
    demoted = [{"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                "reason": "out_of_declared_tissue_scope"} for r in _out]
    _inc_left = [r for r in kept0 if _inc_of(r)]
    if not _inc_left:
        status["status"] = "out_of_scope"
        status["tissue"] = tissue
        return kept0, demoted, status
    # 2) 剩下的在范围候选再走准入线（min_shared / incumbent+margin）。
    #    [W5e-1 card t_706d8f99 · C2 合并] incumbent 判据取**仓库侧语义**（生产库集合派生、
    #    按 library_id 判定；修 2026-10-28 的「staging 库抬杆」缺陷），守卫的**多库结构**
    #    （libs= / scope_map= / 逐候选按其自身库 scope 判定）取**线上侧**。
    #    合并后：_is_incumbent(x) = 生产库集合 & ≠本次被守卫的增量库 & 非 state 条目。
    prod = _production_lib_ids()

    def _is_incumbent(x):
        _p = owner_map.get(x["cell_type"], "")
        return (bool(_p) and _lib_id_of(_p) in prod
                and not _inc_of(x) and not is_state_entry(x))

    best_inc = max([r["n_shared"] for r in kept0 if _is_incumbent(r)] or [0])
    kept = []
    for r in kept0:
        if _inc_of(r) and (
                r["n_shared"] < ANTSEG_MIN_SHARED
                or r["n_shared"] < best_inc + ANTSEG_MARGIN):
            demoted.append({"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                            "reason": "below_increment_eligibility",
                            "best_incumbent_n_shared": best_inc,
                            "needs_n_shared": max(ANTSEG_MIN_SHARED, best_inc + ANTSEG_MARGIN)})
            continue
        kept.append(r)
    status["status"] = "in_scope" if not _out else "in_scope_partial"
    status["tissue"] = tissue
    status["best_incumbent_n_shared"] = best_inc
    return kept, demoted, status


# ---------------------------------------------------------------- Anti-union (composite entry) guard
# [ANTIUNION 2026-10-20 · PI "ok" batch release · prereg = plans/oss_check_20261019/
#  scorer_guard_20261020/PREREG_ANTIUNION_GUARD_20261020.md]
# Why: genes-mode ranks by raw n_shared, so any entry whose marker set is a strict superset of
# another entry (a union such as pr = rod ∪ cone, or macro = three macrophage classes merged)
# dominates its subsets for EVERY query. Empirical: adding such entries moves dr-sc
# (32 clusters / 316,932 cells, PI-signed truth) from 43.8% to 5.2% while the 28 homogeneous
# volumes move only 0.2pp — i.e. invisible on the data the KB was built on.
# Fix = assembly layer, not scoring layer: composite entries are not real cell types, so ON
# removes them from the named ranking (additive key composite_demoted) instead of inventing a
# scale-invariant score (that alternative costs 4.7pp on 28 volumes even with no composites).
# Gate: EYEKB_KB_ANTIUNION, REGISTERED_DEFAULT_OFF — unset = OFF = pre-wiring bytes; enabling by
# default is a PI-reserved gate. Detection uses FULL marker sets (never the query intersection),
# so genes shared with housekeeping panels cannot create false positives; single-gene entries are
# never treated as composites.
def _antiunion_enabled():
    """env EYEKB_KB_ANTIUNION ∈ {1,true,on,yes} (casefold) = ON; unset/anything else = OFF."""
    v = (os.environ.get("EYEKB_KB_ANTIUNION") or "").strip().casefold()
    return v in {"1", "true", "on", "yes"}


def _antiunion_split(rank_full, markers):
    """Return (kept_ranking, demoted_list). A candidate is composite iff its complete marker set
    strictly contains another candidate's complete marker set belonging to a DIFFERENT cell type.

    Same-name entries are never composites: the default route loads several libraries, and
    `retina_interneuron::AC` (thick panel) legitimately contains `retina_v6::AC` / `AC` (thinner
    panels) — those are version duplicates of one cell type, not unions. Demoting them would drop
    the finest panel (golden regression: 155/721 production clusters changed). Deterministic:
    input order kept."""
    present = [r["cell_type"] for r in rank_full]
    sets = {ct: {str(g).upper() for g in (markers.get(ct) or []) if str(g).strip()} for ct in present}
    short = {ct: ct.split("::")[-1].strip().casefold() for ct in present}
    composite = {}
    for a in present:
        A = sets[a]
        if len(A) < 2:
            continue
        subs = [b for b in present
                if b != a and short[b] != short[a] and 2 <= len(sets[b]) < len(A)
                and sets[b] <= A]
        if subs:
            composite[a] = sorted(subs)
    if not composite:
        return rank_full, []
    kept = [r for r in rank_full if r["cell_type"] not in composite]
    demoted = [{"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                "superset_of": composite[r["cell_type"]],
                "reason": "composite_superset_entry"}
               for r in rank_full if r["cell_type"] in composite]
    return kept, demoted


# ---------------------------------------------------------------- CL naming-key layer
# [CLKEY 2026-10-20 · PI "都改" · prereg = plans/oss_check_20261019/scorer_guard_20261020/
#  cl_unify/PREREG_CL_UNIFY_20261020.md]
# Why: one CL cell type can appear in the loaded libraries under several spellings
# (Fibroblast / Limbus_Sclera_fibroblast_C1, Mac_Tissue / Mac_DAM_LAM, Endo / retina_v7::Endo).
# Ranking by raw n_shared lets each spelling take its own candidate slot, pushing the genuine
# runner-up down — the same class of assembly defect as the composite-entry case. The fix is at
# the assembly layer: group ranked candidates by CL idid and keep only the best-ranked member of
# each group in celltype_ranking, moving the rest to the additive key cl_duplicate_demoted.
# Gate: EYEKB_CL_KEY, REGISTERED_DEFAULT_OFF — unset = OFF = pre-wiring bytes. Consequence of a
# missing/corrupt label map is an inert no-op (never an exception).
CL_LABELMAP_FILE = MARKER_DIR / "markers_cl_alignment_v2_unified.json"
_CL_LABELMAP_CACHE = {}  # {"path": str, "mtime": float, "map": dict} once loaded


def _specrank_enabled():
    """env EYEKB_SPECIFICITY_RANK — default OFF.

    Only {1,true,on,yes} (casefold) turns it on; unset/empty/anything else keeps the current
    behaviour, so the OFF state is byte-identical to the pre-wiring response (same convention as
    EYEKB_ANTIUNION / EYEKB_TISSUE_SCOPE / EYEKB_CL_KEY / KBGOV-B5).

    Rationale: raw `n_shared` has no denominator, so a 30-gene panel hitting 5 genes outranks a
    4-gene panel hitting 3 — that is what lets wide "absorption sink" panels (trabecular meshwork,
    lens epithelial, progenitor) swallow unrelated clusters. Evidence and ablations:
    plans/refmap_plan_20261201/L3_SPECIFICITY_RANK_20261202.md
    """
    v = (os.environ.get("EYEKB_SPECIFICITY_RANK") or "").strip().casefold()
    return v in {"1", "true", "on", "yes"}


def _specrank_split(rank_kept, markers):
    """Re-order the genes-mode ranking: candidates with >=2 shared genes first, then by
    n_shared / panel_size (specificity). Entry bodies are untouched — only the order changes,
    plus an additive audit record per entry.

    The >=2 floor matters: precision alone lets a 1-3 gene panel reach score 1.0 and hijack
    unrelated clusters (documented, retina AC -> Corneal Endothelium, 3 regressions).
    """
    size_union = {}
    for ct, gs in (markers or {}).items():
        b = str(ct).split("::")[-1]
        size_union.setdefault(b, set()).update(str(g).upper() for g in gs)
    size = {k: max(len(v), 1) for k, v in size_union.items()}

    def _base(e):
        return str(e.get("cell_type", "")).split("::")[-1]

    # Consolidate same-base duplicates (AC / retina_v6::AC / retina_interneuron::AC): keep the
    # entry with the highest n_shared. Without this the scoring is computed on split votes and
    # the offline-validated numbers are not reproduced.
    best = {}
    for e in rank_kept:
        b = _base(e)
        n = int(e.get("n_shared") or 0)
        if b not in best or n > int(best[b].get("n_shared") or 0):
            best[b] = e

    def _key(e):
        n = int(e.get("n_shared") or 0)
        return (int(n >= 2), n / size.get(_base(e), 1))

    out = sorted(best.values(), key=_key, reverse=True)
    entries = []
    for e in out:
        n = int(e.get("n_shared") or 0)
        s = size.get(_base(e), 1)
        entries.append({"cell_type": e.get("cell_type"), "n_shared": n,
                        "panel_size": s, "score": round(n / s, 6)})
    return out, {"mode": "hit_ge2_then_precision", "entries": entries}


def _cl_key_enabled():
    """env EYEKB_CL_KEY ∈ {1,true,on,yes} (casefold) = ON; unset/anything else = OFF."""
    v = (os.environ.get("EYEKB_CL_KEY") or "").strip().casefold()
    return v in {"1", "true", "on", "yes"}


def _cl_labelmap():
    """Lazily load the CL label map -> {label: {"cl_id","cl_label"}}. None = feature inert.

    Degradation is deliberate: a missing file, a stale path or a corrupt body must leave the
    scorer behaving exactly as before rather than raising inside a query.
    """
    p = CL_LABELMAP_FILE
    try:
        if not p.is_file():
            return None
        mt = p.stat().st_mtime
        if _CL_LABELMAP_CACHE and _CL_LABELMAP_CACHE.get("map") is not None \
                and _CL_LABELMAP_CACHE.get("path") == str(p) \
                and _CL_LABELMAP_CACHE.get("mtime") == mt:
            return _CL_LABELMAP_CACHE["map"]
        with open(p, encoding="utf-8") as f:
            db = json.load(f)
        labels = db.get("labels")
        if not isinstance(labels, dict) or not labels:
            return None
        m = {k: {"cl_id": (v or {}).get("cl_id"), "cl_label": (v or {}).get("cl_label")}
             for k, v in labels.items()}
        _CL_LABELMAP_CACHE["path"] = str(p)
        _CL_LABELMAP_CACHE["mtime"] = mt
        _CL_LABELMAP_CACHE["map"] = m
        return m
    except Exception:
        return None


def _cl_dedup_split(rank_full, labelmap):
    """Return (kept_ranking, demoted_list, attached).

    Candidates whose resolved CL id is identical are collapsed to the best-ranked one.
    Candidates with no CL id (documented no_match, or a label outside the map) are never
    merged — the map's gaps must not silently delete real candidates. Deterministic: input
    order preserved, so the surviving order equals the ranking order minus the merged rows.
    """
    if not labelmap:
        return rank_full, [], {}
    first_by_cl = {}
    keep, demoted = [], []
    for r in rank_full:
        ct = r["cell_type"]
        short = ct.split("::")[-1].strip()
        rec = labelmap.get(short) or labelmap.get(ct)
        cid = (rec or {}).get("cl_id")
        if not cid:
            keep.append(r)
            continue
        if cid not in first_by_cl:
            first_by_cl[cid] = ct
            keep.append({**r, "cl_id": cid, "cl_label": (rec or {}).get("cl_label")})
        else:
            demoted.append({"cell_type": ct, "n_shared": r.get("n_shared"),
                            "cl_id": cid, "cl_label": (rec or {}).get("cl_label"),
                            "merged_into": first_by_cl[cid],
                            "reason": "same_cell_ontology_term"})
    attached = {r["cell_type"]: r["cl_id"] for r in keep if r.get("cl_id")}
    return keep, demoted, attached


# ---------------------------------------------------------------- TISSUE-SCOPE candidate exclusion layer
# [TISSUESCOPE 2026-10-20 · PI directive "补" after the audit found tissue/inventory was never fixed in MCP]
# Criteria source = plans/oss_check_20261019/scorer_guard_20261020/PREREG_TISSUE_SCOPE_20261020.md
# Data source    = kb/baselines/_tissue_class_crosswalk_v1.json (explicit, withdrawable, per-row provenance)
#
# Mechanism level: hard SET filter on the candidate list, applied BEFORE the ranking is returned —
# same layer as the anti-union guard, never a score term. The crosswalk carries class NAMES only, no
# composition percentages, so no composition quantity can reach scoring.
# Default OFF: EYEKB_TISSUE_SCOPE unset → this whole block is skipped and the response is byte-equal to
# the pre-wiring baseline (acceptance gate A1). A `tissue` argument alone only ATTACHES a status record;
# it never narrows candidates unless the switch is on.
CROSSWALK_PATH = None  # resolved lazily by _crosswalk_path() (KBB is not in scope on this surface)
_CROSSWALK = {"loaded": False, "data": None}


def _crosswalk_path():
    here = Path(__file__).resolve().parent
    return here.parent / "kb" / "baselines" / "_tissue_class_crosswalk_v1.json"


def _load_crosswalk():
    """Lazy, cached load. Missing/corrupt file → None (callers must treat as unavailable)."""
    if _CROSSWALK["loaded"]:
        return _CROSSWALK["data"]
    _CROSSWALK["loaded"] = True
    try:
        with open(_crosswalk_path()) as f:
            _CROSSWALK["data"] = json.load(f)
    except (OSError, ValueError):
        _CROSSWALK["data"] = None
    return _CROSSWALK["data"]


_TISSUE_ALIAS = {
    # 本机已标注数据用的组织名与 crosswalk 键不统一 → 组织闸一直 fail-open。
    # 别名只做名称归一，不改任何组织写死的排除清单。
    "macula_lutea": "retina", "fovea_centralis": "retina",
    "peripheral_region_of_retina": "retina", "macula_lutea_proper": "retina",
    "cranial_nerve_ii": "optic_nerve", "optic_disc": "optic_nerve",
    "corneal_epithelium": "cornea", "substantia_propria_of_cornea": "cornea",
    "tunica_fibrosa_of_eyeball": "sclera",
}


def _tissue_alias_enabled():
    v = (os.environ.get("EYEKB_TISSUE_ALIAS") or "1").strip().lower()
    return v not in {"0", "false", "off", "no"}


def _tissue_key(tissue):
    key = str(tissue or "").strip().casefold().replace(" ", "_")
    if _tissue_alias_enabled():
        key = _TISSUE_ALIAS.get(key, key)
    return key


def _tissue_scope_enabled():
    """env EYEKB_TISSUE_SCOPE ∈ {0,false,off,no} (casefold) = explicit OFF revert; unset/any other
    value = ON (default-on, same semantics as EYEKB_KBGOV_B5 above).

    Default changed to ON on 2026-10-20 (PI "ok"); criteria source =
    plans/oss_check_20261019/scorer_guard_20261020/tissue_scope/PREREG_TISSUE_SCOPE_DEFAULT_ON_20261020.md.
    Safety boundary: narrowing runs only inside the `if tissue:` branch, so a call WITHOUT a tissue
    argument stays byte-identical to the pre-change response (gate D1) even though the switch is on.
    """
    v = (os.environ.get("EYEKB_TISSUE_SCOPE") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


def _abstain_reason_enabled():
    """env EYEKB_ABSTAIN_REASON = 1/on/true/yes enables the diagnostic abstention record.

    Default OFF (unset = OFF, the inverse polarity of _tissue_scope_enabled): this key exists only
    so callers and reports can tell a coverage gap from a deliberate withhold. Writing it changes
    response bytes, so it must stay opt-in to keep the frozen default-face anchor intact.
    """
    v = (os.environ.get("EYEKB_ABSTAIN_REASON") or "").strip().casefold()
    return v in {"1", "on", "true", "yes"}


def _fallback_widen_enabled(tissue=None):
    """env EYEKB_FALLBACK_WIDEN turns on the fallback widening for empty rankings.

    Default OFF: unset means the whole mechanism is skipped, so the response is byte-identical to
    the pre-wiring baseline. EYEKB_FALLBACK_WIDEN_DENY_TISSUES holds a comma-separated tissue list
    the mechanism must not run on (an empty entry list means "all tissues allowed").

    Criteria source: plans/retina_deep_20261020/PREREG_FALLBACK_WIDEN_V3_20261021.md. This is a
    caller-visible behaviour switch, not a scoring change: the scorer, the panels, the admission
    floor and the tie-break rules are untouched.
    """
    v = (os.environ.get("EYEKB_FALLBACK_WIDEN") or "").strip().casefold()
    if v not in {"1", "on", "true", "yes"}:
        return False
    deny = [t.strip().casefold() for t in
            (os.environ.get("EYEKB_FALLBACK_WIDEN_DENY_TISSUES") or "").split(",") if t.strip()]
    return not (tissue and tissue.strip().casefold() in deny)


def _fallback_widen_floor():
    """Acceptance floor for a widened answer: shared genes between query and winning class."""
    try:
        return int((os.environ.get("EYEKB_FALLBACK_WIDEN_MIN_SHARED") or "5").strip())
    except ValueError:
        return 5


def _tissue_inventory(tissue):
    """Crosswalk record for a tissue, or None when this tissue has no usable prior.

    A record with inventory_status != 'available' or an empty class list is NOT usable: the
    caller must fail OPEN (no narrowing) and surface the gap — an empty inventory must never be
    read as 'this tissue has no cells'.
    """
    cw = _load_crosswalk()
    if not cw:
        return None
    key = _tissue_key(tissue)
    rec = (cw.get("tissues") or {}).get(key)
    return rec


def _tissue_scope_split(rank_full, tissue):
    """Return (kept, excluded, status_dict).

    Rule: a candidate is excluded iff its base class appears in THIS tissue's explicitly authored
    excluded_classes list (clearly foreign signature identities). Classes merely absent from the
    inventory are NOT excluded — a 10-row baseline is not evidence of absence in tissue, and
    in-vivo vascular/immune/stromal populations the row set does not enumerate must stay nameable.

    A tissue whose inventory_status is not 'available' fails OPEN (no narrowing): without a prior
    there is nothing to justify deleting candidates (PREREG A4).
    """
    base = lambda ct: str(ct).split("::")[-1].strip()
    cw = _load_crosswalk()
    status = {"tissue": tissue, "status": "unavailable", "reason": ""}
    if not cw:
        status["reason"] = "crosswalk_missing"
        return rank_full, [], status
    key = _tissue_key(tissue)
    rec = (cw.get("tissues") or {}).get(key)
    if not rec:
        status["reason"] = "tissue_not_in_crosswalk"
        return rank_full, [], status
    status["inventory_status"] = rec.get("inventory_status", "available")
    if rec.get("inventory_status") != "available":
        status["reason"] = rec.get("reason") or "inventory_absent"
        return rank_full, [], status

    strict = bool(cw.get("strict_whitelist", False))
    banned = {str(c).strip() for c in (rec.get("excluded_classes") or [])}
    whitelist = {str(c.get("kb_class")).strip() for c in (rec.get("classes") or []) if c.get("kb_class")}

    kept, excluded = [], []
    for r in rank_full:
        b = base(r["cell_type"])
        if b in banned or (strict and whitelist and b not in whitelist):
            excluded.append({"cell_type": r["cell_type"], "n_shared": r.get("n_shared"),
                             "reason": "tissue_excluded_class"})
        else:
            kept.append(r)
    status.update({"status": "applied", "mode": "strict_whitelist" if strict else "explicit_exclusions",
                   "n_before": len(rank_full), "n_after": len(kept),
                   "n_excluded": len(excluded),
                   "excluded_classes": sorted(banned)})
    return kept, excluded, status


# ---------------------------------------------------------------- KBGOV-B5 cross-species ranking governance layer
# [B5IMPL t_8960c7e0 · USER_DIRECTIVE_20260928 five-queue item ① · PI pre-authorized wiring]
# Input-species governance for query_marker genes-mode. Sole authoritative criteria source =
# plans/kb_gov_20260928/KBGOV_CANDIDATE.md §G1/§G2/§G3 (main candidate B5, mechanical A/B double-gate
# evidence on file; frozen input sha in plans/kbgov_b5impl_20260928/ledgers/SHA_PRE_B5IMPL.txt):
#   G1 decision tier: three signals title_frac (capitalization convention) / msp (Gm\d+|.*Rik$) /
#       m_only (mouse-unique symbols), frozen threshold T=0.4 (calibration file
#       kbgov_g1_calibration.json: human 231 clusters title_frac max=0.0, mouse 59 clusters min=0.8,
#       human_misdetections=[]).
#   G2 B5 caliber: both mouse_confirmed ∧ mouse_suspected refuse named answers — celltype_ranking is
#       fully moved to unranked_candidates (entries kept, non-named ranking), top level adds
#       no_named_ranking_for='mouse_input' + species_evidence; human_assumed gets zero intervention
#       (pre-registered regression gate = 230 human clusters ranking displacement 0.0%, overkill line
#       >5%).
#   G3 annotation tier (no reordering): shared_genes ⊆ AMBIG{GLUL,VIM,CLU} ∧ n_shared≥1 → entry gets
#       no_naming_claim=true + reason='ambiguous_coexpression_only'; ordering and entry retention
#       untouched (consumer protocol: interpreters must not use flagged entries as the basis for
#       identity naming — carried by the interpretation protocol).
# env switch EYEKB_KBGOV_B5: unset/any other value = ON (the 0.6-kbgov5 implementation default);
#   ∈{0,false,off,no} = OFF reverted state — genes-mode responses byte-equal to the pre baseline
#   (A5-style machine-readable self-proof, comparison table out/B5IMPL_A5_ROLLBACK.tsv). Vocab load
#   failure → whole layer degrades to legacy behavior (fail-soft, one-time stderr registration, no
#   throw). Importing the experiment replica is forbidden — this layer is an independent implementation
#   inside production code, and two-source agreement against the replica is the gate (b505/b506).
#   REGISTERED_DEFAULT_OFF semantics (k9_ocs/lacrimal_v6 not in the default) are orthogonal to this
#   layer and must not be broken.
KBGOV_VOCAB = Path(__file__).resolve().parent / "kbgov_vocab.json.gz"
KBGOV_T_FROZEN = 0.4                                  # frozen criterion (changing it = changing the pre-registration, forbidden)
KBGOV_AMBIG = frozenset({"GLUL", "VIM", "CLU"})       # frozen anchor set (no self-extension — the overkill amplifier was demonstrated)
_KBGOV_RE_LETTER = re.compile(r"[A-Za-z]")
_KBGOV_RE_TITLE = re.compile(r"^[A-Z][a-z]")
_KBGOV_RE_GM = re.compile(r"^Gm\d+$")
_KBGOV_RE_RIK = re.compile(r"Rik$")
_kbgov_voc_cache = {"sig": None, "data": None, "warned": False}


def _kbgov_b5_enabled():
    """env EYEKB_KBGOV_B5 ∈ {0,false,off,no} (casefold) = OFF revert; unset/any other value = ON governance."""
    v = (os.environ.get("EYEKB_KBGOV_B5") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


def _kbgov_vocab():
    """Lazily load the sha-anchored vocabulary (mcp_server/kbgov_vocab.json.gz = byte-for-byte copy of
    the KBGOV frozen artifact, sha256 9b504a2e...). Returns (HUMSYM, MOUSYM_raw, MOUSYM_upper) or None
    (degrade to legacy)."""
    st = _kbgov_voc_cache
    sig = None
    try:
        p_st = KBGOV_VOCAB.stat()
        sig = (p_st.st_mtime_ns, p_st.st_size)
    except OSError:
        pass
    if sig is not None and st["sig"] == sig and st["data"] is not None:
        return st["data"]
    try:
        with gzip.open(KBGOV_VOCAB, "rt", encoding="utf-8") as f:
            v = json.load(f)
        data = (frozenset(v["hum"]), frozenset(v["m_raw"]), frozenset(v["m_up"]))
        st.update(sig=sig, data=data)
        return data
    except Exception as e:  # noqa: BLE001
        if not st["warned"]:
            sys.stderr.write(f"[kbgov-b5] vocab load failed ({type(e).__name__}: {e}) "
                             f"-> B5 degraded to legacy behavior\n")
            st["warned"] = True
        return None


def _kbgov_g1_tier(raw_genes, hum, m_raw, m_up):
    """G1 input-species decision (production implementation, criteria verbatim-identical to the
    replica kbgov_ab.tier_of). Input = the raw-case gene-name list (before upper()).
    Returns (tier, evidence)."""
    letters = [g for g in raw_genes if _KBGOV_RE_LETTER.search(g)]
    title = [g for g in letters if (not g.isupper()) and _KBGOV_RE_TITLE.match(g)]
    msp = [g for g in raw_genes if _KBGOV_RE_GM.match(g) or _KBGOV_RE_RIK.search(g)]
    monly = [g for g in raw_genes
             if g.upper() not in hum and (g.upper() in m_up or g in m_raw)]
    tf = len(title) / max(len(letters), 1)
    ev = {"title_frac": round(tf, 3), "msp": len(msp), "m_only": len(monly),
          "msp_examples": list(msp)[:5], "m_only_examples": list(monly)[:5]}
    if tf < KBGOV_T_FROZEN:
        return "human_assumed", ev
    return ("mouse_confirmed" if (msp or monly) else "mouse_suspected"), ev


def _kbgov_govern_genes_resp(resp, raw_gl, species=None, volume_id=None, volume_species=None):
    """B5 governance branch: mutates the genes-mode resp in place (G3 annotation → G2 refusal move).
    Zero changes when the vocabulary is unavailable (fail-soft=legacy). Returns the governance state
    for tracing/tests.

    [SPECROUTE t_b9952795] the species decision is handed over to the L1 resolution layer
    (three-source priority + evidence families, SPEC §2/§3); effective only when the
    EYEKB_SPECIES_ROUTE escape door is explicitly powered on, otherwise the legacy branch runs
    verbatim (OFF state = the full pre-wiring state)."""
    if _species_route.enabled():
        return _species_route.attach(resp, raw_gl, explicit=species,
                                     volume_id=volume_id, volume_species=volume_species)
    voc = _kbgov_vocab()
    if voc is None:
        return {"applied": False, "reason": "vocab_unavailable"}
    hum, m_raw, m_up = voc
    tier, ev = _kbgov_g1_tier(raw_gl, hum, m_raw, m_up)
    flagged = []
    for e in resp["celltype_ranking"]:
        sh = e.get("shared_genes") or []
        if e.get("n_shared", 0) >= 1 and sh and set(sh) <= KBGOV_AMBIG:
            e["no_naming_claim"] = True
            e["reason"] = "ambiguous_coexpression_only"
            flagged.append(e["cell_type"])
    resp["input_species"] = tier
    refused = tier in ("mouse_confirmed", "mouse_suspected")
    if refused:
        resp["unranked_candidates"] = resp["celltype_ranking"]
        resp["celltype_ranking"] = []
        resp["no_named_ranking_for"] = "mouse_input"
        resp["species_evidence"] = ev
    return {"applied": True, "tier": tier, "refused": refused, "flagged": flagged}


def _load_marker_dbs(library="all"):
    lib = (library or "all").strip().lower()
    if lib == "all":
        names = ["retina", "membrane", "retina_interneuron"]  # the three active libraries (OFF state = full set)
        if _v6_act_enabled():
            names = names + list(V6_DEFAULT_LIBS)  # whitelist append; lacrimal_v6 never here
        if _k9_act_enabled():
            names = names + list(K9_DEFAULT_LIBS)  # [ACT t_abfebe59] k9_ocs append; no injectable lib names
        if _antseg_act_enabled():
            names = names + list(ANTSEG_DEFAULT_LIBS)  # [ANTSEG] non-retinal increment, ON since 2026-10-20
        if _optic_v12_act_enabled():
            names = names + list(OPTIC_V12_DEFAULT_LIBS)  # [OPTICV12] optic-nerve glia increment
        if _choroid_v16_act_enabled():
            names = names + list(CHOROID_V16_DEFAULT_LIBS)  # [CHOROIDV16] choroid increment (STEP-C)
        if _onfibro_act_enabled():
            names = names + list(ONFIBRO_DEFAULT_LIBS)  # [ONFIBRO] W5e-2: whitelist replayed non-empty
            # (2026-10-22 PI-signed activation); OFF via EYEKB_ACT_ONFIBRO=0 appends nothing
        if _subtype_act_enabled():
            names = names + list(SUBTYPE_DEFAULT_LIBS)  # [SUBTYPE2] empty whitelist: appends nothing,
            # and the branch is kept so the OFF state is auditable rather than implicit
        if _cl56_act_enabled():
            names = names + list(CL56_DEFAULT_LIBS)  # [CL56] empty whitelist: appends nothing,
            # and the branch is kept so the OFF state is auditable rather than implicit
    elif lib in MARKER_LIBS:
        names = [lib]
    else:
        raise ValueError("library must be one of retina|membrane|retina_interneuron|retina_v6|"
                         "face_v6|lacrimal_v6|k9_ocs|retina_v7|retina_dev|antseg_v10|optic_nerve_v12|"
                         "choroid_v16|lensiris_v11|holefill_v12|onfibro_v13|subtype_v14|cl56_v15|"
                         "all, got: "
                         + repr(library))
    dbs = []
    for n in names:
        p = MARKER_LIBS[n]
        if p.is_file():
            with open(p, encoding="utf-8") as f:
                db = json.load(f)
            if n in ("face_v6", "lacrimal_v6") and "markers" not in db:
                # Normalize-and-derive at load time (release-file bodies zero-modified): each
                # *_repair/*_increment's core[{gene,...}] → class-name → gene list; classes with empty
                # core are kept (0 independent criteria genes are registered as-is)
                derived = {}
                # [X4B-FIX determinism t_95015c8a] the original srcs was a set literal whose iteration
                # order follows PYTHONHASHSEED — face_v6's two sources have no class-name overlap, but
                # the derived insertion order fixes the tie order of the ranking surface (measured: the
                # PRE code flips twice in 6 consecutive runs, see out/ASSERT_DETERMINISM.json). Now an
                # explicit tuple pinned to ("stromal_repair","face_increment") = the seed0 iteration
                # order of the original set, i.e. the guard-OFF state stays byte-identical to the
                # pre-wiring baseline (measured under PYTHONHASHSEED=0) while becoming deterministic
                # across processes; same spirit as the ERRATA-E3 BLAS pins.
                srcs = (("stromal_repair", "face_increment") if n == "face_v6"
                        else ("lacrimal_increment",))
                for src in srcs:
                    for cls, e in (db.get(src) or {}).items():
                        derived[cls] = [str(x.get("gene", "")).strip().upper()
                                        for x in (e.get("core") or [])
                                        if isinstance(x, dict) and x.get("gene")]
                db = dict(db)
                db["markers"] = derived
            _lib_id_of(p, db)  # [Q2 LIBID] fail-loud: every loaded library carries a resolvable identity
            dbs.append((n, p, db))
    return dbs


# ---------------------------------------- X4B-FIX concept-kind stratification + off-domain flag (t_95015c8a)
# Pre-registration = plans/x4b_fix_20261012/PREREG_X4BFIX.md §1/§3 (mirror of the D-side production
# implementation, same semantics; Chinese-commented sibling lives at /mnt/D/EyeKB/mcp_server/eyekb_core.py).
# F1: on the genes-mode ranking surface, entries annotated concept_kind=state_program in the sidecar
# (proliferation/disease-state programs) take no part in cell_type candidate ranking — they are moved
# to the additive key state_annotations (present only when non-empty; kept entries/order/fields untouched).
# F3: off_domain advisory for "adult vocabulary on a fetal volume" (inert data read of the dev-panel
# file; the dev panel is never merged into the ranking surface — adult-path semantics frozen).
# Global rollback: env EYEKB_STATE_GUARD ∈ {0,false,off,no} (strip+casefold) = OFF = pre-wiring
# behavior (zero new keys on both surfaces; explicit-route error strings byte-untouched, proved by T3);
# unset/any other value = ON (following the ACT-v6 discipline).
# [Q2 LIBID 2026-12-20] Sidecar is FAIL-LOUD when the state guard is ON: a missing/corrupt sidecar
# file or a missing per-library block raises LibraryIdentityError (no silent no-filtering fallback).
CONCEPT_KIND_SIDECAR = MARKER_DIR / "_concept_kind_sidecar_v2.json"  # [Q2 LIBID] keyed by library_id
DEV_PANEL_FILE = MARKER_DIR / "markers_v9_dev_retina.json"  # F3 probe data source (== MARKER_LIBS["retina_dev"] path on the D production face)
_ck_cache = {"sig": None, "kindmap": None, "libs": None, "devsets": None, "warned": False}


def _state_guard_enabled():
    """env EYEKB_STATE_GUARD ∈ {0,false,off,no} (casefold) = OFF rollback; unset/other values = ON."""
    v = (os.environ.get("EYEKB_STATE_GUARD") or "").strip().casefold()
    return v not in {"0", "false", "off", "no"}


def _concept_kind_map():
    """Lazily load the sidecar -> {(library_id, entry): concept_kind}.
    [Q2 LIBID 2026-12-20] the sidecar `libs` map is keyed by the stable in-file `library_id`
    (never by the file basename). Missing / unreadable sidecar while the state guard is ON is
    fail-loud: silent degradation to "no filtering" is what let a rename erase a state layer."""
    st = _ck_cache
    try:
        p_st = CONCEPT_KIND_SIDECAR.stat()
        sig = (p_st.st_mtime_ns, p_st.st_size)
    except OSError:
        raise LibraryIdentityError("concept-kind sidecar %s is missing (fail-loud, Q2 LIBID)"
                                   % CONCEPT_KIND_SIDECAR)
    if st["sig"] == sig and st["kindmap"] is not None:
        return st["kindmap"]
    try:
        with open(CONCEPT_KIND_SIDECAR, encoding="utf-8") as f:
            d = json.load(f)
    except Exception as e:  # noqa: BLE001
        raise LibraryIdentityError("concept-kind sidecar %s unreadable (%s: %s)"
                                   % (CONCEPT_KIND_SIDECAR.name, type(e).__name__, e))
    km = {}
    for lib_id, ann in (d.get("libs") or {}).items():
        for entry, a in (ann or {}).items():
            if isinstance(a, dict) and a.get("concept_kind"):
                km[(str(lib_id), entry)] = a["concept_kind"]
    st.update(sig=sig, kindmap=km, libs=set((d.get("libs") or {}).keys()))
    return km


def _dev_panel_gene_sets():
    """F3 probe: dev-panel entry gene sets (inert data read; missing/corrupt file -> None = probe off)."""
    st = _ck_cache
    try:
        p_st = DEV_PANEL_FILE.stat()
        sig = (p_st.st_mtime_ns, p_st.st_size)
    except OSError:
        return None
    if st.get("dev_sig") == sig and st.get("devsets") is not None:
        return st["devsets"]
    try:
        with open(DEV_PANEL_FILE, encoding="utf-8") as f:
            d = json.load(f)
        ds = {e: set(g.upper() for g in gs) for e, gs in (d.get("markers") or {}).items()}
        st.update(dev_sig=sig, devsets=ds)
        return ds
    except Exception:  # noqa: BLE001
        return None


def _x4b_state_map():
    """The (library_id, entry name) -> concept_kind map when the state split is active,
    else None. Single source of truth for "is this entry a non-competing state program?" — shared
    by the split itself and by callers that must not count state entries as incumbents."""
    if not _state_guard_enabled():
        return None
    return _concept_kind_map()


def _require_sidecar_covers(dbs):
    """[Q2 LIBID] fail-loud pre-flight: every loaded library must have a concept-kind sidecar
    block (keyed by its library_id). Missing block -> LibraryIdentityError, never silent skip."""
    if not _state_guard_enabled():
        return
    _concept_kind_map()
    have = _ck_cache.get("libs") or set()
    missing = sorted({_lib_id_of(p, d) for _n, p, d in dbs} - have)
    if missing:
        raise LibraryIdentityError(
            "concept-kind sidecar %s has no block for loaded library id(s): %s; refusing to "
            "degrade silently (fail-loud, Q2 LIBID)" % (CONCEPT_KIND_SIDECAR.name, ", ".join(missing)))


def _x4b_state_kind(e, km):
    """concept_kind of one ranking entry, or None. Never mutates the entry."""
    if km is None:
        return None
    name = str(e.get("cell_type", ""))
    _path = str(e.get("library", ""))
    if not _path:
        return None
    lid = _lib_id_of(_path)
    ent = name.split("::")[-1]
    return km.get((lid, ent)) or km.get((lid, name))


def _x4b_split_state_ranking(rank_full, km=None):
    """F1 split: return (cell_type ranking surface, state_annotations sidecar list).

    Match key = (owner library basename, entry name; disambiguated 'lib::name' takes the '::' suffix).
    Both lists keep the original relative order (stable). OFF / no sidecar / zero hits -> (list, []).

    `km` may be supplied by a caller that already resolved `_x4b_state_map()`; passing it explicitly
    guarantees the split and that caller used the same snapshot.
    """
    if km is None:
        km = _x4b_state_map()
    if km is None:
        return rank_full, []
    kept, states = [], []
    for e in rank_full:
        if _x4b_state_kind(e, km) == "state_program":
            s = dict(e)
            s["concept_kind"] = "state_program"
            states.append(s)
        else:
            kept.append(e)
    return kept, states


def _x4b_off_domain_flag(gl, kept_ranking):
    """F3 criterion (frozen in PREREG §3.1, no post-hoc thresholds): dev_best >= 2 and
    dev_best > top1.n_shared (empty ranking counts as 0) -> advisory dict; else None.
    Adds a key only; never touches the ranking body."""
    if not _state_guard_enabled():
        return None
    ds = _dev_panel_gene_sets()
    if not ds:
        return None
    gset = set(gl)
    best, best_terms = 0, []
    for entry, gs in ds.items():
        n = len(gset & gs)
        if n > best:
            best, best_terms = n, [entry]
        elif n == best and n > 0:
            best_terms.append(entry)
    top1_ns = int(kept_ranking[0]["n_shared"]) if kept_ranking else 0
    if best >= 2 and best > top1_ns:
        return {"flag": "possible_dev_fetal_content", "dev_best": best,
                "dev_best_terms": sorted(best_terms)[:3],
                "hint": ("fetal/developing material should pass development_stage "
                         "(fetal|developing|postnatal) to route the dev panel library (retina_dev)")}
    return None


# ------------------------------------------------------------------ ORGDEMOTE 2026-12-03
# [PANEL-OPS Step B t_08cad4ee] 组织条件化的逐基因排除（不是权重、不是删库）。
#   引擎现状（本轮侦察实测，见 plans/panel_ops_20261203/STEP_B_RESULT.md §1）：
#     * 打分 = 命中数 n_shared（markers[cls] 是纯基因字符串列表，**无逐基因权重**可用）；
#     * 已有的组织条件化机制都是**类级**的：TISSUESCOPE 的 per-tissue excluded_classes 硬排除、
#       ANTSEGGUARD 的 applicability/scope_tissues 出界降级 —— 没有**逐基因**的组织条件化。
#   因此按 BRIEF §Step B.3 做最小接线：一张「基因 × 面板族」排除表 + 独立开关。
#   表的口径由**面板所属库**决定（不写死类名，用 owner 路径），即「在眼前节/角膜类面板里排除」
#   = 在 antseg_v10 这一族面板里排除；成纤维类面板（membrane 等）保持完全生效。
#   这样：脉络膜/视网膜查询里，眼前节面板不能靠 DCN/APOD 这类泛基质基因抢读数；
#         而角膜/眼前节查询里成纤维面板仍用 DCN/APOD 正常判别（实测：若连成纤维面板也排除，
#         153 组 −3、82 簇 −1，见 out/GATES_B_on_v1_tissuedirection.json）。
#   OFF（默认：unset 或非 {1,true,on,yes}）= 与改动前逐字节相同
#         （自证：14 条固定查询，BYTES_PRE_EDIT.json vs BYTES_OFF_STEPB.json 逐条相同）。
ORG_GENE_DEMOTE = {
    "DCN": (ANTSEG_LIB_ID,),
    "APOD": (ANTSEG_LIB_ID,),
}


def _org_demote_enabled():
    """env EYEKB_ORG_GENE_DEMOTE ∈ {1,true,on,yes} = ON; 其它（含未设）= OFF（与改动前字节相同）。"""
    v = (os.environ.get("EYEKB_ORG_GENE_DEMOTE") or "").strip().casefold()
    return v in {"1", "true", "on", "yes"}


def query_marker(genes=None, cell_type=None, library="all",
                 species=None, volume_id=None, volume_species=None, tissue=None,
                 fallback_genes=None, _widen_depth=0):
    """Local authoritative marker library query (multi-library; see MARKER_LIBS).
    - cell_type mode: return that class's markers (retina library attaches micro/rpe detail)
    - genes mode: which classes each gene reverse-hits
    genes: list[str] or comma/space-separated str. Both empty → return the class inventory.
    Cross-library class-name conflicts are disambiguated as "library::class" (v1 has none; conflict
    list in provenance.conflicts).
    library=retina_v6|face_v6 (t_38b99a15 registration): KB7 v6 repair panels; t_5d5853c9 activation
    (USER_DIRECTIVE_20260926 A1/A2): default all includes retina_v6+face_v6, env EYEKB_ACT_V6=0
    |false|off|no reverts to the three active libraries (byte-equal to the pre-activation baseline);
    lacrimal_v6 never in the default in any state (PI A3 not switched yet, explicit routing only);
    v6 release-file bodies are read-only at query time.
    library=k9_ocs (t_4bb75b26 registration, PI D17): KB9 plan-B ocular-surface 4 new entries
    REGISTERED_DEFAULT_OFF — never in the default all in any state (not in V6_DEFAULT_LIBS, no
    activation env), reachable via explicit queries only; activation requires the §10-6 mandatory
    run + separate PI approval.
    """
    dbs = _load_marker_dbs(library)
    markers, owner = {}, {}
    seen_upper = {}
    conflicts = []
    for name, path, db in dbs:
        for ct, gs in db.get("markers", {}).items():
            up = ct.upper()
            if up in seen_upper:  # cross-library class-name conflict → disambiguating suffix (display name keeps original case, v1 semantics)
                alt = f"{name}::{ct}"
                conflicts.append({"class": ct, "kept": ct, "alias": alt})
                markers[alt] = [g.upper() for g in gs]
                owner[alt] = str(path)
                continue
            markers[ct] = [g.upper() for g in gs]
            owner[ct] = str(path)
            seen_upper[up] = ct
    prov = {"library_requested": library,
            "files": [{"library": n, "path": str(p), "version": d.get("version"),
                       "note": d.get("note")} for n, p, d in dbs],
            "conflicts": conflicts}
    # Reverse-lookup index
    gene2ct = {}
    for ct, gs in markers.items():
        for g in gs:
            gene2ct.setdefault(g, []).append(ct)

    if cell_type:
        want = cell_type.strip().upper()
        hit = {ct: gs for ct, gs in markers.items() if ct.upper() == want}
        extra = {}
        if want in ("MICRO", "MICROGLIA"):
            for _, _, db in dbs:
                if "micro_detail" in db:
                    extra["micro_detail"] = db["micro_detail"]
        if want == "RPE":
            for _, _, db in dbs:
                if "rpe_detail" in db:
                    extra["rpe_detail"] = db["rpe_detail"]
        # Per-gene provenance for the membrane library (given only for hit classes, to control
        # response volume)
        for name, path, db in dbs:
            for ct in hit:
                raw = ct.split("::")[-1]
                pp = (db.get("provenance") or {}).get(raw)
                if pp and db.get("version", "").startswith("v1-membrane"):
                    extra[f"provenance_{raw}"] = pp
        # face_v6 (t_38b99a15 wiring) / lacrimal_v6 (t_e7ec73ab wiring): when a hit is a v6 entry,
        # attach the release file's granularity_note_* warning notes (data-side originals). After the
        # t_5d5853c9 activation face_v6 is inside the default all → queries for same-named stromal
        # classes (incl. the membrane canonical row) may attach the stromal caution; lacrimal_v6 is
        # explicit-routing only.
        for name, path, db in dbs:
            for gkey, gval in db.items():
                if not str(gkey).startswith("granularity_note_"):
                    continue
                if gval and any(ct.split("::")[-1] in (db.get("markers") or {})
                                for ct in hit):
                    extra[f"v6_{gkey}"] = gval
                    break
        resp = {"mode": "cell_type", "query": cell_type, "found": bool(hit),
                "markers": hit, "detail": extra, "provenance": prov}
        return _sf.wrap_resp(resp, markers, "cell_type",
                             found_classes=list(hit.keys()), provenance=prov)

    if genes:
        if isinstance(genes, str):
            raw_gl = [g.strip() for g in genes.replace(",", " ").split() if g.strip()]
        else:
            raw_gl = [str(g).strip() for g in genes if str(g).strip()]
        gl = [g.upper() for g in raw_gl]  # verbatim-equivalent to the old per-element strip().upper() (proved by the OFF full-equality gate)
        # [ORGDEMOTE 2026-12-03] 逐基因 × 面板族排除（见 ORG_GENE_DEMOTE 注释块）。
        # OFF（默认）= 整段不起作用 → 计分与响应字节与改动前相同。
        _org_on = _org_demote_enabled()
        org_demoted = []
        hits = {g: gene2ct.get(g, []) for g in gl}
        # [GENEEVIDSCOPE 2026-12-03 t_9c77c61e] 证据层与排名层守卫对齐（BRIEF §2.1–2.3）。
        # 同一个响应里 celltype_ranking 已按 scope_tissues 排除的增量类，证据层原来还在报
        # （tissue='retina' 仍出脉络膜命中）——同一个查询说出两句互相矛盾的话。这里改为：
        #   * 命中类按**它自己所属库**的 scope_tissues 判定（_inc_scope_excludes，与排名守卫同一函数）；
        #   * 出界的**不丢弃**，移到 additive 键 gene_evidence_out_of_scope（带 library +
        #     declared_scope），并集可还原（G7）；
        #   * 只在默认 all 路由生效——显式 library=X 的调用已经自己选了范围，保持零变动；
        #   * 只动证据，不动任何分数（153 组 / 82 簇 / PROBE 两态逐位相同）；
        #   * EYEKB_GENE_EVIDENCE_SCOPE=0 → 整段不起作用 → 逐字节回到改动前。
        gene_evidence_out_of_scope = {}
        if _gene_evidence_scope_enabled() and str(library or "all").strip().lower() == "all":
            _ev_reg = _scoped_inc_registry(dbs)
            _ev_key = _tissue_key(tissue)
            _ev_excl = {lib: _inc_scope_excludes(scope, _ev_key) for lib, scope in _ev_reg.items()}
            if any(_ev_excl.values()):
                for _g in gl:
                    _keep, _moved = [], []
                    for _ct in hits.get(_g, []):
                        _lb = os.path.basename(str(owner.get(_ct, "")))
                        _lb_id = _lib_id_of(str(owner.get(_ct, "")))
                        if _ev_excl.get(_lb_id):
                            _moved.append({"cell_type": _ct, "library": _lb,
                                           "declared_scope": list(_ev_reg[_lb_id])})
                        else:
                            _keep.append(_ct)
                    if _moved:
                        gene_evidence_out_of_scope[_g] = _moved
                        hits[_g] = _keep
        score = {}
        for ct in markers:
            _gs = markers[ct]
            _deny = ()
            if _org_on:
                _p = str(owner.get(ct, ""))
                _own = _lib_id_of(_p) if _p else ""
                _deny = tuple(g for g in gl if g in _gs and _own in ORG_GENE_DEMOTE.get(g, ()))
                if _deny:
                    org_demoted.extend(_deny)
            n = sum(1 for g in gl if g in _gs and g not in _deny)
            if n:
                score[ct] = {"n_shared": n, "shared_genes":
                             [g for g in gl if g in _gs and g not in _deny], "library": owner[ct]}
        ranked = sorted(score.items(), key=lambda kv: -kv[1]["n_shared"])
        # [X4B-FIX F1] concept-kind stratification on the ranking surface: state_program entries are
        # moved out into the additive key state_annotations (present only when non-empty; kept
        # entries/order/fields byte-untouched; entirely bypassed in the OFF state = pre-wiring bytes)
        rank_full = [{"cell_type": c, **s} for c, s in ranked]
        # [ANTIUNION 2026-10-20] composite (strict-superset) entries dropped from the named ranking.
        # OFF (default) = this block is skipped entirely → bytes equal the pre-wiring response.
        composite_demoted = []
        if _antiunion_enabled():
            rank_full, composite_demoted = _antiunion_split(rank_full, markers)
        # [TISSUESCOPE 2026-10-20] tissue-level candidate exclusion (hard set filter, never a score).
        # OFF (default) = skipped entirely → bytes equal the pre-wiring response; a tissue argument
        # alone only attaches the status record so callers can see whether a prior exists at all.
        tissue_scope = None
        tissue_excluded = []
        if tissue:
            if _tissue_scope_enabled():
                rank_full, tissue_excluded, tissue_scope = _tissue_scope_split(rank_full, tissue)
            else:
                rec = _tissue_inventory(tissue) or {}
                tissue_scope = {"tissue": tissue, "status": "disabled",
                                "inventory_status": rec.get("inventory_status", "not_in_crosswalk"),
                                "reason": "switch_off: EYEKB_TISSUE_SCOPE not enabled; candidates not narrowed"}
        # [ANTSEGGUARD 2026-10-20] increment eligibility: hard filter on the default composite
        # route only. Position matters (SOL item C wiring invariants):
        #   * AFTER the anti-union / tissue-scope filters, so "ownership" and the incumbent margin
        #     are measured on the candidate set that those rules really leave;
        #   * BEFORE the CL-key merge, because that merge keeps only the best-ranked member of each
        #     CL group — if a failing increment candidate ran first it could delete a production
        #     candidate of the same CL and the deletion would be unrecoverable;
        #   * state_program entries are excluded from the margin (see `_antseg_guard_split`) — they
        #     leave the ranking entirely, so they must not raise the bar for a real cell type.
        antseg_demoted = []
        antseg_guard = None
        _require_sidecar_covers(dbs)   # [Q2 LIBID] fail-loud before any state split
        _state_km = _x4b_state_map()   # one snapshot shared by the guard and the split below
        _inc_present = tuple(b for b in SCOPED_INC_LIB_IDS
                             if any(_lib_id_of(owner[c]) == b for c in owner))
        if str(library or "all").strip().lower() == "all" and _inc_present:
            rank_full, antseg_demoted, antseg_guard = _antseg_guard_split(
                rank_full, owner, tissue, _antseg_scope_tissues(dbs),
                lambda e: _x4b_state_kind(e, _state_km) == "state_program",
                libs=_inc_present, scope_map=_inc_scope_map(dbs))
        # [CLKEY 2026-10-20] same-cell-ontology-term merge (assembly layer, never a score change).
        # OFF (default) = skipped entirely → bytes equal the pre-wiring response. Runs after the
        # anti-union, tissue-scope and increment-eligibility filters so it merges what actually
        # survives, and before the state split so the state bucket keeps its existing semantics.
        cl_demoted = []
        if _cl_key_enabled():
            rank_full, cl_demoted, _cl_attached = _cl_dedup_split(rank_full, _cl_labelmap())
        rank_kept, state_ann = _x4b_split_state_ranking(rank_full, _state_km)
        # [SPECRANK 2026-12-02] specificity-weighted re-ranking (hit>=2 first, then
        # n_shared/panel_size). OFF (default) = skipped entirely -> response bytes equal the
        # pre-wiring response. Runs after every filter/split so it only re-orders what survived,
        # and after the state split so state_program entries keep their bucket untouched.
        specrank_meta = None
        if _specrank_enabled():
            rank_kept, specrank_meta = _specrank_split(rank_kept, markers)
        # compatibility field: on a single library the top-level auc_threshold semantics are kept
        auc = next((d.get("auc_threshold") for _, _, d in dbs if d.get("auc_threshold")), None)
        resp = {"mode": "genes", "query": gl, "gene_to_celltypes": hits,
                "celltype_ranking": rank_kept,
                "auc_threshold": auc, "provenance": prov}
        # [ORGDEMOTE 2026-12-03] 审计键：只在开关 ON 且确有基因被排除时出现（OFF 态字节不变）
        if org_demoted:
            resp["org_gene_demoted"] = sorted(set(org_demoted))
        # [GENEEVIDSCOPE 2026-12-03] 审计键：只在开关 ON 且确有证据被移出时出现（OFF 态字节不变）
        if gene_evidence_out_of_scope:
            resp["gene_evidence_out_of_scope"] = gene_evidence_out_of_scope
        if state_ann:
            resp["state_annotations"] = state_ann
        # [SPECRANK 2026-12-02] additive audit key, present only when the switch is ON.
        if specrank_meta is not None:
            resp["specificity_rank"] = specrank_meta
        if composite_demoted:
            resp["composite_demoted"] = composite_demoted
        # [TISSUESCOPE 2026-10-20] additive keys, present only when a tissue was supplied
        if tissue_scope is not None:
            resp["tissue_scope"] = tissue_scope
        if tissue_excluded:
            resp["tissue_excluded_candidates"] = tissue_excluded
        if cl_demoted:
            resp["cl_duplicate_demoted"] = cl_demoted
        # [ANTSEGGUARD 2026-10-20] additive keys, written only when the guard actually ran (the
        # increment is loaded on the default route). OFF state -> not present -> bytes unchanged.
        if antseg_guard is not None:
            resp["antseg_guard"] = antseg_guard
        if antseg_demoted:
            resp["antseg_guard_demoted"] = antseg_demoted
        # [ABSTAINREASON 2026-10-21] Why did this query get no answer? Additive key, opt-in only.
        # Default OFF (EYEKB_ABSTAIN_REASON unset) -> key never written -> default bytes unchanged.
        # Motivation: abstention is 17.79pp of the evaluation corpus and callers had no way to tell
        # "we have no evidence" (a coverage gap) from "we deliberately withheld a candidate" (the
        # guards doing their job). Those two need opposite responses from a user.
        if _abstain_reason_enabled() and not rank_kept:
            causes = []
            if not score:
                causes.append("no_marker_overlap")
            if composite_demoted:
                causes.append("composite_superset")
            if tissue_excluded:
                causes.append("tissue_out_of_scope")
            if antseg_demoted:
                causes.append("increment_guard")
            if state_ann:
                causes.append("state_program_only")
            if cl_demoted:
                causes.append("cl_duplicate_collapse")
            resp["abstain_reason"] = {
                "cause": causes[0] if len(causes) == 1 else ("multiple" if causes else "unknown"),
                "causes": causes,
                "n_query_genes": len(gl),
                "n_genes_with_hit": sum(1 for g in gl if hits.get(g)),
                "n_scored_classes": len(score),
                "demoted": {"composite_superset": len(composite_demoted),
                            "tissue_out_of_scope": len(tissue_excluded),
                            "increment_guard": len(antseg_demoted),
                            "state_program_only": len(state_ann or []),
                            "cl_duplicate_collapse": len(cl_demoted)},
            }
            # [ABSTAINNEAR 2026-10-22 · PI approved in chat · card = plans/abstain_grade_20261022/CARD.md]
            # An abstention currently reads as one blank bit. This additive key answers the next
            # question a caller has: what came close, and by how much did it miss.
            #
            # Whitelist is deliberately narrow — ONLY the two demotion causes whose meaning is
            # "the class is right, the release bar was not met":
            #   * state_program_only          the entry is a state/program, not a named cell type
            #   * below_increment_eligibility  right class, too few shared genes vs the incumbent
            # The other two antseg sub-reasons (out_of_declared_tissue_scope, no_declared_scope)
            # and composite/tissue exclusions mean "this class is wrong here" and are NEVER
            # surfaced — a tissue filter that leaks its own exclusions is not a filter (PI red
            # line, amendment 1). Numbers are copied verbatim from the guard; nothing is scored.
            # Key is written only when non-empty, so an all-empty abstention keeps its old bytes.
            _nm = []
            for _s in (state_ann or []):
                if _s.get("cell_type"):
                    _nm.append({"cell_type": _s.get("cell_type"),
                                "n_shared": _s.get("n_shared"),
                                "shared_genes": _s.get("shared_genes"),
                                "why": "state_program_only"})
            for _d in (antseg_demoted or []):
                if _d.get("reason") == "below_increment_eligibility" and _d.get("cell_type"):
                    _nm.append({"cell_type": _d.get("cell_type"),
                                "n_shared": _d.get("n_shared"),
                                "shared_genes": _d.get("shared_genes"),
                                "why": "increment_guard",
                                "needs_n_shared": _d.get("needs_n_shared"),
                                "best_incumbent_n_shared": _d.get("best_incumbent_n_shared")})
            if _nm:
                _nm.sort(key=lambda x: -(x.get("n_shared") or 0))
                resp["abstain_reason"]["near_miss"] = _nm[:3]
        # [X4B-FIX F3] off-domain low-confidence advisory (additive key only; criterion frozen in
        # PREREG §3.1 — the dev-panel file being absent on this surface makes the probe inert, zero
        # drift). Attached on the default all-route only — the "adult vocabulary on fetal material"
        # coverage-routing scenario is precisely the default route; explicit single-library responses
        # stay zero-change (T4 literal caliber, finalized 2026-10-12 after battery evidence).
        if ((library or "all").strip().lower()) == "all":
            od = _x4b_off_domain_flag(gl, rank_kept)
            if od:
                resp["off_domain"] = od
        # [KBGOV-B5] governance branch — skipped entirely in the OFF state; resp equals the pre baseline (A5 acceptance gate)
        if _kbgov_b5_enabled():
            _kbgov_govern_genes_resp(resp, raw_gl, species=species, volume_id=volume_id,
                                     volume_species=volume_species)
        # [FALLBACKWIDEN 2026-10-21] Empty ranking + a wider gene list offered by the caller ->
        # re-ask once on that wider list and accept the answer only if the winner shares at least
        # _fallback_widen_floor() genes. Caller-visible behaviour switch, default OFF: in the OFF
        # state this block never runs, so default bytes are unchanged. Nothing here re-scores,
        # re-ranks or relaxes a guard - the second call is the same query on more genes, and the
        # answer is only adopted when the evidence meets the floor.
        if (fallback_genes and _widen_depth == 0 and not resp["celltype_ranking"]
                and _fallback_widen_enabled(tissue)):
            fb_resp = query_marker(genes=fallback_genes, library=library, species=species,
                                  volume_id=volume_id, volume_species=volume_species,
                                  tissue=tissue, _widen_depth=1)
            fb_rank = fb_resp.get("celltype_ranking") or []
            if fb_rank and fb_rank[0].get("n_shared", 0) >= _fallback_widen_floor():
                fb_resp["fallback_widen"] = {
                    "from_genes": len(gl),
                    "to_genes": len(fb_resp.get("query") or []),
                    "n_shared": fb_rank[0].get("n_shared"),
                    "floor": _fallback_widen_floor(),
                    "reason": "empty_ranking_at_narrow_query",
                }
                return fb_resp
        return _sf.wrap_resp(resp, markers, "genes", query_genes=gl,
                             ranking=resp["celltype_ranking"], provenance=prov)

    return {"mode": "list", "cell_types": sorted(markers), "provenance": prov}


# ---------------------------------------------------------------- Tools 4/5: interpretation-layer priors (KB1, KB1v2 extension)
PRIORS_DIR = (KB / "priors").resolve()
BASELINES_DIR = (KB / "baselines").resolve()  # KB1v2-W1: general ophthalmology composition baseline layer (donor level)


def _apply_marker_repairs(priors):
    """KB7-WIRE (t_38b99a15) item ②: baseline::retina 4 red-word marker fixes — an append-style overlay.

    The original baseline JSON stays byte-untouched; the single authoritative source of the fix
    semantics =
    kb/markers/markers_v6_retina_repair.json#baseline_retina4_disposition (t_2e5e103a frozen release).
    This function applies the row_fixes of kb/baselines/_marker_repair_*.json (schema
    eyekb-marker-repair/1.0, which does not match the eyekb-baseline/ prefix → is never loaded as an
    entry) onto the entries already loaded in memory; a failed row match (cell_type + old_markers
    verbatim full equality) → that row is skipped and registered truthfully in skipped_rows
    (fail-closed: no numbers are changed from memory). Only the marker description layer is touched;
    composition fractions / distributions / identity signatures stay exactly as in the source file."""
    if not BASELINES_DIR.is_dir():
        return
    for p in sorted(BASELINES_DIR.glob("_marker_repair_*.json")):
        try:
            rep = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not str(rep.get("schema", "")).startswith("eyekb-marker-repair/"):
            continue
        entry = priors.get(rep.get("target_entry_id", ""))
        if not isinstance(entry, dict):
            continue
        applied, skipped = [], []
        for fix in rep.get("row_fixes", []):
            rows = entry.get(fix.get("target_list", "states"), [])
            hit_row = None
            for r in rows:
                if (isinstance(r, dict) and r.get("cell_type") == fix.get("cell_type")
                        and r.get("markers") == fix.get("old_markers")):
                    hit_row = r
                    break
            if hit_row is None:
                skipped.append({"cell_type": fix.get("cell_type"),
                                "reason": "old_markers row match failed (baseline body drifted or was "
                                          "already fixed) — not applied; reported rather than edited "
                                          "on assumption"})
                continue
            hit_row["markers"] = list(fix.get("new_markers", []))
            hit_row["marker_revision"] = {
                "old_markers": list(fix.get("old_markers", [])),
                "removed": fix.get("removed", []),
                "added_ref": fix.get("added_ref", ""),
                "note": fix.get("note", ""),
                "disposition_source": rep.get("disposition_source", ""),
                "repair_file": p.name,
                "repair_card": rep.get("card", ""),
            }
            applied.append(fix.get("cell_type"))
        entry["marker_repair"] = {
            "file": str(p), "schema": rep.get("schema"),
            "version": rep.get("version"), "card": rep.get("card"),
            "created": rep.get("created"),
            "original_body_untouched": True,
            "disposition_source": rep.get("disposition_source", ""),
            "applied_rows": applied, "skipped_rows": skipped,
            "residual_observations": rep.get("residual_observations", []),
            "redline": ("this fix affects only the marker description layer; composition fractions / "
                        "distributions / identity signatures keep the original file values; the original "
                        "usage_redline is unchanged — for interpretation contrast and QC flags only, "
                        "never for scoring"),
        }


def _load_priors():
    """Scan kb/priors/**/*.json (schema eyekb-prior/1.0) + kb/baselines/*.json
    (schema eyekb-baseline/1.0, KB1v2) → {entry_id: dict}.
    baseline entries carry _kind='baseline' and take query precedence over the older composition
    entries (copy, never move; the old entries stay archived)."""
    out = {}
    for p in sorted(PRIORS_DIR.rglob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if d.get("schema") == "eyekb-prior/1.0":
            d["_file"] = str(p)
            d.setdefault("_kind", "legacy")
            out[d["entry_id"]] = d
        elif d.get("schema") == "eyekb-disease/1.1":
            # KB1v2-W2: disease thin-layer entries (identity hierarchy + state axis), query precedence over v1 disease entries
            d["_file"] = str(p)
            d["_kind"] = "disease_v2"
            out[d["entry_id"]] = d
    if BASELINES_DIR.is_dir():
        for p in sorted(BASELINES_DIR.glob("*.json")):
            if p.name in ("baselines.json", "fetal_development_transitions.json",
                          "_STAGE_DISCLOSURE.json"):
                continue
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            if str(d.get("schema", "")).startswith("eyekb-baseline/"):
                # KB2c: both 1.0 and 1.1 are accepted; 1.1 carries the organism_stage dual developmental-axis tiers
                d["_file"] = str(p)
                d["_kind"] = "baseline"
                out[d["entry_id"]] = d
    _apply_marker_repairs(out)  # KB7-WIRE ② (t_38b99a15): append-style red-word fix overlay layer
    return out


def _fetal_concept_response(request_stage):
    """KB2c red line 1: fetal/developing queries must not borrow the adult bucket — returns the transition-state concept entry (ruling Q5)."""
    p = BASELINES_DIR / "fetal_development_transitions.json"
    concept = None
    if p.is_file():
        try:
            concept = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            concept = None
    return {"mode": "fetal_development_concept",
            "entry_id": "fetal_development_transitions",
            "request_stage": request_stage,
            "note": ("the KB currently has no filled fetal/developing composition baseline; per the KB2c "
                     "ruling and the PI red line, adult baselines must not answer fetal/developing-stage "
                     "questions by proxy (\"even for the same tissue, fetal profiles are not "
                     "interchangeable with adult ones\" — the maintainer's methodological rule). "
                     "The active interpretation engine must abstain on fetal/developing-stage samples "
                     "(E4 = OOD_strict)."),
            "concept": concept,
            "source_file": str(p),
            "usage_redline": ("this response is not a composition baseline; extrapolating the fraction "
                              "intervals of adult entries onto fetal/developing material is forbidden.")}


def _resolve_sources(entry):
    """sid → traceable source object (PMID/path); interpretation-layer red line: every expectation is expected to carry a citation."""
    return {s["sid"]: {k: v for k, v in s.items() if k != "sid"}
            for s in entry.get("sources", [])}


# KB2c developmental-stage contract at the query surface (ruling Q1, red line 2).
# The four level names are fetal / adult / developing / unknown. "" means "not specified" and
# resolves to the adult main file; the documented synonyms fold onto a level and say so; every
# other literal -- organoid, organoid_Day30, a misspelling -- resolves to the unknown tier with a
# flag naming it. The builder side has implemented this rule since KB2c
# (scripts/baselines/build_baselines.py:classify_uberon -> "organoid -> unknown + flag", and the
# stage_axis block shipped with every baseline carries the same unknown_rule); the query path used
# to fall through to the adult baseline instead, which is the silent adult assignment the ruling
# forbids.
STAGE_TIERS = ("fetal", "adult", "developing", "unknown")
STAGE_FOLD = {"any": "adult", "postnatal": "developing"}
STAGE_FOLD_RULE = {
    "adult": 'documented synonym: "any" = the main-file caliber (adult-only entries)',
    "developing": "postnatal -> developing (KB2c ruling Q1 mapping)",
}
STAGE_UNRECOGNISED_RULE = ("unrecognised development_stage literal -> the unknown tier (KB2c ruling "
                           "Q1: organoid is neither fetal tissue nor adult; red line 2: no stage is "
                           "ever silently assigned to adult)")
STAGE_ACCEPTED_LITERALS = ("", "fetal", "adult", "developing", "unknown", "postnatal", "any")


def _stage_literal_note(requested, tier, recognised, rule):
    """Disclosure block for a development_stage literal that was not itself a contract tier name.

    It names the caller's literal, whether it is a recognised spelling, the tier it resolved to and
    the accepted spellings, so a caller can see that its input was folded rather than matched. It is
    disclosure only: it changes no row, no interval and no name.
    """
    return {"requested": requested, "recognised_literal": recognised, "tier": tier,
            "flag": "stage_literal_folded" if recognised
                    else "unrecognised_development_stage_literal",
            "accepted_literals": list(STAGE_ACCEPTED_LITERALS), "rule": rule}


def _composition_answer_view(resp):
    """Return only the parts of a composition response that answer the question.

    Rows carry their own citations (sources_resolved per row), so the provenance lookup, the
    stratum breakdown, the stage disclosure and the caliber metadata can be left out without
    losing evidence. What is dropped is named in omitted_fields, and repeated calls with
    detail="full" (the default) return everything exactly as before.
    """
    keep = ("entry_id", "title", "species", "tissue", "disease", "organism_stage",
            "development_stage", "rows", "states", "fine_types", "flags", "caveats",
            "source_file", "usage_redline", "usage_scope", "inventory_status", "inventory_note",
            "baseline_status", "distribution_method", "composition_status", "stage_query_note",
            "stage_literal")
    out = {k: resp[k] for k in keep if k in resp}
    dropped = sorted(k for k in resp if k not in out)
    out["detail"] = "answer"
    out["omitted_fields"] = dropped
    out["omitted_note"] = (
        "These fields were left out to keep the response readable. Their absence is a size choice, "
        "not a statement that the evidence is missing: every row still carries its own citations "
        "in sources_resolved. Call again with detail=\"full\" (the default) for strata, "
        "stage_disclosure, provenance and the rest of the caliber metadata.")
    return out


def get_tissue_composition(species, tissue, disease="", development_stage="", detail="full"):
    """Composition-baseline query: cell-composition list + fraction intervals + citations for this
    species and tissue (optionally with a disease).
    species: human|mouse|...; tissue: retina|fibrovascular_membrane|...; disease optional.
    development_stage (KB2c two-axis retrieval): ""|any = main-file caliber (adult-only entries);
    adult = adult main file;
    fetal|developing = returns the transition-state concept entry (borrowing the adult bucket is
    forbidden, PI red line); unknown = only the unknown-tier entries
    (e.g. GSE158629 RPE, a source with no age column).
    The literal is resolved, never guessed: "any" and "" reach the adult main file, postnatal folds
    to developing, and every other literal -- organoid, organoid_Day30, a misspelling -- resolves to
    the unknown tier (ruling Q1: organoid→unknown+flag). A folded or unrecognised literal adds a
    stage_literal block naming the literal and the tier it reached, so no stage is ever silently
    assigned to adult (red line 2).
    Returned rows = main table (normal entries major_classes / disease membrane entries
    major_compartments) + state layer + flags + caveats + provenance. Evidence and QC flags only,
    never for scoring."""
    requested = development_stage or ""
    want = requested.strip().lower()
    stage_literal = None        # disclosure block; set only when the literal was not a tier name
    if want in STAGE_FOLD:
        want = STAGE_FOLD[want]
        stage_literal = _stage_literal_note(requested, want, True, STAGE_FOLD_RULE[want])
    elif want and want not in STAGE_TIERS:
        # KB2c red line 2: an unrecognised literal must not reach the adult baseline by falling
        # through -- it resolves to the unknown tier, and says so.
        want = "unknown"
        stage_literal = _stage_literal_note(requested, "unknown", False, STAGE_UNRECOGNISED_RULE)
    if want in ("fetal", "developing"):
        resp = _fetal_concept_response(want)
        if stage_literal:
            resp["stage_literal"] = stage_literal
        return resp
    priors = _load_priors()
    sp = (species or "").strip().lower()
    ti = (tissue or "").strip().lower()
    dis = (disease or "").strip().lower()
    cands = []
    for e in priors.values():
        if sp and e.get("species", "").lower() != sp:
            continue
        if ti and ti not in (e.get("tissue", "") or "").lower():
            continue
        if dis:
            if (e.get("disease") or "").lower().find(dis) < 0:
                continue
        elif e.get("disease"):
            # no disease given → only baseline entries are wanted; but if this tissue has only disease
            # entries, return those too and mark them
            cands.append((2, e))
            continue
        cands.append((0 if not dis else 1, e))
    if not cands:
        resp = {"error": f"no matching composition entry (species={species!r} tissue={tissue!r} disease={disease!r})",
                "available": [{"entry_id": e["entry_id"], "species": e.get("species"),
                               "tissue": e.get("tissue"), "disease": e.get("disease")}
                              for e in priors.values()]}
        # The literal was resolved before this branch. Carry the disclosure here too, so the one
        # case where nothing answered at all is still the case where the caller can see that its
        # literal was folded rather than matched (the block claims exactly that, unconditionally).
        if stage_literal:
            resp["stage_literal"] = stage_literal
        return resp
    cands.sort(key=lambda x: (x[0], 0 if x[1].get("_kind") == "baseline" else 1))
    # KB2c: development_stage=unknown → only the unknown-tier entries (e.g. RPE); adult/"" → the current main file
    if want == "unknown":
        unk = [c for c in cands if str(c[1].get("organism_stage", "")).startswith("unknown")]
        if not unk:
            resp = {"mode": "no_unknown_stage_entry", "request_stage": "unknown",
                    "note": (f"this query has no organism_stage=unknown tier entry (species={species!r} "
                             f"tissue={tissue!r}); the unknown-tier source list is in "
                             f"kb/baselines/_STAGE_DISCLOSURE.md"),
                    "disclosure_file": str(BASELINES_DIR / "_STAGE_DISCLOSURE.md")}
            if stage_literal:
                resp["stage_literal"] = stage_literal
            return resp
        cands = unk
    entry = cands[0][1]
    rows = entry.get("major_classes") or entry.get("major_compartments") or []
    for r in rows:  # guard: every source_id in the row must resolve
        r["sources_resolved"] = [_resolve_sources(entry).get(s, {"sid": s, "MISSING": True})
                                 for s in r.get("source_ids", [])]
    resp = {"entry_id": entry["entry_id"], "title": entry["title"],
            "species": entry.get("species"), "tissue": entry.get("tissue"),
            "disease": entry.get("disease"), "frozen_date": entry.get("frozen_date"),
            "organism_stage": entry.get("organism_stage",
                                        "unannotated(v1 archived entry — adult assertions must use the "
                                        "kb/baselines v1.1 main file)"),
            # KB3 (t_5425a7ca) clause 6: a composition statement must be able to answer "which development
            # stage" — exit-level pass-through
            "development_stage": entry.get("development_stage", "unknown"),
            "evidence_grades": entry.get("evidence_grades"),
            "rows": rows,
            "states": entry.get("states") or entry.get("myeloid_states") or [],
            "fine_types": entry.get("fine_types"),
            "flags": entry.get("flags"),
            "caveats": entry.get("caveats"),
            "provenance": _resolve_sources(entry),
            "source_file": entry["_file"],
            "usage_redline": ("for interpretation contrast and QC flags only; converting it into a "
                              "module score / label weighting / confidence bonus / candidate ranking "
                              "score / composite QC score is forbidden (KB1v2 red line 1, fully "
                              "inheriting the REVIEWER_LLM T3 extended wording)")}
    # [TISSUESCOPE 2026-10-20] inventory_status: an EMPTY major_classes list must never be read as
    # "this tissue has no cells". It means the prior has not been built yet. Callers get an explicit
    # gap signal plus whatever class list IS available from the crosswalk (names only, no fractions).
    _cw = _load_crosswalk() or {}
    _ti = _tissue_key(tissue)
    _rec = (_cw.get("tissues") or {}).get(_ti)
    if not rows:
        resp["inventory_status"] = "absent"
        resp["inventory_note"] = ("major_classes is empty for this tissue: the composition prior has "
                                  "not been built. This is a GAP, not a statement that the tissue "
                                  "contains no cells.")
    else:
        resp["inventory_status"] = "available"
    if _rec is not None:
        resp["tissue_class_crosswalk"] = {
            "crosswalk": "_tissue_class_crosswalk_v1.json",
            "inventory_status": _rec.get("inventory_status"),
            "kb_classes": [c.get("kb_class") for c in (_rec.get("classes") or [])],
            "unmapped_baseline_rows": _rec.get("unmapped_rows") or [],
            "note": "class names only; candidate-exclusion prior, never a score or weight"}
    # KB1v2 (REVIEWER_LLM T2): baseline entries pass through their caliber fields; skeleton entries are
    # explicitly marked "interval not estimable"
    if entry.get("_kind") == "baseline":
        resp.update({
            "baseline_status": entry.get("status"),
            "anchor": entry.get("anchor"),
            "t2_fields": entry.get("t2_fields"),
            "usage_scope": entry.get("usage_scope"),
            "distribution_method": entry.get("distribution_method"),
            "donor_level_main": entry.get("donor_level_main"),
            "pooled_all_cells": entry.get("pooled_all_cells"),
            "composition_status": entry.get("composition_status"),
            "mapping_from_t_6f5cc731": entry.get("mapping_from_t_6f5cc731"),
            "verdict": entry.get("verdict"),
            # KB2c dual-tier pass-through on the developmental axis (red line: the two tiers keep separate
            # identity signatures; unknown must be disclosed)
            "stage_axis": entry.get("stage_axis"),
            "stage_note": entry.get("stage_note"),
            "stage_disclosure": entry.get("stage_disclosure"),
            "excluded_nonadult_units": entry.get("excluded_nonadult_units"),
            "adult_only_meta": entry.get("adult_only_meta"),
            "donor_level_adult_pool_contrast": entry.get("donor_level_adult_pool_contrast"),
            "pooled_adult_only_main": entry.get("pooled_adult_only_main"),
            "identity_signature": entry.get("identity_signature"),
            "strata": entry.get("strata"),
            "stage_query_note": (
                "main file = adult-only (donor_age>=18y, KB2c ruling Q2); citing the mixed-caliber v1.0 "
                "legacy numbers may only be attached to "
                "donor_level_adult_pool_contrast (tier=...__adult_pool__v1.0); the two tiers' signatures "
                "are not interchangeable; fetal/developing queries must not borrow this entry "
                "(the transition-state concept entry is returned instead)"
                if entry.get("organism_stage") == "adult" else
                "this entry has organism_stage=unknown — citing it as an adult baseline is forbidden "
                "(KB2c red line 2 disclosure entry)"
                if str(entry.get("organism_stage", "")).startswith("unknown") else ""),
        })
    # KB7-WIRE ② (t_38b99a15): pass-through of the marker-fix ledger (the field appears only on entries that
    # already carry the overlay; unfixed entries see a zero-change response) — consumers can audit old→new
    # and the citation
    if entry.get("marker_repair"):
        resp["marker_repair"] = entry["marker_repair"]
    if stage_literal:
        resp["stage_literal"] = stage_literal
    if (detail or "").strip().lower() in ("answer", "compact", "brief", "short"):
        return _composition_answer_view(resp)
    return resp


def get_disease_prior(disease, tissue=""):
    """Disease-prior query: expected cell×state matrix + unexpected/contamination flags + marker
    signatures + citations.
    disease: substring matching (e.g. 'proliferative'/'PDR' → the proliferative diabetic retinopathy
    entry); tissue optionally filters the tissue side.
    Evidence and QC flags only, never for scoring."""
    priors = _load_priors()
    dis = (disease or "").strip().lower()
    alias = {"pdr": "proliferative diabetic", "增殖期糖网": "proliferative diabetic",
             "增殖型糖尿病视网膜病变": "proliferative diabetic",
             "proliferative dr": "proliferative diabetic"}
    dis = alias.get(dis, dis)
    ti = (tissue or "").strip().lower()
    ddis = (lambda e: (e.get("disease") or "").lower())
    hits = [e for e in priors.values()
            if (ddis(e) and dis and dis in ddis(e))
            or dis in (e.get("entry_id", "").lower())
            or any(dis in w for w in (e.get("title", "") or "").lower().split()[:6])]
    if not hits and dis:
        hits = [e for e in priors.values()
                if e.get("disease") and (set(dis.split()) & set(ddis(e).split()))]
    # disease judgement entries (kb/priors/disease/, carrying the expected matrix) take precedence over
    # composition entries (composition/);
    # KB1v2: new-schema thin-layer entries (disease_v2) take precedence over v1 disease entries
    hits.sort(key=lambda e: (0 if e.get("_kind") == "disease_v2" else
                             (1 if e.get("expected_cell_state_matrix") else 2)))
    if not hits:
        return {"error": f"no matching disease entry: {disease!r}",
                "available": [{"entry_id": e["entry_id"], "disease": e.get("disease")}
                              for e in priors.values() if e.get("disease")]}
    entry = hits[0]
    matrix = entry.get("expected_cell_state_matrix") or []
    if ti:
        matrix = [m for m in matrix if ti in (m.get("tissue") or "").lower()]
    src = _resolve_sources(entry)
    for m in entry.get("expected_cell_state_matrix") or []:
        m["sources_resolved"] = [src.get(s, {"sid": s, "MISSING": True})
                                 for s in m.get("source_ids", [])]
    resp = {"entry_id": entry["entry_id"], "title": entry["title"],
            "disease": entry.get("disease"), "species": entry.get("species"),
            "organism_stage": entry.get("organism_stage",
                                        "unannotated(v1 archived entry)"),  # KB2c clause 6: an assertion must carry its development stage
            "tissue_scope": entry.get("tissue_scope"),
            "expected_cell_state_matrix": matrix,
            "unexpected_flags": entry.get("unexpected_flags"),
            "contamination_flags": entry.get("contamination_flags"),
            "signatures": entry.get("signatures"),
            "caveats": entry.get("caveats"),
            "provenance": src, "source_file": entry["_file"],
            "usage_redline": ("for interpretation contrast and QC flags only; converting it into a "
                              "module score / label weighting / confidence bonus / candidate ranking "
                              "score / composite QC score is forbidden (KB1v2 red line 1, fully "
                              "inheriting the REVIEWER_LLM T3 extended wording)")}
    # KB1v2-W2 (T4/T2): thin-layer entries pass through identity hierarchy / state axis / evidence conditions
    # / mismatch warnings
    if entry.get("_kind") == "disease_v2":
        resp.update({
            "schema_version": entry.get("schema"),
            "context": entry.get("context"),
            "usage_scope": entry.get("usage_scope"),
            "sampling_mismatch_warning": entry.get("sampling_mismatch_warning"),
            "identity_hierarchies": entry.get("identity_hierarchies"),
            "state_axes": entry.get("state_axes"),
            "signature_evidence_T4": entry.get("signature_evidence_T4"),
            "unexpected_disposition_queues": entry.get("unexpected_disposition_queues"),
            "minimum_usability_criteria": entry.get("minimum_usability_criteria"),
            "matrix_anchor": entry.get("matrix_anchor"),
        })
    return resp


# ------------------------------------------------- reason-tag join table (K3->KB1v2-W4 three fields)
# KB11-A convergence (card t_0ec42aa8, 2026-10-15): the join table is switched to the v2.4.2 full
# sidecar (kb/literature_db/evidence_meta_v2.4.2_2026-10.jsonl; 3885 rows / 3885 unique PMIDs,
# a strict superset of the v2.0 file). Authority layers are separate and must not be collapsed:
# content authority = that file, byte-identical on both mirror sides (sha256 25f225db...); delivery
# authority = this repository copy; runtime entry = the D-side service directory, unchanged.
# Retrieval semantics / ranking / scoring are untouched -- additive join fields only (the K3
# additive contract is unchanged).
# Fallback shape follows the runtime entry: a missing primary file falls back to v2.0, so a
# rollback is "restore the previous file layout", not "edit this code back".
# External face: the v2.4.2 rows carry Chinese reviewer prose in exactly two leaves
# (evidence_context.locator_anchor, claim_relation[].note). This repository copy is the English
# delivery face, so the sampling point below renders a sanitised projection instead of
# machine-translating: a dict key or list element whose subtree carries CJK is dropped, and
# residual CJK code points are stripped from surviving plain strings. Judge: CJK count on the
# external output path = 0.
REASON_SIDECAR = (EYEKB_ROOT / "kb" / "literature_db" /
                  "evidence_meta_v2.4.2_2026-10.jsonl")
_REASON_SIDECAR_V20 = (EYEKB_ROOT / "kb" / "literature_db" /
                       "evidence_meta_v2.0_2026-09.jsonl")  # pre-KB11 default, kept as fallback
_REASON_SIDECAR_V1 = (EYEKB_ROOT / "kb" / "literature_db" /
                      "inclusion_reason_v2.0_2026-09.jsonl")  # v1 archive, read-only
_reason_cache = {"path": None, "mtime": None, "map": {}}

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")
_WS_RE = re.compile(r"[ \t]{2,}")
_DROP = object()


def _external_face(v):
    """Project a reason-join value onto the English delivery face (CJK dropped, never translated)."""
    if isinstance(v, str):
        if not _CJK_RE.search(v):
            return v
        s = _WS_RE.sub(" ", _CJK_RE.sub("", v)).strip()
        return s if s else _DROP
    if isinstance(v, list):
        return [y for y in (_external_face(x) for x in v) if y is not _DROP]
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            y = _external_face(x)
            if y is not _DROP:
                out[k] = y
        return out
    return v


def _ext(v):
    y = _external_face(v)
    return None if y is _DROP else y


def _reason_sidecar_path():
    return REASON_SIDECAR if REASON_SIDECAR.is_file() else _REASON_SIDECAR_V20


def _reason_map():
    path = _reason_sidecar_path()
    try:
        mt = path.stat().st_mtime
    except Exception:
        return {}
    if _reason_cache["mtime"] != mt or _reason_cache["path"] != str(path):
        _reason_cache["map"] = {}
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                    _reason_cache["map"][str(d["pmid"])] = {
                        "inclusion_reason": _ext(d["inclusion_reason"]),
                        "reason_confidence": _ext(d["confidence"]),
                        "reason_method": _ext(d.get("matched_rule", "")),
                        # KB1v2-W4 three-field pass-through: multi-select + claim relation
                        # + evidence context
                        "inclusion_reasons": _ext(d.get("inclusion_reasons")),
                        "claim_relation": _ext(d.get("claim_relation")),
                        "evidence_context": _ext(d.get("evidence_context")),
                        "evidence_verification_status": _ext(d.get("verification_status")),
                    }
                except Exception:
                    continue
        _reason_cache["mtime"] = mt
        _reason_cache["path"] = str(path)
    return _reason_cache["map"]


# ---------------------------------------------------------------- Tool 6: annotation evidence
# [LINKSPINE 2026-10-21] Reader-facing evidence trail for a cell-type entry. This is a disclosure
# surface: it reports what identifies an entry, where the knowledge came from, which pages describe
# it and which papers in the shipped corpus back it. Like the retrieval service, it must not be
# consumed as input to any score, weighting, ranking or confidence measure.
# [card t_05e9bfb0, P-3] the disclosure surface reads registry v2 (scope all ∪ retina_dev,
# chunk backfilled, structured locator, corpus provenance). v1 stays on disk untouched so the
# previous generation can still be compared row by row.
LINK_REGISTRY = KB / "link_registry" / "LINK_REGISTRY_v2.jsonl"
_link_cache = {"mtime": None, "rows": []}


def _link_rows():
    """Lazy-load the link registry, re-reading it when the file changes on disk."""
    try:
        mt = LINK_REGISTRY.stat().st_mtime
    except OSError:
        return []
    if _link_cache["mtime"] != mt:
        rows = []
        try:
            for line in LINK_REGISTRY.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    d = json.loads(line)
                    if "error" not in d:
                        rows.append(d)
        except Exception:
            rows = []
        _link_cache["rows"] = rows
        _link_cache["mtime"] = mt
    return _link_cache["rows"]


def _link_norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


# Cell Ontology alignment: short library names ("MG", "Rod") mapped to their official CL label
# ("Mueller cell", "retinal rod cell"). Used only to widen the lookup, so a reader who searches by
# the standard ontology name lands on the same entry as one who searches by the library's own name.
# A reader who knows the cell type should not be told it is unknown because they used CL's spelling.
CL_ALIGNMENT = KB / "markers" / "markers_cl_alignment_v2_unified.json"
_cl_label_cache = {"mtime": None, "by_label": {}}


def _cl_label_lookup():
    """{normalised CL label: short library name}."""
    try:
        mt = CL_ALIGNMENT.stat().st_mtime
    except OSError:
        return {}
    if _cl_label_cache["mtime"] != mt:
        by_label = {}
        try:
            labels = json.loads(CL_ALIGNMENT.read_text(encoding="utf-8")).get("labels", {})
            for short, meta in labels.items():
                cl_label = (meta or {}).get("cl_label")
                if cl_label:
                    by_label.setdefault(_link_norm(cl_label), short)
        except Exception:
            by_label = {}
        _cl_label_cache["by_label"] = by_label
        _cl_label_cache["mtime"] = mt
    return _cl_label_cache["by_label"]


# The gene x paper index records, per (gene, paper), where the symbol occurs in the shipped corpus.
# It is the row-level proof behind a citation's gene-match flag: a citation may claim `gene_match`
# only if this index has a row for that (paper, gene). Loaded lazily and cached by mtime.
GENE_PAPER_INDEX = KB / "link_registry" / "out" / "GENE_PAPER_INDEX_v1.tsv"
_gene_index_cache = {"mtime": None, "by_pmid": {}}


def _gene_index():
    """{pmid: {gene, ...}} for the (paper, gene) pairs actually present in the shipped index."""
    try:
        mt = GENE_PAPER_INDEX.stat().st_mtime
    except OSError:
        return {}
    if _gene_index_cache["mtime"] != mt:
        by_pmid = {}
        try:
            with GENE_PAPER_INDEX.open(encoding="utf-8") as fh:
                header = fh.readline().rstrip("\n").split("\t")
                ix = {name: i for i, name in enumerate(header)}
                gi = ix.get("gene")
                pi = ix.get("pmid", ix.get("paper_id"))
                if gi is not None and pi is not None:
                    for line in fh:
                        parts = line.rstrip("\n").split("\t")
                        if len(parts) > max(gi, pi):
                            by_pmid.setdefault(parts[pi], set()).add(parts[gi])
        except Exception:
            by_pmid = {}
        _gene_index_cache["by_pmid"] = by_pmid
        _gene_index_cache["mtime"] = mt
    return _gene_index_cache["by_pmid"]


def _citation_view(c):
    """One citation, with the evidence that lets a reader check it against the paper's own text."""
    indexed = _gene_index().get(str(c.get("pmid")), set())
    genes_in_text = [g for g in (c.get("genes_in_text") or []) if g in indexed]
    verified = bool(genes_in_text)
    out = {"pmid": c.get("pmid"), "title": c.get("title"),
           "journal": c.get("journal"), "year": c.get("year"),
           "tissues": c.get("tissues"), "marker_genes": c.get("marker_genes"),
           "relevance": c.get("relevance"), "snippet": c.get("chunk")}
    if verified:
        out["gene_match"] = True
        out["genes_in_text"] = genes_in_text
        out["evidence_locator"] = c.get("evidence_locator")
        out["evidence_source"] = c.get("evidence_source")
    else:
        out["gene_match"] = False
        out["note"] = ("topical match only — this paper is about the cell type but its text does "
                       "not name the marker genes used here, so they should not be expected in it")
    return out


def explain_annotation(cell_type, tissue=None, top_k=5):
    """Evidence bundle behind a cell-type entry.

    cell_type: the label to explain (e.g. "RPE", "Muller glia", "lens fiber cell").
    tissue: optional filter over the attached citations (retina/cornea/RPE/...).
    top_k: how many citations to return.

    Returns the entry's marker panel, the library it lives in, whether it is reachable on the
    default answer surface or only by explicit routing, the knowledge-base pages that describe it,
    any textbook edition+page anchor behind its definition, and the papers in the shipped corpus
    that back it — each with journal and year, so the trail can be checked without network access.

    Each citation also says whether it was verified against the paper's own full text: `gene_match`
    is true when at least one of the entry's marker genes actually occurs in that paper's text,
    `genes_in_text` lists which ones, and `evidence_locator` gives the chunk and section where the
    first of them was found. A citation with `gene_match: false` is a topical match only — the paper
    is about this cell type but its text does not name the genes used here, so a reader should not
    expect to find them there. A citation is counted as verified only when the shipped gene index
    has a row for it, so the flag cannot be set by hand.

    Unknown labels return the nearest available entries instead of an empty object.
    """
    rows = _link_rows()
    if not rows:
        return {"error": "link registry not found",
                "expected_at": str(LINK_REGISTRY),
                "hint": "rebuild it with kb/link_registry/scripts/build_link_registry.py"}
    want = _link_norm(cell_type)
    exact = [r for r in rows if _link_norm(r.get("cell_type")) == want]
    matched_by = "library name"
    if not exact and want:
        # The reader may have used the Cell Ontology's own label ("Mueller cell") instead of the
        # library's short name ("MG"). Resolve through the alignment before giving up.
        short = _cl_label_lookup().get(want)
        if short:
            exact = [r for r in rows if _link_norm(r.get("cell_type")) == _link_norm(short)]
            if exact:
                matched_by = "cell ontology label"
    if not exact and want:
        exact = [r for r in rows if want in _link_norm(r.get("cell_type"))]
        if exact:
            matched_by = "partial name"
    if not exact:
        return {"found": False, "cell_type": cell_type,
                "available": sorted({r.get("cell_type", "") for r in rows if r.get("cell_type")})}
    hits = []
    for r in exact:
        cites = r.get("citations", [])
        if tissue:
            t = str(tissue).lower()
            filt = [c for c in cites if t in str(c.get("tissues", "")).lower()]
            if filt:
                cites = filt
        views = [_citation_view(c) for c in cites[:int(top_k)]]
        hits.append({
            "entry_id": r.get("entry_id"),
            "cell_type": r.get("cell_type"),
            "library": r.get("library"),
            "key_markers": r.get("genes_top", []),
            "n_genes": r.get("n_genes"),
            "wiki_pages": r.get("wiki_pages", []),
            "textbook_anchors": [{"book": b, "page": p} for b, p in r.get("book_anchors", [])],
            "citations": views,
            "citations_verified": sum(1 for v in views if v.get("gene_match")),
            "mcp_route": r.get("mcp_route"),
            "skill": r.get("skill_trigger"),
        })
    return {"found": True, "cell_type": cell_type, "n_matches": len(hits),
            "matched_by": matched_by,
            "entries": hits,
            "discipline": "evidence disclosure only — not an input to any score, weighting or ranking"}


if __name__ == "__main__":
    # minimal self-test without MCP (tool kernel layer)
    print(json.dumps(query_marker(cell_type="RPE", library="retina"), ensure_ascii=False)[:400])
    print(json.dumps(query_marker(cell_type="Endo")["found"], ensure_ascii=False))
    print(json.dumps(get_kb_page("topic", "vascular")["file"], ensure_ascii=False))
    print(json.dumps(get_kb_page("topic", "../../etc/passwd"), ensure_ascii=False))
