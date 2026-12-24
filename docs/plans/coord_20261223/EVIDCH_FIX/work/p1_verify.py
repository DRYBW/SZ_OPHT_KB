#!/usr/bin/env python3
"""p1_verify.py — regression + before/after tables for the rebuilt registry (card t_05e9bfb0).

Compares LINK_REGISTRY_v1.jsonl (frozen) with LINK_REGISTRY_v2.jsonl (rebuilt) on the fields the
brief freezes (P-1 gate ①, P-3 gate ①) and reports the chunk backfill (P-1 gate ① before/after).
Writes post/P1_REGRESSION.json + prints a summary.
"""
import json
import sys
from collections import Counter
from pathlib import Path

REG = Path("/home/ubuntu/EYEKB_REPO/kb/link_registry")
OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX")

FROZEN_FIELDS = ("genes_in_text", "evidence_locator", "n_genes_in_text", "gene_match",
                 "evidence_source", "evidence_tier", "n_chunks_with_gene")


def load(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    v1 = load(REG / "LINK_REGISTRY_v1.jsonl")
    v2 = load(REG / "LINK_REGISTRY_v2.jsonl")
    m1 = {r["entry_id"]: r for r in v1 if r.get("source_kind") == "marker_library"}
    m2 = {r["entry_id"]: r for r in v2 if r.get("source_kind") == "marker_library"}
    t1 = {r["entry_id"]: r for r in v1 if r.get("source_kind") == "textbook"}
    t2 = {r["entry_id"]: r for r in v2 if r.get("source_kind") == "textbook"}

    rep = {"v1_rows": len(v1), "v2_rows": len(v2), "v1_marker": len(m1), "v2_marker": len(m2),
           "v1_textbook": len(t1), "v2_textbook": len(t2),
           "v1_citations": sum(len(r.get("citations") or []) for r in v1),
           "v2_citations": sum(len(r.get("citations") or []) for r in v2),
           "v1_empty_chunk": sum(1 for r in v1 for c in (r.get("citations") or []) if not (c.get("chunk") or "")),
           "v2_empty_chunk": sum(1 for r in v2 for c in (r.get("citations") or []) if not (c.get("chunk") or "")),
           "v1_empty_chunk_geneindex": sum(1 for r in v1 for c in (r.get("citations") or [])
                                          if not (c.get("chunk") or "") and c.get("evidence_source", "").startswith("gene index")),
           "v1_citations_geneindex": sum(1 for r in v1 for c in (r.get("citations") or [])
                                         if c.get("evidence_source", "").startswith("gene index")),
           }

    # --- existing entries: frozen fields must be equal -------------------------
    bad = []
    pmids_changed = []
    entries_compared = 0
    for eid, r1 in m1.items():
        r2 = m2.get(eid)
        if r2 is None:
            bad.append((eid, "entry missing in v2"))
            continue
        entries_compared += 1
        if r1.get("pmids") != r2.get("pmids"):
            pmids_changed.append(eid)
        if r1.get("n_citations") != r2.get("n_citations"):
            bad.append((eid, f"n_citations {r1.get('n_citations')} -> {r2.get('n_citations')}"))
        c1, c2 = r1.get("citations") or [], r2.get("citations") or []
        if len(c1) != len(c2):
            bad.append((eid, f"citation list length {len(c1)} -> {len(c2)}"))
            continue
        for i, (a, b) in enumerate(zip(c1, c2)):
            if a.get("pmid") != b.get("pmid"):
                bad.append((eid, f"citation[{i}] pmid {a.get('pmid')} -> {b.get('pmid')}"))
                continue
            for f in FROZEN_FIELDS:
                if a.get(f) != b.get(f):
                    bad.append((eid, f"citation[{i}] {a.get('pmid')} {f}: {a.get(f)!r} -> {b.get(f)!r}"))
            # chunk: non-empty must stay unchanged; empty must be filled
            if a.get("chunk"):
                if a["chunk"] != b.get("chunk"):
                    bad.append((eid, f"citation[{i}] {a.get('pmid')} non-empty chunk changed"))
            elif not b.get("chunk"):
                bad.append((eid, f"citation[{i}] {a.get('pmid')} chunk still empty"))
    rep.update({"entries_compared": entries_compared, "frozen_field_mismatches": len(bad),
                "pmids_changed": pmids_changed, "mismatch_sample": bad[:20]})

    # --- textbook rows unchanged ----------------------------------------------
    tb_bad = []
    for eid, r1 in t1.items():
        r2 = t2.get(eid)
        if r2 is None:
            tb_bad.append(eid); continue
        for f in ("book_anchors", "wiki_pages", "mcp_route", "skill_trigger", "quote"):
            if r1.get(f) != r2.get(f):
                tb_bad.append(f"{eid}:{f}")
    rep["textbook_rows_changed"] = tb_bad[:10]
    rep["textbook_rows_changed_n"] = len(tb_bad)

    # --- new entries ------------------------------------------------------------
    new = sorted(set(m2) - set(m1))
    rep["new_entries"] = len(new)
    rep["new_entries_by_library"] = dict(Counter(m2[e]["library"] for e in new))
    rep["new_entries_zero_citations"] = sorted(e for e in new if not m2[e].get("n_citations"))
    rep["new_entries_zero_wiki"] = sorted(e for e in new if not m2[e].get("n_wiki_pages"))

    # --- per-entry chunk emptiness after -----------------------------------------
    rep["v2_entries_with_empty_chunk"] = sorted(
        e for e, r in m2.items()
        if any(not (c.get("chunk") or "") for c in (r.get("citations") or [])))

    # --- provenance ---------------------------------------------------------------
    provs = {json.dumps(r.get("built_against_corpus"), sort_keys=True) for r in v2}
    rep["built_against_corpus_distinct"] = [json.loads(p) for p in provs]
    rep["v2_rows_without_provenance"] = sum(1 for r in v2 if not r.get("built_against_corpus"))

    # --- new locator fields present -----------------------------------------------
    rep["v2_citations_with_chunk_type"] = sum(1 for r in v2 for c in (r.get("citations") or [])
                                              if c.get("evidence_chunk_type"))
    rep["v2_citations_with_section"] = sum(1 for r in v2 for c in (r.get("citations") or [])
                                           if c.get("evidence_section"))
    rep["v2_citations_total"] = sum(len(r.get("citations") or []) for r in v2)

    (OUT / "post/P1_REGRESSION.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n")
    for k in ("v1_rows", "v2_rows", "v1_marker", "v2_marker", "v1_citations", "v2_citations",
              "v1_empty_chunk", "v2_empty_chunk", "v1_empty_chunk_geneindex", "v1_citations_geneindex",
              "entries_compared", "frozen_field_mismatches", "new_entries", "new_entries_by_library",
              "new_entries_zero_citations", "new_entries_zero_wiki", "built_against_corpus_distinct",
              "v2_rows_without_provenance", "v2_citations_with_chunk_type", "v2_citations_total"):
        print(f"{k}: {rep[k]}")
    if bad:
        print("MISMATCH SAMPLE:", bad[:5])


if __name__ == "__main__":
    main()
