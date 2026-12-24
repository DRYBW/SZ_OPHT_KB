#!/bin/bash
# P0-4 A4 download — single-stream, serial, rate-limited, resumable (RUNBOOK §2.1)
OUT=/mnt/D/EyeKB/plans/p0_4_external_run/01_download/A4
BASE=https://ftp.ncbi.nlm.nih.gov/geo/series/GSE299nnn/GSE299152/suppl
LOG=$OUT/DOWNLOAD.log
for f in GSE299152_Donor2046_filtered_feature_bc_matrix.h5 \
         GSE299152_Donor2206_filtered_feature_bc_matrix.h5 \
         GSE299152_Donor3748_filtered_feature_bc_matrix.h5 \
         GSE299152_hCornea.joint.paper.clean.rds ; do
  for attempt in 1 2 3 4 5; do
    /usr/bin/curl -sS -L --fail --retry 5 --retry-delay 30 -C - --limit-rate 2M \
         -o "$OUT/$f" "$BASE/$f"
    rc=$?
    if [ $rc -eq 0 ]; then echo "OK $f attempt=$attempt $(date -Is)" >> "$LOG"; break; fi
    if [ $rc -eq 33 ]; then echo "OK416 $f (already complete) $(date -Is)" >> "$LOG"; break; fi
    echo "FAIL $f attempt=$attempt rc=$rc $(date -Is)" >> "$LOG"
    /bin/sleep 20
  done
  /bin/sleep 5
done
echo "DOWNLOAD_LOOP_DONE $(date -Is)" >> "$LOG"
