#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探针: AGENT_ROLE config 的 LLM_CHANNEL* provider 是否可跑 qwen4-max（thinking）"""
import json, sys, urllib.request, urllib.error
import yaml

CFG = "/home/ubuntu/.hermes/profiles/AGENT_ROLE/config.yaml"
c = yaml.safe_load(open(CFG))
provs = [p for p in c["custom_providers"] if p.get("name","").startswith("LLM_CHANNEL")]
print("providers:", [p.get("name") for p in provs])

for P in provs:
    BASE = P["base_url"].rstrip("/")
    KEY = P["api_key"]
    body = json.dumps({
        "model": "qwen4-max",
        "messages": [{"role": "user", "content": "只回复两个字：在线"}],
        "max_tokens": 8, "temperature": 0,
        "enable_thinking": False,
    }).encode()
    req = urllib.request.Request(BASE + "/chat/completions", data=body,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=60).read())
        print(P.get("name"), "OK", r.get("model"), r["choices"][0]["message"].get("content"))
    except urllib.error.HTTPError as e:
        print(P.get("name"), "HTTP", e.code, e.read().decode("utf-8","replace")[:200])
    except Exception as e:
        print(P.get("name"), "ERR", type(e).__name__, str(e)[:200])
