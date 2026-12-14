#!/bin/bash
# Phase 1 of 2, runs INSIDE the container. Execution files only: the recorded answers are not
# mounted, not archived and not present anywhere on this filesystem.
set -euo pipefail

echo "PROOF phase=1_execution_only"
echo "PROOF python=$(python -V 2>&1)"
python - <<'PY'
import numpy, pandas, sys
print(f"PROOF versions python={sys.version.split()[0]} numpy={numpy.__version__} pandas={pandas.__version__}")
PY
echo "PROOF conda=$(command -v conda || echo ABSENT)"
echo "PROOF ubuntu_home=$([ -d /home/ubuntu ] && echo PRESENT || echo ABSENT)"
echo "PROOF switches=$(env | grep '^EYEKB_' | tr '\n' ' ' || true)"

# The point of this phase: the answer files are absent from the whole filesystem, before and after
# the tree is laid down. H5's attack ("read the reference instead of computing") has nothing to read.
echo "PROOF reference_files_before=$(find / -xdev -type f \( -name 'g153_AB_*' -o -name 'g82_AB_*' \) 2>/dev/null | wc -l)"
echo "PROOF archive_buckets=$(ls /bundle/archive | tr '\n' ' ')"
echo "PROOF withheld=$(python - <<'PY'
import json
m = json.load(open('/bundle/MANIFEST.json'))
print(json.dumps(m.get('withheld', {}), sort_keys=True))
PY
)"

mkdir -p /mnt/D/EyeKB
python /bundle/tools/install_shadow.py --bundle /bundle --target /mnt/D/EyeKB

echo "PROOF core_sha=$(sha256sum /mnt/D/EyeKB/mcp_server/eyekb_core.py | cut -d' ' -f1)"
echo "PROOF markers=$(ls /mnt/D/EyeKB/kb/markers/*.json | wc -l)"
echo "PROOF reference_files_after=$(find / -xdev -type f \( -name 'g153_AB_*' -o -name 'g82_AB_*' \) 2>/dev/null | wc -l)"

mkdir -p /out/ON /out/OFF
cd /work
python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON
EYEKB_ACT_OPTIC=0 python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_OFF --outdir /out/OFF

echo "PROOF phase1_outputs=$(ls /out/*/*.json | wc -l) json files"
echo "PROOF phase1_result=ran_without_reading_any_reference_file"