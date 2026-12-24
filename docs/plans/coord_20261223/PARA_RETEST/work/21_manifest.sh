#!/bin/bash
# Build MANIFEST.sha256 over all deliverables in PARA_RETEST (exclude the manifest itself and pycache).
set -euo pipefail
cd /mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST
find . -type f ! -name MANIFEST.sha256 ! -path '*/__pycache__/*' ! -name '*.pyc' -printf '%P\n' \
  | LC_ALL=C sort | xargs -d '\n' sha256sum > MANIFEST.sha256
n=$(wc -l < MANIFEST.sha256)
echo "manifest entries: $n"
sha256sum -c MANIFEST.sha256 > /tmp/paratest_manifest_check.txt 2>&1
echo "verify rc=$?  ok=$(grep -c ': OK' /tmp/paratest_manifest_check.txt) failed=$(grep -vc ': OK' /tmp/paratest_manifest_check.txt || true)"
grep -v ': OK' /tmp/paratest_manifest_check.txt | head -5 || true
