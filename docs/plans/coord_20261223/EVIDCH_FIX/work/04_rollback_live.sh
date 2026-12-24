#!/usr/bin/env bash
# 04_rollback_live.sh — restore the live tree to the pre-sync state (card t_05e9bfb0).
# Only run if a gate fails after the sync. Restores the 12 pre-existing files from pre_live/ and
# removes the 3 files this card created (if they did not exist before).
set -u
export PATH="/usr/local/bin:/usr/bin:/bin:${PATH:-}"
LIVE=/mnt/D/EyeKB
OUT=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX
RB=$OUT/rollback

while read -r line; do
  f=${line#NEW (absent on live before this card): }
  [ -n "$f" ] && rm -f "$LIVE/$f" && echo "removed new file: $f"
done < "$RB/PRE_LIVE_NEW_FILES.txt" 2>/dev/null

cd "$RB/pre_live" || exit 1
find . -type f | while read -r f; do
  cp -p "$f" "$LIVE/${f#./}" && echo "restored ${f#./}"
done

echo "== verify against PRE_LIVE_SHA256 =="
(cd "$LIVE" && sha256sum -c "$RB/PRE_LIVE_SHA256.txt" 2>&1 | sed 's/^/  /') || true
