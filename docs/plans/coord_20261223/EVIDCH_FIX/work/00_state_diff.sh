#!/usr/bin/env bash
# 00_state_diff.sh — record repo (EYEKB_REPO) vs live (/mnt/D/EyeKB) differences for the two
# surfaces this card may touch: kb/link_registry/ and mcp_server/.
# Read-only. Output -> pre/repo_vs_live_diff.txt
set -u
REPO=/home/ubuntu/EYEKB_REPO
LIVE=/mnt/D/EyeKB
OUT=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/pre/repo_vs_live_diff.txt
{
  echo "# repo vs live diff — $(date -Is)"
  echo "## repo HEAD: $(git -C $REPO rev-parse HEAD) $(git -C $REPO log -1 --format=%s)"
  echo
  echo "== kb/link_registry =="
  diff -rq "$REPO/kb/link_registry" "$LIVE/kb/link_registry" 2>&1 | grep -v __pycache__
  echo
  echo "== mcp_server =="
  diff -rq "$REPO/mcp_server" "$LIVE/mcp_server" 2>&1 | grep -v -e __pycache__ -e '\.bak'
  echo
  echo "== sha256 of the files that differ (both sides) =="
  for f in kb/link_registry/LINK_REGISTRY_v1.jsonl kb/link_registry/README.md \
           kb/link_registry/scripts/build_link_registry.py kb/link_registry/scripts/build_citation_appendix.py \
           kb/link_registry/scripts/build_gene_paper_index.py kb/link_registry/scripts/validate_linkage.py \
           kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv kb/link_registry/out/GENE_PAPER_INDEX_v1.json \
           mcp_server/eyekb_core.py mcp_server/server.py; do
    a=$(sha256sum "$REPO/$f" 2>/dev/null | cut -d' ' -f1)
    b=$(sha256sum "$LIVE/$f" 2>/dev/null | cut -d' ' -f1)
    printf '%-60s repo=%s live=%s %s\n' "$f" "${a:0:16}" "${b:0:16}" "$([ "$a" = "$b" ] && echo SAME || echo DIFF)"
  done
  echo
  echo "== row counts =="
  echo "repo registry lines: $(wc -l < $REPO/kb/link_registry/LINK_REGISTRY_v1.jsonl)"
  echo "live registry lines: $(wc -l < $LIVE/kb/link_registry/LINK_REGISTRY_v1.jsonl)"
  echo
  echo "== pointer default corpus (role: default) =="
  grep -n 'role: default' "$REPO/kb/literature_db/EYEKB_DB_POINTER.yaml" | sed 's/^/repo: /'
  grep -n 'role: default' "$LIVE/kb/literature_db/EYEKB_DB_POINTER.yaml" | sed 's/^/live: /'
} > "$OUT" 2>&1
echo "wrote $OUT"
