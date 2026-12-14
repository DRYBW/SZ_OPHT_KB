#!/usr/bin/env python3
"""Referee: run the same call corpus against two core builds and classify every difference.

This is the Wave 0 acceptance device. It answers one question per (function, input) pair:
  did the two builds return the same thing, and if not, in what way?

It never ranks or scores -- it only reports what changed. The classifier is deliberately
conservative: a difference is "value_diff" unless every differing path is a key that exists
on exactly one side (a pure addition). Missing keys are not treated as harmless; they are
reported with their path so a reviewer can decide.

Usage:
  referee.py <core_A> <core_B> <out.json> [--tag A=live B=repo]
Each core runs in its own subprocess so module-level state never crosses.
"""
import json
import os
import subprocess
import sys

# ---------------------------------------------------------------- corpus
# Every entry is (function, kwargs). Inputs are fixed strings so the corpus itself is
# reproducible; no value here is derived from an earlier run of the same corpus.
STAGE_LITERALS = ["", "adult", "fetal", "developing", "postnatal", "unknown", "organoid", "Organoid_Day30"]
GENES_RETINA = ["RPE65", "BEST1", "TTR", "SERPINF1", "CD3D", "TRAC", "KLRF1", "NCR1", "PTPRC"]
GENES_GLIA = ["GFAP", "VIM", "S100B", "AQP4", "MPZ", "PLP1", "MBP", "SOX10"]
GENES_MIXED = ["CD68", "C1QA", "C1QB", "MSR1", "TMEM119", "P2RY12", "CD14", "LYZ"]


def corpus():
    calls = []
    for lit in STAGE_LITERALS:
        calls.append(("get_tissue_composition",
                      {"species": "human", "tissue": "RPE", "disease": "", "development_stage": lit}))
    for scope in ("index", "scope", "catalogue"):
        calls.append(("get_kb_page", {"scope": scope, "name": ""}))
    for genes, lib in ((GENES_RETINA, "all"), (GENES_GLIA, "all"), (GENES_MIXED, "all"),
                       (GENES_RETINA, "retina"), (GENES_RETINA, "antseg_v10")):
        calls.append(("query_marker", {"genes": genes, "library": lib}))
    for ct in ("RPE", "Muller glia", "Fibroblast", "Macrophage", "T cell"):
        calls.append(("explain_annotation", {"cell_type": ct, "tissue": "retina", "top_k": 5}))
    for ct in ("RPE", "Fibroblast"):
        calls.append(("search_literature", {"cell_type": ct, "top_k": 3}))
    calls.append(("list_kb_pages", {}))
    return calls


CHILD = r'''
import importlib.util, json, os, sys, traceback
core = os.path.abspath(sys.argv[1])
root = os.path.dirname(os.path.dirname(core))          # EYEKB_ROOT = parents[1] of the core file
staged_root = sys.argv[2] if len(sys.argv) > 2 else root
sys.path.insert(0, os.path.dirname(core))
spec = importlib.util.spec_from_file_location("core_under_test", core)
mod = importlib.util.module_from_spec(spec)
sys.modules["core_under_test"] = mod
spec.loader.exec_module(mod)
calls = json.loads(sys.stdin.read())
res = []
for fn, kw in calls:
    rec = {"function": fn, "kwargs": kw}
    try:
        f = getattr(mod, fn)
        rec["result"] = f(**kw)
    except Exception as e:
        rec["raised"] = type(e).__name__ + ": " + str(e)[:400]
    res.append(rec)
# Normalize every path string that names this sandbox, so two sandboxes holding identical data
# do not look different just because they live in different directories.
blob = json.dumps(res, ensure_ascii=False, default=str).replace(root, staged_root or root)
print(blob)
'''


def run_core(core, calls):
    p = subprocess.run([sys.executable, "-c", CHILD, core, "<EYEKB_ROOT>"],
                       input=json.dumps(calls), capture_output=True, text=True, timeout=1800)
    if p.returncode != 0:
        raise RuntimeError(f"{core} failed: {p.stderr[-1200:]}")
    return json.loads(p.stdout)


# ---------------------------------------------------------------- diff
# Fields whose string value is prose (a sentence for a human to read). A difference here is
# reported as text_diff. Everything else that differs -- including a string field such as
# cell_type, library or entry_id -- is treated as substantive, because two different labels are
# two different answers, not two translations of one answer.
PROSE_KEYS = {
    "title", "note", "notes", "desc", "description", "rule", "reason", "caveats", "caveat",
    "label", "computation", "message", "doc", "docs", "explanation", "quote", "text",
    "disclosure", "definition", "comment", "why", "detail_text",
}


def walk(a, b, path, out, depth=0, key=""):
    """Collect differing paths. Compares structure first, then leaves."""
    if depth > 12:
        out.append({"path": path, "kind": "too_deep"})
        return
    if type(a) is not type(b):
        out.append({"path": path, "kind": "type_diff",
                    "a_type": type(a).__name__, "b_type": type(b).__name__,
                    "a": _short(a), "b": _short(b)})
        return
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append({"path": f"{path}.{k}", "kind": "only_in_b", "b": _short(b[k])})
            elif k not in b:
                out.append({"path": f"{path}.{k}", "kind": "only_in_a", "a": _short(a[k])})
            else:
                walk(a[k], b[k], f"{path}.{k}", out, depth + 1, k)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append({"path": f"{path}[len]", "kind": "len_diff", "a": len(a), "b": len(b)})
        for i in range(min(len(a), len(b))):
            walk(a[i], b[i], f"{path}[{i}]", out, depth + 1, key)
    else:
        if a != b:
            if isinstance(a, str) and isinstance(b, str):
                kind = "text_diff" if key in PROSE_KEYS else "id_text_diff"
            else:
                kind = f"value_diff[{type(a).__name__}]"
            out.append({"path": path, "kind": kind, "key": key,
                        "a": _short(a), "b": _short(b)})


def _short(v, cap=160):
    s = v if isinstance(v, (int, float, bool)) or v is None else json.dumps(v, ensure_ascii=False, default=str)
    s = str(s)
    return s if len(s) <= cap else s[:cap] + f"...({len(s)} chars)"


def classify(diffs):
    """Independent existence flags plus one derived verdict.

    The flags describe what is present; none of them implies another. `text_only` is derived and
    is true only when a text difference exists and nothing else does -- an earlier version used
    text_only as a flag and produced calls with text_only and substantive both true, which is a
    contradiction a reader cannot act on.
    """
    if not diffs:
        return {"has_additions": False, "has_removals": False, "has_text_diff": False,
                "has_substantive_diff": False, "text_only": False, "verdict": "identical"}
    kinds = {d["kind"] for d in diffs}
    has_additions = "only_in_b" in kinds or "len_diff" in kinds
    has_removals = "only_in_a" in kinds or "len_diff" in kinds
    has_text = "text_diff" in kinds
    has_sub = bool(kinds - {"only_in_a", "only_in_b", "text_diff", "len_diff"}) or "len_diff" in kinds
    if has_sub:
        verdict = "substantive_diff"
    elif has_additions or has_removals:
        verdict = "additive_only"
    elif has_text:
        verdict = "text_only"
    else:
        verdict = "other"
    return {"has_additions": has_additions, "has_removals": has_removals,
            "has_text_diff": has_text, "has_substantive_diff": has_sub,
            "text_only": bool(has_text and not has_sub and not has_additions and not has_removals),
            "verdict": verdict}


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    ca, cb, dest = sys.argv[1], sys.argv[2], sys.argv[3]
    tagA = "A"
    tagB = "B"
    for extra in sys.argv[4:]:
        if extra.startswith("--tag"):
            _, a, b = extra.replace("=", " ").split()
            tagA, tagB = a, b

    calls = corpus()
    ra = run_core(ca, calls)
    rb = run_core(cb, calls)

    rows = []
    for i, (c, x, y) in enumerate(zip(calls, ra, rb)):
        row = {"i": i, "function": c[0], "kwargs": c[1]}
        if "raised" in x or "raised" in y:
            row["verdict"] = "raise_diff" if x.get("raised") != y.get("raised") else "raise_same"
            row["a_raised"] = x.get("raised")
            row["b_raised"] = y.get("raised")
        else:
            diffs = []
            walk(x.get("result"), y.get("result"), "$", diffs)
            cls = classify(diffs)
            row.update(cls)
            row["n_diff_paths"] = len(diffs)
            row["diffs"] = diffs[:60]
        rows.append(row)

    from collections import Counter
    tally = Counter(r["verdict"] for r in rows)
    by_fn = {}
    for r in rows:
        d = by_fn.setdefault(r["function"], Counter())
        d[r["verdict"]] += 1

    out = {
        "core_a": ca, "core_b": cb, "tag_a": tagA, "tag_b": tagB,
        "n_calls": len(calls),
        "tally": dict(tally),
        "by_function": {k: dict(v) for k, v in by_fn.items()},
        "rows": rows,
    }
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"{tagA} vs {tagB}  {len(calls)} calls")
    for k in sorted(by_fn):
        print(f"  {k:26s} {dict(by_fn[k])}")
    print("  TOTAL", dict(tally))
    worst = [r for r in rows if r["verdict"] == "substantive_diff"]
    if worst:
        print(f"\n{len(worst)} substantive_diff calls; first five differing paths:")
        for r in worst[:5]:
            print(f"  {r['function']}({json.dumps(r['kwargs'], ensure_ascii=False)[:80]})")
            for d in r["diffs"][:3]:
                if d["kind"].startswith("text"):
                    continue
                print(f"     {d['path']}: {d['kind']}  A={d.get('a')}  B={d.get('b')}")


if __name__ == "__main__":
    main()