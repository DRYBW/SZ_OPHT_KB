#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage 1 · port the live-only annotate_matrix wiring into the repo server.py (verbatim).

Source of the block: /mnt/D/EyeKB/mcp_server/server.py lines 511-576
  (_ANNOTATE_MATRIX_DOC + annotate_matrix() + app.tool()(annotate_matrix))
plus the TREE-WIRE import comment+line from lines 40-44.

Idempotent: refuses to run twice (assert count == 1 on both anchors, and the
marker strings must not already be present).
"""
from pathlib import Path

LIVE = Path("/mnt/D/EyeKB/mcp_server/server.py")
REPO = Path("/home/ubuntu/EYEKB_REPO/mcp_server/server.py")

live_lines = LIVE.read_text(encoding="utf-8").splitlines(keepends=True)
# 1-indexed 511..576 -> 0-indexed 510..575
block = "".join(live_lines[510:576])
assert block.startswith("_ANNOTATE_MATRIX_DOC = "), block[:60]
assert block.rstrip().endswith("app.tool()(annotate_matrix)"), block[-80:]

# import block verbatim from live lines 40..44 (comment + import)
imp_block = "".join(live_lines[39:44])
assert imp_block.lstrip("# \n").startswith("[TREE-WIRE 2026-12-06]"), imp_block[:60]
assert imp_block.rstrip().splitlines()[-1].strip() == "import eyekb_tree_matrix as treematrix", imp_block[-120:]

txt = REPO.read_text(encoding="utf-8")
assert "eyekb_tree_matrix" not in txt, "already patched — refusing to run twice"
assert "def annotate_matrix" not in txt, "already patched — refusing to run twice"

imp_anchor = ("                     # and to the pointer's registered v2.4.2 identity; "
              "frozen fallback for fresh clones)\n")
assert txt.count(imp_anchor) == 1, txt.count(imp_anchor)
txt = txt.replace(imp_anchor, imp_anchor + imp_block + "\n")

tail_anchor = '\nif __name__ == "__main__":\n'
assert txt.count(tail_anchor) == 1, txt.count(tail_anchor)
new_tail = "\n\n" + block + "\nif __name__ == \"__main__\":\n"
txt = txt.replace(tail_anchor, new_tail)

REPO.write_text(txt, encoding="utf-8")
print("patched", REPO, "bytes", REPO.stat().st_size)
