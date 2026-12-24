#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Confirm the two new default tiers on the deployed live server (get_kb_page / get_tissue_composition).

Usage: EYEKB_PROBE_PY=<python> python probe_tiers.py <server.py> <out.json>
"""
import asyncio, json, os, sys, tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PY = os.environ.get("EYEKB_PROBE_PY", sys.executable)

CALLS = [
    ("get_kb_page:default_topic", "get_kb_page", {"scope": "topic", "name": "vascular"}),
    ("get_kb_page:index_default", "get_kb_page", {"scope": "index"}),
    ("get_kb_page:detail_full", "get_kb_page", {"scope": "topic", "name": "vascular", "detail": "full"}),
    ("get_kb_page:detail_slice", "get_kb_page", {"scope": "topic", "name": "vascular", "detail": "slice", "offset": 0, "limit": 20}),
    ("get_kb_page:detail_outline", "get_kb_page", {"scope": "topic", "name": "vascular", "detail": "outline"}),
    ("get_tissue_composition:default_human_retina", "get_tissue_composition", {"species": "human", "tissue": "retina"}),
    ("get_tissue_composition:detail_full_human_retina", "get_tissue_composition", {"species": "human", "tissue": "retina", "detail": "full"}),
    ("get_tissue_composition:default_mouse_retina", "get_tissue_composition", {"species": "mouse", "tissue": "retina"}),
]


async def main(srv, outp):
    trace = tempfile.mkdtemp(prefix="probe_trace_")
    env = dict(os.environ)
    env["EYEKB_TRACE_DIR"] = trace
    sp = StdioServerParameters(command=PY, args=[srv], env=env)
    out = {"server": srv, "calls": {}}
    async with stdio_client(sp) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            for key, tool, args in CALLS:
                res = await s.call_tool(tool, args)
                txt = res.content[0].text if res.content else ""
                try:
                    j = json.loads(txt)
                except Exception:
                    j = None
                rec = {"tool": tool, "args": args, "len": len(txt),
                       "is_error": bool(getattr(res, "isError", False))}
                if isinstance(j, dict):
                    rec["keys"] = list(j)[:12]
                    for k in ("view", "chars", "lines", "detail", "tier", "tier_note", "n_rows", "rows"):
                        if k in j:
                            v = j[k]
                            rec[k] = v if not isinstance(v, list) else ("list", len(v))
                out["calls"][key] = rec
    json.dump(out, open(outp, "w"), ensure_ascii=False, indent=1)
    for k, v in out["calls"].items():
        print(k, "len=%s" % v["len"], {x: v[x] for x in v if x in ("view", "chars", "lines", "tier_note", "n_rows", "detail")})


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2]))
