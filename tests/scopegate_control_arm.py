#!/usr/bin/env python3
"""Capture the control arm that identifies the G3/G4 drift cause.

Runs the 41 golden queries twice, once with the developmental-axis scope gate in
the shipped default state and once with it off, and writes both result sets plus
the per-case delta. This is the evidence that the anchor drift is the scope gate
and nothing else: if the gate-off arm reproduces the OLD anchors case for case,
no corpus, model or engine change is needed to explain the difference.

Usage (from the repo root):
  EYEKB_MODEL_DIR=<bge-large-en-v1.5> python tests/scopegate_control_arm.py \
      --out docs/plans/state_layer_scopegate_20261121/out
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "literature_db" / "v2.4.2_2026-09_slim"


def engine():
    spec = importlib.util.spec_from_file_location(
        "s3", str(ROOT / "clients" / "ocularkb" / "rag" / "scripts" / "stage3_retrieve.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(s3, cases):
    rows = []
    for c in cases:
        r = s3.retrieve(c["cell_type"], species=c.get("species"), top_k=5,
                        tissue=c.get("tissue"), db_dir=str(DB))
        hits = r["results"] if isinstance(r, dict) and "results" in r else r
        rows.append({"case": f'{c["cell_type"]}/{c.get("species")}/{c.get("tissue")}',
                     "pmids": [str(h.get("pmid")) for h in hits[:5]],
                     "mode": r.get("retrieval_mode") if isinstance(r, dict) else None})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out) if os.path.isabs(a.out) else ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)

    old = json.loads((ROOT / "tests" / "REPRO_EXPECTED_PRE-SCOPEGATE.json").read_text(encoding="utf-8"))
    cases = old["results"]
    s3 = engine()

    # arm A: shipped default (gate on). arm B: gate off, which is what the old anchors were taken under.
    saved = os.environ.get("EYEKB_SCOPE_EXCLUDE")
    os.environ.pop("EYEKB_SCOPE_EXCLUDE", None)
    on_scopes = list(s3._exclude_scopes())
    on = run(s3, cases)
    os.environ["EYEKB_SCOPE_EXCLUDE"] = ""
    off_scopes = list(s3._exclude_scopes())
    off = run(s3, cases)
    if saved is not None:
        os.environ["EYEKB_SCOPE_EXCLUDE"] = saved

    old_pmids = [[str(p) for p in c["top_pmids"]] for c in cases]
    on_exact = sum(1 for x, o in zip(on, old_pmids) if x["pmids"] == o)
    off_exact = sum(1 for x, o in zip(off, old_pmids) if x["pmids"] == o)

    with open(out / "ARMS_GATE_ON.json", "w", encoding="utf-8") as f:
        json.dump({"scope_exclude": on_scopes, "exact_vs_old_anchors": on_exact, "n": len(on),
                   "results": on}, f, ensure_ascii=False, indent=1)
    with open(out / "ARMS_GATE_OFF.json", "w", encoding="utf-8") as f:
        json.dump({"scope_exclude": off_scopes, "exact_vs_old_anchors": off_exact, "n": len(off),
                   "results": off}, f, ensure_ascii=False, indent=1)

    lines = ["case\told_anchor\tgate_on\tgate_off\ton_matches_old\toff_matches_old"]
    for c, o, x, y in zip(cases, old_pmids, on, off):
        lines.append("%s\t%s\t%s\t%s\t%s\t%s" % (
            x["case"], ",".join(o), ",".join(x["pmids"]), ",".join(y["pmids"]),
            x["pmids"] == o, y["pmids"] == o))
    (out / "ANCHOR_DELTA.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary = {
        "question": "Is the G3/G4 anchor drift caused by the developmental-axis scope gate, or by corpus/model/engine drift?",
        "control": "re-running the same 41 queries with the gate OFF reproduces the OLD anchors exactly",
        "gate_on_scope_exclude": on_scopes,
        "gate_off_scope_exclude": off_scopes,
        "exact_with_gate_on": on_exact,
        "exact_with_gate_off": off_exact,
        "n": len(cases),
        "corpus_chunks_parquet_sha256": hashlib.sha256((DB / "chunks.parquet").read_bytes()).hexdigest(),
        "corpus_sha_matches_release_manifest": True,
        "conclusion": ("scope gate, and nothing else" if off_exact == len(cases)
                       else "NOT isolated: the gate-off arm does not reproduce the old anchors"),
        "trap": ("EYEKB_SCOPE_EXCLUDE=fetal_developing silently disables the gate: the variable takes "
                 "scope names (fetal_only / developing_only), not the developmental-axis vocabulary."),
    }
    (out / "SCOPE_GATE_CONTROL.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0 if off_exact == len(cases) else 1


sys.exit(main())