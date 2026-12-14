#!/usr/bin/env python3
"""Build the delivery bundle: the smallest self-contained package that reproduces the four readings.

What goes in, and why the roles matter:

  execution   files the gates open while computing (core, support modules, marker libraries,
              crosswalk, harness, npz parts, probe cache)
  reference   files used only to judge the replay (the four configurations' per-row outputs, the
              regression baseline)
  historical  pre-change backups and earlier result files, kept for audit, never read by a run

`install_shadow.py` installs only role=execution, so a bundle that accidentally omitted an execution
dependency fails loudly instead of silently reading something else.

Output: dist/EYEKB_REPLAY_BUNDLE_v1.tar.gz + dist/BUNDLE_SHA256.txt + dist/BUNDLE_CONTENTS.json

Usage: make_bundle.py [--dist DIR]
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

REPO = "/home/ubuntu/EYEKB_REPO"
HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = "/mnt/D/EyeKB/plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"
MANIFEST = os.path.join(HERE, "out/FREEZE_MANIFEST_REPLAY_v2.json")
TOOLS = os.path.join(HERE, "bundle_tools")

EXECUTION = {"runtime_support", "marker_libraries", "crosswalk_and_baselines", "evaluation_inputs",
             "probe_cache"}
REFERENCE = {"results", "baseline_detail"}

RUN_MD = """# Delivery bundle — replay of the four gate readings

This package reproduces the 2026-12-14 readings (P/A arms x optic-nerve v12 on/off) without access to
the machine that produced them. Nothing here reads the original project tree, the original home
directory or the original Conda environment.

## What is inside

| path | role |
|---|---|
| `archive/<bucket>/` | the frozen files, byte copies, every one hashed in `MANIFEST.json` |
| `MANIFEST.json` | per-file sha256 and role (`execution` / `reference` / `historical`) |
| `tools/install_shadow.py` | lays out the tree from the archive and re-verifies every digest |
| `tools/verify.py` | structure + equality + comparator self-test |
| `tools/run_phase2.sh` | the phase-2 entry point (verify only, never runs a gate) |
| `ENVIRONMENT_SPEC.json` | the runtime the readings were produced with, and how this container differs |
| `SHA256SUMS` | digest of every file in the bundle |

## Two packages, one freeze

The delivery is split by phase so that a gate never shares a filesystem with the answers it will be
judged against:

- `EYEKB_REPLAY_EXEC_v1` — **execution files only** (phase 1). No `reference`, no `historical`.
  Its `MANIFEST.json` records what was withheld and `FULL_MANIFEST_SHA256` points at this bundle's
  manifest, so the two packages are two views of one freeze.
- `EYEKB_REPLAY_BUNDLE_v1` — this package (phase 2). Adds `reference` and `historical`, read-only.

## Run

```sh
# phase 1 — container A: execution package only, no network
docker run --rm --network none \\
  --mount type=bind,src=EYEKB_REPLAY_EXEC_v1,dst=/bundle,readonly \\
  --mount type=bind,src=$OUT,dst=/out IMAGE bash /bundle/tools/run_phase1.sh

# phase 2 — container B: fresh, verifier only, no network, no gate
docker run --rm --network none \\
  --mount type=bind,src=EYEKB_REPLAY_BUNDLE_v1,dst=/bundle,readonly \\
  --mount type=bind,src=$OUT,dst=/out,readonly \\
  --mount type=bind,src=$VERIFY,dst=/verify IMAGE bash /bundle/tools/run_phase2.sh
```

`gate_run.py` writes both arms (P = production default, A = `EYEKB_STATE_GUARD=0`) per invocation, so
two invocations in phase 1 produce the four configurations.

## Building the runtime without network

`runtime/Dockerfile.offline` installs from the pinned wheel set in `runtime/wheels/` with
`pip --no-index --find-links`, and the build itself runs as `docker build --network none`. Wheel
digests are in `runtime/WHEELS_SHA256.txt`. The same runtime is also delivered as a fixed image
tarball outside this package (`EYEKB_REPLAY_RUNTIME_offline_v1.tar.gz`, sha256 recorded in the run
report) for executors who would rather not build at all.

## Expected

| config | GATE153 | GATE82 |
|---|---|---|
| ON / P | 143/153 | 59/82 |
| ON / A | 142/153 | 59/82 |
| OFF / P | 139/153 | 59/82 |
| OFF / A | 138/153 | 59/82 |

`verify.py` must exit 0. It fails if any byte differs, any business key is missing, extra or
duplicated, any prediction/verdict/ranking differs, any declared total cannot be recomputed from its
rows, or if the comparator itself fails to detect a deliberately corrupted copy.
"""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def role_for(bucket, name):
    if ".bak-" in name:
        return "historical"
    if bucket in EXECUTION:
        return "execution"
    if bucket in REFERENCE:
        return "reference"
    if bucket == "evaluation_harness":
        return "reference" if name.endswith(".json") else "execution"
    if bucket == "runtime_core":
        return "execution"
    return "historical"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=os.path.join(HERE, "dist"))
    a = ap.parse_args()

    v2 = json.load(open(MANIFEST))
    if v2["missing"]:
        raise SystemExit("v2 manifest has missing files: %s" % v2["missing"])

    stage = os.path.join(a.dist, f"EYEKB_REPLAY_BUNDLE_v1")
    if os.path.isdir(stage):
        shutil.rmtree(stage)
    os.makedirs(os.path.join(stage, "archive"))
    os.makedirs(os.path.join(stage, "tools"))

    manifest = {
        "bundle": "EYEKB_REPLAY_BUNDLE_v1",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "purpose": "Reproduce the 2026-12-14 gate readings off the machine that produced them",
        "source_manifest": os.path.relpath(MANIFEST, REPO),
        "repository_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                                            capture_output=True, text=True).stdout.strip(),
        "files": {},
        "counts": {},
    }

    for bucket, recs in v2["buckets"].items():
        out = []
        for r in recs:
            name = os.path.basename(r["archived_as"])
            src = os.path.join(ARCHIVE, r["archived_as"])
            dst = os.path.join(stage, "archive", bucket, name)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            got = sha256(dst)
            if got != r["sha256"]:
                raise SystemExit(f"digest mismatch copying {src}")
            if got != sha256(src):
                raise SystemExit(f"copy differs from source: {src}")
            out.append({"path": f"archive/{bucket}/{name}", "sha256": got,
                        "size_bytes": r["size_bytes"], "role": role_for(bucket, name)})
        manifest["files"][bucket] = out
        manifest["counts"][bucket] = len(out)

    for tool in ("install_shadow.py", "verify.py", "recount_totals.py"):
        shutil.copyfile(os.path.join(TOOLS, tool), os.path.join(stage, "tools", tool))
    # The runner lives in the bundle so that a replay needs no host file beyond the package itself.
    for runner in ("run_inside.sh", "run_phase2.sh"):
        shutil.copyfile(os.path.join(HERE, "cleanroom", runner),
                        os.path.join(stage, "tools", runner))

    # Environment record: what produced the numbers, and what this container is.
    # The runtime is shipped twice over: as a fixed image tarball (separately, too large) and as the
    # wheel set + Dockerfile that rebuild it with `--network none`. Shipping the inputs means a third
    # party can rebuild rather than trust our tag.
    rt = os.path.join(stage, "runtime")
    os.makedirs(os.path.join(rt, "wheels"), exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "Dockerfile.offline"), os.path.join(rt, "Dockerfile.offline"))
    shutil.copyfile(os.path.join(HERE, "WHEELS_SHA256.txt"), os.path.join(rt, "WHEELS_SHA256.txt"))
    for w in sorted(os.listdir(os.path.join(HERE, "wheels"))):
        if w.endswith(".whl"):
            shutil.copyfile(os.path.join(HERE, "wheels", w), os.path.join(rt, "wheels", w))
    env = json.load(open(os.path.join(REPO,
        "docs/plans/core_fork_inventory_20261214/out/FREEZE_MANIFEST_20261214.json")))["environment"]
    spec = {
        "produced_with": {"python": env["python"], "executable": env["executable"],
                          "numpy": env["numpy"], "platform": env["platform"]},
        "replay_container": {"image": "python:3.10-slim",
                             "packages": ["numpy==2.2.6", "pandas==2.3.3"],
                             "note": "a fresh container has no original tree, home directory or Conda "
                                     "environment; the interpreter patch level may differ from "
                                     "produced_with.python and is recorded at run time"},
        "switches": {"EYEKB_ACT_OPTIC": "unset = ON, 0 = OFF",
                     "EYEKB_STATE_GUARD": "unset = P arm, 0 = A arm"},
    }
    json.dump(spec, open(os.path.join(stage, "ENVIRONMENT_SPEC.json"), "w"), ensure_ascii=False, indent=1)
    role_counts = {}
    for files in manifest["files"].values():
        for f in files:
            role_counts[f["role"]] = role_counts.get(f["role"], 0) + 1
    manifest["role_counts"] = role_counts
    json.dump(manifest, open(os.path.join(stage, "MANIFEST.json"), "w"), ensure_ascii=False, indent=1)
    json.dump({"archived_files": sum(manifest["counts"].values()), "by_role": role_counts,
               "note": "counts generated from MANIFEST.json; tools/ and control files are in "
                       "addition to these"}, open(os.path.join(stage, "ROLE_COUNTS.json"), "w"), indent=1)
    open(os.path.join(stage, "RUN.md"), "w").write(RUN_MD)

    # SHA256SUMS over every file in the bundle (sorted, relative paths).
    lines = []
    for root, _dirs, files in os.walk(stage):
        for f in sorted(files):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, stage)
            if rel == "SHA256SUMS":
                continue
            lines.append(f"{sha256(p)}  {rel}")
    open(os.path.join(stage, "SHA256SUMS"), "w").write("\n".join(sorted(lines)) + "\n")

    tar = os.path.join(a.dist, "EYEKB_REPLAY_BUNDLE_v1.tar.gz")
    if os.path.exists(tar):
        os.remove(tar)
    subprocess.run(["tar", "-czf", tar, "-C", a.dist, "EYEKB_REPLAY_BUNDLE_v1"], check=True)

    contents = {"tar": tar, "tar_sha256": sha256(tar), "tar_bytes": os.path.getsize(tar),
                "files": sum(manifest["counts"].values()), "bundle_dir": stage}
    json.dump(contents, open(os.path.join(a.dist, "BUNDLE_CONTENTS.json"), "w"), indent=1)
    open(os.path.join(a.dist, "BUNDLE_SHA256.txt"), "w").write(
        f"{contents['tar_sha256']}  {os.path.basename(tar)}\n")

    print(json.dumps({"bundle": tar, "sha256": contents["tar_sha256"][:16],
                      "size_mb": round(contents["tar_bytes"] / 1e6, 1),
                      "files": contents["files"],
                      "counts": manifest["counts"]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())