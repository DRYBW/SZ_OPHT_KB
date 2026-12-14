#!/usr/bin/env python3
"""Build the phase-1 (execution-only) bundle from the full delivery bundle.

Why a second package exists at all:

The full bundle carries `reference` files — the recorded per-row outputs that a replay is judged
against. If those files sit in the same mount as the run, then "not installed" is not "not present",
and a gate that reads its own answer file would pass silently. The reviewer's H5 asks exactly that.

So the delivery is split by phase:

  phase 1  EXEC bundle    execution files only. No reference, no historical. Gates run here.
  phase 2  FULL bundle    reference files read-only. The verifier runs here, in a fresh container,
                          and never runs a gate.

The EXEC bundle keeps a pointer (FULL_MANIFEST_SHA256) to the digest of the full bundle's
MANIFEST.json, so the two packages are provably two views of one freeze rather than two freezes.

Output: dist/EYEKB_REPLAY_EXEC_v1.tar.gz + dist/EXEC_SHA256.txt + dist/EXEC_CONTENTS.json

Usage: make_exec_bundle.py [--dist DIR]
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))

RUN_PHASE1_MD = """# Execution package (phase 1 of 2) — run only

This package contains **execution files only**. It deliberately does not contain the recorded
reference outputs, because a run that can read the answers it will be judged against is not a
replay. Comparison happens in phase 2, in a different container, against the full bundle.

## What is inside

| path | content |
|---|---|
| `archive/<bucket>/` | the frozen execution files, every one hashed in `MANIFEST.json` |
| `MANIFEST.json` | execution entries only, plus the digests of what was withheld |
| `FULL_MANIFEST_SHA256` | sha256 of the full bundle's `MANIFEST.json` — the link to phase 2 |
| `tools/install_shadow.py` | lays out the tree and re-verifies every digest |
| `tools/run_phase1.sh` | the runner this package expects |

## Held back on purpose

The withheld entries are counted in `MANIFEST.json` under `withheld`, by role. They are not
recoverable from this package: `archive/` has no such file and no directory for them.

## Run

```sh
python tools/install_shadow.py --bundle . --target /mnt/D/EyeKB
python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON  --outdir /out/ON
EYEKB_ACT_OPTIC=0 python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_OFF --outdir /out/OFF
```

`gate_run.py` writes both arms (P = production default, A = `EYEKB_STATE_GUARD=0`) per invocation,
so two invocations produce the four configurations. No expected totals are stated in this package:
whoever runs it should not be able to tune to the answer.
"""


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dist", default=os.path.join(HERE, "dist"))
    a = ap.parse_args()

    full = os.path.join(a.dist, "EYEKB_REPLAY_BUNDLE_v1")
    full_manifest_path = os.path.join(full, "MANIFEST.json")
    if not os.path.exists(full_manifest_path):
        raise SystemExit("full bundle not built: run make_bundle.py first")
    fm = json.load(open(full_manifest_path))

    stage = os.path.join(a.dist, "EYEKB_REPLAY_EXEC_v1")
    if os.path.isdir(stage):
        shutil.rmtree(stage)
    os.makedirs(os.path.join(stage, "archive"))
    os.makedirs(os.path.join(stage, "tools"))

    manifest = {
        "bundle": "EYEKB_REPLAY_EXEC_v1",
        "phase": "1 of 2 — execution only",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "purpose": "Run the gates in a container where the recorded answers are physically absent",
        "source_bundle": "EYEKB_REPLAY_BUNDLE_v1",
        "source_manifest_sha256": sha256(full_manifest_path),
        "repository_commit": fm.get("repository_commit"),
        "files": {},
        "counts": {},
        "withheld": {},
    }

    for bucket, recs in fm["files"].items():
        keep = []
        withheld = 0
        for r in recs:
            if r["role"] != "execution":
                withheld += 1
                continue
            name = os.path.basename(r["path"])
            src = os.path.join(full, "archive", bucket, name)
            dst = os.path.join(stage, "archive", bucket, name)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            got = sha256(dst)
            if got != r["sha256"]:
                raise SystemExit(f"digest mismatch copying {src}")
            keep.append({"path": f"archive/{bucket}/{name}", "sha256": got,
                         "size_bytes": r["size_bytes"], "role": "execution"})
        if keep:
            manifest["files"][bucket] = keep
            manifest["counts"][bucket] = len(keep)
        if withheld:
            manifest["withheld"][bucket] = withheld

    for tool in ("install_shadow.py",):
        shutil.copyfile(os.path.join(HERE, "bundle_tools", tool),
                        os.path.join(stage, "tools", tool))
    shutil.copyfile(os.path.join(HERE, "cleanroom/run_phase1.sh"),
                    os.path.join(stage, "tools", "run_phase1.sh"))
    # The runtime inputs travel with phase 1 as well: phase 1 is where the image is actually used.
    src_rt = os.path.join(full, "runtime")
    if os.path.isdir(src_rt):
        shutil.copytree(src_rt, os.path.join(stage, "runtime"))

    json.dump(manifest, open(os.path.join(stage, "MANIFEST.json"), "w"),
              ensure_ascii=False, indent=1)
    open(os.path.join(stage, "FULL_MANIFEST_SHA256"), "w").write(
        manifest["source_manifest_sha256"] + "  EYEKB_REPLAY_BUNDLE_v1/MANIFEST.json\n")
    open(os.path.join(stage, "RUN_PHASE1.md"), "w").write(RUN_PHASE1_MD)

    lines = []
    for root, _d, files in os.walk(stage):
        for f in sorted(files):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, stage)
            if rel == "SHA256SUMS":
                continue
            lines.append(f"{sha256(p)}  {rel}")
    open(os.path.join(stage, "SHA256SUMS"), "w").write("\n".join(sorted(lines)) + "\n")

    tar = os.path.join(a.dist, "EYEKB_REPLAY_EXEC_v1.tar.gz")
    if os.path.exists(tar):
        os.remove(tar)
    subprocess.run(["tar", "-czf", tar, "-C", a.dist, "EYEKB_REPLAY_EXEC_v1"], check=True)

    contents = {"tar": tar, "tar_sha256": sha256(tar), "tar_bytes": os.path.getsize(tar),
                "execution_files": sum(manifest["counts"].values()),
                "withheld": manifest["withheld"],
                "source_manifest_sha256": manifest["source_manifest_sha256"]}
    json.dump(contents, open(os.path.join(a.dist, "EXEC_CONTENTS.json"), "w"), indent=1)
    open(os.path.join(a.dist, "EXEC_SHA256.txt"), "w").write(
        f"{contents['tar_sha256']}  {os.path.basename(tar)}\n")

    print(json.dumps(contents, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())