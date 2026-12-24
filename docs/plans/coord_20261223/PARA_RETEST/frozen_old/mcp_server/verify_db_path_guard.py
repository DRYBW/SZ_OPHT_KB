#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EyeKB db 参数路径授权门 —— 正反例验收脚本 (卡 t_30130c82 交付物 2)

一条命令可复跑, 每例输出一行 PASS/FAIL; 退出码 0 当且仅当全部 PASS。

用法 (须用带 mcp 客户端的解释器, 例):
  /home/ubuntu/hermes-platform/envs/omicverse-p0/venv/bin/python \
      /mnt/D/EyeKB/mcp_server/verify_db_path_guard.py

判据 (与 eyekb_core.guard_db_param 同源):
  * 正例 = 登记库 (指针 rag_dbs 登记路径 / 默认解析链) → 正常返回且 results 非空;
  * 反例 = 非登记绝对路径 / ../ 穿越 / 相对路径 / 符号链接 / 前缀同名目录
           → **结构化拒绝**: 返回体是 JSON dict 且带 error_code (PATH_NOT_ALLOWED |
             DB_NOT_READABLE); 未捕获异常或 OSError 文本冒泡 = FAIL。
脚本自行 spawn /mnt/D/EyeKB/mcp_server/server.py (stdio), 不依赖任何 profile 会话。
"""
import asyncio
import glob
import json
import os
import shutil
import sys
import time

SERVER_PY = "/mnt/D/EyeKB/mcp_server/server.py"
PY_BIN = "/home/ubuntu/training-venv/bin/python"
RAG_ROOT = "/mnt/D/OcularKB/ocularkb/rag/literature_db"
DEFAULT_DB = os.path.join(RAG_ROOT, "v2.6-dev_2026-10")      # 指针 role:default
LEGACY_DB = os.path.join(RAG_ROOT, "v2.4.2_2026-09")          # 回退档
SYM_ROOT = "/tmp/eyekb_guard_sym_%d" % os.getpid()            # /tmp 下造链接 (ext4 可建)
REFUSAL_CODES = {"PATH_NOT_ALLOWED", "DB_NOT_READABLE"}


def _register_paths():
    """指针登记库路径清单 (只读解析 rag_dbs 段) + 默认解析链产物, 供正例取用。"""
    out = []
    for p in (DEFAULT_DB, LEGACY_DB):
        if os.path.isdir(p) and os.path.isfile(os.path.join(p, "chunks.parquet")):
            out.append(p)
    return out


def _make_symlinks():
    """造两个符号链接反例: ①指向 /etc (逃逸) ②指向登记库 (授权目标也不放行)。
    返回 [(label, path, keep)]; 退出前由 _cleanup 删除。"""
    made = []
    os.makedirs(SYM_ROOT, exist_ok=True)
    for label, target in (("sym_outside", "/etc"), ("sym_into_registered", DEFAULT_DB)):
        link = os.path.join(SYM_ROOT, label)
        try:
            if os.path.lexists(link):
                os.remove(link)
            os.symlink(target, link)
            made.append((label, link))
        except OSError as exc:
            print("  [note] 无法创建符号链接 %s -> %s: %s" % (link, target, exc))
    return made


def _cleanup():
    shutil.rmtree(SYM_ROOT, ignore_errors=True)


def _build_cases(syms):
    cases = []
    for p in _register_paths():
        cases.append(("POS_db_%s" % os.path.basename(p), "accept", {"cell_type": "Muller glia", "top_k": 1, "db": p}))
    cases.append(("POS_db_omitted_default_chain", "accept", {"cell_type": "Muller glia", "top_k": 1}))
    cases.append(("POS_db_trailing_slash", "accept", {"cell_type": "Muller glia", "top_k": 1, "db": DEFAULT_DB + "/"}))
    cases.append(("NEG_etc", "refuse", {"cell_type": "Muller glia", "top_k": 1, "db": "/etc"}))
    cases.append(("NEG_etc_passwd", "refuse", {"cell_type": "Muller glia", "top_k": 1, "db": "/etc/passwd"}))
    cases.append(("NEG_dotdot_traversal", "refuse",
                  {"cell_type": "Muller glia", "top_k": 1,
                   "db": os.path.join(RAG_ROOT, "..", "..", "..", "..", "etc", "passwd")}))
    cases.append(("NEG_relative_dotdot", "refuse", {"cell_type": "Muller glia", "top_k": 1, "db": "../../etc"}))
    cases.append(("NEG_unregistered_rag_root", "refuse", {"cell_type": "Muller glia", "top_k": 1, "db": RAG_ROOT}))
    cases.append(("NEG_prefix_sibling_dir", "refuse",
                  {"cell_type": "Muller glia", "top_k": 1, "db": DEFAULT_DB + "-evil"}))
    cases.append(("NEG_tmp_dir", "refuse", {"cell_type": "Muller glia", "top_k": 1, "db": "/tmp"}))
    for label, link in syms:
        cases.append(("NEG_%s" % label, "refuse", {"cell_type": "Muller glia", "top_k": 1, "db": link}))
    # 既有能力冒烟: 非 db 参数的既有 eyekb-* 工具 (服务重启后能力未退化)
    cases.append(("SMOKE_query_marker_existing_op", "accept",
                  {"genes": ["VIM"], "library": "retina"}))
    return cases


async def _run(cases, timeout=600.0):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    env = {"PATH": "/bin:/usr/bin:/usr/local/bin", "HOME": "/home/ubuntu", "LANG": "C.UTF-8"}
    params = StdioServerParameters(command=PY_BIN, args=[SERVER_PY], env=env)
    results = []

    async def run():
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as session:
                await session.initialize()
                tools = await session.list_tools()
                names = sorted(t.name for t in tools.tools)
                results.append(("__tools__", names))
                for label, expect, args in cases:
                    tool = "query_marker" if label.startswith("SMOKE_") else "search_literature"
                    t0 = time.time()
                    item = {"label": label, "expect": expect, "args": args, "secs": None}
                    try:
                        res = await session.call_tool(tool, args)
                        item["is_error"] = bool(getattr(res, "isError", False))
                        texts = []
                        for c in getattr(res, "content", []) or []:
                            texts.append(getattr(c, "text", "") or "")
                        item["raw_head"] = (texts[0] if texts else "")[:400]
                        try:
                            payload = json.loads(texts[0]) if texts else {}
                        except Exception:
                            payload = None
                        item["payload_is_json"] = isinstance(payload, dict)
                        if isinstance(payload, dict):
                            item["error_code"] = payload.get("error_code")
                            n = payload.get("results")
                            item["n_results"] = len(n) if isinstance(n, list) else None
                    except Exception as exc:
                        item["exception"] = "%s: %s" % (type(exc).__name__, exc)
                    item["secs"] = round(time.time() - t0, 2)
                    results.append((label, item))
    await asyncio.wait_for(run(), timeout=timeout)
    return results


def _verdict(item):
    """→ (ok: bool, detail: str)"""
    if item.get("exception"):
        return False, "未捕获异常/连接失败: %s" % item["exception"]
    if not item.get("payload_is_json"):
        return False, "非结构化返回 (无 JSON error_code 字段): %s" % (item.get("raw_head") or "")[:160]
    code = item.get("error_code")
    if item["expect"] == "refuse":
        if code in REFUSAL_CODES:
            return True, "结构化拒绝 error_code=%s" % code
        if code is None and item.get("n_results") is not None:
            return False, "**被接受** (未拒绝, results=%s)" % item["n_results"]
        return False, "拒绝码不在白名单 {PATH_NOT_ALLOWED,DB_NOT_READABLE}: %r" % code
    # accept
    if code in REFUSAL_CODES:
        return False, "登记库被误拒 error_code=%s: %s" % (code, (item.get("raw_head") or "")[:120])
    if item.get("n_results") is None:
        # query_marker smoke: 无 results 键, 只要非拒绝且非空即算通过
        if item["label"].startswith("SMOKE_") and code is None:
            return True, "既有 op 正常返回 (无拒绝码)"
        return False, "返回体无 results 键: %s" % (item.get("raw_head") or "")[:160]
    if item["n_results"] < 1:
        return False, "results 为空"
    return True, "正常检索 results=%d" % item["n_results"]


def main():
    print("== EyeKB db 路径授权门 正反例验收 (%s) ==" % time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    syms = _make_symlinks()
    cases = _build_cases(syms)
    try:
        results = asyncio.run(_run(cases))
    finally:
        _cleanup()
    tools = None
    npass = nfail = 0
    for label, item in results:
        if label == "__tools__":
            tools = item
            continue
        ok, detail = _verdict(item)
        npass += 1 if ok else 0
        nfail += 0 if ok else 1
        print("%s  %-42s expect=%-7s %ss  | %s"
              % ("PASS" if ok else "FAIL", label, item["expect"], item["secs"], detail))
    print("-- server tools: %s" % (", ".join(tools) if tools else "?"))
    print("== summary: PASS=%d FAIL=%d ==" % (npass, nfail))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
