#!/usr/bin/env python3
"""Dump explain_annotation citations for a list of (library, cell_type, tissue, stage) keys from the
FROZEN-OLD tree (PARA_RETEST/frozen_old, core sha 21418c65 = the v1.0-audited core).

Usage: old_core_dump.py <keys.json> <out.json>
keys.json: [{"library":..,"cell_type":..,"tissue":..,"stage":..}, ...]
out.json: {"lib|ct|T|S": {"found": bool, "n_citations": int, "citations":[{pmid,journal,year,section,snippet}]}}
"""
import json
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
sys.path.insert(0, str(OUT / "frozen_old" / "mcp_server"))
import eyekb_core as core  # noqa: E402


def main():
    keys = json.load(open(sys.argv[1]))
    res = {}
    for k in keys:
        lib, ct, T, S = k["library"], k["cell_type"], k["tissue"], k["stage"]
        resp = core.explain_annotation(ct, tissue=T, top_k=5)
        ent = None
        if resp.get("found"):
            for e in resp.get("entries", []):
                if e.get("library") == lib:
                    ent = e
                    break
            if ent is None and len(resp.get("entries", [])) == 1:
                ent = resp["entries"][0]
        cites = (ent or {}).get("citations", [])
        res[f"{lib}|{ct}|{T}|{S}"] = {
            "found": bool(resp.get("found")), "n_matches": resp.get("n_matches"),
            "n_citations": len(cites),
            "citations": [{"pmid": c.get("pmid"), "journal": c.get("journal"), "year": c.get("year"),
                           "section": c.get("evidence_locator") or "",
                           "snippet": (c.get("snippet") or "").replace("\n", " ")}
                          for c in cites],
        }
    json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False)
    print("dumped", len(res), "entries; total citations", sum(v["n_citations"] for v in res.values()))


if __name__ == "__main__":
    main()
