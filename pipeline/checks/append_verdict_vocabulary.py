#!/usr/bin/env python3
"""One-shot: append the verdict vocabulary to the CL alignment table (<=5 diff lines).

The brief allows this file to gain a verdict-vocabulary field and nothing else: ids,
labels and library membership must stay byte-identical.  So this script inserts exactly
one new top-level key after ``convention`` and verifies every ``labels`` record against
its own pre-image before and after the write.

Usage:  python pipeline/checks/append_verdict_vocabulary.py [--dry-run]
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

TARGETS = [
    Path("/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json"),
    Path("/home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json"),
]
PREIMAGE_DIR = Path("/mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/_preimage_rules_v1")

VOCAB = {
    "schema": "verdict_vocab_v1",
    "frozen": "2026-12-10",
    "implemented_by": "pipeline/checks/qc_rules.py (RULES inventory)",
    "concordance_axis": ["exact", "under_specified", "relative", "different_lineage",
                         "abstain", "out_of_domain"],
    "numerator_rule": "only `exact` counts in the agreement numerator; "
                      "`under_specified` is its own class (granularity gap, not agreement)",
    "kb_error_axis": ["over_specification_tissue_incompatible",
                      "over_specification_unsupported", "unsupported_name"],
    "claim_scope_axis": ["donor_bound", "donor_limited", "cross_sample_supported"],
    "label_axes": ["cell_type(CL)", "state"],
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv=None) -> int:
    dry = "--dry-run" in (argv if argv is not None else sys.argv)
    PREIMAGE_DIR.mkdir(parents=True, exist_ok=True)
    vocab_line = ' "verdict_vocabulary": ' + json.dumps(VOCAB, ensure_ascii=False) + ","
    for target in TARGETS:
        text = target.read_text(encoding="utf-8")
        before = json.loads(text)
        if "verdict_vocabulary" in before:
            print(f"skip (already present): {target}")
            continue
        pre = PREIMAGE_DIR / (target.name + ".pre_rules_v1")
        if not pre.exists():
            shutil.copy2(target, pre)
        anchor = ' "convention": '
        idx = text.index(anchor)
        eol = text.index("\n", idx)
        new_text = text[:eol + 1] + vocab_line + "\n" + text[eol + 1:]
        after = json.loads(new_text)
        # integrity: ids / labels / libraries must be untouched
        assert set(after) == set(before) | {"verdict_vocabulary"}, "top-level keys drifted"
        assert after["labels"] == before["labels"], "labels records changed"
        assert after["libraries"] == before["libraries"], "libraries changed"
        assert after["cl_release"] == before["cl_release"], "CL release changed"
        assert after["verdict_vocabulary"] == VOCAB
        added = len(new_text.splitlines()) - len(text.splitlines())
        changed = sum(1 for a, b in zip(new_text.splitlines(), text.splitlines()) if a != b)
        print(f"{target}: pre sha256 {sha(pre)[:16]} -> post sha256 "
              f"{hashlib.sha256(new_text.encode()).hexdigest()[:16]}; "
              f"lines added {added}, common-prefix changed {changed}")
        if dry:
            continue
        target.write_text(new_text, encoding="utf-8")
        # re-validate from disk
        disk = json.loads(target.read_text(encoding="utf-8"))
        assert disk["labels"] == before["labels"]
        print(f"  written, verdict_vocabulary keys: {list(disk['verdict_vocabulary'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())