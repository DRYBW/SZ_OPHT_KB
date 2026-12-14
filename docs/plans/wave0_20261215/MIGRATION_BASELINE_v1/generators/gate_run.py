#!/usr/bin/env python3
"""统一跑四条读数（两臂 × 两门）并输出结构化对比。

臂 P = 生产默认（EYEKB_STATE_GUARD 未设 = ON）
臂 A = EYEKB_STATE_GUARD=0（复现上游预注册基线的配置）

用法：
  gate_run.py <tag> [patch.json] [--outdir DIR] [--prev prev.json]
输出：<outdir>/GATES_<tag>.json  与终端对比表
"""
import sys, os, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = "/mnt/D/EyeKB/plans/refmap_plan_20261201/parts/"
PY = sys.executable

ARGS = sys.argv[1:]
TAG = ARGS[0]
PATCH = None
OUTDIR = os.path.join(HERE, "out")
PREV = None
i = 1
while i < len(ARGS):
    a = ARGS[i]
    if a == "--outdir":
        OUTDIR = ARGS[i + 1]; i += 2; continue
    if a == "--prev":
        PREV = ARGS[i + 1]; i += 2; continue
    if a.endswith(".json"):
        PATCH = a
    i += 1
os.makedirs(OUTDIR, exist_ok=True)

res = {"tag": TAG, "patch": PATCH, "arms": {}}

for arm, envset in (("P", {}), ("A", {"EYEKB_STATE_GUARD": "0"})):
    env = dict(os.environ)
    env.update(envset)
    j153 = os.path.join(OUTDIR, f"g153_{TAG}_{arm}.json")
    j82 = os.path.join(OUTDIR, f"g82_{TAG}_{arm}.json")
    c153 = [PY, os.path.join(HERE, "GATE153.py"), PARTS, "--twin", "--json", j153]
    c82 = [PY, os.path.join(HERE, "GATE82.py"), "--json", j82]
    if PATCH:
        c153.insert(3, PATCH)
        c82 += ["--patch", PATCH]
    r1 = subprocess.run(c153, env=env, capture_output=True, text=True)
    r2 = subprocess.run(c82, env=env, capture_output=True, text=True)
    if r1.returncode or r2.returncode:
        print(r1.stdout[-800:], r1.stderr[-800:], r2.stdout[-800:], r2.stderr[-800:])
        raise SystemExit(f"gate failed tag={TAG} arm={arm}")
    d153 = json.load(open(j153))
    d82 = json.load(open(j82))
    res["arms"][arm] = {
        "g153": {"total": d153["total"], "correct": d153["correct"], "acc": d153["acc"],
                 "by_src": d153["by_src"], "by_study": d153["by_study"]},
        "g82": {"total": d82["n"], "correct": d82["total"], "acc": d82["acc"], "sets": d82["sets"]},
    }
res["files"] = {"root": OUTDIR}
outp = os.path.join(OUTDIR, f"GATES_{TAG}.json")
json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)

prev = json.load(open(PREV)) if PREV else None


def line(name, cur, base):
    d = cur - base
    return f"{name}: {cur} ({d:+d})" if base is not None else f"{name}: {cur}"


print(f"[{TAG}]")
for arm in ("P", "A"):
    a = res["arms"][arm]
    g153, g82 = a["g153"], a["g82"]
    if prev:
        p153, p82 = prev["arms"][arm]["g153"], prev["arms"][arm]["g82"]
        s = "  arm %s 153 %3d/%d (%+d)  %s | 82 %2d/%d (%+d)  %s" % (
            arm, g153["correct"], g153["total"], g153["correct"] - p153["correct"],
            ",".join(f"{k}:{v['ok']}" for k, v in sorted(g153["by_src"].items())),
            g82["correct"], g82["total"], g82["correct"] - p82["correct"],
            ",".join(f"{k}:{v['ok']}/{v['clusters']}" for k, v in g82["sets"].items()))
    else:
        s = "  arm %s 153 %3d/%d  %s | 82 %2d/%d  %s" % (
            arm, g153["correct"], g153["total"],
            ",".join(f"{k}:{v['ok']}" for k, v in sorted(g153["by_src"].items())),
            g82["correct"], g82["total"],
            ",".join(f"{k}:{v['ok']}/{v['clusters']}" for k, v in g82["sets"].items()))
    print(s)

if prev:
    # 逐研究 / 逐套下降清单
    drops = []
    for arm in ("P", "A"):
        cur, base = res["arms"][arm], prev["arms"][arm]
        for s, v in cur["g153"]["by_study"].items():
            b = base["g153"]["by_study"].get(s, {}).get("ok")
            if b is not None and v["ok"] < b:
                drops.append(f"arm{arm} study {s}: {b}->{v['ok']}")
        for s, v in cur["g82"]["sets"].items():
            b = base["g82"]["sets"].get(s, {}).get("ok")
            if b is not None and v["ok"] < b:
                drops.append(f"arm{arm} probe {s}: {b}->{v['ok']}")
        for s, v in cur["g153"]["by_src"].items():
            b = base["g153"]["by_src"].get(s, {}).get("ok")
            if b is not None and v["ok"] < b:
                drops.append(f"arm{arm} src {s}: {b}->{v['ok']}")
    print("  DROPS:", "; ".join(drops) if drops else "none")
print(f"  -> {outp}")