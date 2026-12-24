
import asyncio, json, os, sys, hashlib
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
PY="/home/ubuntu/training-venv/bin/python"
CALLS = [
 ("search_literature", {"cell_type":"Rod","top_k":3}),
 ("get_kb_page", {"scope":"topic","name":"vascular"}),
 ("query_marker", {"cell_type":"RPE","library":"retina"}),
 ("get_tissue_composition", {"species":"human","tissue":"retina"}),
 ("get_disease_prior", {"disease":"PDR"}),
 ("explain_annotation", {"cell_type":"Rod"}),
 ("query_cell_state", {}),
 ("query_disease_state", {}),
 ("annotate_disease_state", {"genes":"COL1A1,COL1A2","disease":"PDR"}),
 ("get_release_identity", {}),
]
async def run(label, srv):
    env=dict(os.environ); env["EYEKB_TRACE_DIR"]="/tmp/probe_trace"
    sp=StdioServerParameters(command=PY,args=[srv],env=env)
    out={"label":label,"calls":{}}
    try:
        async with stdio_client(sp) as (r,w):
            async with ClientSession(r,w) as s:
                await s.initialize()
                tl=await s.list_tools(); names=sorted(t.name for t in tl.tools)
                out["n_tools"]=len(names); out["tools"]=names
                for tool,args in CALLS:
                    if tool not in names:
                        out["calls"][tool]={"status":"ABSENT"}; continue
                    try:
                        res=await s.call_tool(tool,args)
                        txt=res.content[0].text if res.content else ""
                        d=hashlib.sha256(txt.encode()).hexdigest()[:12]
                        try:
                            j=json.loads(txt); keys=list(j)[:6] if isinstance(j,dict) else str(type(j))
                        except Exception:
                            keys="nonjson:"+txt[:80]
                        iserr = getattr(res,"isError",False)
                        out["calls"][tool]={"status":"ERR" if iserr else "OK","sha12":d,"len":len(txt),"keys":keys}
                    except Exception as e:
                        out["calls"][tool]={"status":"EXC","err":repr(e)[:200]}
    except Exception as e:
        out["FATAL"]=repr(e)[:400]
    print(json.dumps(out,ensure_ascii=False))
async def main():
    await run("shadow_repo_plus_corpus_stats","/tmp/swap_shadow/mcp_server/server.py")
    await run("live","/mnt/D/EyeKB/mcp_server/server.py")
asyncio.run(main())
