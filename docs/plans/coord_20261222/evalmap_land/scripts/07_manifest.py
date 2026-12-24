#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R13 KB-EVALMAP-LAND · step 7: write MANIFEST.sha256 (must be the LAST write step).

Excludes (documented in the manifest header, per the exit-closeout discipline):
  · MANIFEST.sha256 itself (a file cannot contain its own hash)
  · checks/VALIDATION_REPORT.txt  — rewritten by 06_checks.py on every re-run (timestamped)
  · checks/POSTCHECK.sha256       — rewritten by 06_checks.py on every re-run
Everything else in this directory is hashed. Run `sha256sum -c MANIFEST.sha256` with cwd here.

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。
"""
import hashlib
import os
import sys

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(OUT, "MANIFEST.sha256")
EXCLUDE_REL = {
    "MANIFEST.sha256",
    "checks/VALIDATION_REPORT.txt",
    "checks/POSTCHECK.sha256",
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    entries = []
    for root, dirs, files in os.walk(OUT):
        dirs.sort()
        for fn in sorted(files):
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, OUT)
            if rel in EXCLUDE_REL:
                continue
            entries.append((rel, sha(p)))
    with open(MAN, "w", encoding="utf-8") as f:
        f.write("# R13 KB-EVALMAP-LAND · MANIFEST (cwd = evalmap_land/)\n")
        f.write("# 口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；严格档只作并列，不得用于承重或判阴性。\n")
        f.write("# excluded (runtime-rewritten or self): MANIFEST.sha256, checks/VALIDATION_REPORT.txt, checks/POSTCHECK.sha256\n")
        for rel, h in entries:
            f.write(f"{h}  {rel}\n")
    print(f"[manifest] {len(entries)} files hashed -> MANIFEST.sha256")


if __name__ == "__main__":
    main()
