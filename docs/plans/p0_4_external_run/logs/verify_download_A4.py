#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S04：A4 下载件校验 + DOWNLOAD_RECORD.tsv（RUNBOOK §2.3）

bytes_expected 取预注册 work/PREREG_NUMBERS_P0_4.tsv 的 [A23]（GEO 元数据四舍五入，以字节为准并登记）。
"""
import hashlib
import os
import subprocess
import time

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
D = os.path.join(RUN, "01_download/A4")
BASE = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE299nnn/GSE299152/suppl"
FILES = [
    ("GSE299152_Donor2046_filtered_feature_bc_matrix.h5", "23M"),
    ("GSE299152_Donor2206_filtered_feature_bc_matrix.h5", "43M"),
    ("GSE299152_Donor3748_filtered_feature_bc_matrix.h5", "38M"),
    ("GSE299152_hCornea.joint.paper.clean.rds", "416M"),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


log = open(os.path.join(D, "DOWNLOAD.log")).read()
rows = []
sha_lines, byte_lines = [], []
for fn, exp in FILES:
    p = os.path.join(D, fn)
    b = os.path.getsize(p)
    s = sha(p)
    nfail = log.count(f"FAIL {fn}")
    ok_e = [l for l in log.splitlines() if l.startswith(f"OK {fn}")]
    dl_at = ok_e[-1].split()[-1] if ok_e else ""
    rows.append(dict(candidate="A4", file=fn, url=f"{BASE}/{fn}", bytes_expected=exp,
                     bytes_expected_mib=round(int(exp.rstrip("M")) * 1024 * 1024 / 1e6, 1),
                     bytes_actual=b, sha256=s,
                     curl_exit=("0" if ok_e else "?"), curl_retries=nfail,
                     downloaded_at=dl_at,
                     note=f"GEO metadata rounded ({exp}); actual bytes authoritative; retries due to rc=56 (recv failure), resumed with -C -"))
    sha_lines.append(f"{s}  {fn}")
    byte_lines.append(f"{b}  {fn}")

open(os.path.join(D, "SHA256SUMS.local"), "w").write("\n".join(sha_lines) + "\n")
open(os.path.join(D, "BYTES.local"), "w").write("\n".join(byte_lines) + "\n")
cols = ["candidate", "file", "url", "bytes_expected", "bytes_expected_mib", "bytes_actual",
        "sha256", "curl_exit", "curl_retries", "downloaded_at", "note"]
with open(os.path.join(RUN, "01_download/DOWNLOAD_RECORD.tsv"), "w") as f:
    f.write("\t".join(cols) + "\n")
    for r in rows:
        f.write("\t".join(str(r[c]) for c in cols) + "\n")
for r in rows:
    print(r["file"], r["bytes_actual"], r["sha256"][:16], r["curl_exit"], r["curl_retries"])
print("wrote DOWNLOAD_RECORD.tsv")
