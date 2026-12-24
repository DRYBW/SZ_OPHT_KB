#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
KB_RULING_Q1Q3 / 03_make_manifest.py
生成 MANIFEST.sha256（sha256sum -c 可验，cwd 必须为本目录）。
排除：MANIFEST.sha256 自身（文件不可能含自身哈希）。
本脚本幂等：每次重建覆盖写。
"""
import hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "MANIFEST.sha256")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    files = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "__pycache__")]
        for f in sorted(fn):
            fp = os.path.join(dp, f)
            rel = os.path.relpath(fp, ROOT)
            if rel == "MANIFEST.sha256":
                continue
            files.append(rel)
    files.sort()
    lines = ["%s  %s" % (sha(os.path.join(ROOT, r)), r) for r in files]
    open(OUT, "wb").write(("\n".join(lines) + "\n").encode("utf-8"))
    print("MANIFEST.sha256 written, %d entries" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
