#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build MIGRATION_BASELINE_v1: the starting line for the migration, with full records.

Why a new baseline instead of reusing the old one
-------------------------------------------------
`plans/panel_ops_20261203/REGRESSION_BASELINE_153.json` is the baseline the
2026-12-03 acceptance round was recorded against. It keeps that identity and is
not touched here: its sha256 is recorded in this manifest so a later change to it
cannot pass unnoticed.

What this baseline adds is the record the old one never carried:

  * the artefact each number was read from, by content hash;
  * the field inside that artefact, as a machine-applied extraction rule;
  * the generator scripts by content hash (including the git blob for the anchor
    script, pinned at the commit that delivered the measurement);
  * the inputs by content hash;
  * the interpreter, its version, and every EYEKB_* switch in effect;
  * a reproduce.py that re-runs both chains and compares hashes.

Nothing in here is a corrected value. If a value here disagreed with the old
baseline, that would be a finding to report, not a silent overwrite.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
MIRROR = Path("/mnt/D/EyeKB")
DEST = REPO / "docs/plans/wave0_20261215/MIGRATION_BASELINE_v1"
PY = str(Path.home() / ".conda/envs/pipeline_env/bin/python")

OPTIC = MIRROR / "plans/optic_v12_ab_20261214"
GATE = MIRROR / "plans/panel_ops_20261203"
MEM = REPO / "docs/plans/mem_tree_20261211"

GATE_ARTEFACTS = [
    # (config label, file, switch, extraction of the value)
    ("G153_ON_P", OPTIC / "out/g153_AB_ON_P.json", "", "correct/total"),
    ("G153_ON_A", OPTIC / "out/g153_AB_ON_A.json", "EYEKB_STATE_GUARD=0", "correct/total"),
    ("G153_OFF_P", OPTIC / "out/g153_AB_OFF_P.json", "EYEKB_ACT_OPTIC=0", "correct/total"),
    ("G153_OFF_A", OPTIC / "out/g153_AB_OFF_A.json", "EYEKB_ACT_OPTIC=0,EYEKB_STATE_GUARD=0", "correct/total"),
    ("G82_ON_P", OPTIC / "out/g82_AB_ON_P.json", "", "total/n"),
    ("G82_ON_A", OPTIC / "out/g82_AB_ON_A.json", "EYEKB_STATE_GUARD=0", "total/n"),
    ("G82_OFF_P", OPTIC / "out/g82_AB_OFF_P.json", "EYEKB_ACT_OPTIC=0", "total/n"),
    ("G82_OFF_A", OPTIC / "out/g82_AB_OFF_A.json", "EYEKB_ACT_OPTIC=0,EYEKB_STATE_GUARD=0", "total/n"),
]

ANCHOR_ARTEFACTS = [
    "ANCHOR_AB_GATES.json",
    "ANCHOR_AB_BY_LEAF.tsv",
    "ANCHOR_AB_CM.tsv",
    "ANCHOR_AB_MOVES.tsv",
    "ANCHOR_AB_G3_ATTRIBUTION.json",
]


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_value(path: Path, rule: str):
    d = json.load(open(path))
    a, b = rule.split("/")
    return f"{d[a]}/{d[b]}"


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    (DEST / "artefacts").mkdir(exist_ok=True)
    (DEST / "generators").mkdir(exist_ok=True)

    old_baseline = GATE / "REGRESSION_BASELINE_153.json"
    manifest = {
        "created": "2026-12-15",
        "what_this_is": ("migration starting line: every number with its artefact, field, generator, inputs, "
                         "interpreter and switches recorded, plus a script that re-runs and compares"),
        "not_a_correction": ("values here are the values already delivered; a disagreement with "
                            "REGRESSION_BASELINE_153.json would be reported, never overwritten"),
        "old_baseline_untouched": {
            "path": str(old_baseline),
            "sha256": sha256(old_baseline),
            "role": "identity kept separate: it is what the 2026-12-03 acceptance was recorded against",
        },
        "environment": {
            "interpreter": PY,
            "python_version": subprocess.run([PY, "-V"], capture_output=True, text=True).stdout.strip(),
            "repo_head": subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                                        capture_output=True, text=True).stdout.strip(),
            "serving_core_sha256": sha256(MIRROR / "mcp_server/eyekb_core.py"),
        },
        "gate_chain": {"artefacts": [], "generators": [], "inputs": []},
        "anchor_chain": {"artefacts": [], "generators": [], "inputs": []},
    }

    for label, src, switches, rule in GATE_ARTEFACTS:
        assert src.is_file(), f"missing {src}"
        dst = DEST / "artefacts" / src.name
        shutil.copy2(src, dst)
        manifest["gate_chain"]["artefacts"].append({
            "config": label,
            "switches": [s for s in switches.split(",") if s],
            "file": src.name,
            "value": read_value(src, rule),
            "extraction_rule": rule,
            "sha256": sha256(src),
        })

    for name, rel in [("gate_run.py", "plans/panel_ops_20261203/gate_run.py"),
                      ("GATE153.py", "plans/panel_ops_20261203/GATE153.py"),
                      ("GATE82.py", "plans/panel_ops_20261203/GATE82.py"),
                      ("run_gate_guarded.py", "plans/optic_v12_ab_20261214/run_gate_guarded.py")]:
        src = MIRROR / rel
        shutil.copy2(src, DEST / "generators" / name)
        manifest["gate_chain"]["generators"].append({"file": name, "source": str(src), "sha256": sha256(src)})

    for part in sorted((MIRROR / "plans/refmap_plan_20261201/parts").glob("part_*.npz")):
        manifest["gate_chain"]["inputs"].append({"path": str(part), "sha256": sha256(part), "bytes": part.stat().st_size})
    for tsv in sorted((MIRROR / "plans/refmap_plan_20261201/probe_cache").glob("*.tsv")):
        manifest["gate_chain"]["inputs"].append({"path": str(tsv), "sha256": sha256(tsv), "bytes": tsv.stat().st_size})

    # -- anchor chain -------------------------------------------------------
    for name in ANCHOR_ARTEFACTS:
        src = MEM / "anchor_ab_20261214" / name
        shutil.copy2(src, DEST / "artefacts" / name)
        manifest["anchor_chain"]["artefacts"].append({"file": name, "source": str(src), "sha256": sha256(src)})

    anchor_script = "docs/plans/mem_tree_20261211/scripts/s13_anchor_ab.py"
    blob = subprocess.run(["git", "-C", str(REPO), "show", f"fc00a3f:{anchor_script}"],
                          capture_output=True, check=True).stdout
    (DEST / "generators" / "s13_anchor_ab_at_fc00a3f.py").write_bytes(blob)
    manifest["anchor_chain"]["generators"].append({
        "file": "s13_anchor_ab_at_fc00a3f.py",
        "git_ref": f"fc00a3f:{anchor_script}",
        "sha256": hashlib.sha256(blob).hexdigest(),
        "bytes": len(blob),
        "why_this_revision": ("committed 2026-12-14 20:48:08, 37 s after the artefact mtime; it is self-contained "
                              "(the anchor table lived inside the script then and was extracted into "
                              "pipeline/choroid_tree_engine/anchor_layer.py at 4e6eece, 21:03)"),
    })
    for fold in sorted((REPO / "pipeline/choroid_tree_engine/run_tree_work").glob("MEM-LODO-*/map.json")):
        manifest["anchor_chain"]["inputs"].append({"path": str(fold), "sha256": sha256(fold), "bytes": fold.stat().st_size})
    ref = MIRROR / "plans/mem_tree_20261211/ref_MEM-v1_counts.h5ad"
    manifest["anchor_chain"]["inputs"].append({"path": str(ref), "sha256": sha256(ref), "bytes": ref.stat().st_size})

    p = DEST / "MANIFEST.json"
    json.dump(manifest, open(p, "w"), ensure_ascii=False, indent=1)
    print("wrote", p)
    print("gate artefacts:", len(manifest["gate_chain"]["artefacts"]),
          "anchor artefacts:", len(manifest["anchor_chain"]["artefacts"]),
          "inputs:", len(manifest["gate_chain"]["inputs"]) + len(manifest["anchor_chain"]["inputs"]))
    print("sha256", sha256(p))


if __name__ == "__main__":
    main()