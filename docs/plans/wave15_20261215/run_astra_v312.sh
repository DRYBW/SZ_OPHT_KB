#!/usr/bin/env bash
# Send prereg v3.12 to gpt-6.3-astra with a bounded retry ring.
# Retries only on transport-shaped failures (124 timeout / 1 HTTP+transport); stops on local errors.
cd /home/ubuntu/EYEKB_REPO/docs/plans/wave15_20261215 || exit 9
rm -f astra_prereg_v312_review.md
: > astra_v312_attempts.log
for i in 1 2 3 4 5; do
  echo "=== attempt $i $(date +%H:%M:%S) ===" >> astra_v312_attempts.log
  timeout 1700 python3 ask_astra_prereg_v312.py astra_prereg_v312_review.md >> astra_v312_attempts.log 2>&1
  rc=$?
  echo "rc=$rc" >> astra_v312_attempts.log
  if [ -s astra_prereg_v312_review.md ]; then
    echo "ASTRA_V312_OK" >> astra_v312_attempts.log
    break
  fi
  if [ "$rc" -ne 124 ] && [ "$rc" -ne 1 ]; then
    echo "LOCAL_ERROR_NOT_TRANSPORT - stopping" >> astra_v312_attempts.log
    break
  fi
  sleep 180
done
echo "RING_DONE" >> astra_v312_attempts.log