#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Does the provenance table fail when it should?

A verification artefact that has never produced a failure is not evidence. This runs the
table three times, once clean and three times with one row deliberately corrupted, and
asserts the corruption is caught every time.

    python3 provenance_selftest.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "provenance_legacy.py"


def run(dest: Path, perturb: str | None):
    cmd = [sys.executable, str(SCRIPT), "--dest", str(dest)]
    if perturb:
        cmd += ["--perturb", perturb]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
        raise SystemExit(f"builder failed (perturb={perturb})")
    return json.load(open(dest / "SOURCE_TABLE_LEGACY.json"))


def main():
    ok = True
    with tempfile.TemporaryDirectory() as td:
        base = run(Path(td) / "clean", None)
        c = base["counts"]
        print(f"clean          rows={c['total']} verified={c['VERIFIED']} "
              f"reproduced={c['REPRODUCED_ONLY']} unresolved={c['UNRESOLVED']} "
              f"mismatches={c['artifact_mismatch']}")
        if c["artifact_mismatch"] != 0:
            print("FAIL: the clean run reports a mismatch, so the table is not stable")
            ok = False
        if c["total"] != 19:
            print(f"FAIL: expected 19 rows, got {c['total']}")
            ok = False
        # the corrected grading: three rows have no rerun, so they cannot be in a reproduced state
        if (c["REPRODUCED_ONLY"], c["UNRESOLVED"], c["comparisons_not_run"]) != (0, 4, 3):
            print("FAIL: grade counts changed: "
                  f"REPRODUCED_ONLY={c['REPRODUCED_ONLY']} UNRESOLVED={c['UNRESOLVED']} "
                  f"not_run={c['comparisons_not_run']}")
            ok = False

        cases = {
            "value": "a delivered value that the artefact does not support",
            "artifact": "a row pointed at the wrong artefact",
            "extraction": "a row reading a field that does not exist",
        }
        for name, desc in cases.items():
            d = run(Path(td) / name, name)
            caught = d["counts"]["artifact_mismatch"] > 0
            print(f"perturb={name:11s} caught={caught}  ({desc})")
            if not caught:
                print(f"FAIL: corrupting the row by {name} was not detected")
                ok = False

    print("\nPASS" if ok else "\nFAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())