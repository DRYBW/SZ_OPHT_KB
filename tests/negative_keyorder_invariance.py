#!/usr/bin/env python3
"""Negative test (xfail): marker category key-order invariance of the frozen core.

KNOWN DEFECT (2026-12-20, KB-MARKER-KEYORDER / KB-TIE-EXPOSURE):
  eyekb_core.query_marker ranks candidates with a STABLE sort whose key is only
  `-n_shared` (single key).  Therefore candidates tied on n_shared inherit the
  insertion order of `score`, which inherits the key order of the `markers`
  object of the loaded marker JSON.  Re-serialising the marker library with a
  re-ordered `markers` mapping (semantically identical JSON: same classes, same
  gene lists) therefore changes the reported top-1 on tied groups:
      original order  -> GATE153 ON_P 143/153
      markers reverse -> 139
      markers sorted  -> 141
  This script records that failure as XFAIL (expected failure) so it is not
  silent.  It is NOT wired into tests/run_gates.sh on purpose: it must not turn
  the existing gate chain red.  When the explicit total-order patch (plus the
  W1 equivalence commit) lands, this script should turn XPASS; then promote it.

Scope (minimal set, on purpose):
  * GATE153 only, one configuration only (ON = production default, no
    EYEKB_STATE_GUARD=0), twin scoring on (same invocation as the baseline run)
  * only kb/markers/markers_membrane_v1.json is permuted (2 permutations:
    reverse of the `markers` object key order, and a sorted `markers` object)
  * frozen core from baselines/prod_core_20261216/files is copied into a
    throwaway shadow root under a temp dir; the live tree (/mnt/D/EyeKB) and the
    repo working tree are never written by this script.

Exit code: always 0 when the script itself ran to completion (XFAIL or XPASS).
Non-zero only for infrastructure failures (missing input, gate crash).

Usage:
  /srv/kbprod_step1/env/bin/python tests/negative_keyorder_invariance.py [--outdir DIR] [--keep]
"""
import argparse
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

FROZEN_CORE_DIR = "/mnt/D/EyeKB/baselines/prod_core_20261216/files"
FROZEN_CORE_EXPECT_SHA = "1ac69fdbfff16af53f713425c8190b7f92d9f5033a3c2128f3f3e448815fb1e9"
KB_SRC = "/mnt/D/EyeKB/kb"
CLIENTS_SRC = "/mnt/D/EyeKB/clients"
MARKER_REL = os.path.join("kb", "markers", "markers_membrane_v1.json")
MARKER_SRC = os.path.join(KB_SRC, "markers", "markers_membrane_v1.json")
GATE153 = "/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py"
PARTS = "/mnt/D/EyeKB/plans/refmap_plan_20261201/parts"
PY = "/srv/kbprod_step1/env/bin/python"
BASELINE_CORRECT = 143          # frozen baseline, GATE153 ON_P, twin scoring
BASELINE_GROUPS = 153


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def build_shadow(tmp):
    root = os.path.join(tmp, "shadow", "root")
    os.makedirs(root, exist_ok=True)
    core_dst = os.path.join(root, "mcp_server")
    os.makedirs(core_dst, exist_ok=True)
    for fn in sorted(os.listdir(FROZEN_CORE_DIR)):
        if fn == "__pycache__" or fn.endswith(".pyc"):
            continue
        src = os.path.join(FROZEN_CORE_DIR, fn)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(core_dst, fn))
    kb_dst = os.path.join(root, "kb")
    if not os.path.exists(kb_dst):
        shutil.copytree(KB_SRC, kb_dst, symlinks=True)
    if not os.path.exists(os.path.join(root, "clients")):
        os.symlink(CLIENTS_SRC, os.path.join(root, "clients"))
    core_sha = sha_file(os.path.join(core_dst, "eyekb_core.py"))
    if core_sha != FROZEN_CORE_EXPECT_SHA:
        raise SystemExit("frozen core sha mismatch: %s" % core_sha)
    return root, core_sha


def make_variants(marker_src):
    raw = open(marker_src, "r", encoding="utf-8").read()
    d = json.loads(raw, object_pairs_hook=collections.OrderedDict)
    mk = list(d["markers"].items())
    out = collections.OrderedDict()
    out["orig"] = raw                                          # verbatim bytes
    for name, items in (("reverse", list(reversed(mk))),
                        ("sorted", sorted(mk, key=lambda kv: kv[0]))):
        nd = collections.OrderedDict(d)
        nd["markers"] = collections.OrderedDict(items)
        out[name] = json.dumps(nd, ensure_ascii=False, indent=1) + "\n"
    meta = {}
    base_obj = json.loads(raw)
    for name, txt in out.items():
        meta[name] = {
            "sha256": sha_bytes(txt.encode("utf-8")),
            "bytes": len(txt.encode("utf-8")),
            "semantic_equal_to_orig": json.loads(txt) == base_obj,
        }
    return out, meta


def row_signature(payload):
    rows = sorted(payload["rows"], key=lambda r: (r["study"], r["ct"]))
    sig_rows = [[r["study"], r["ct"], r["pred"], r["ok"],
                 json.dumps(r["top3"], ensure_ascii=False)] for r in rows]
    blob = json.dumps(sig_rows, ensure_ascii=False, separators=(",", ":"))
    return sha_bytes(blob.encode("utf-8"))


def run_gate(shadow_root, variant_txt, tag, outdir):
    marker_dst = os.path.join(shadow_root, MARKER_REL)
    with open(marker_dst, "w", encoding="utf-8") as f:
        f.write(variant_txt)
    j = os.path.join(outdir, "g153_on_p_%s.json" % tag)
    env = dict(os.environ)
    env["EYEKB_GATE_CORE_ROOT"] = os.path.join(shadow_root, "mcp_server")
    env.pop("EYEKB_STATE_GUARD", None)          # ON (production default)
    env["PYTHONHASHSEED"] = "0"
    t0 = time.time()
    r = subprocess.run([PY, GATE153, PARTS, "--twin", "--json", j],
                       env=env, capture_output=True, text=True)
    dt = round(time.time() - t0, 1)
    if r.returncode != 0:
        sys.stderr.write(r.stdout[-1500:] + "\n" + r.stderr[-1500:] + "\n")
        raise SystemExit("GATE153 failed for %s rc=%d" % (tag, r.returncode))
    payload = json.load(open(j, encoding="utf-8"))
    return payload, dt, j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    outdir = args.outdir or tempfile.mkdtemp(prefix="keyorder_xfail_out_")
    os.makedirs(outdir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="keyorder_xfail_")
    print("[xfail] temp shadow root: %s" % tmp)
    print("[xfail] marker src: %s sha256=%s" % (MARKER_SRC, sha_file(MARKER_SRC)))
    print("[xfail] gate153 sha256: %s" % sha_file(GATE153))

    shadow_root, core_sha = build_shadow(tmp)
    print("[xfail] frozen core sha256=%s (matches 1ac69fdb...=True)" % core_sha)

    variants, vmeta = make_variants(MARKER_SRC)
    for name, m in vmeta.items():
        print("[xfail] variant %-8s sha256=%s bytes=%d semantic_equal=%s"
              % (name, m["sha256"], m["bytes"], m["semantic_equal_to_orig"]))

    results = {}
    for name in ("orig", "reverse", "sorted"):
        payload, dt, j = run_gate(shadow_root, variants[name], name, outdir)
        sig = row_signature(payload)
        results[name] = {
            "correct": payload["correct"], "total": payload["total"],
            "elapsed_s": dt, "row_signature": sig, "json": j,
            "core_actual_sha": payload.get("core_actual", {}).get("sha256"),
        }
        print("[xfail] %-8s GATE153 ON_P correct=%d/%d elapsed=%ss row_sig=%s"
              % (name, payload["correct"], payload["total"], dt, sig[:16]))

    # invariance assertion: every permutation must give the same rows as orig,
    # and orig must equal the frozen baseline reading.
    ref_sig = results["orig"]["row_signature"]
    diverged = [n for n in ("reverse", "sorted")
                if results[n]["row_signature"] != ref_sig or
                results[n]["correct"] != results["orig"]["correct"]]
    baseline_ok = (results["orig"]["correct"] == BASELINE_CORRECT and
                   results["orig"]["total"] == BASELINE_GROUPS)

    summary = {
        "test": "negative_keyorder_invariance",
        "core_sha256": core_sha,
        "gate153_sha256": sha_file(GATE153),
        "marker_src_sha256": sha_file(MARKER_SRC),
        "variants": vmeta,
        "results": results,
        "baseline_expected": {"correct": BASELINE_CORRECT, "total": BASELINE_GROUPS},
        "baseline_reproduced": baseline_ok,
        "invariant": len(diverged) == 0,
        "diverged_permutations": diverged,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(os.path.join(outdir, "keyorder_xfail_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    if not baseline_ok:
        print("[xfail] WARNING: orig reading %s != frozen baseline %d/%d"
              % (results["orig"]["correct"], BASELINE_CORRECT, BASELINE_GROUPS))
    if diverged:
        print("XFAIL: marker category key-order permutation changes GATE153 ON_P reading "
              "(orig=%d correct; %s) -- known defect: query_marker stable sort with "
              "single key -n_shared, ties inherit markers key order. "
              "Expected to become XPASS after the explicit total-order patch + W1."
              % (results["orig"]["correct"],
                 ", ".join("%s=%d" % (n, results[n]["correct"]) for n in ("reverse", "sorted"))))
    else:
        print("XPASS: marker category key-order permutation leaves the GATE153 ON_P "
              "reading unchanged (rows identical across orig/reverse/sorted) -- "
              "known defect appears fixed; promote this test into the gate chain.")
    print("[xfail] summary -> %s" % os.path.join(outdir, "keyorder_xfail_summary.json"))

    if not args.keep:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
