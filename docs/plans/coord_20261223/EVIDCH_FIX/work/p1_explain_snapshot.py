#!/usr/bin/env python3
"""p1_explain_snapshot.py <tag> — snapshot `explain_annotation` for every entry in the registry that
`eyekb_core._link_rows()` currently serves (P-1 regression gate ④).

For each entry: n citations returned, per-citation fields, and whether any `snippet` is empty.
Writes work/p1_explain_<tag>.json. PRE = before the registry switch (v1), POST = after (v2).
"""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX")
sys.path.insert(0, str(REPO / "mcp_server"))
import eyekb_core as core   # noqa: E402


def main(tag):
    rows = core._link_rows()
    res = {}
    for r in rows:
        if r.get("source_kind") != "marker_library":
            continue
        eid = r["entry_id"]
        resp = core.explain_annotation(r["cell_type"], top_k=5)
        entries = resp.get("entries", [])
        n_cit = sum(len(e.get("citations", [])) for e in entries)
        empties = sum(1 for e in entries for c in e.get("citations", []) if not (c.get("snippet") or ""))
        res[eid] = {
            "found": resp.get("found"),
            "n_matches": resp.get("n_matches"),
            "matched_by": resp.get("matched_by"),
            "n_citations_returned": n_cit,
            "n_empty_snippets": empties,
            "sha": hashlib.sha256(json.dumps(resp, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:32],
            "citations": [
                {"pmid": c.get("pmid"), "snippet_len": len(c.get("snippet") or ""),
                 "snippet_head": (c.get("snippet") or "")[:40], "gene_match": c.get("gene_match"),
                 "evidence_locator": c.get("evidence_locator")}
                for e in entries for c in e.get("citations", [])],
        }
    p = OUT / "work" / f"p1_explain_{tag}.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=0) + "\n")
    tot = sum(v["n_citations_returned"] for v in res.values())
    emp = sum(v["n_empty_snippets"] for v in res.values())
    print(f"{tag}: entries={len(res)} citations_returned={tot} empty_snippets={emp} -> {p}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "PRE")
