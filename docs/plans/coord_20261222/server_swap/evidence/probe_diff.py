
import asyncio, json, os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
PY="/home/ubuntu/training-venv/bin/python"
CALLS=[("query_marker",{"cell_type":"RPE","library":"retina"}),
       ("query_disease_state",{}),("annotate_disease_state",{"genes":"COL1A1,COL1A2","disease":"PDR"})]
async def run(srv):
    env=dict(os.environ); env["EYEKB_TRACE_DIR"]="/tmp/probe_trace"
    sp=StdioServerParameters(command=PY,args=[srv],env=env); res_out={}
    async with stdio_client(sp) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            for tool,args in CALLS:
                res=await s.call_tool(tool,args)
                res_out[tool]=res.content[0].text if res.content else ""
    return res_out
async def main():
    L=await run("/mnt/D/EyeKB/mcp_server/server.py")
    S=await run("/tmp/swap_shadow/mcp_server/server.py")
    for t in L:
        a,b=L[t],S[t]
        # find first diff
        i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y), min(len(a),len(b)))
        print("==",t,"len",len(a),len(b),"firstdiff@",i)
        print(" live:",a[max(0,i-80):i+160].replace("\n"," "))
        print(" repo:",b[max(0,i-80):i+160].replace("\n"," "))
asyncio.run(main())
