#!/usr/bin/env bash
# Send BASELINE_DELTA_v1 (Wave 1.5-C) to gpt-6.3-astra with a bounded retry ring.
# Retries only on transport-shaped failures (124 timeout / 1 HTTP+transport); stops on local errors.
cd /home/ubuntu/EYEKB_REPO/docs/plans/wave15_20261215 || exit 9
rm -f astra_baseline_v1_review.md
: > astra_baseline_v1_attempts.log
for i in 1 2 3 4 5; do
  echo "=== attempt $i $(date +%H:%M:%S) ===" >> astra_baseline_v1_attempts.log
  timeout 1700 python3 ask_astra_baseline_v1.py astra_baseline_v1_review.md >> astra_baseline_v1_attempts.log 2>&1
  rc=$?
  echo "rc=$rc" >> astra_baseline_v1_attempts.log
  if [ -s astra_baseline_v1_review.md ]; then
    echo "ASTRA_BASELINE_V1_OK" >> astra_baseline_v1_attempts.log
    break
  fi
  if [ "$rc" -ne 124 ] && [ "$rc" -ne 1 ]; then
    echo "LOCAL_ERROR_NOT_TRANSPORT - stopping" >> astra_baseline_v1_attempts.log
    break
  fi
  sleep 180
done
echo "RING_DONE" >> astra_baseline_v1_attempts.log