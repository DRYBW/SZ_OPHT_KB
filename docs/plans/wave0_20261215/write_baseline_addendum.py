#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Addendum 1 to MIGRATION_BASELINE_v1, written instead of rewriting v1.

MANIFEST.json is left byte-identical: a baseline that gets edited whenever a reviewer finds
a documentation gap stops being a baseline. This file carries the four things the review
asked to be made explicit:

  A. the generator inventory is 5 scripts, not 4, plus the replay entry itself;
  B. what an empty switch list means, and evidence that an inherited EYEKB_* cannot
     silently change the arm;
  C. self-containment scope: artefacts travel with the baseline, inputs are identified by
     content and recovered from named frozen copies;
  D. input archival mapping, including the one input that has no frozen duplicate.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
BASE = REPO / "docs/plans/wave0_20261215/MIGRATION_BASELINE_v1"
PROV = Path("/home/ubuntu/eyekb_prov_20261215")
MIRROR = Path("/mnt/D/EyeKB")


def sha256(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    man = json.load(open(BASE / "MANIFEST.json"))

    # ---- D first: freeze copies of the inputs that had none ------------------
    frozen_maps = {}
    for entry in man["anchor_chain"]["inputs"]:
        p = Path(entry["path"])
        if p.name != "map.json":
            continue
        fold = p.parent.name
        dst = PROV / "baseline_inputs/fold_maps" / fold / "map.json"
        assert dst.is_file(), f"missing frozen copy {dst}"
        assert sha256(dst) == entry["sha256"], f"frozen copy differs: {dst}"
        frozen_maps[str(p)] = {"frozen_copy": str(dst), "sha256": entry["sha256"]}

    ref = [e for e in man["anchor_chain"]["inputs"] if e["path"].endswith(".h5ad")]
    ref_entry = ref[0] if ref else None

    addendum = {
        "what_this_is": ("addendum 1 to MANIFEST.json; the manifest itself is unchanged so the baseline keeps "
                         "its original content identity"),
        "created": "2026-12-15",
        "manifest_sha256_unchanged": sha256(BASE / "MANIFEST.json"),
        "A_generator_inventory": {
            "gate": [g["file"] for g in man["gate_chain"]["generators"]],
            "anchor": [g["file"] for g in man["anchor_chain"]["generators"]],
            "n_generator_scripts": len(man["gate_chain"]["generators"]) + len(man["anchor_chain"]["generators"]),
            "correction": ("the report said four generators; the manifest lists five (4 gate-related, 1 anchor). "
                           "The replay entry itself is a sixth file and is hashed here."),
            "replay_entry": {"file": "reproduce.py", "sha256": sha256(BASE / "reproduce.py"),
                             "bytes": (BASE / "reproduce.py").stat().st_size},
        },
        "B_switch_semantics": {
            "rule": ("reproduce.py removes every EYEKB_* variable from the child environment before applying the "
                     "declared switches for that arm"),
            "empty_list_means": ("no EYEKB_* variable is set at all: the shipping default of every switch. It does "
                                 "not mean 'inherit whatever the caller had'."),
            "tested": {
                "question": "with EYEKB_ACT_OPTIC=0, EYEKB_ANCHOR_LAYER=1, EYEKB_STATE_GUARD=0 in the parent shell, what does the ON arm give?",
                "observed": "cleared inherited switches: ['EYEKB_ACT_OPTIC', 'EYEKB_ANCHOR_LAYER', 'EYEKB_STATE_GUARD']; applied: none",
                "result": "ON arm 143/153 (82: 59/82), OFF arm 139/153, all eight artefacts byte-identical",
                "meaning": "an inherited switch cannot turn the ON arm into the OFF arm",
            },
        },
        "C_self_containment": {
            "reference_outputs": f"13 artefacts travel with the baseline in {BASE.name}/artefacts/",
            "replay_inputs": ("identified by path and full sha256 in MANIFEST.json, and recovered from the frozen "
                              "copies named in D; the baseline does not carry the 300 MB of input bytes"),
            "scope": ("post-process over stored artefacts: does not re-derive evaluation inputs, does not re-run "
                      "the tree engine, does not establish that a candidate core equals the serving core"),
        },
        "D_input_archival_mapping": {
            "npz_parts_and_probe_tsv": {
                "frozen_copy": str(MIRROR / "plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"),
                "note": "evaluation_inputs/ (4 npz) and probe_cache/ (4 tsv) in the frozen archive, hash-verified there",
            },
            "fold_maps": frozen_maps,
            "reference_count_matrix": {
                "path": ref_entry["path"] if ref_entry else None,
                "sha256": ref_entry["sha256"] if ref_entry else None,
                "bytes": ref_entry["bytes"] if ref_entry else None,
                "frozen_copy": None,
                "limitation": ("single mutable copy under /mnt/D; no frozen duplicate exists. Recoverable only by "
                               "rebuilding with docs/plans/mem_tree_20261211/scripts/s3_build_ref.py from GSE245561 "
                               "and GSE294329, and a rebuild is not guaranteed to be byte-identical. The hash above "
                               "makes tampering detectable but does not make the input recoverable."),
            },
        },
        "E_failure_semantics": {
            "gate_chain": "runs into a fresh temporary directory; every output must be newer than the run start",
            "anchor_chain": "the five artefacts are moved aside before the run, so the run has to create them",
            "on_mismatch": ("the produced file is copied to failures/<utc>/ before the archived copy is restored; "
                            "the failure verdict stands after the restore"),
            "archived_copies": "never written by a run",
            "selftest": "reproduce.py --selftest exercises missing output, differing output and identical output",
        },
    }
    p = BASE / "MANIFEST_ADDENDUM_1.json"
    json.dump(addendum, open(p, "w"), ensure_ascii=False, indent=1)
    print("wrote", p, "sha256", sha256(p))
    print("generators:", addendum["A_generator_inventory"]["n_generator_scripts"],
          "+ replay entry", addendum["A_generator_inventory"]["replay_entry"]["sha256"][:16])


if __name__ == "__main__":
    main()