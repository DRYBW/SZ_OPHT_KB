#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLAIM_BOUNDARY / 03_make_manifest.py
生成 MANIFEST.sha256（本目录全量产物的 sha256，仓根相对路径，给 sha256sum -c 用）。

纪律：
  - 排除自身 MANIFEST.sha256 与任何运行期件（logs/、work/、__pycache__/、*.log、*.tmp）。
  - 只哈希本目录下已写完的工件；本脚本自己不进清单。
  - 输出格式必须是 canonical「  」（两个空格）两列，否则 sha256sum -c 会 rc=1。
"""
import hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = "MANIFEST.sha256"
EXCL_DIRS = {"__pycache__", "logs", "work"}
EXCL_SUFFIX = (".log", ".tmp", ".pyc")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    rows = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = sorted(d for d in dn if d not in EXCL_DIRS)
        for f in sorted(fn):
            if f == MANIFEST or f.endswith(EXCL_SUFFIX):
                continue
            fp = os.path.join(dp, f)
            rel = os.path.relpath(fp, ROOT)
            rows.append((sha256(fp), rel, os.path.getsize(fp)))
    rows.sort(key=lambda r: r[1])
    with open(os.path.join(ROOT, MANIFEST), "w", encoding="utf-8", newline="\n") as fh:
        for h, rel, _ in rows:
            fh.write(f"{h}  {rel}\n")
    print(f"MANIFEST.sha256: {len(rows)} entries")
    for h, rel, sz in rows:
        print(f"  {h[:12]}  {sz:>8}  {rel}")


if __name__ == "__main__":
    main()
