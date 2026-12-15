#!/usr/bin/env bash
# Send the three Wave 2-A materials to gpt-6.3-astra. Retries only on transport failures.
# rc 2 = local error, or any traceback in the log -> stop the ring immediately.
cd /home/ubuntu/EYEKB_REPO/docs/plans/wave15_20261215 || exit 9
rm -f astra_wave2a_v2_review.md
: > astra_wave2a_v2_attempts.log
for i in 1 2 3 4 5; do
  echo "=== attempt $i $(date +%H:%M:%S) ===" >> astra_wave2a_v2_attempts.log
  timeout 1700 python3 ask_astra_wave2a_v2.py astra_wave2a_v2_review.md >> astra_wave2a_v2_attempts.log 2>&1
  rc=$?
  echo "rc=$rc" >> astra_wave2a_v2_attempts.log
  if [ -s astra_wave2a_v2_review.md ]; then echo "ASTRA_WAVE2A_V2_OK" >> astra_wave2a_v2_attempts.log; break; fi
  if [ "$rc" -eq 2 ] || grep -q "Traceback" astra_wave2a_v2_attempts.log; then
    echo "LOCAL_ERROR_NOT_TRANSPORT - stopping" >> astra_wave2a_v2_attempts.log; break; fi
  if [ "$rc" -ne 124 ] && [ "$rc" -ne 1 ]; then
    echo "UNEXPECTED_RC_${rc} - stopping" >> astra_wave2a_v2_attempts.log; break; fi
  sleep 180
done
echo "RING_DONE" >> astra_wave2a_v2_attempts.log
