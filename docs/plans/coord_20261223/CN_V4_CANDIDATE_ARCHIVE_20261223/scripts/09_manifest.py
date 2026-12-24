#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 9: build the immutable MANIFEST (sha256, two-space format).

Excludes: MANIFEST.sha256 itself; __pycache__; transient work dirs (07_reg28/work,
06_reg8/work_cnv4, 06_reg8/work_cnv2, 05_a4_tree/a4_CN-v4/work/query.h5ad* are NOT excluded
on purpose? -> see EXCLUDE below).

Run from anywhere: writes ../cn_v4_dev/MANIFEST.sha256 and prints sha256sum -c result.
"""
import hashlib
import os
import subprocess

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
EXCLUDE_DIRS = {"__pycache__"}
EXCLUDE_REL = {"MANIFEST.sha256"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    files = []
    for root, dirs, fns in os.walk(DEV):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for fn in fns:
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, DEV)
            if rel in EXCLUDE_REL:
                continue
            files.append(rel)
    files.sort()
    tmp = os.path.join(DEV, "MANIFEST.sha256.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for rel in files:
            f.write(f"{sha(os.path.join(DEV, rel))}  {rel}\n")
    os.replace(tmp, os.path.join(DEV, "MANIFEST.sha256"))
    r = subprocess.run(["sha256sum", "-c", "MANIFEST.sha256"], cwd=DEV,
                       capture_output=True, text=True)
    ok = sum(1 for l in r.stdout.splitlines() if l.endswith(": OK"))
    bad = [l for l in r.stdout.splitlines() if not l.endswith(": OK")]
    print(f"[manifest] entries={len(files)} ok={ok} rc={r.returncode} bad={len(bad)}")
    if bad:
        print("\n".join(bad[:10]))
    open("/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev_MANIFEST_CHECK.txt", "w",
         encoding="utf-8").write(
        f"sha256sum -c MANIFEST.sha256 (cwd={DEV})\nentries={len(files)} ok={ok} rc={r.returncode}\n"
        + "\n".join(bad[:20]) + "\n")


if __name__ == "__main__":
    main()
