#!/bin/bash
# Phase 2 of 2, runs INSIDE a fresh container that never runs a gate.
# It sees the recorded answers (read-only) and the phase-1 output (read-only), and writes only its
# own verdict. Nothing here can influence what phase 1 computed.
set -euo pipefail

echo "PROOF phase=2_verify_only"
echo "PROOF python=$(python -V 2>&1)"
echo "PROOF conda=$(command -v conda || echo ABSENT)"
echo "PROOF ubuntu_home=$([ -d /home/ubuntu ] && echo PRESENT || echo ABSENT)"
echo "PROOF tree_installed=$([ -d /mnt/D/EyeKB ] && echo PRESENT || echo ABSENT)_this_container_runs_no_gate"

python /bundle/tools/verify.py --out /out --bundle /bundle --json /verify/VERIFY.json
rc=$?
echo "PROOF verify_exit=$rc"
exit $rc