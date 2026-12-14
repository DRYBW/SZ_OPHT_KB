#!/usr/bin/env python3
"""Freeze the production marker-ranking engine and everything its numbers depend on.

Step 0 of the reviewer's ruling: keep the evidence before arguing about it. Nothing here is
translated, re-serialised, reordered or refactored -- the archive holds byte copies and a SHA-256
manifest of every input, so that a third party can later check what was actually measured.

Archive location is deliberately OUTSIDE the repository (the repository's text is English-only and
the runtime core carries Chinese comments; translating it would break byte identity, which is the
whole point of a freeze).

Usage: freeze_manifest.py [--archive DIR] [--json PATH]
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time

MIRROR = "/mnt/D/EyeKB"
REPO = "/home/ubuntu/EYEKB_REPO"

TARGETS = {
    "runtime_core": [
        "mcp_server/eyekb_core.py",
        "mcp_server/eyekb_core.py.bak-20261206-treewire",
        "mcp_server/eyekb_core.py.bak-pre-geneevidence",
        "mcp_server/eyekb_core.py.bak-pre-orgdemote",
        "mcp_server/eyekb_core.py.bak-pre-tissuealias",
        "mcp_server/eyekb_core.py.bak-20261202-specrank",
    ],
    "marker_libraries": [],  # filled by glob
    "crosswalk_and_baselines": [
        "kb/baselines/_tissue_class_crosswalk_v1.json",
    ],
    "evaluation_harness": [
        "plans/panel_ops_20261203/gate_run.py",
        "plans/panel_ops_20261203/GATE153.py",
        "plans/panel_ops_20261203/GATE82.py",
        "plans/panel_ops_20261203/REGRESSION_BASELINE_153.json",
    ],
    "evaluation_inputs": [
        "plans/refmap_plan_20261201/parts/part_0.npz",
        "plans/refmap_plan_20261201/parts/part_1.npz",
        "plans/refmap_plan_20261201/parts/part_2.npz",
        "plans/refmap_plan_20261201/parts/part_3.npz",
    ],
    "results": [
        "plans/optic_v12_ab_20261214/out/GATES_AB_ON.json",
        "plans/optic_v12_ab_20261214/out/GATES_AB_OFF.json",
        "plans/optic_v12_ab_20261214/out/FAILED_ON.txt",
        "plans/optic_v12_ab_20261214/out/FAILED_OFF.txt",
        "plans/optic_v12_ab_20261214/out/PAIRED_BOOTSTRAP.json",
    ],
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def describe(src, archive, bucket):
    st = os.stat(src)
    rec = {
        "source": src,
        "size_bytes": st.st_size,
        "mtime_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(st.st_mtime)),
        "sha256": sha256(src),
    }
    if archive:
        dst = os.path.join(archive, bucket, os.path.basename(src))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) or sha256(dst) != rec["sha256"]:
            shutil.copyfile(src, dst)  # copyfile, never copy2: /mnt/D cannot chown
        rec["archived_as"] = os.path.relpath(dst, archive)
        rec["archived_sha256"] = sha256(dst)
    return rec


def git_describe():
    def run(*a):
        return subprocess.run(a, cwd=REPO, capture_output=True, text=True).stdout.strip()
    return {
        "head": run("git", "rev-parse", "HEAD"),
        "head_subject": run("git", "log", "-1", "--format=%s"),
        "dirty": bool(run("git", "status", "--porcelain")),
        "core_last_commit": run("git", "log", "-1", "--format=%h %ad %s", "--date=short",
                                "--", "mcp_server/eyekb_core.py"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", default=os.path.join(MIRROR, "plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"))
    ap.add_argument("--json", default=os.path.join(
        REPO, "docs/plans/core_fork_inventory_20261214/out/FREEZE_MANIFEST_20261214.json"))
    ap.add_argument("--no-copy", action="store_true", help="hashes only, do not write the archive")
    a = ap.parse_args()
    archive = None if a.no_copy else a.archive
    if archive:
        os.makedirs(archive, exist_ok=True)

    TARGETS["marker_libraries"] = sorted(
        os.path.relpath(os.path.join(MIRROR, "kb/markers", f), MIRROR)
        for f in os.listdir(os.path.join(MIRROR, "kb/markers")) if f.endswith(".json"))

    manifest = {
        "purpose": "Byte-level freeze of the engine and inputs behind the 2026-12-14 153/82 gate numbers",
        "rule": "copies are byte-identical; nothing translated, re-serialised or reordered",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "mirror_root": MIRROR,
        "repository": git_describe(),
        "environment": {
            "python": sys.version.split()[0],
            "executable": sys.executable,
            "platform": platform.platform(),
            "numpy": _safe_numpy(),
            "eyekb_switches_in_env": {k: v for k, v in os.environ.items() if k.startswith("EYEKB_")},
            "note": "a leaked EYEKB_ACT_OPTIC in a shell produced two invalid arms on 2026-12-14; "
                    "the switch state is part of the measurement and is frozen here for that reason",
        },
        "buckets": {},
        "missing": [],
    }
    for bucket, rels in TARGETS.items():
        recs = []
        for rel in rels:
            src = os.path.join(MIRROR, rel)
            if not os.path.exists(src):
                manifest["missing"].append(rel)
                continue
            recs.append(describe(src, archive, bucket))
        manifest["buckets"][bucket] = recs
        print(f"{bucket:26s} {len(recs):3d} files")

    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    json.dump(manifest, open(a.json, "w"), ensure_ascii=False, indent=1)
    total = sum(len(v) for v in manifest["buckets"].values())
    print(f"frozen {total} files, {len(manifest['missing'])} missing -> {a.json}")
    if archive:
        print("archive:", archive)
    return 0


def _safe_numpy():
    try:
        import numpy
        return numpy.__version__
    except Exception:
        return None


if __name__ == "__main__":
    sys.exit(main())