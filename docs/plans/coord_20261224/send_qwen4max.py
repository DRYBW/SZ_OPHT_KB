#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""送审 qwen4-max（AGENT_ROLE config 的 LLM_CHANNEL* provider，thinking=max）
用法: python3 send_qwen4max.py <pkg> <out> [provider=LLM_CHANNEL] [budget=65536]
"""
import json, sys, time, urllib.request, urllib.error
import yaml

CFG = "/home/ubuntu/.hermes/profiles/AGENT_ROLE/config.yaml"
c = yaml.safe_load(open(CFG))
prov = sys.argv[3] if len(sys.argv) > 3 else "LLM_CHANNEL"
P = [p for p in c["custom_providers"] if p.get("name") == prov][0]
BASE = P["base_url"].rstrip("/")
KEY = P["api_key"]
MODEL = "qwen4-max"
budget = int(sys.argv[4]) if len(sys.argv) > 4 else 65536

pkg = open(sys.argv[1], encoding="utf-8").read()
out_path = sys.argv[2]

sysmsg = ("你是独立技术审稿人/裁决者，不属于本项目。严格、直接、给可执行结论；不要客套；不要复述材料；"
          "独立判断，不要因为材料里写了'我方倾向案A'就顺着同意。")

body = json.dumps({
    "model": MODEL,
    "messages": [{"role": "system", "content": sysmsg}, {"role": "user", "content": pkg}],
    "max_tokens": 48000 + budget,
    "temperature": 0.0,
    "enable_thinking": True,
    "thinking_budget": budget,
}).encode()

req = urllib.request.Request(BASE + "/chat/completions", data=body,
                             headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
t0 = time.time()
try:
    r = json.loads(urllib.request.urlopen(req, timeout=3600).read())
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read().decode("utf-8", "replace")[:1000]); sys.exit(1)

msg = r["choices"][0]["message"]
txt = msg.get("content") or ""
reasoning = msg.get("reasoning_content") or ""
with open(out_path, "w", encoding="utf-8") as f:
    f.write("# qwen4-max 送审回稿 (2026-12-24)\n\n")
    f.write(f"- 模型: {MODEL} provider=LLM_CHANNEL({prov}) enable_thinking=true thinking_budget={budget}\n")
    f.write(f"- 送审件: {sys.argv[1]}\n")
    f.write(f"- usage: {json.dumps(r.get('usage', {}), ensure_ascii=False)}\n\n")
    f.write("## 正文\n\n" + txt + "\n")
    if reasoning:
        f.write("\n## 思考过程\n\n" + reasoning + "\n")
print("OK chars=", len(txt), "reasoning=", len(reasoning), "elapsed", round(time.time()-t0, 1), "usage", r.get("usage"))
