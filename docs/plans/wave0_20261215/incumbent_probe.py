#!/usr/bin/env python3
"""Measure the antseg admission floor on both builds with the data layer held constant.

The question this answers, on the current object rather than on a 2026-10-28 narrative:
does the serving build compute a different incumbent set from the repository build, and does
that difference move the admission floor for any input?

Reads `antseg_guard` out of every response -- the three public values are
  best_incumbent_n_shared : max n_shared over the candidates counted as incumbents
  min_shared / margin     : the two constants, asserted equal on both sides below
  library                 : which increment libraries the guard policed
The floor a candidate must reach is max(min_shared, best_incumbent_n_shared + margin), so a
difference in best_incumbent_n_shared is exactly a difference in the floor.

Usage: incumbent_probe.py <core_A> <core_B> <out.json>
"""
import itertools
import json
import os
import subprocess
import sys

GENESETS = {
    "rpe_panel": ["RPE65", "BEST1", "TTR", "SERPINF1", "RPE65", "TYR", "PMEL"],
    "cornea_panel": ["KRT3", "KRT12", "PAX6", "TP63", "KRT15", "AQP5", "CDH1"],
    "conjunctiva_panel": ["KRT13", "KRT4", "MUC5AC", "TFF1", "KRT19", "AQP3"],
    "iris_lens_panel": ["CRYAA", "CRYBB2", "MIP", "PAX6", "SLC45A2", "DCT", "TYRP1"],
    "mixed_surface": ["KRT12", "KRT3", "RPE65", "CRYAA", "MUC5AC", "TP63"],
    "single_gene_each": ["KRT12", "RPE65", "CRYAA", "MUC5AC", "TYR", "PAX6"],
    # panels that can put the optic-nerve and choroid increments in the incumbent set:
    # on the serving build their candidates are counted as incumbents, on the repository build
    # they are not (the repository derives the set from the activation whitelists instead).
    "optic_glia_panel": ["GFAP", "VIM", "S100B", "AQP4", "MPZ", "PLP1", "MBP", "SOX10", "OLIG1", "OLIG2"],
    "choroid_panel": ["DCN", "APOD", "CYP1B1", "COL8A2", "SLC38A1", "PECAM1", "CDH5"],
}
TISSUES = ["", "cornea", "retina", "conjunctiva", "iris", "lens", "choroid", "optic nerve"]

CHILD = r'''
import importlib.util, json, os, sys
core = os.path.abspath(sys.argv[1]); root = os.path.dirname(os.path.dirname(core))
sys.path.insert(0, os.path.dirname(core))
spec = importlib.util.spec_from_file_location("c", core)
m = importlib.util.module_from_spec(spec); sys.modules["c"] = m; spec.loader.exec_module(m)
print(json.dumps({
    "ANTSEG_MIN_SHARED": getattr(m, "ANTSEG_MIN_SHARED", None),
    "ANTSEG_MARGIN": getattr(m, "ANTSEG_MARGIN", None),
    "SCOPED_INC_LIBS": list(getattr(m, "SCOPED_INC_LIBS", ()) or ()),
    "has_production_lib_basenames": hasattr(m, "_production_lib_basenames"),
}))
'''


def consts(core):
    p = subprocess.run([sys.executable, "-c", CHILD, core], capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(p.stderr[-800:])
    return json.loads(p.stdout)


def calls():
    out = []
    for name, genes in GENESETS.items():
        for tis in TISSUES:
            kw = {"genes": genes, "library": "all"}
            if tis:
                kw["tissue"] = tis
            out.append((name + ("@" + tis.replace(" ", "_") if tis else ""), kw))
    return out


RUNNER = r'''
import importlib.util, json, os, sys
core = os.path.abspath(sys.argv[1])
sys.path.insert(0, os.path.dirname(core))
spec = importlib.util.spec_from_file_location("c", core)
m = importlib.util.module_from_spec(spec); sys.modules["c"] = m; spec.loader.exec_module(m)
res = {}
for name, kw in json.loads(sys.stdin.read()):
    try:
        r = m.query_marker(**kw)
        res[name] = {"antseg_guard": r.get("antseg_guard"),
                     "n_ranked": len(r.get("celltype_ranking") or []),
                     "n_demoted": len(r.get("antseg_guard_demoted") or [])}
    except Exception as e:
        res[name] = {"raised": type(e).__name__ + ": " + str(e)[:200]}
print(json.dumps(res))
'''


def run(core, cl):
    p = subprocess.run([sys.executable, "-c", RUNNER, core], input=json.dumps(cl),
                       capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        raise SystemExit(p.stderr[-1200:])
    return json.loads(p.stdout)


def floor(g):
    if not g:
        return None
    return max(g.get("min_shared") or 0, (g.get("best_incumbent_n_shared") or 0) + (g.get("margin") or 0))


def main():
    a, b, dest = sys.argv[1], sys.argv[2], sys.argv[3]
    ca, cb = consts(a), consts(b)
    cl = calls()
    ra, rb = run(a, cl), run(b, cl)
    rows = []
    for name, kw in cl:
        x, y = ra[name], rb[name]
        gx, gy = x.get("antseg_guard"), y.get("antseg_guard")
        rows.append({
            "case": name, "kwargs": kw,
            "A_guard": gx, "B_guard": gy,
            "A_floor": floor(gx), "B_floor": floor(gy),
            "floor_differs": floor(gx) != floor(gy),
            "A_n_ranked": x.get("n_ranked"), "B_n_ranked": y.get("n_ranked"),
            "A_n_demoted": x.get("n_demoted"), "B_n_demoted": y.get("n_demoted"),
        })
    out = {"core_A": a, "core_B": b, "consts_A": ca, "consts_B": cb,
           "constants_identical": ca == cb, "rows": rows}
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("constants identical on both sides:", ca == cb)
    for k in ("ANTSEG_MIN_SHARED", "ANTSEG_MARGIN", "SCOPED_INC_LIBS"):
        print(f"  {k:22s} A={ca.get(k)}  B={cb.get(k)}")
    print(f"  {'_production_lib_basenames':22s} A={ca['has_production_lib_basenames']} "
          f"B={cb['has_production_lib_basenames']}")
    print(f"\n{'case':22s} {'A_floor':>8s} {'B_floor':>8s} {'A_best':>7s} {'B_best':>7s} "
          f"{'A_rank':>7s} {'B_rank':>7s}  differs")
    for r in rows:
        ab = (r["A_guard"] or {}).get("best_incumbent_n_shared")
        bb = (r["B_guard"] or {}).get("best_incumbent_n_shared")
        print(f"{r['case']:22s} {str(r['A_floor']):>8s} {str(r['B_floor']):>8s} "
              f"{str(ab):>7s} {str(bb):>7s} {str(r['A_n_ranked']):>7s} {str(r['B_n_ranked']):>7s}"
              f"  {r['floor_differs']}")
    n = sum(1 for r in rows if r["floor_differs"])
    print(f"\n{n}/{len(rows)} cases have a different admission floor")


if __name__ == "__main__":
    main()