#!/usr/bin/env python3
"""Register two membrane-relevant CL terms that have NO marker list yet.

Why not put them in `labels`?  Because `labels` is the mapping surface actually consumed
when ranking: an entry there without genes would be a candidate that can never win, and
`libraries.membrane.labels` must keep matching the 23 classes really present in
markers_membrane_v1.json.  A separate `pending_terms` block states the fact without
pretending we have evidence we do not have.

Both ids were resolved by name against the local Cell Ontology OBO release
(plans/devline_ont_20261002/downloads/cl.obo, 18,914 terms) — not typed from memory.

Usage: python3 register_pending_cl_terms.py [--write]
Without --write it prints the plan and exits (dry run).
"""
import json
import sys
from pathlib import Path

PATHS = [
    Path("/mnt/D/EyeKB/kb/markers/markers_cl_alignment_v2_unified.json"),
    Path("/home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json"),
]

PENDING = [
    {
        "label": "Hyalocyte",
        "cl_id": "CL:0000142",
        "cl_label": "hyalocyte",
        "resolution": "name-exact match against the local Cell Ontology OBO release "
                      "(plans/devline_ont_20261002/downloads/cl.obo, 18,914 terms)",
        "status": "cl_resolved_marker_pending",
        "why_pending": "No marker gene list with a citable per-gene source exists yet. Writing genes "
                       "from memory is exactly the failure mode that flipped the 2026-12-10 headline "
                       "(a hand-typed MG->microglia). Genes land only after the membrane literature "
                       "wave supplies per-gene evidence.",
        "evidence_available_now": [
            "PMID 33042148 - human hyalocyte transcriptome (bulk), first definition as an innate immune population",
            "PMID 34795670 - hyalocyte-to-myofibroblast transdifferentiation reported in PDR neovascular membranes",
            "GSE276892 - vitreous hyalocytes in PDR (bulk RNA-seq, 10 samples)",
        ],
        "expected_role": "identity, vitreous/membrane interface; may appear as a state parent for myofibroblast",
    },
    {
        "label": "lens epithelial cell",
        "cl_id": "CL:0002224",
        "cl_label": "lens epithelial cell",
        "resolution": "name-exact match against the local Cell Ontology OBO release "
                      "(plans/devline_ont_20261002/downloads/cl.obo, 18,914 terms)",
        "status": "cl_resolved_marker_pending",
        "why_pending": "Relevant only when lens capsule is part of the specimen (anterior-segment and "
                       "some trauma membranes). No membrane panel class yet; genes deferred to the "
                       "same literature wave.",
        "evidence_available_now": [],
        "expected_role": "identity, contamination guard for specimens that include lens capsule",
    },
]


def main() -> int:
    write = "--write" in sys.argv
    for p in PATHS:
        if not p.is_file():
            print(f"SKIP (missing): {p}")
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        have = {x.get("label") for x in d.get("pending_terms", [])}
        added = [x for x in PENDING if x["label"] not in have]
        print(f"{p}: existing pending={len(have)}, adding {len(added)}")
        if not write:
            continue
        if added:
            d["pending_terms"] = d.get("pending_terms", []) + added
            p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"  written {len(added)} -> {p}")
        # invariants: the ranking surface must be untouched
        print(f"  labels={len(d['labels'])} (must stay 79), "
              f"membrane.labels={d['libraries']['membrane']['labels']} (must stay 23), "
              f"pending={len(d.get('pending_terms', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())