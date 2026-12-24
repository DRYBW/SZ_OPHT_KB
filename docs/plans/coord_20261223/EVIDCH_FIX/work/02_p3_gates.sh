#!/usr/bin/env bash
# 02_p3_gates.sh — P-3 gate runs + the mandatory reverse test (card t_05e9bfb0).
#   A. gate on the shipped v2 registry                      -> expect rc=0 (PASS)
#   B. gate on an unmodified copy of v2                     -> expect rc=0 (PASS)
#   C. gate on a copy with ONE required row removed          -> expect rc=1 and C01 MISSING_ENTRY
#   D. gate run with an explicit corpus (v3.1, the live default) -> re-resolve rate there too
set -u
export PATH="/usr/local/bin:/usr/bin:/bin:${PATH:-}"
PY=/home/ubuntu/training-venv/bin/python
REPO=/home/ubuntu/EYEKB_REPO
G=$REPO/kb/link_registry/scripts/validate_linkage.py
OUT=/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/post
TMP=/tmp/evidch_p3_$$
mkdir -p "$TMP"

echo "== A. shipped v2 =="
$PY "$G" --json "$OUT/LINKAGE_GATE_A_shipped.json"; echo "rc=$?" | tee "$OUT/p3_gate_A.rc"

echo "== B. unmodified copy =="
cp "$REPO/kb/link_registry/LINK_REGISTRY_v2.jsonl" "$TMP/copy_unmodified.jsonl"
$PY "$G" --registry "$TMP/copy_unmodified.jsonl" --json "$OUT/LINKAGE_GATE_B_copy.json"; echo "rc=$?" | tee "$OUT/p3_gate_B.rc"

echo "== C. reverse test: remove one row that must exist (retina_dev::RPC_late) =="
$PY - "$REPO/kb/link_registry/LINK_REGISTRY_v2.jsonl" "$TMP/copy_minus_one.jsonl" <<'EOF'
import json, sys
src, dst = sys.argv[1], sys.argv[2]
rows = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
keep = [r for r in rows if r.get("entry_id") != "retina_dev::RPC_late"]
assert len(keep) == len(rows) - 1, (len(rows), len(keep))
with open(dst, "w", encoding="utf-8") as fh:
    for r in keep:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")
print("removed 1 row: retina_dev::RPC_late, rows", len(rows), "->", len(keep))
EOF
$PY "$G" --registry "$TMP/copy_minus_one.jsonl" --json "$OUT/LINKAGE_GATE_C_reverse.json"; echo "rc=$?" | tee "$OUT/p3_gate_C.rc"

echo "== D. explicit live-default corpus v3.1 =="
$PY "$G" --corpus /mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12 --json "$OUT/LINKAGE_GATE_D_v31.json"; echo "rc=$?" | tee "$OUT/p3_gate_D.rc"

rm -rf "$TMP"
