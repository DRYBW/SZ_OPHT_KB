#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stdio probe for the repo server (post-merge): list_tools + one call per advertised tool.

Usage:
  EYEKB_PROBE_PY=/home/ubuntu/training-venv/bin/python probe_tools.py <server.py> <label> \
      [--annotate-matrix <h5ad path>]

Writes one JSON line to stdout. EYEKB_TRACE_DIR is isolated to a scratch dir so no
production trace is written.
"""
import asyncio, hashlib, json, os, sys, tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PY = os.environ.get("EYEKB_PROBE_PY", sys.executable)

CALLS = [
    ("search_literature", {"cell_type": "Rod", "top_k": 3}),
    ("get_kb_page", {"scope": "topic", "name": "vascular"}),
    ("query_marker", {"cell_type": "RPE", "library": "retina"}),
    ("get_tissue_composition", {"species": "human", "tissue": "retina"}),
    ("get_disease_prior", {"disease": "PDR"}),
    ("explain_annotation", {"cell_type": "Rod"}),
    ("query_cell_state", {}),
    ("query_disease_state", {}),
    ("annotate_disease_state", {"genes": "COL1A1,COL1A2", "disease": "PDR"}),
    ("get_release_identity", {}),
    ("annotate_matrix", {"matrix_path": "/tmp/definitely_absent.h5ad", "tree_id": "RET-v1"}),
]


async def run(label, srv, matrix_path=None):
    trace = tempfile.mkdtemp(prefix="probe_trace_")
    env = dict(os.environ)
    env["EYEKB_TRACE_DIR"] = trace
    sp = StdioServerParameters(command=PY, args=[srv], env=env)
    out = {"label": label, "server": srv, "calls": {}}
    try:
        async with stdio_client(sp) as (r, w):
            async with ClientSession(r, w) as s:
                init = await s.initialize()
                out["handshake_version"] = getattr(init.server_info, "version", "?")
                tl = await s.list_tools()
                names = sorted(t.name for t in tl.tools)
                out["n_tools"] = len(names)
                out["tools"] = names
                for tool, args in CALLS:
                    if tool not in names:
                        out["calls"][tool] = {"status": "ABSENT"}
                        continue
                    if tool == "annotate_matrix" and matrix_path:
                        args = {"matrix_path": matrix_path, "tree_id": "RET-v1"}
                    try:
                        res = await s.call_tool(tool, args)
                        txt = res.content[0].text if res.content else ""
                        d = hashlib.sha256(txt.encode()).hexdigest()[:12]
                        try:
                            j = json.loads(txt)
                            keys = list(j)[:8] if isinstance(j, dict) else str(type(j))
                            st = j.get("status") if isinstance(j, dict) else None
                        except Exception:
                            keys = "nonjson:" + txt[:80]
                            st = None
                        iserr = getattr(res, "isError", False)
                        out["calls"][tool] = {"status": "ERR" if iserr else "OK",
                                              "inner_status": st, "sha12": d,
                                              "len": len(txt), "keys": keys}
                    except Exception as e:
                        out["calls"][tool] = {"status": "EXC", "err": repr(e)[:200]}
    except Exception as e:
        out["FATAL"] = repr(e)[:400]
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    argv = [a for a in sys.argv[1:] if not a.startswith("--")]
    mp = None
    if "--annotate-matrix" in sys.argv:
        mp = sys.argv[sys.argv.index("--annotate-matrix") + 1]
    asyncio.run(run(argv[1], argv[0], mp))
