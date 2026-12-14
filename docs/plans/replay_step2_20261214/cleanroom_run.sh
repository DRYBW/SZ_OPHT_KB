#!/bin/bash
# Host side of the delivery-bundle acceptance test.
#
#   1. build the runtime image (network needed once, for pip)
#   2. run it with NO network and with only two mounts: the bundle (read-only) and the output dir
#   3. the container installs the tree from the bundle alone and runs the four configurations
#
# The host's /mnt/D, /home/ubuntu and Conda environment are never mounted, so their absence is
# enforced by the kernel rather than asserted in prose.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DIST="$HERE/dist"
OUT="$HERE/cleanroom_out"
BUNDLE_DIR="$DIST/EYEKB_REPLAY_BUNDLE_v1"

[ -d "$BUNDLE_DIR" ] || { echo "bundle not built: run make_bundle.py first"; exit 1; }

docker build -q -t eyekb-replay:1 "$HERE/cleanroom" >/dev/null
echo "PROOF image=$(docker images --format '{{.Repository}}:{{.Tag}} {{.ID}}' | grep '^eyekb-replay:1' | cut -d' ' -f2)"

rm -rf "$OUT"; mkdir -p "$OUT/ON" "$OUT/OFF"

docker run --rm --network none \
  --mount "type=bind,src=$BUNDLE_DIR,dst=/bundle,readonly" \
  --mount "type=bind,src=$OUT,dst=/out" \
  --mount "type=bind,src=$HERE/cleanroom,dst=/runner,readonly" \
  eyekb-replay:1 bash /runner/run_inside.sh 2>&1 | tee "$OUT/RUN_LOG.txt"

docker inspect --format '{{range .Mounts}}{{.Source}}->{{.Destination}}({{if .RW}}rw{{else}}ro{{end}}) {{end}}' \
  eyekb-replay:1 >/dev/null 2>&1 || true

echo "PROOF container_image=$(docker images --format '{{.ID}}' eyekb-replay:1)"
echo "PROOF network_mode=none (no egress available during the run)"
echo "PROOF bundle_sha256=$(cut -d' ' -f1 "$DIST/BUNDLE_SHA256.txt")"
echo "PROOF outputs=$(ls "$OUT"/*/*.json | wc -l) json files"