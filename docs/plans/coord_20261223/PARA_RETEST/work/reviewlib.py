"""Shared dual-review + adjudication engine for KB-PARA-RETEST (frozen prompts v1.0).

Reviewers: A = deepseek-v4.1-flash, B = qwen3.8-flash (provider custom:LLM_CHANNEL, with key fallback
chain LLM_CHANNEL -> LLM_CHANNEL-cy -> LLM_CHANNEL-zjy on HTTP errors / 429). Adjudicator = gpt-6.1-sol
(provider 'LLM_CHANNEL贵点的gpt（便宜的LLM_CHANNEL用不了可以用这个）').
"""
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import yaml

CFG = "/home/ubuntu/.hermes/profiles/AGENT_ROLE/config.yaml"
R2 = "/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST"
V1 = "/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221"

VERDICTS = ["Direct", "Partial", "Context only", "Contradictory", "Unverifiable"]
SCOPES = ["expression_only", "specific_discrimination", "none", "not_applicable"]
LLM_CHANNEL_CHAIN = ["LLM_CHANNEL", "LLM_CHANNEL-cy", "LLM_CHANNEL-zjy"]
ADJ_PROVIDER = "LLM_CHANNEL贵点的gpt（便宜的LLM_CHANNEL用不了可以用这个）"

_providers = None
_lock = threading.Lock()


def providers():
    global _providers
    if _providers is None:
        c = yaml.safe_load(open(CFG))
        _providers = {p.get("name"): p for p in c.get("custom_providers", [])}
    return _providers


def _chat_once(prov_name, model, messages, temperature, max_tokens, timeout):
    p = providers()[prov_name]
    url = p["base_url"].rstrip("/") + "/chat/completions"
    key = p.get("api_key") or ""
    body = {"model": model, "messages": messages, "temperature": temperature,
            "max_tokens": max_tokens}
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + str(key)})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        j = json.loads(r.read().decode())
    return j["choices"][0]["message"]["content"]


def chat(provider, model, messages, temperature=0.0, max_tokens=600, timeout=180, retries=3):
    chain = LLM_CHANNEL_CHAIN if provider == "LLM_CHANNEL" else [provider]
    last = None
    for attempt in range(retries):
        for pv in chain:
            try:
                return _chat_once(pv, model, messages, temperature, max_tokens, timeout)
            except urllib.error.HTTPError as e:
                last = f"{pv} HTTP {e.code}"
                if e.code == 429:
                    time.sleep(5 * (attempt + 1))
                    continue
            except Exception as e:  # noqa: BLE001
                last = f"{pv} {type(e).__name__}: {e}"
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"chat failed: {last}")


def parse_json(txt):
    if not txt:
        return None
    s = txt.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
        s = re.sub(r"\n?```$", "", s)
    i, j = s.find("{"), s.rfind("}")
    if i < 0 or j < 0:
        return None
    for cand in (s[i:j + 1], s[i:j + 1].replace("'", '"')):
        try:
            return json.loads(cand)
        except Exception:
            pass
    return None


def norm_verdict(v):
    if not v:
        return None
    v = str(v).strip().lower().replace("_", " ")
    if v in ("context only", "context-only", "contextonly"):
        return "Context only"
    for x in VERDICTS:
        if x.lower() == v:
            return x
    return None


def norm_scope(s):
    if not s:
        return None
    s = str(s).strip().lower().replace(" ", "_").replace("-", "_")
    for x in SCOPES:
        if x == s:
            return x
    return None


def prompt_for_item(item, template):
    snip = (item.get("snippet") or "").strip()
    if not snip:
        snip = "[NO PARAGRAPH WAS RETURNED BY THE SYSTEM FOR THIS CLAIM]"
        pmid, journal, year, sec = "-", "-", "-", "-"
    else:
        pmid = item.get("pmid") or "-"
        journal = item.get("journal") or "-"
        year = item.get("year") or "-"
        sec = item.get("section") or "-"
    return (template.replace("{claim_text}", item["claim_text"])
            .replace("{cell_type}", item["cell_type"]).replace("{gene}", item["gene"])
            .replace("{tissue}", item["tissue"]).replace("{stage}", item["stage"])
            .replace("{pmid}", str(pmid)).replace("{journal}", str(journal))
            .replace("{year}", str(year)).replace("{section}", str(sec))
            .replace("{snippet}", snip))


def ask(provider, model, prompt, max_tokens=600):
    for attempt in range(3):
        try:
            raw = chat(provider, model, [{"role": "user", "content": prompt}],
                       temperature=0.0, max_tokens=max_tokens, timeout=200)
            p = parse_json(raw)
            if p is not None and norm_verdict(p.get("verdict")) is not None:
                p["verdict"] = norm_verdict(p.get("verdict"))
                p["scope"] = norm_scope(p.get("scope")) or "none"
                if "any_direct" in p:
                    p["any_direct"] = str(p.get("any_direct")).strip().lower()
                return {"raw": raw, "parsed": p, "attempts": attempt + 1}
            if attempt == 2:
                return {"raw": raw, "parsed": None, "attempts": attempt + 1}
        except Exception as e:  # noqa: BLE001
            if attempt == 2:
                return {"raw": f"ERROR: {type(e).__name__}: {e}", "parsed": None, "attempts": attempt + 1}
            time.sleep(4)
    return {"raw": "", "parsed": None, "attempts": 3}


def load_done(path):
    d = {}
    try:
        for ln in open(path, encoding="utf-8"):
            r = json.loads(ln)
            if r.get("parsed"):
                d[r["anon_id"]] = r
    except FileNotFoundError:
        pass
    return d


def run_review(items, out_a, out_b, prompt_builder, workers_a=5, workers_b=5):
    """items: list of dicts with anon_id; prompt_builder(item) -> prompt string."""
    results = {}
    for tag, path, prov, model, wk in (("A", out_a, "LLM_CHANNEL", "deepseek-v4.1-flash", workers_a),
                                       ("B", out_b, "LLM_CHANNEL", "qwen3.8-flash", workers_b)):
        done = load_done(path)
        todo = [it for it in items if it["anon_id"] not in done]
        print(f"[{tag}] {model}: done {len(done)} todo {len(todo)}", flush=True)
        if not todo:
            results[tag] = done
            continue
        lock = threading.Lock()
        f = open(path, "a", encoding="utf-8")

        def work(it):
            res = ask(prov, model, prompt_builder(it))
            rec = {"anon_id": it["anon_id"], "reviewer": tag, "provider": prov, "model": model,
                   "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **res}
            with lock:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
            return rec

        with ThreadPoolExecutor(max_workers=wk) as ex:
            for i, rec in enumerate(ex.map(work, todo)):
                if i % 10 == 0:
                    print(f"  [{tag}] {i}/{len(todo)} {rec['anon_id']} "
                          f"{(rec.get('parsed') or {}).get('verdict')}", flush=True)
        f.close()
        results[tag] = load_done(path)
    return results["A"], results["B"]


def run_adjudication(items, A, B, out_path, prompt_builder, workers=4):
    done = load_done(out_path)
    need = []
    for it in items:
        uid = it["anon_id"]
        a, b = A.get(uid), B.get(uid)
        if not a or not b:
            print("MISSING reviewer record", uid, bool(a), bool(b))
            continue
        pa, pb = a["parsed"], b["parsed"]
        if (pa["verdict"] != pb["verdict"] or pa.get("scope") != pb.get("scope")) and uid not in done:
            need.append(it)
    print("disagreements needing adjudication:", len(need), flush=True)
    if not need:
        return done
    lock = threading.Lock()
    f = open(out_path, "a", encoding="utf-8")

    def work(it):
        uid = it["anon_id"]
        prompt = prompt_builder(it, A[uid]["parsed"], B[uid]["parsed"])
        res = ask(ADJ_PROVIDER, "gpt-6.1-sol", prompt)
        rec = {"anon_id": uid, "provider": ADJ_PROVIDER, "model": "gpt-6.1-sol",
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **res}
        with lock:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
        return rec

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for rec in ex.map(work, need):
            print("  adj", rec["anon_id"], (rec.get("parsed") or {}).get("verdict"), flush=True)
    f.close()
    return load_done(out_path)
