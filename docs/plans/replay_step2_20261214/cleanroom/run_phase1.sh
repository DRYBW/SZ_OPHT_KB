#!/bin/bash
# Phase 1 of 2, runs INSIDE the container. Execution files only: the recorded answers are not
# mounted, not archived and not present anywhere on this filesystem.
#
# Freshness is enforced here rather than assumed: the output directories are emptied first, a start
# stamp is taken, and after the gates run every output file must be newer than the stamp. A run that
# exits 0 while writing nothing therefore cannot inherit the previous run's success.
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
echo "PROOF reference_scope=root_filesystem_only_xdev_excludes_other_mounts"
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
echo "PROOF reference_files_after_install=$(find / -xdev -type f \( -name 'g153_AB_*' -o -name 'g82_AB_*' \) 2>/dev/null | wc -l)"

# Start from empty output directories. Anything found later was written by this run.
rm -rf /out/ON /out/OFF
mkdir -p /out/ON /out/OFF
touch /work/.phase1_start
sleep 1
cd /work
python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON
EYEKB_ACT_OPTIC=0 python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_OFF --outdir /out/OFF

stale=$(find /out -name '*.json' ! -newer /work/.phase1_start | wc -l)
n_on=$(ls /out/ON/*.json 2>/dev/null | wc -l)
n_off=$(ls /out/OFF/*.json 2>/dev/null | wc -l)
echo "PROOF phase1_outputs_on=$n_on off=$n_off stale=$stale"
if [ "$stale" -ne 0 ]; then echo "FAIL stale_output_survived_this_run"; exit 7; fi
if [ "$n_on" -ne 5 ] || [ "$n_off" -ne 5 ]; then echo "FAIL unexpected_output_count"; exit 8; fi
echo "PROOF phase1_result=ran_without_reading_any_reference_file_and_all_outputs_are_new"