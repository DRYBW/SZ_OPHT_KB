#!/bin/bash
# Runs INSIDE the clean container. No host tree, no host home, no Conda, no network.
set -euo pipefail

echo "PROOF python=$(python -V 2>&1)"
python - <<'PY'
import numpy, pandas, sys
print(f"PROOF versions python={sys.version.split()[0]} numpy={numpy.__version__} pandas={pandas.__version__}")
PY
echo "PROOF conda=$(command -v conda || echo ABSENT)"
echo "PROOF home_dirs=$(ls /home 2>/dev/null | tr '\n' ' ')"
echo "PROOF mnt_dirs=$(ls /mnt 2>/dev/null | tr '\n' ' ')"
echo "PROOF ubuntu_home=$([ -d /home/ubuntu ] && echo PRESENT || echo ABSENT)"
echo "PROOF switches=$(env | grep '^EYEKB_' | tr '\n' ' ' || true)"

mkdir -p /mnt/D/EyeKB
python /bundle/tools/install_shadow.py --bundle /bundle --target /mnt/D/EyeKB

echo "PROOF core_sha=$(sha256sum /mnt/D/EyeKB/mcp_server/eyekb_core.py | cut -d' ' -f1)"
echo "PROOF markers=$(ls /mnt/D/EyeKB/kb/markers/*.json | wc -l)"

mkdir -p /out/ON /out/OFF
cd /work
python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_ON --outdir /out/ON
EYEKB_ACT_OPTIC=0 python /mnt/D/EyeKB/plans/panel_ops_20261203/gate_run.py REPLAY_OFF --outdir /out/OFF

python /bundle/tools/verify.py --out /out --bundle /bundle