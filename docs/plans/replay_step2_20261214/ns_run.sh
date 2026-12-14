#!/bin/bash
# Run one gate configuration against the frozen shadow, inside a private mount namespace.
#
#     sudo unshare -m bash ns_run.sh <shadow> <tag> <outdir>
#
# The shadow is bind-mounted over /mnt/D/EyeKB read-only. Because the mount is private to this
# process, the live mirror is untouched and invisible; the harness scripts keep their hardcoded
# /mnt/D/EyeKB literals unedited, which is the point -- the replay runs the frozen harness bytes.
set -euo pipefail
SHADOW=$1
TAG=$2
OUTDIR=$3

# Pinned by FREEZE_MANIFEST_20261214.json -> environment.executable (the interpreter that produced
# the recorded numbers). Do not let PATH decide this: the interactive shell today is 3.14.4.
PY=/home/ubuntu/.conda/envs/pipeline_env/bin/python

mount --bind "$SHADOW" /mnt/D/EyeKB
mount -o remount,ro,bind /mnt/D/EyeKB

echo "PROOF core_sha=$(sha256sum /mnt/D/EyeKB/mcp_server/eyekb_core.py | cut -d' ' -f1)"
echo "PROOF core_modules=$(ls /mnt/D/EyeKB/mcp_server | tr '\n' ' ')"
echo "PROOF live_only_dir=$([ -d /mnt/D/EyeKB/plans/optic_v12_ab_20261214 ] && echo PRESENT || echo ABSENT)"
echo "PROOF literature_db=$([ -e /mnt/D/EyeKB/kb/literature_db ] && echo PRESENT || echo ABSENT)"
echo "PROOF markers=$(ls /mnt/D/EyeKB/kb/markers/*.json | wc -l)"
echo "PROOF python=$($PY -V 2>&1) exe=$PY"
echo "PROOF numpy=$($PY -c 'import numpy;print(numpy.__version__)')"
echo "PROOF switches=$(env | grep '^EYEKB_' | sort | tr '\n' ' ')"

mkdir -p "$OUTDIR"
cd /tmp
$PY /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py "$TAG" --outdir "$OUTDIR"