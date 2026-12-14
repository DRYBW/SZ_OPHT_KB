#!/bin/bash
# Phase 2 of 2, runs INSIDE a fresh container that never runs a gate.
# It sees the recorded answers (read-only) and the phase-1 output (read-only), and writes only its
# own verdict. Nothing here can influence what phase 1 computed.
#
# Two independent programs run, in this order:
#   1. recount_totals.py  — recomputes every declared total from the rows, imports nothing from the
#                           verifier, so "the number and its judge" are not the same code
#   2. verify.py          — structure, byte equality, row equality, cross-configuration on both axes,
#                           comparator self-test
# Either failing fails the phase.
set -euo pipefail

echo "PROOF phase=2_verify_only"
echo "PROOF python=$(python -V 2>&1)"
echo "PROOF conda=$(command -v conda || echo ABSENT)"
echo "PROOF ubuntu_home=$([ -d /home/ubuntu ] && echo PRESENT || echo ABSENT)"
echo "PROOF this_container_runs_no_gate=$([ -e /mnt/D/EyeKB ] && echo tree_present || echo tree_absent)"

echo "--- independent total recount ---"
set +e
python /bundle/tools/recount_totals.py --out /out --bundle /bundle --json /verify/TOTALS_RECOMPUTED.json
rc_recount=$?
echo "PROOF recount_exit=$rc_recount"

echo "--- verifier ---"
python /bundle/tools/verify.py --out /out --bundle /bundle --json /verify/VERIFY.json
rc=$?
echo "PROOF verify_exit=$rc"

if [ "$rc_recount" -ne 0 ] || [ "$rc" -ne 0 ]; then exit 1; fi
exit 0