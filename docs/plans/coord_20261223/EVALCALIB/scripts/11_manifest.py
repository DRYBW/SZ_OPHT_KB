#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build MANIFEST.sha256 for EVALCALIB (excludes itself and logs/ runtime stdout)."""
import hashlib
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {"logs", "__pycache__"}
EXCLUDE_FILES = {"MANIFEST.sha256"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    rows = []
    for root, dirs, files in os.walk(HERE):
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)
        for fn in sorted(files):
            if root == HERE and fn in EXCLUDE_FILES:
                continue
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, HERE)
            rows.append((sha(p), rel))
    rows.sort(key=lambda x: x[1])
    with open(os.path.join(HERE, "MANIFEST.sha256"), "w", encoding="utf-8") as f:
        for h, rel in rows:
            f.write(f"{h}  {rel}\n")
    print("manifest rows:", len(rows))


if __name__ == "__main__":
    main()
