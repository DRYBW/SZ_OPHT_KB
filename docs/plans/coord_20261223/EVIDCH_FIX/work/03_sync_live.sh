#!/usr/bin/env bash
# 03_sync_live.sh — sync the EVIDCH_FIX artefacts from the repo into the live tree
# (/mnt/D/EyeKB), keeping a byte-exact rollback point. card t_05e9bfb0.
set -u
export PATH="/usr/local/bin:/usr/bin:/bin:${PATH:-}"
REPO=/home/ubuntu/EYEKB_REPO
LIVE=/mnt/D/EyeKB
OUT=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX
RB=$OUT/rollback
mkdir -p "$RB/pre_live"

FILES="
kb/link_registry/LINK_REGISTRY_v2.jsonl
kb/link_registry/REGISTRY_SCOPE_EXCEPTIONS.json
kb/link_registry/README.md
kb/link_registry/scripts/build_link_registry.py
kb/link_registry/scripts/build_gene_paper_index.py
kb/link_registry/scripts/validate_linkage.py
kb/link_registry/scripts/build_citation_appendix.py
kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv
kb/link_registry/out/GENE_PAPER_INDEX_v1.json
kb/link_registry/out/ANNOTATION_EVIDENCE_APPENDIX_v1.md
kb/link_registry/out/ANNOTATION_EVIDENCE_APPENDIX_v1.tsv
kb/link_registry/out/ANNOTATION_EVIDENCE_SUMMARY_v1.md
kb/markers/markers_v9_dev_retina_README.md
mcp_server/eyekb_core.py
mcp_server/server.py
"

# --- 1. pre-images (only files that already exist on live) --------------------
: > "$RB/PRE_LIVE_SHA256.txt"
for f in $FILES; do
  if [ -f "$LIVE/$f" ]; then
    mkdir -p "$RB/pre_live/$(dirname "$f")"
    cp -p "$LIVE/$f" "$RB/pre_live/$f"
    sha256sum "$LIVE/$f" >> "$RB/PRE_LIVE_SHA256.txt"
  else
    echo "NEW (absent on live before this card): $f" >> "$RB/PRE_LIVE_NEW_FILES.txt"
  fi
done

# --- 2. copy -------------------------------------------------------------------
for f in $FILES; do
  mkdir -p "$LIVE/$(dirname "$f")"
  cp "$REPO/$f" "$LIVE/$f"
done

# --- 3. verify repo == live ----------------------------------------------------
: > "$OUT/post/LIVE_SHA_POST.txt"
fail=0
for f in $FILES; do
  a=$(sha256sum "$REPO/$f" | cut -d' ' -f1)
  b=$(sha256sum "$LIVE/$f" | cut -d' ' -f1)
  if [ "$a" != "$b" ]; then echo "MISMATCH $f repo=$a live=$b"; fail=1; fi
  printf '%s  %s\n' "$b" "$f" >> "$OUT/post/LIVE_SHA_POST.txt"
done
echo "sync_verify_fail=$fail"
