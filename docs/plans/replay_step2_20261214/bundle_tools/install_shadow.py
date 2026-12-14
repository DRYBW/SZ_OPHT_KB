#!/usr/bin/env python3
"""Lay out the shadow tree from the delivery bundle alone.

Runs inside the clean container. Reads MANIFEST.json next to this script, copies each file with
role=execution into its target path, verifies every SHA-256, and refuses to proceed if the target is
not empty (so a half-run can never be mistaken for a clean extraction).

Only files with role=execution are installed. Reference outputs and historical backups stay in the
bundle: they are for comparison and audit, not for the run.

Usage: python install_shadow.py --bundle DIR --target DIR [--force]
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

# Where each manifest bucket lands in the replayed tree. A file may override this (see DEFAULT_ROLE's
# sibling OVERRIDES); the mapping is part of the delivery contract, not of the harness.
LAYOUT = {
    "runtime_core": "mcp_server",
    "runtime_support": "mcp_server",
    "marker_libraries": "kb/markers",
    "crosswalk_and_baselines": "kb/baselines",
    "evaluation_harness": "plans/panel_ops_20261203",
    "evaluation_inputs": "plans/refmap_plan_20261201/parts",
    "probe_cache": "plans/refmap_plan_20261201/probe_cache",
}
OVERRIDES = {("runtime_support", "stage3_retrieve.py"): "clients/ocularkb/rag/scripts"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--target", default="/mnt/D/EyeKB")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    man = json.load(open(os.path.join(a.bundle, "MANIFEST.json")))
    if os.path.isdir(a.target) and os.listdir(a.target) and not a.force:
        raise SystemExit("target not empty, refusing: " + a.target)

    placed, skipped, errors = 0, 0, []
    for bucket, files in man["files"].items():
        for f in files:
            name = os.path.basename(f["path"])
            if f["role"] != "execution":
                skipped += 1
                continue
            dest_rel = OVERRIDES.get((bucket, name), LAYOUT.get(bucket))
            if not dest_rel:
                errors.append(f"{bucket}/{name}: no layout rule")
                continue
            src = os.path.join(a.bundle, "archive", bucket, name)
            dst = os.path.join(a.target, dest_rel, name)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            got = sha256(dst)
            if got != f["sha256"]:
                errors.append(f"{dst}: sha256 {got[:12]} != {f['sha256'][:12]}")
                continue
            placed += 1

    print(json.dumps({"placed": placed, "skipped_non_execution": skipped,
                      "errors": errors, "target": a.target},
                     ensure_ascii=False, indent=1))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())