#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-CL-SEMANTICS-R3 (t_10e03e68) · step 12
生成 CL_SEMANTICS_R3/ 的 MANIFEST.sha256（两空格 canonical 格式；排除自身与 __pycache__），
随后在本目录内跑 `sha256sum -c` 并把结果打印到 stdout（不写进目录，避免运行期件自毁清单）。

⚠ 清单必须是最后一步：本脚本在全部交付件写完之后再跑；重跑只改 MANIFEST 自身（被排除）。
"""
import hashlib
import os
import shutil
import subprocess

ROOT = "/mnt/D/EyeKB/plans/coord_20261223/CL_SEMANTICS_R3"
EXCLUDE_REL = {"MANIFEST.sha256"}
EXCLUDE_DIRS = {"__pycache__"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    files = []
    for root, dirs, fns in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for fn in fns:
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, ROOT)
            if rel in EXCLUDE_REL or rel.endswith(".pyc"):
                continue
            files.append(rel)
    files.sort()
    with open(f"{ROOT}/MANIFEST.sha256", "w", encoding="utf-8") as f:
        for rel in files:
            f.write(f"{sha(os.path.join(ROOT, rel))}  {rel}\n")   # 两空格（canonical）
    exe = shutil.which("sha256sum") or "/usr/bin/sha256sum"
    r = subprocess.run([exe, "-c", "MANIFEST.sha256"], cwd=ROOT, capture_output=True, text=True)
    ok = sum(1 for l in r.stdout.splitlines() if l.endswith(": OK"))
    bad = [l for l in r.stdout.splitlines() if not l.endswith(": OK")]
    print(f"[manifest] entries={len(files)} ok={ok} rc={r.returncode} bad={len(bad)}")
    if bad:
        print("\n".join(bad[:20]))
    print(f"[manifest] sha256(MANIFEST.sha256)={sha(ROOT + '/MANIFEST.sha256')}")
    raise SystemExit(0 if r.returncode == 0 and ok == len(files) else 1)


if __name__ == "__main__":
    main()
