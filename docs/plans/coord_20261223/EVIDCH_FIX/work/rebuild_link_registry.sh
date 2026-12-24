#!/usr/bin/env bash
# rebuild_link_registry.sh — P-3/P-1 rebuild to a fixed point (card t_05e9bfb0)
# Order (README: the three builders consume each other):
#   index(A: genes from v1) -> registry(B) -> index(C: genes from v1∪v2) -> registry(D)
#   -> index(E) -> registry(F)   ; B/D/F and C/E are compared for byte stability
set -u
export PATH="/usr/local/bin:/usr/bin:/bin:${PATH:-}"
PY=/home/ubuntu/training-venv/bin/python
REPO=/home/ubuntu/EYEKB_REPO
OUT=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/post
SCR=$REPO/kb/link_registry/scripts
STABLE=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/post/rebuild_sha.tsv

cd "$SCR" || exit 1
: > "$STABLE"
rec () {  # rec <tag>
  printf '%s\t%s\t%s\n' "$1" "$(sha256sum "$REPO/kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv" | cut -d' ' -f1)" \
      "$(sha256sum "$REPO/kb/link_registry/LINK_REGISTRY_v2.jsonl" 2>/dev/null | cut -d' ' -f1)" >> "$STABLE"
}

$PY build_gene_paper_index.py > "$OUT/build_01_index_A.log" 2>&1; echo "index_A rc=$?"; rec idxA
$PY build_link_registry.py    > "$OUT/build_02_registry_B.log" 2>&1; echo "registry_B rc=$?"; rec regB
$PY build_gene_paper_index.py > "$OUT/build_03_index_C.log" 2>&1; echo "index_C rc=$?"; rec idxC
$PY build_link_registry.py    > "$OUT/build_04_registry_D.log" 2>&1; echo "registry_D rc=$?"; rec regD
$PY build_gene_paper_index.py > "$OUT/build_05_index_E.log" 2>&1; echo "index_E rc=$?"; rec idxE
$PY build_link_registry.py    > "$OUT/build_06_registry_F.log" 2>&1; echo "registry_F rc=$?"; rec regF
$PY build_citation_appendix.py > "$OUT/build_07_appendix.log" 2>&1; echo "appendix rc=$?"
echo "DONE"
cat "$STABLE"
