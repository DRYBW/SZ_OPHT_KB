#!/bin/bash
# Two-phase acceptance run: the gates never coexist with the recorded answers.
#
#   phase 1  container A   exec-only bundle, --network none   installs tree, runs two gate
#                            invocations (4 configurations), writes /out
#   phase 2  container B   full bundle + /out, both read-only, --network none   verifies only
#
# Between the phases the host only copies bytes; it never edits an output.
#
# Usage: phase_separation_run.sh [--out DIR]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DIST="$HERE/dist"
OUT="${2:-$HERE/phases_out}"
VERIFY_OUT="$OUT/VERIFY"
EXEC_DIR="$DIST/EYEKB_REPLAY_EXEC_v1"
FULL_DIR="$DIST/EYEKB_REPLAY_BUNDLE_v1"
IMAGE="${EYEKB_REPLAY_IMAGE:-eyekb-replay:1}"

[ -d "$EXEC_DIR" ] || { echo "exec bundle missing: run make_exec_bundle.py"; exit 1; }
[ -d "$FULL_DIR" ] || { echo "full bundle missing: run make_bundle.py"; exit 1; }
docker image inspect "$IMAGE" >/dev/null 2>&1 || \
  docker load -i "$DIST/EYEKB_REPLAY_RUNTIME_v1.tar.gz" >/dev/null
IMGID=$(docker inspect --format '{{.Id}}' "$IMAGE")
echo "PROOF image=$IMAGE id=$IMGID"
echo "PROOF run_flags=--network_none,bundle_readonly,out_only_writable"

rm -rf "$OUT"; mkdir -p "$OUT/run" "$VERIFY_OUT"

echo "=== PHASE 1: execution-only package, no reference files present ==="
docker run --rm --network none \
  --mount "type=bind,src=$EXEC_DIR,dst=/bundle,readonly" \
  --mount "type=bind,src=$OUT/run,dst=/out" \
  --workdir /work \
  "$IMAGE" bash /bundle/tools/run_phase1.sh 2>&1 | tee "$OUT/RUN_LOG_PHASE1.txt"

echo
echo "=== PHASE 2: fresh container, verifier only, no gate run ==="
docker run --rm --network none \
  --mount "type=bind,src=$FULL_DIR,dst=/bundle,readonly" \
  --mount "type=bind,src=$OUT/run,dst=/out,readonly" \
  --mount "type=bind,src=$VERIFY_OUT,dst=/verify" \
  "$IMAGE" bash /bundle/tools/run_phase2.sh 2>&1 | tee "$OUT/RUN_LOG_PHASE2.txt"

echo
echo "PROOF phase1_reference_files_before=$(grep -o 'reference_files_before=[0-9]*' "$OUT/RUN_LOG_PHASE1.txt" | cut -d= -f2)"
echo "PROOF phase1_reference_files_after_install=$(grep -o 'reference_files_after_install=[0-9]*' "$OUT/RUN_LOG_PHASE1.txt" | cut -d= -f2)"
echo "PROOF phase1_freshness=$(grep -o 'phase1_outputs_on=.*' "$OUT/RUN_LOG_PHASE1.txt")"
echo "PROOF phase2_recount=$(grep -o 'files checked [0-9]*  failures .*' "$OUT/RUN_LOG_PHASE2.txt" | head -1)"
echo "PROOF exec_withheld=$(python3 -c 'import json;print(json.load(open("'"$DIST"'/EXEC_CONTENTS.json"))["withheld"])')"
echo "PROOF verify_json=$VERIFY_OUT/VERIFY.json"
python3 - "$VERIFY_OUT/VERIFY.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
print("PROOF verify_failures=", r["failures"])
for ck, e in r["configs"].items():
    print(f"  {ck}: byte={all(e['byte_identical'].values())} diffs153={len(e['diffs']['g153'])} "
          f"diffs82={len(e['diffs']['g82'])} pass={e['pass']}")
PY