#!/usr/bin/env python3
"""Materialise a shadow EyeKB tree from the frozen archive alone.

The shadow is what gets bind-mounted over /mnt/D/EyeKB inside a private mount namespace, so the
unmodified harness scripts run against frozen bytes without a single path literal being edited.

Every file is verified against FREEZE_MANIFEST_REPLAY_v2.json after copying; a mismatch or a
missing file aborts the build. The shadow intentionally contains only what a gate run reads:
mcp_server (core + support modules), kb/markers, kb/baselines, the harness, the four npz parts
and the probe cache. Anything a run would need beyond that shows up as a failure, not a silent
fallback to the live mirror.

Usage: build_shadow.py [--shadow DIR] [--manifest PATH]
"""
import argparse
import hashlib
import json
import os
import shutil
import sys

REPO = "/home/ubuntu/EYEKB_REPO"
ARCHIVE = "/mnt/D/EyeKB/plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"
MANIFEST = os.path.join(REPO, "docs/plans/replay_step2_20261214/out/FREEZE_MANIFEST_REPLAY_v2.json")

# bucket -> (shadow directory, filenames to skip)
LAYOUT = {
    "runtime_core": ("mcp_server", lambda n: n.endswith(".bak-20261206-treewire") or ".bak-" in n),
    "runtime_support": ("mcp_server", lambda n: False),
    "marker_libraries": ("kb/markers", lambda n: False),
    "crosswalk_and_baselines": ("kb/baselines", lambda n: False),
    "evaluation_harness": ("plans/panel_ops_20261203", lambda n: False),
    "evaluation_inputs": ("plans/refmap_plan_20261201/parts", lambda n: False),
    "probe_cache": ("plans/refmap_plan_20261201/probe_cache", lambda n: False),
    "results": (None, lambda n: False),          # reference only, not mounted
    "baseline_detail": (None, lambda n: False),  # reference only, not mounted
}

# One bucket can hold files that belong in different places; the client-side retrieval kernel is
# imported from clients/ocularkb/rag/scripts, not from mcp_server.
OVERRIDES = {("runtime_support", "stage3_retrieve.py"): "clients/ocularkb/rag/scripts"}


def dest_for(bucket, name):
    if (bucket, name) in OVERRIDES:
        return OVERRIDES[(bucket, name)]
    return LAYOUT[bucket][0]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default="/home/ubuntu/replay_20261214/shadow")
    ap.add_argument("--manifest", default=MANIFEST)
    a = ap.parse_args()

    m = json.load(open(a.manifest))
    if m["missing"]:
        raise SystemExit("manifest lists missing files: %s" % m["missing"])

    if os.path.isdir(a.shadow):
        shutil.rmtree(a.shadow)
    os.makedirs(a.shadow)

    placed, skipped, errors = 0, [], []
    total_bytes = 0
    inventory = {}
    for bucket, recs in m["buckets"].items():
        skip = LAYOUT[bucket][1]
        for r in recs:
            name = os.path.basename(r["archived_as"])
            dest_rel = dest_for(bucket, name)
            if dest_rel is None:
                skipped.append(f"{bucket}/{name} (reference only)")
                continue
            if skip(name):
                skipped.append(f"{bucket}/{name} (backup, not runtime)")
                continue
            src = os.path.join(ARCHIVE, r["archived_as"])
            dst = os.path.join(a.shadow, dest_rel, name)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)  # copyfile: /mnt/D cannot chown
            got = sha256(dst)
            if got != r["sha256"]:
                errors.append(f"{dst}: sha256 {got[:12]} != {r['sha256'][:12]}")
                continue
            placed += 1
            total_bytes += r["size_bytes"]
            inventory[os.path.relpath(dst, a.shadow)] = got

    json.dump({"shadow": a.shadow, "files": placed, "bytes": total_bytes,
               "inventory": inventory, "skipped": skipped, "errors": errors},
              open(os.path.join(os.path.dirname(a.manifest), "SHADOW_INVENTORY.json"), "w"),
              ensure_ascii=False, indent=1)

    print(f"shadow   : {a.shadow}")
    print(f"placed   : {placed} files, {total_bytes/1e6:.1f} MB")
    print(f"skipped  : {len(skipped)}")
    print(f"errors   : {len(errors)}")
    for e in errors:
        print("  !", e)
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())