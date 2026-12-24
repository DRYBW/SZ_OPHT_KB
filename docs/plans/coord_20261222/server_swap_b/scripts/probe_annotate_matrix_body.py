#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Call annotate_matrix once on the deployed server and save the full response body.

Usage: EYEKB_PROBE_PY=<python> python probe_annotate_matrix_body.py <server.py> <h5ad> <out.json>
"""
import asyncio, json, os, sys, tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PY = os.environ.get("EYEKB_PROBE_PY", sys.executable)


async def main(srv, h5ad, outp):
    trace = tempfile.mkdtemp(prefix="probe_trace_")
    env = dict(os.environ)
    env["EYEKB_TRACE_DIR"] = trace
    sp = StdioServerParameters(command=PY, args=[srv], env=env)
    async with stdio_client(sp) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            res = await s.call_tool("annotate_matrix",
                                    {"matrix_path": h5ad, "tree_id": "RET-v1"})
            txt = res.content[0].text if res.content else ""
            j = json.loads(txt)
            json.dump(j, open(outp, "w"), ensure_ascii=False, indent=1)
            print("status=%s tree_id=%s n_cells=%s n_clusters=%s n_judged=%s n_kept=%s" % (
                j.get("status"), j.get("tree_id"), j.get("n_cells"), j.get("n_clusters"),
                j.get("n_judged"), j.get("n_kept") if "n_kept" in j else len(j.get("clusters") or [])))
            vs = {}
            for c in (j.get("clusters") or []):
                vs[c.get("verdict")] = vs.get(c.get("verdict"), 0) + 1
            print("verdicts", vs)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3]))
