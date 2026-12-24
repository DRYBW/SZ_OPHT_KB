#!/usr/bin/env bash
# rebuild_link_registry_v1era.sh — P-3/P-1 rebuild under the v1-era retrieval switches
# (EYEKB_SCOPE_EXCLUDE="" + EYEKB_PREPRINT_DEDUP=0: the two defaults that moved on 2026-10-27 and
# are the measured cause of the v1 -> current drift). card t_05e9bfb0
set -u
export PATH="/usr/local/bin:/usr/bin:/bin:${PATH:-}"
export EYEKB_SCOPE_EXCLUDE=""
export EYEKB_PREPRINT_DEDUP=0
PY=/home/ubuntu/training-venv/bin/python
REPO=/home/ubuntu/EYEKB_REPO
OUT=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/post
SCR=$REPO/kb/link_registry/scripts
cd "$SCR" || exit 1

$PY build_link_registry.py    > "$OUT/build_11_registry_v1era.log" 2>&1; echo "registry_v1era rc=$?"
RES=$REPO/kb/link_registry/LINK_REGISTRY_v2.jsonl
sha256sum "$RES" > "$OUT/rebuild_v1era_pass1.sha"
$PY build_link_registry.py    > "$OUT/build_12_registry_v1era_again.log" 2>&1; echo "registry_v1era_again rc=$?"
sha256sum "$RES" > "$OUT/rebuild_v1era_pass2.sha"
$PY build_citation_appendix.py > "$OUT/build_13_appendix_v1era.log" 2>&1; echo "appendix rc=$?"
diff <(cut -d' ' -f1 "$OUT/rebuild_v1era_pass1.sha") <(cut -d' ' -f1 "$OUT/rebuild_v1era_pass2.sha") \
  && echo "STABLE: two registry passes byte-identical" || echo "UNSTABLE: registry changed between passes"
echo DONE
