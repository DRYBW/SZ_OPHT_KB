#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-run MIGRATION_BASELINE_v1 and compare every artefact by content hash.

    python3 reproduce.py              # both chains
    python3 reproduce.py --gate       # gate chain only
    python3 reproduce.py --anchor     # anchor chain only
    python3 reproduce.py --selftest   # prove the checker fails when it should

Exit 0 = every artefact reproduced byte-for-byte. Exit 1 = at least one failed.

Failure semantics (fixed 2026-12-15 after review)
-------------------------------------------------
A checker that can be made to pass by putting a file back is not a checker. So:

  * the gate chain runs into a fresh temporary directory, so no pre-existing file can
    satisfy the comparison, and every output must be newer than the run start;
  * the anchor chain writes in place (the pinned script hardcodes its output directory),
    so the five artefacts are moved aside first: the run has to *create* them;
  * a produced artefact that differs is copied to `failures/<utc-stamp>/` **before** the
    archived copy is restored, and the failure verdict stands after the restore;
  * the archived copies under `artefacts/` are never written by a run.

Scope, stated plainly: both chains are post-processes over stored artefacts. This does not
re-derive the evaluation inputs and does not re-run the tree engine. Reproducing them shows
the recorded numbers are stable against the recorded code and data; it says nothing about
whether the labels are right.

Switch isolation: every EYEKB_* variable is removed from the child environment before the
declared switches are applied, so a polluted parent shell cannot silently turn the ON arm
into the OFF arm.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = json.load(open(HERE / "MANIFEST.json"))
PY = MANIFEST["environment"]["interpreter"]
OPTIC = Path("/mnt/D/EyeKB/plans/optic_v12_ab_20261214")
ANCHOR_OUT = Path("/mnt/D/EyeKB/plans/mem_tree_20261211/anchor_ab_20261214")
ARCHIVE = HERE / "artefacts"


def sha256(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def clean_env(extra: dict) -> tuple[dict, list]:
    env = dict(os.environ)
    cleared = sorted(k for k in env if k.startswith("EYEKB_"))
    for k in cleared:
        env.pop(k, None)
    env.update(extra)
    return env, cleared


def record(results, label, verdict, produced=None, expected=None):
    results.append({"item": label, "verdict": verdict,
                    "produced_sha256": sha256(produced) if produced and Path(produced).is_file() else None,
                    "expected_sha256": expected})


def run_gate(results):
    guarded = HERE / "generators" / "run_gate_guarded.py"
    core = MANIFEST["environment"]["serving_core_sha256"]
    for tag, extra in (("REPRO_ON", {}), ("REPRO_OFF", {"EYEKB_ACT_OPTIC": "0"})):
        tmp = Path(tempfile.mkdtemp(prefix=f"repro_{tag}_"))
        env, cleared = clean_env(extra)
        print(f"[{tag}] cleared inherited switches: {cleared or 'none'}; applied: {extra or 'none'}")
        t0 = time.time()
        r = subprocess.run([PY, str(guarded), tag, "--expect-core-sha256", core, "--outdir", str(tmp)],
                           env=env, capture_output=True, text=True, cwd=str(tmp))
        print((r.stdout or "").strip() or (r.stderr or "")[-400:])
        if r.returncode:
            record(results, f"gate:{tag}", "RUN_FAILED")
            shutil.rmtree(tmp, ignore_errors=True)
            continue
        state = "ON" if tag.endswith("ON") else "OFF"
        for entry in MANIFEST["gate_chain"]["artefacts"]:
            cfg = entry["config"]
            if cfg.split("_")[0] == "G153" and not cfg.startswith("G153_" + state):
                continue
            if cfg.split("_")[0] == "G82" and not cfg.startswith("G82_" + state):
                continue
            gate, _, arm = cfg.split("_")
            prod = tmp / f"{gate.lower()}_{tag}_{arm}.json"
            if not prod.is_file():
                record(results, f"gate:{cfg}", "MISSING")
            elif prod.stat().st_mtime < t0:
                record(results, f"gate:{cfg}", "STALE")
            else:
                got = sha256(prod)
                record(results, f"gate:{cfg}", "PASS" if got == entry["sha256"] else "DIFF",
                       prod, entry["sha256"])
        shutil.rmtree(tmp, ignore_errors=True)


def run_anchor(results):
    script = HERE / "generators" / "s13_anchor_ab_at_fc00a3f.py"
    names = [e["file"] for e in MANIFEST["anchor_chain"]["artefacts"]]
    holding = Path(tempfile.mkdtemp(prefix="anchor_holding_"))
    moved = []
    for n in names:
        if (ANCHOR_OUT / n).is_file():
            shutil.move(str(ANCHOR_OUT / n), str(holding / n))
            moved.append(n)
    env, cleared = clean_env({})
    t0 = time.time()
    r = subprocess.run([PY, str(script)], capture_output=True, text=True, cwd=str(HERE / "generators"), env=env)
    print(f"anchor rerun rc={r.returncode}; cleared switches: {cleared or 'none'}")
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    faildir = HERE / "failures" / stamp
    for entry in MANIFEST["anchor_chain"]["artefacts"]:
        n = entry["file"]
        prod = ANCHOR_OUT / n
        if not prod.is_file():
            record(results, f"anchor:{n}", "MISSING")
            if (holding / n).is_file():
                shutil.move(str(holding / n), str(prod))
            continue
        if prod.stat().st_mtime < t0:
            record(results, f"anchor:{n}", "STALE", prod, entry["sha256"])
        else:
            got = sha256(prod)
            verdict = "PASS" if got == entry["sha256"] else "DIFF"
            record(results, f"anchor:{n}", verdict, prod, entry["sha256"])
            if verdict == "DIFF":
                faildir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(prod, faildir / n)
        # Whatever the verdict, the archived copy goes back, so a run can never leave the
        # live directory holding bytes that were not there before it started.
        if (holding / n).is_file():
            prod.unlink(missing_ok=True)
            shutil.move(str(holding / n), str(prod))
    shutil.rmtree(holding, ignore_errors=True)
    if r.returncode:
        record(results, "anchor:RUN", "RUN_FAILED")


def selftest():
    """Two negative cases the reviewer named as most discriminating."""
    ok = True
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ref = td / "ref"
        ref.mkdir()
        (ref / "a.json").write_text('{"v":1}')
        expect = sha256(ref / "a.json")

        def fake_gen(mode, outdir):
            outdir.mkdir(parents=True, exist_ok=True)
            if mode == "silent":
                return 0
            (outdir / "a.json").write_text('{"v":2}' if mode == "wrong" else '{"v":1}')
            return 0

        for mode, want in (("silent", "MISSING"), ("wrong", "DIFF"), ("good", "PASS")):
            out = td / f"out_{mode}"
            rc = fake_gen(mode, out)
            res = []
            p = out / "a.json"
            if not p.is_file():
                record(res, "a.json", "MISSING")
            else:
                record(res, "a.json", "PASS" if sha256(p) == expect else "DIFF", p, expect)
            got = res[0]["verdict"]
            good = got == want
            print(f"selftest {mode:7s} -> {got:6s} (expected {want}) {'ok' if good else 'FAIL'}")
            ok = ok and good
    print("selftest", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--anchor", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    do_gate = a.gate or not (a.gate or a.anchor)
    do_anchor = a.anchor or not (a.gate or a.anchor)

    results = []
    if do_gate:
        run_gate(results)
    if do_anchor:
        run_anchor(results)

    print()
    bad = 0
    for r in results:
        if r["verdict"] != "PASS":
            bad += 1
        print(f"{r['verdict']:12s} {r['item']:34s} {(r['produced_sha256'] or '')[:12]:12s} "
              f"{(r['expected_sha256'] or '')[:12]}")
    total = len(results)
    print(f"\n{total - bad}/{total} artefacts reproduced byte-for-byte")
    summary = HERE / "reproduce_last_run.json"
    json.dump({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "python": sys.version.split()[0], "results": results,
               "passed": total - bad, "total": total}, open(summary, "w"), indent=1)
    print("wrote", summary)
    if bad:
        print("FAIL: the baseline did not reproduce; see rows above")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())