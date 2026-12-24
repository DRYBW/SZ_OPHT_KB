#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MANIFEST.sha256（canonical 两空格格式；覆盖交付件，排除大二进制中间件与自身）

排除并注明理由：
  - 01_download/A4/*.h5|*.rds  : 原始下载件（sha256 已在 01_download/DOWNLOAD_RECORD.tsv + SHA256SUMS.local）
  - 02_audit/A4_*.h5ad         : 由 h5 派生的全特征 h5ad（中间件，audit 用）
  - 06_tree/*/work/query.h5ad  : 树引擎 work 中间件
  - 05_kb/A4_run2/stage_a/processed.h5ad : 与 run1 逐字节相同（确定性证据，sha 已在 RUN_MANIFEST）
  - MANIFEST.sha256            : 自身（文件不可能含自身哈希）
"""
import hashlib
import os

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
EXCLUDE_PREFIX = [
    "01_download/A4/",
    "02_audit/A4_GSE299152_",
    "06_tree/A4_CN-v2/work/query.h5ad",
    "06_tree/A4_CN-v3/work/query.h5ad",
    "05_kb/A4_run2/stage_a/processed.h5ad",
    "MANIFEST.sha256",
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


rows = []
for root, dirs, files in os.walk(RUN):
    for fn in files:
        ap = os.path.join(root, fn)
        rel = os.path.relpath(ap, RUN)
        if any(rel == e or rel.startswith(e) for e in EXCLUDE_PREFIX):
            continue
        rows.append((rel, sha(ap)))
rows.sort()
op = os.path.join(RUN, "MANIFEST.sha256")
with open(op, "w") as f:
    f.write("# P0-4 A4 RUN manifest — canonical sha256sum format; excluded: 01_download/A4/* (see DOWNLOAD_RECORD.tsv), "
            "02_audit/A4_GSE299152_*.h5ad, 06_tree/*/work/query.h5ad, 05_kb/A4_run2/stage_a/processed.h5ad (== run1), MANIFEST.sha256 (self)\n")
    for rel, s in rows:
        f.write(f"{s}  {rel}\n")
print("wrote", op, "n_files=", len(rows))
