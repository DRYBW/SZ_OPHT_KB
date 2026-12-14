#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-run MIGRATION_BASELINE_v1 and compare every artefact by content hash.

    python3 reproduce.py            # both chains, ~40 s
    python3 reproduce.py --gate     # gate chain only
    python3 reproduce.py --anchor   # anchor chain only

Exit code 0 = every artefact reproduced byte-for-byte; 1 = at least one differed.

What "reproduce" means here, precisely
--------------------------------------
The gate chain is re-executed through the identity-gated runner against the live
mirror and the frozen inputs; the four artefacts per switch state are then compared
to the copies in `artefacts/`. The anchor chain is re-executed from the generator
blob pinned in the manifest at git revision fc00a3f against the nine stored fold
maps and the reference count matrix.

Neither chain re-derives the evaluation inputs, and neither re-runs the tree engine:
both are post-processes over stored artefacts. Reproducing them shows the recorded
numbers are stable against the recorded code and data, not that the labels are right.

The anchor chain writes into /mnt/D/EyeKB/plans/mem_tree_20261211/anchor_ab_20261214
because the pinned script hardcodes that output directory. If a file differs from the
manifest, this script puts the manifest copy back and reports it, so a mismatch can
never quietly replace the archived artefact.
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
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = json.load(open(HERE / "MANIFEST.json"))
PY = MANIFEST["environment"]["interpreter"]
OPTIC = Path("/mnt/D/EyeKB/plans/optic_v12_ab_20261214")
ANCHOR_OUT = Path("/mnt/D/EyeKB/plans/mem_tree_20261211/anchor_ab_20261214")


def sha256(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def check(label: str, produced: Path, expected_sha: str, results: list):
    if not produced.is_file():
        results.append((label, "MISSING", None, expected_sha))
        return
    got = sha256(produced)
    results.append((label, "PASS" if got == expected_sha else "DIFF", got, expected_sha))


def run_gate(results: list):
    """Re-run both switch states through the identity-gated runner."""
    guarded = HERE / "generators" / "run_gate_guarded.py"
    core = MANIFEST["environment"]["serving_core_sha256"]
    for tag, extra_env in (("REPRO_ON", {}), ("REPRO_OFF", {"EYEKB_ACT_OPTIC": "0"})):
        tmp = Path(tempfile.mkdtemp(prefix=f"repro_{tag}_"))
        env = dict(os.environ)
        env.pop("EYEKB_STATE_GUARD", None)
        env.pop("EYEKB_ACT_OPTIC", None)
        env.update(extra_env)
        r = subprocess.run([PY, str(guarded), tag, "--expect-core-sha256", core,
                            "--outdir", str(tmp)], env=env, capture_output=True, text=True, cwd=str(tmp))
        print((r.stdout or "").strip() or (r.stderr or "")[-400:])
        if r.returncode:
            results.append((f"gate:{tag}", "RUN_FAILED", None, None))
            shutil.rmtree(tmp, ignore_errors=True)
            continue
        state = "ON" if tag.endswith("ON") else "OFF"
        for entry in MANIFEST["gate_chain"]["artefacts"]:
            cfg = entry["config"]
            if not cfg.startswith("G153_" + state) and not cfg.startswith("G82_" + state):
                continue
            gate, _, arm = cfg.split("_")
            prod = tmp / f"{gate.lower()}_{tag}_{arm}.json"
            check(f"gate:{cfg}", prod, entry["sha256"], results)
        shutil.rmtree(tmp, ignore_errors=True)


def run_anchor(results: list):
    script = HERE / "generators" / "s13_anchor_ab_at_fc00a3f.py"
    r = subprocess.run([PY, str(script)], capture_output=True, text=True,
                       cwd=str(HERE / "generators"))
    tail = (r.stdout or "").strip().splitlines()[-1:] or [""]
    print("anchor rerun:", tail[0])
    if r.returncode:
        results.append(("anchor:RUN", "RUN_FAILED", None, None))
        return
    for entry in MANIFEST["anchor_chain"]["artefacts"]:
        produced = ANCHOR_OUT / entry["file"]
        before = len(results)
        check(f"anchor:{entry['file']}", produced, entry["sha256"], results)
        if results[before][1] == "DIFF":
            shutil.copy2(HERE / "artefacts" / entry["file"], produced)
            print(f"  restored archived copy of {entry['file']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--anchor", action="store_true")
    a = ap.parse_args()
    do_gate = a.gate or not (a.gate or a.anchor)
    do_anchor = a.anchor or not (a.gate or a.anchor)

    results = []
    if do_gate:
        run_gate(results)
    if do_anchor:
        run_anchor(results)

    print()
    bad = 0
    for label, verdict, got, want in results:
        if verdict != "PASS":
            bad += 1
        print(f"{verdict:12s} {label:34s} {(got or '')[:12]:12s} {(want or '')[:12]}")
    total = len(results)
    print(f"\n{total - bad}/{total} artefacts reproduced byte-for-byte")
    if bad:
        print("FAIL: the baseline did not reproduce; see rows above")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())