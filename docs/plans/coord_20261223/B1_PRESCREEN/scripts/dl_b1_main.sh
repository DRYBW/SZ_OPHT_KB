#!/bin/bash
# B1 main-volume conditional download (t_17b480bd)
# single stream, --limit-rate 2M, resume with -C -, serial, no parallel.
# All binaries invoked by absolute path (background/systemd PATH may be stripped).
URL="https://datasets.cellxgene.cziscience.com/4fdc4108-e945-4b49-bcc9-c31b669cc748.h5ad"
OUT="/mnt/D/EyeKB/plans/p0_4_external_run/01_download/B1/97fc8fab-39b6-4a99-b1e2-2c9bf260cc96.h5ad"
LOG="/mnt/D/EyeKB/plans/coord_20261223/B1_PRESCREEN/01_download/download.log"
EXPECT=2472259098
T0=$(/usr/bin/date +%s)
echo "$(/usr/bin/date -Iseconds) BEGIN expect=$EXPECT url=$URL out=$OUT" >> "$LOG"
i=0
while [ "$i" -lt 20 ]; do
  i=$((i+1))
  sz=$(/usr/bin/stat -c %s "$OUT" 2>/dev/null || echo 0)
  if [ "$sz" -eq "$EXPECT" ]; then
    echo "$(/usr/bin/date -Iseconds) ALREADY_COMPLETE bytes=$sz" >> "$LOG"
    break
  fi
  echo "$(/usr/bin/date -Iseconds) attempt=$i start_bytes=$sz" >> "$LOG"
  /usr/bin/curl -sS -L -C - --limit-rate 2M --connect-timeout 30 --max-time 5400 -o "$OUT" "$URL" >> "$LOG" 2>&1
  rc=$?
  sz2=$(/usr/bin/stat -c %s "$OUT" 2>/dev/null || echo 0)
  echo "$(/usr/bin/date -Iseconds) attempt=$i curl_rc=$rc bytes=$sz2" >> "$LOG"
  if [ "$sz2" -eq "$EXPECT" ]; then break; fi
  /usr/bin/sleep 10
done
T1=$(/usr/bin/date +%s)
FINAL=$(/usr/bin/stat -c %s "$OUT" 2>/dev/null || echo 0)
echo "$(/usr/bin/date -Iseconds) END bytes=$FINAL expect=$EXPECT elapsed_s=$((T1-T0)) equal=$([ "$FINAL" -eq "$EXPECT" ] && echo yes || echo no)" >> "$LOG"
