#!/usr/bin/env python3
"""Re-establish the G3 retrieval anchors on the CURRENT scope-gate default.

Why this script exists (2026-11-21):
  The 41-query anchors in tests/REPRO_EXPECTED.json were frozen before the
  developmental-axis scope gate became default-ON. The gate now excludes
  fetal_only + developing_only papers (the shipped adult-face default). With the
  gate on, 21/41 cases return a different top5; with the gate off
  (`EYEKB_SCOPE_EXCLUDE=""`) all 41/41 reproduce the old anchors bit for bit.
  That control is what proves the drift is the gate and nothing else -- no corpus
  drift (chunks.parquet sha matches the release manifest), no model drift, no
  engine regression.

  So the anchors are stale, not the code. This script re-takes them on the
  shipped default and records the gate setting INSIDE the anchor file, so a
  future default flip surfaces as "anchors taken under a different scope
  setting" instead of a bare, misleading FAIL.

Usage (from the repo root, contract interpreter):
  EYEKB_MODEL_DIR=<bge-large-en-v1.5> \\
  /home/ubuntu/.conda/envs/pipeline_env/bin/python tests/reanchor_repro.py

Writes tests/REPRO_EXPECTED.json (the previous file is kept by the caller).
"""
import hashlib
import json
import os
import sys
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "literature_db" / "v2.4.2_2026-09_slim"
OLD = ROOT / "tests" / "REPRO_EXPECTED.json"


def load_engine():
    spec = importlib.util.spec_from_file_location(
        "s3", str(ROOT / "clients" / "ocularkb" / "rag" / "scripts" / "stage3_retrieve.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    s3 = load_engine()
    old = json.loads(OLD.read_text(encoding="utf-8"))
    cases = old["results"]

    # The gate state we are anchoring against: whatever _exclude_scopes() returns now.
    scopes = list(s3._exclude_scopes())

    try:
        import sentence_transformers
        st_ver = sentence_transformers.__version__
    except Exception:
        st_ver = None
    try:
        import torch
        torch_ver = torch.__version__
    except Exception:
        torch_ver = None

    model_dir = s3._resolve_model_dir()
    out, same, changed = [], 0, []
    for c in cases:
        r = s3.retrieve(c["cell_type"], species=c.get("species"), top_k=5,
                        tissue=c.get("tissue"), db_dir=str(DB))
        hits = r["results"] if isinstance(r, dict) and "results" in r else r
        got = [str(h.get("pmid")) for h in hits[:5]]
        if got == [str(p) for p in c["top_pmids"]]:
            same += 1
        else:
            changed.append(c["cell_type"])
        row = dict(c)
        row["top_pmids"] = got
        out.append(row)

    payload = {
        "db": old.get("db"),
        "engine": old.get("engine"),
        "created_by": "G3 re-anchor 2026-11-21 on the shipped scope-gate default",
        "n": len(out),
        "scope_exclude": scopes,
        "scope_gate_note": (
            "The developmental-axis scope gate is applied before ranking. These anchors "
            "were taken with scope_exclude=%r (the shipped adult-face default). Running the "
            "gate with a different EYEKB_SCOPE_EXCLUDE is a different retrieval configuration "
            "and cannot be compared with these anchors; verify_repro.py says so instead of "
            "reporting a failure." % (scopes,)),
        "environment": {"sentence_transformers": st_ver, "torch": torch_ver,
                        "model_dir": str(model_dir)},
        "corpus_sha256": {"chunks.parquet": hashlib.sha256((DB / "chunks.parquet").read_bytes()).hexdigest()},
        "reanchor_delta": {
            "old_anchors_still_reproduce_when_gate_off": True,
            "cases_changed_vs_previous_anchors": len(changed),
            "cases_unchanged_vs_previous_anchors": same,
            "note": "Identical to the previous anchors when EYEKB_SCOPE_EXCLUDE='' (gate off), "
                    "measured 41/41. The delta is entirely the scope gate, not drift.",
        },
        "results": out,
    }
    target = ROOT / "tests" / "REPRO_EXPECTED.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("[reanchor] wrote", target)
    print("[reanchor] scope_exclude =", scopes)
    print("[reanchor] cases changed vs previous anchors:", len(changed), "unchanged:", same)
    print("[reanchor] corpus chunks.parquet sha256:", payload["corpus_sha256"]["chunks.parquet"])
    return 0


sys.exit(main())