#!/usr/bin/env python3
"""Run GATE153.py against a shadow KB tree (/tmp/shadow) instead of the live mirror.

Usage: run_gate.py <tag> [variant ...]
  variants: noexclude   -> drop scoring_exclude block from the shadow membrane library
            noapod      -> drop APOD from the Fibroblast panel of the shadow membrane library
Prints one line per (variant, arm) and writes out/GATES_<tag>.json.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SHADOW = os.environ.get("SHADOW_DIR", "/tmp/shadow")
PARTS = "/mnt/D/EyeKB/plans/refmap_plan_20261201/parts/"
GATE153 = "/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py"
PY = sys.executable
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def variant_path(name):
    """Return the membrane library path for a variant, materialised in the shadow tree."""
    src = os.path.join(SHADOW, "kb", "markers", "markers_membrane_v1.json")
    if name == "asis":
        return src
    dst = os.path.join(SHADOW, "kb", "markers", f"_variant_{name}.json")
    d = json.load(open(src))
    if name == "noexclude":
        d.pop("scoring_exclude", None)
    elif name == "noapod":
        genes = d["markers"]["Fibroblast"]
        d["markers"]["Fibroblast"] = [g for g in genes if g != "APOD"]
        if "APOD" in d.get("provenance", {}):
            d["provenance"].pop("APOD")
    else:
        prepared = os.path.join(SHADOW, "kb", "markers", f"_variant_{name}.json")
        if os.path.exists(prepared):
            return prepared
        raise SystemExit("unknown variant " + name)
    json.dump(d, open(dst, "w"), ensure_ascii=False, indent=1)
    return dst


def patch_core(marker_path):
    """Shadow core module bound to a specific membrane library file."""
    for p in [k for k in sys.path if "mcp_server" in k]:
        sys.path.remove(p)
    sys.path.insert(0, os.path.join(SHADOW, "mcp_server"))
    for m in [m for m in list(sys.modules) if m == "eyekb_core"]:
        del sys.modules[m]
    sys.path.insert(0, os.path.join(SHADOW, "mcp_server"))
    import eyekb_core as kb  # noqa: E402
    from pathlib import Path
    kb.MARKER_LIBS["membrane"] = Path(marker_path)
    return kb


def run(tmp, tag):
    sys.argv = ["GATE153.py", PARTS, "--twin", "--json", tmp]
    sys.path.insert(0, os.path.dirname(GATE153))
    g = {"__name__": "__main__", "__file__": GATE153}
    code = compile(open(GATE153).read(), GATE153, "exec")
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        exec(code, g)
    return json.load(open(tmp))


def main():
    tag = sys.argv[1]
    variants = sys.argv[2:] or ["asis"]
    res = {}
    for v in variants:
        for arm, envset in (("P", {}), ("A", {"EYEKB_STATE_GUARD": "0"})):
            env = dict(os.environ)
            env.update(envset)
            os.environ.clear()
            os.environ.update(env)
            mp = variant_path(v)
            patch_core(mp)
            tmp = os.path.join(OUT, f"_g153_{tag}_{v}_{arm}.json")
            d = run(tmp, tag)
            res.setdefault(v, {})[arm] = {"correct": d["correct"], "total": d["total"],
                                          "by_src": d["by_src"], "by_study": d["by_study"]}
            print(f"{v:10s} arm {arm}  153 {d['correct']}/{d['total']}  "
                  + ",".join(f"{k}:{x['ok']}" for k, x in sorted(d["by_src"].items())))
    json.dump(res, open(os.path.join(OUT, f"VARIANTS_{tag}.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()