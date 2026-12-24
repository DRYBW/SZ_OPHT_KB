#!/usr/bin/env python3
"""probe_live_evidch.py — stdio probe of an EyeKB MCP server for card t_05e9bfb0.

Usage: probe_live_evidch.py <server.py> <label> [--registry <path>] [--json <out>]

Drives the server over stdio (same transport as a client) and reports:
  * list_tools / n_tools
  * explain_annotation for every marker entry of the registry: how many top-5 citations come back,
    how many carry an EMPTY snippet, and how many entries found
  * search_literature default call hashes (byte identity before/after the sync)
  * search_literature with gene= (query echo + retrieval_mode + gene echo)
  * explain_annotation for the two entries whose name is now shared across libraries
"""
import argparse
import asyncio
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PY = os.environ.get("EYEKB_PROBE_PY", sys.executable)
REG = "/home/ubuntu/EYEKB_REPO/kb/link_registry/LINK_REGISTRY_v2.jsonl"

DEFAULT_CALLS = [
    ("search_literature", {"cell_type": "Rod", "top_k": 3}),
    ("search_literature", {"cell_type": "Cone", "species": "human", "tissue": "retina", "top_k": 5}),
    ("search_literature", {"cell_type": "Endo", "tissue": "fibrovascular_membrane", "top_k": 5}),
    ("search_literature", {"cell_type": "lens epithelial cell", "tissue": "lens", "top_k": 5}),
]
GENE_CALLS = [
    ("search_literature", {"cell_type": "Rod", "tissue": "retina", "top_k": 5, "gene": "RHO"}),
    ("search_literature", {"cell_type": "lens epithelial cell", "tissue": "lens", "top_k": 5,
                           "gene": "PAX6"}),
]


async def run(label, srv, registry, out_path):
    trace = tempfile.mkdtemp(prefix="probe_trace_")
    env = dict(os.environ)
    env["EYEKB_TRACE_DIR"] = trace
    sp = StdioServerParameters(command=PY, args=[srv], env=env)
    rows = [json.loads(l) for l in Path(registry).read_text(encoding="utf-8").splitlines() if l.strip()]
    marker = [r for r in rows if r.get("source_kind") == "marker_library"]
    out = {"label": label, "server": srv, "calls": {}, "default_sha12": {}, "gene": {}}
    async with stdio_client(sp) as (r, w):
        async with ClientSession(r, w) as s:
            init = await s.initialize()
            out["handshake_version"] = getattr(init.server_info, "version", "?")
            tl = await s.list_tools()
            out["tools"] = sorted(t.name for t in tl.tools)
            out["n_tools"] = len(out["tools"])

            async def call(tool, args):
                res = await s.call_tool(tool, args)
                txt = res.content[0].text if res.content else ""
                return txt, getattr(res, "isError", False)

            for i, (tool, args) in enumerate(DEFAULT_CALLS):
                txt, err = await call(tool, args)
                d = json.loads(txt)
                pm = [x.get("pmid") for x in d.get("results", [])]
                out["default_sha12"][f"{i}:{tool}:{json.dumps(args, sort_keys=True)}"] = {
                    "sha12": hashlib.sha256(txt.encode()).hexdigest()[:12],
                    "pmids": pm, "query": d.get("query"), "retrieval_mode": d.get("retrieval_mode"),
                    "has_gene_key": "gene" in d, "err": err}

            for i, (tool, args) in enumerate(GENE_CALLS):
                try:
                    txt, err = await call(tool, args)
                    d = json.loads(txt)
                except Exception as exc:                       # e.g. pre-P-2 server rejects `gene`
                    out["gene"][f"{i}:{json.dumps(args, sort_keys=True)}"] = {"err": repr(exc)[:200]}
                    continue
                out["gene"][f"{i}:{json.dumps(args, sort_keys=True)}"] = {
                    "query": d.get("query"), "gene": d.get("gene"),
                    "retrieval_mode": d.get("retrieval_mode"),
                    "pmids": [x.get("pmid") for x in d.get("results", [])],
                    "err": err}

            n_found = n_cit = n_empty = 0
            per_entry = {}
            for row in marker:
                txt, err = await call("explain_annotation", {"cell_type": row["cell_type"], "top_k": 5})
                d = json.loads(txt)
                cits = [c for e in d.get("entries", []) for c in e.get("citations", [])]
                emp = sum(1 for c in cits if not (c.get("snippet") or ""))
                per_entry[row["entry_id"]] = {"found": d.get("found"),
                                              "n_matches": d.get("n_matches"),
                                              "n_citations": len(cits), "n_empty": emp,
                                              "matched_by": d.get("matched_by")}
                n_found += int(bool(d.get("found")))
                n_cit += len(cits)
                n_empty += emp
            out["explain"] = {"entries": len(marker), "found": n_found, "citations": n_cit,
                              "empty_snippets": n_empty, "per_entry": per_entry}
    out_path.write_text(json.dumps(out, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{label}: n_tools={out['n_tools']} explain_entries={out['explain']['entries']} "
          f"found={out['explain']['found']} citations={out['explain']['citations']} "
          f"empty_snippets={out['explain']['empty_snippets']}")
    for k, v in out["gene"].items():
        print("  gene call:", k, "query=", v["query"], "mode=", v["retrieval_mode"], "gene_key=", v["gene"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("server")
    ap.add_argument("label")
    ap.add_argument("--registry", default=REG)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    outp = Path(a.json or f"/tmp/probe_{a.label}.json")
    asyncio.run(run(a.label, a.server, a.registry, outp))


if __name__ == "__main__":
    main()
