
import asyncio, json, sys, os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PY = "/home/ubuntu/training-venv/bin/python"
targets = {
  "live": "/mnt/D/EyeKB/mcp_server/server.py",
  "repo": "/home/ubuntu/EYEKB_REPO/mcp_server/server.py",
}
async def probe(label, srv):
    env = dict(os.environ)
    sp = StdioServerParameters(command=PY, args=[srv], env=env)
    try:
        async with stdio_client(sp) as (r, w):
            async with ClientSession(r, w) as s:
                init = await s.initialize()
                tl = await s.list_tools()
                names = sorted(t.name for t in tl.tools)
                print(json.dumps({"label":label,"server_info":str(init.server_info),"n_tools":len(names),"tools":names}, ensure_ascii=False))
    except Exception as e:
        print(json.dumps({"label":label,"ERROR":repr(e)[:500]}))

async def main():
    for k,v in targets.items():
        await probe(k,v)
asyncio.run(main())
