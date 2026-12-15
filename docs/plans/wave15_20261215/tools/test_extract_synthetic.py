#!/usr/bin/env python3
"""Synthetic-data tests for extract.py.

astra authorised testing tool logic on synthetic records (§6 of its v3 review:
"使用合成数据测试工具逻辑 — 批准"), which needs no real prediction result.

Each test targets one branch of the inclusion logic, so a pass means the branch is
actually reachable and classified as declared — not merely that the file runs.
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "extract.py")
PY = sys.executable

FAILS = []


def check(name, cond, detail=None):
    print(("  PASS  " if cond else "  FAIL  ") + name + (f"   {detail}" if detail and not cond else ""))
    if not cond:
        FAILS.append(name)


def build_parts(root):
    """Two parts. Gene space padded so union expansion is exercised."""
    genes_a = ["G1", "G2", "G3", "G4"]
    genes_b = ["G3", "G5"]  # overlaps part 0 on G3 -> union must not duplicate
    os.makedirs(root, exist_ok=True)

    # part 0: 4 groups
    #  key layout in GATE153 is  p{pi}|{k}  so decoding gives study=seg[1], ct=seg[-1]
    keys0 = [
        "s1|Retina|RGC",           # passes: n>=200, genes detected, RGC in T2G
        "s1|Retina|Rod",           # passes
        "s1|Retina|Tiny_Group",    # n < 200 -> skip n_below_MIN_CELLS
        "s1|Retina|NotInTruth",    # ct not in T2G -> skip
    ]
    N0 = np.array([500.0, 400.0, 50.0, 300.0])
    S0 = np.array(
        [
            [100.0, 100.0, 0.0, 0.0],
            [0.0, 0.0, 100.0, 100.0],
            [10.0, 0.0, 0.0, 0.0],
            [5.0, 5.0, 5.0, 5.0],
        ]
    )
    SS0 = S0 * 2.0
    NZ0 = np.array([[200.0, 200.0, 0.0, 0.0], [0.0, 0.0, 200.0, 200.0], [20.0, 0.0, 0.0, 0.0], [30.0, 30.0, 30.0, 30.0]])
    np.savez(os.path.join(root, "part_0.npz"), genes=np.array(genes_a), S=S0, SS=SS0, NZ=NZ0, N=N0,
             keys=np.array(keys0), tissue=np.array(["retina"] * 4))

    # part 1: single group -> n_out == 0 -> t is nan -> top_genes must return empty
    keys1 = ["s2|OpticNerve|Astro"]
    N1 = np.array([300.0])
    S1 = np.array([[50.0, 50.0]])
    SS1 = S1 * 2.0
    NZ1 = np.array([[100.0, 100.0]])
    np.savez(os.path.join(root, "part_1.npz"), genes=np.array(genes_b), S=S1, SS=SS1, NZ=NZ1, N=N1,
             keys=np.array(keys1), tissue=np.array(["optic_nerve"]))


def build_cache(root):
    os.makedirs(root, exist_ok=True)
    hdr = "cluster\tn\tpurity\ttruth\ttg\ttissue\tgenes\n"
    rows = [
        "c1\t100\t0.95\tRGC\tRGC\tretina\tG1,G2",
        "c2\t90\t0.80\tRod\tRod\tretina\tG3",
        "c3\t80\t0.79\tRod\tRod\tretina\tG4",        # purity below -> skip
        "c4\t70\t0.99\tX\tUNMAPPED\tretina\tG5",     # tg UNMAPPED -> skip
    ]
    for tag in ["cn", "tm", "as", "ret"]:
        open(os.path.join(root, tag + ".tsv"), "w").write(hdr + "\n".join(rows) + "\n")


def run(*args):
    return subprocess.run([PY, TOOL, *args], capture_output=True, text=True)


def main():
    tmp = tempfile.mkdtemp(prefix="extract_synth_")
    parts = os.path.join(tmp, "parts")
    cache = os.path.join(tmp, "cache")
    build_parts(parts)
    build_cache(cache)

    print("== guard: refuses to run with a core already imported ==")
    code = (
        "import sys, types;"
        "sys.modules['eyekb_core']=types.ModuleType('eyekb_core');"
        f"sys.argv=['extract.py','id82','--cache','{cache}'];"
        f"exec(open('{TOOL}').read())"
    )
    r = subprocess.run([PY, "-c", code], capture_output=True, text=True)
    check("guard exits non-zero when a core is preloaded", r.returncode != 0, r.stdout + r.stderr)
    check("guard names the offending module", "eyekb_core" in (r.stdout + r.stderr), r.stdout + r.stderr)

    print("== id153: four inclusion branches ==")
    out153 = os.path.join(tmp, "frozen153.json")
    r = run("id153", "--parts", parts, "--out", out153)
    check("id153 exits 0", r.returncode == 0, r.stderr)
    fz = json.load(open(out153))
    reasons = sorted(s["reason"] for s in fz["skipped"])
    check("n<MIN_CELLS branch fires once", reasons.count("n_below_MIN_CELLS") == 1, reasons)
    check("ct_not_in_T2G branch fires once", reasons.count("ct_not_in_T2G") == 1, reasons)
    check("top_genes_empty branch fires on the single-group part",
          reasons.count("top_genes_empty") == 1, reasons)
    check("two items pass", fz["n_items"] == 2, fz["n_items"])
    items = {i["ct"]: i for i in fz["items"]}
    check("study decoded from seg[1] of the p{pi}|{study}|{ct} key", items["RGC"]["study"] == "s1", items["RGC"])
    check("want resolved from the gate's own literal block", items["RGC"]["want"] == "RGC", items["RGC"])
    check("src carries the part prefix", items["RGC"]["src"] == "p0", items["RGC"])
    check("genes frozen and non-empty", len(items["RGC"]["genes"]) > 0, items["RGC"]["genes"])
    check("truth-block range recorded", fz["truth_block"]["range"] == [34, 117], fz["truth_block"])
    check("truth-block sha recorded", len(fz["truth_block"]["sha256"]) == 64, fz["truth_block"])
    check("provenance has input hashes", all(len(x["sha256"]) == 64 for x in fz["provenance"]["inputs"]),
          fz["provenance"]["inputs"])

    print("== id82: purity and UNMAPPED filters ==")
    out82 = os.path.join(tmp, "frozen82.json")
    r = run("id82", "--cache", cache, "--out", out82)
    check("id82 exits 0", r.returncode == 0, r.stderr)
    f8 = json.load(open(out82))
    check("2 of 4 rows per set survive", f8["n_items"] == 2 * 4, f8["n_items"])
    check("2 of 4 rows per set skipped as filtered", len(f8["skipped"]) == 2 * 4, len(f8["skipped"]))
    check("genes truncated to 12", all(len(i["genes"]) <= 12 for i in f8["items"]))
    check("purity 0.80 is inclusive", any(abs(i["purity"] - 0.80) < 1e-12 for i in f8["items"]))

    print("== compare: match, then a deliberate single-field drift ==")
    # an artefact that agrees on the core-independent fields but carries pred/ok we must ignore
    art = {"rows": [{"src": i["src"], "study": i["study"], "ct": i["ct"], "n": i["n"],
                     "want": i["want"], "tissue": i["tissue"], "pred": "WHATEVER", "ok": 1, "top3": []}
                    for i in fz["items"]]}
    artp = os.path.join(tmp, "art_ok.json")
    json.dump(art, open(artp, "w"))

    r = run("compare", "--gate", "153", "--frozen", out153, "--artefact", artp, "--out",
            os.path.join(tmp, "cmp_ok.json"))
    check("compare exits 0 on agreement", r.returncode == 0, r.stdout + r.stderr)
    rep = json.load(open(os.path.join(tmp, "cmp_ok.json")))
    check("pred/ok/top3 withheld, not compared", rep["fields_withheld"] == ["pred", "ok", "top3", "genes"], rep)
    check("agreement reported as match", rep["match"] is True, rep)

    art["rows"][0]["n"] = 999
    artp2 = os.path.join(tmp, "art_drift.json")
    json.dump(art, open(artp2, "w"))
    r = run("compare", "--gate", "153", "--frozen", out153, "--artefact", artp2, "--out",
            os.path.join(tmp, "cmp_drift.json"))
    check("compare exits 2 on a drifted field", r.returncode == 2, r.stdout + r.stderr)
    rep2 = json.load(open(os.path.join(tmp, "cmp_drift.json")))
    check("drift reported as mismatch", rep2["match"] is False, rep2)
    check("drift located, not just flagged", len(rep2["only_in_frozen"]) == 1 and len(rep2["only_in_artefact"]) == 1, rep2)

    print()
    if FAILS:
        print(f"FAILED {len(FAILS)}: {FAILS}")
        return 1
    print("ALL SYNTHETIC TESTS PASSED")
    print(f"artifacts under {tmp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())