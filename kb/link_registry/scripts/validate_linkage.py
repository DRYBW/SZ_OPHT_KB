#!/usr/bin/env python3
"""Linkage gate: a knowledge entry counts as wired only when all five fields are populated.

    kb_entry  <->  wiki_page  <->  pmids  <->  mcp_route  <->  skill_trigger

Exit code 0 = pass, 1 = at least one check failed (silent gaps are what this gate exists to
prevent). Every failure prints a check code so a reading can name what failed:

  per-row linkage (the original rule, now with codes)
    L01 NO_EVIDENCE_LINK        no citation and no source page
    L02 NO_WIKI_PAGE            no page a reader can open
    L03 NO_MCP_ROUTE            no explicit tool call
    L04 NO_SKILL_TRIGGER        no documented way to consume it
    L05 WIKI_PAGE_MISSING_FILE  a listed page path does not exist under kb/
    L06 ROUTE_NOT_ANSWERING     the row's own mcp_route does not answer when re-issued
    L07 UNSUPPORTED_VERIFIED_CITATION  gene-verified citation with no row in the shipped index

  coverage completeness (card t_05e9bfb0, P-3 — "the gate could not see the 25 missing entries")
    C01 MISSING_ENTRY           an entry of the authoritative scope has no registry row
    C02 ORPHAN_ROW              a row names an entry that is neither in scope nor a declared extra
    C03 DUPLICATE_KEY           the same entry_id appears more than once
    C04 SCOPE_UNENUMERABLE      the library loader could not be run (fail-closed, not a pass)

  locator / provenance (card t_05e9bfb0, P-1c)
    P01 LOCATOR_UNRESOLVED      a citation locator does not re-resolve on the current corpus
    P02 CORPUS_UNPROVENANCED    rows carry no built_against_corpus
    P03 CORPUS_ABSENT           no corpus could be resolved, so P01 could not be measured

The scope is enumerated from the SAME loader the builder uses (`eyekb_core._load_marker_dbs`), so
the "should be registered" set is the service's own answer surface and not a list copied from the
builder. Libraries that are registered in addition to that scope are read from
`REGISTRY_SCOPE_EXCEPTIONS.json` — each one must carry a reason, and an exception that does not
name a registered marker library is itself a failure (C02).
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REG = HERE.parent / "LINK_REGISTRY_v2.jsonl"
EXCEPTIONS_FILE = HERE.parent / "REGISTRY_SCOPE_EXCEPTIONS.json"

MIN_PMIDS = 1        # at least one in-corpus paper backing the entry
# A textbook row backs a structural claim with a book page rather than a paper, so it satisfies the
# evidence link through book_anchors instead of pmids. Every other link is still required.
REQUIRE_WIKI = True  # the entry must be reachable from a written page
REQUIRE_MCP = True   # the entry must be reachable by an explicit tool call
REQUIRE_SKILL = True # a skill must document how to consume it

# Consistency rule for the citation layer: a citation labelled "this paper states our marker genes"
# must be backed by a row in the shipped full-text gene index for that paper. Without this check the
# flag could be asserted by hand and nothing would notice. The index ships with the knowledge base,
# so the check runs anywhere, with no corpus and no network.
REQUIRE_INDEX_ROW_FOR_VERIFIED = True
GENE_INDEX = HERE.parent / "out" / "GENE_PAPER_INDEX_v1.tsv"

SCOPE_LIBS = ("all", "retina_dev")      # authoritative coverage scope (P-3): all ∪ retina_dev
# Same token rule as the shipped gene index: standalone uppercase symbol, non-alphanumerics on
# both sides, dashed and undashed spellings both accepted.
TOKEN = re.compile(r'(?<![A-Za-z0-9])([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*)(?![A-Za-z0-9])')


def index_papers():
    if not GENE_INDEX.is_file():
        return None
    out = {}
    with GENE_INDEX.open(encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if len(p) < len(head):
                continue
            out.setdefault(p[1], set()).add(p[0])
    return out


def _load_scope():
    """(entry_id -> (library, cell_type)) for every entry the service says exists in scope.

    Returns (mapping, error). Both come from `eyekb_core._load_marker_dbs`, the same loader the
    registry builder iterates, so a library that answers `query_marker` but is absent from the
    registry is visible here by construction.
    """
    sys.path.insert(0, str(ROOT / "mcp_server"))
    try:
        import eyekb_core as core
    except Exception as exc:                                            # noqa: BLE001
        return {}, f"cannot import eyekb_core ({type(exc).__name__}: {exc})"
    out = {}
    try:
        for lib in SCOPE_LIBS:
            for name, _path, data in core._load_marker_dbs(lib):
                for cls, genes in (data.get("markers") or {}).items():
                    if not isinstance(genes, list):
                        continue
                    out[f"{name}::{cls}"] = (name, cls)
    except Exception as exc:                                            # noqa: BLE001
        return {}, f"loader raised ({type(exc).__name__}: {exc})"
    return out, None


def _exceptions():
    """Declared libraries outside the scope: {library: reason}. Raises on a malformed file."""
    if not EXCEPTIONS_FILE.is_file():
        return {}
    d = json.loads(EXCEPTIONS_FILE.read_text(encoding="utf-8"))
    out = {}
    for ex in d.get("exceptions") or []:
        lib = (ex.get("library") or "").strip()
        reason = (ex.get("reason") or "").strip()
        if not lib or len(reason) < 20:
            raise ValueError(f"declared exception without a reason: {ex!r}")
        out[lib] = reason
    return out


def _route_answers(row):
    """Re-issue the row's own mcp_route. True/False/None (None = could not be parsed)."""
    route = row.get("mcp_route") or ""
    m = re.match(r"query_marker\(cell_type='(?P<ct>.*?)', library='(?P<lib>[^']+)'\)$", route)
    if not m:
        return None
    sys.path.insert(0, str(ROOT / "mcp_server"))
    try:
        import eyekb_core as core
        resp = core.query_marker(cell_type=m.group("ct"), library=m.group("lib"))
    except Exception:                                                  # noqa: BLE001
        return False
    return bool(resp.get("found"))


def _corpus_dir(arg=None):
    if arg:
        return Path(arg)
    env = os.environ.get("EYEKB_DB_DIR")
    if env:
        return Path(env)
    sys.path.insert(0, str(ROOT / "mcp_server"))
    try:
        import eyekb_core as core
        return Path(core._default_db_dir())
    except Exception:                                                  # noqa: BLE001
        return None


def _chunk_index(pmids, corpus):
    """{paper_id: {ordinal: (chunk_type, text)}} — ordinal = the paper's own chunk sequence index."""
    want = {str(p) for p in pmids}
    out = {}
    try:
        import pyarrow.parquet as pq
        pf = pq.ParquetFile(Path(corpus) / "chunks.parquet")
        ordn = {}
        for batch in pf.iter_batches(batch_size=8000, columns=["paper_id", "chunk_type", "text"]):
            pids = batch.column("paper_id").to_pylist()
            cts = batch.column("chunk_type").to_pylist()
            txts = batch.column("text").to_pylist()
            for pid, ct, txt in zip(pids, cts, txts):
                k = ordn.get(pid, 0) + 1
                ordn[pid] = k
                if pid in want:
                    out.setdefault(pid, {})[k] = (ct, txt or "")
    except Exception:                                                  # noqa: BLE001
        return None
    return out


def _gene_tokens(text, genes):
    """Gene symbols of the citation that occur as standalone tokens in this chunk."""
    toks = set(TOKEN.findall(text or ""))
    hit = []
    for g in genes or []:
        up = str(g).upper()
        if up in toks or up.replace("-", "") in toks:
            hit.append(g)
    return hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", default=str(REG), help="registry jsonl under test")
    ap.add_argument("--corpus", default="", help="corpus dir for the locator re-resolve check "
                                                 "(default: EYEKB_DB_DIR, else the pointer default)")
    ap.add_argument("--json", default="", help="write the structured result to this path")
    a = ap.parse_args()

    reg_path = Path(a.registry)
    rows = [json.loads(l) for l in reg_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if "error" not in r]
    gidx = index_papers()

    fails = []          # (code, entry_id, detail)

    # ---------------- per-row linkage -------------------------------------------
    hollow = []
    for r in rows:
        eid = r.get("entry_id", "?")
        if r.get("n_pmids", 0) < MIN_PMIDS and not r.get("book_anchors"):
            fails.append(("L01 NO_EVIDENCE_LINK", eid, "no citation and no source page"))
        if REQUIRE_WIKI and not r.get("n_wiki_pages"):
            fails.append(("L02 NO_WIKI_PAGE", eid, "no wiki page"))
        if REQUIRE_MCP and not r.get("mcp_route"):
            fails.append(("L03 NO_MCP_ROUTE", eid, "no MCP route"))
        if REQUIRE_SKILL and not r.get("skill_trigger"):
            fails.append(("L04 NO_SKILL_TRIGGER", eid, "no skill entry point"))
        # a page link that names a file nothing ships is not a link
        for p in r.get("wiki_pages") or []:
            if not (HERE.parents[2] / "kb" / str(p)).is_file():
                fails.append(("L05 WIKI_PAGE_MISSING_FILE", eid, f"page not on disk: kb/{p}"))
        # the route the row advertises must answer when re-issued
        if r.get("source_kind") == "marker_library":
            ok = _route_answers(r)
            if ok is False:
                fails.append(("L06 ROUTE_NOT_ANSWERING", eid,
                              f"mcp_route does not answer: {r.get('mcp_route')}"))
        # verified citations must be checkable in the shipped index
        for c in r.get("citations") or []:
            if not c.get("gene_match"):
                continue
            genes = set(c.get("genes_in_text") or c.get("matched_panel_genes") or [])
            have = (gidx.get(str(c.get("pmid"))) if gidx is not None else None) or set()
            if REQUIRE_INDEX_ROW_FOR_VERIFIED and (gidx is not None) and not (have & genes):
                hollow.append((eid, c.get("pmid"), sorted(genes)))
                fails.append(("L07 UNSUPPORTED_VERIFIED_CITATION", eid,
                              f"PMID {c.get('pmid')} claims {','.join(sorted(genes))}"))

    # ---------------- coverage completeness (P-3) ------------------------------
    scope, scope_err = _load_scope()
    try:
        exc_libs = _exceptions()
    except Exception as exc:                                            # noqa: BLE001
        exc_libs = {}
        fails.append(("C02 ORPHAN_ROW", "-", f"REGISTRY_SCOPE_EXCEPTIONS.json is malformed: {exc}"))
    if scope_err:
        fails.append(("C04 SCOPE_UNENUMERABLE", "-", scope_err))
    marker_rows = [r for r in rows if r.get("source_kind") == "marker_library"]
    seen = {}
    for r in marker_rows:
        eid = r.get("entry_id")
        if eid in seen:
            fails.append(("C03 DUPLICATE_KEY", eid, "entry_id appears more than once"))
        seen[eid] = r
    if not scope_err:
        for eid in sorted(scope):
            if eid not in seen:
                lib, cls = scope[eid]
                fails.append(("C01 MISSING_ENTRY", eid,
                              f"in scope ({lib}) but has no registry row"))
        for eid, r in seen.items():
            if eid in scope:
                continue
            lib = r.get("library")
            if lib in exc_libs:
                continue
            fails.append(("C02 ORPHAN_ROW", eid,
                          f"registry row not in scope and library {lib!r} is not a declared extra"))
        # an exception must name a library the service actually registers
        try:
            import eyekb_core as core
            for lib in exc_libs:
                if lib not in core.MARKER_LIBS:
                    fails.append(("C02 ORPHAN_ROW", f"exception:{lib}",
                                  "declared extra is not a registered marker library"))
        except Exception:                                              # noqa: BLE001
            pass

    # ---------------- locator provenance (P-1c) --------------------------------
    corpus = _corpus_dir(a.corpus or None)
    prov_missing = sum(1 for r in rows if not r.get("built_against_corpus"))
    if prov_missing:
        for r in rows[:5]:
            if not r.get("built_against_corpus"):
                fails.append(("P02 CORPUS_UNPROVENANCED", r.get("entry_id", "?"),
                              "no built_against_corpus on the row"))
                break
    loc_total = loc_ok = 0
    if corpus is None or not (corpus / "chunks.parquet").is_file():
        fails.append(("P03 CORPUS_ABSENT", "-", f"no corpus at {corpus}"))
    else:
        pmids = {str(c.get("pmid")) for r in rows for c in (r.get("citations") or [])
                 if c.get("evidence_locator")}
        cidx = _chunk_index(pmids, corpus)
        if cidx is None:
            fails.append(("P03 CORPUS_ABSENT", "-", f"corpus unreadable: {corpus}"))
        else:
            for r in rows:
                for c in r.get("citations") or []:
                    if not c.get("evidence_locator"):
                        continue
                    loc_total += 1
                    eid = r.get("entry_id", "?")
                    ctype = c.get("evidence_chunk_type") or ""
                    ordinal = c.get("evidence_chunk_ordinal")
                    if not ctype or ordinal is None:      # fall back to the legacy string
                        t, _, k = str(c["evidence_locator"]).split(" @ ")[0].rpartition(":")
                        ctype, ordinal = t, int(k) if k.isdigit() else None
                    got = (cidx.get(str(c.get("pmid"))) or {}).get(ordinal)
                    genes = c.get("genes_in_text") or c.get("matched_panel_genes") or []
                    if not got or (got[0] != ctype) or not _gene_tokens(got[1], genes):
                        fails.append(("P01 LOCATOR_UNRESOLVED", eid,
                                      f"PMID {c.get('pmid')} {ctype}:{ordinal} does not "
                                      f"re-resolve in {corpus.name}"))
                    else:
                        loc_ok += 1

    # ---------------- report ----------------------------------------------------
    print(f"linkage gate: registry={reg_path}")
    print(f"rows={len(rows)} (marker={len(marker_rows)}, textbook={len(rows) - len(marker_rows)}) "
          f"scope_entries={len(scope)}")
    if gidx is None:
        print("note: no shipped gene index found - citation-layer consistency not checked")
    print(f"locator re-resolve: {loc_ok}/{loc_total} on corpus "
          f"{corpus.name if corpus else 'ABSENT'}")
    if fails:
        codes = {}
        for code, _eid, _d in fails:
            codes[code] = codes.get(code, 0) + 1
        print(f"FAIL — {len(fails)} finding(s): "
              + ", ".join(f"{k}={v}" for k, v in sorted(codes.items())))
        for code, eid, det in fails[:60]:
            print(f"  {code}: {eid}: {det}")
        if len(fails) > 60:
            print(f"  ... and {len(fails) - 60} more")
        rc = 1
    else:
        print("PASS: every entry carries a citation, a page, a route and a skill entry point; every "
              "gene-verified citation matches the shipped full-text index; the registry covers the "
              "whole scope with no orphan or duplicate row; every locator re-resolves on the "
              "current corpus")
        rc = 0
    if a.json:
        Path(a.json).write_text(json.dumps({
            "registry": str(reg_path), "rows": len(rows), "marker_rows": len(marker_rows),
            "scope_entries": len(scope),
            "locator_total": loc_total, "locator_resolved": loc_ok,
            "corpus": str(corpus) if corpus else None,
            "findings": [{"code": c, "entry_id": e, "detail": d} for c, e, d in fails],
            "rc": rc}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return rc


if __name__ == "__main__":
    sys.exit(main())
