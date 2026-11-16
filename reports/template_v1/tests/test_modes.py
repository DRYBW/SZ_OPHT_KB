#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for the two report modes ([MODE-SPLIT] 2026-11-16) and the metric name.

Self-contained: builds its own fixtures (tests/make_fixture.py) and needs no CX04 result
directory, so the contract can be checked on any machine.

What is guarded:
  * evidence mode is a legal report: no reference annotation is required, and no agreement
    statistic exists — it is not defaulted to any comparison category;
  * evaluation mode still requires the reference table and still computes the statistic;
  * asking for evaluation mode without the table fails closed (exit 3 under --strict);
  * the statistic carries its full name, not a bare "concordance";
  * rendering never writes into the result directory.

Run: /path/to/python tests/test_modes.py
"""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
PY = sys.executable
FIXTURES = {"eval": HERE / "fixture_eval", "evidence": HERE / "fixture_evidence"}
OUT = HERE / "_out"


def ensure_fixtures():
    if not all(p.is_dir() for p in FIXTURES.values()):
        subprocess.run([PY, str(HERE / "make_fixture.py")], check=True)
    OUT.mkdir(exist_ok=True)


def run(result_dir, out_name, strict=True, mode=None):
    out = OUT / out_name
    cmd = [PY, str(ROOT / "render_eyekb_report.py"),
           "--result-dir", str(result_dir), "--out", str(out)]
    if strict:
        cmd.append("--strict")
    if mode:
        cmd += ["--mode", mode]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return proc, (out.read_text(encoding="utf-8") if out.is_file() else "")


def tree_digest(root):
    h = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            h[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return h


# ---------------------------------------------------------------- mode behaviour

def test_evidence_mode_is_a_legal_report():
    ensure_fixtures()
    proc, html = run(FIXTURES["evidence"], "ev.html")
    assert proc.returncode == 0, proc.stderr[-1200:]
    assert "mode          : evidence" in proc.stdout, proc.stdout
    assert "Not applicable" in html
    assert "no agreement statistic" in html
    assert "C | Concordance" not in html, "comparison vocabulary must not appear without a reference"
    assert 'class="badge M"' not in html, "no cluster may be defaulted into a comparison category"
    assert 'data-verdict="absent"' in html


def test_evaluation_mode_still_computes_the_statistic():
    ensure_fixtures()
    proc, html = run(FIXTURES["eval"], "ec.html")
    assert proc.returncode == 0, proc.stderr[-1200:]
    assert "mode          : evaluation" in proc.stdout
    assert "<td>40.0%</td>" in html or "40.0<em>%" in html, "expected 1200/3000 = 40.0%"
    assert 'class="badge C"' in html and 'class="badge D"' in html
    assert 'data-verdict="C"' in html


def test_forced_evaluation_without_table_fails_closed():
    ensure_fixtures()
    proc, _ = run(FIXTURES["evidence"], "force.html", mode="evaluation")
    assert proc.returncode == 3, f"expected strict exit 3, got {proc.returncode}"
    assert "comparison_table.csv" in proc.stderr


def test_auto_mode_follows_the_table():
    ensure_fixtures()
    p1, _ = run(FIXTURES["evidence"], "auto_ev.html", strict=False)
    p2, _ = run(FIXTURES["eval"], "auto_ec.html", strict=False)
    assert "mode          : evidence" in p1.stdout, p1.stdout
    assert "mode          : evaluation" in p2.stdout, p2.stdout


def test_unknown_mode_is_rejected():
    ensure_fixtures()
    proc, _ = run(FIXTURES["eval"], "bad.html", strict=False, mode="whatever")
    assert proc.returncode != 0


# ---------------------------------------------------------------- metric naming

def test_metric_carries_its_full_name():
    ensure_fixtures()
    _, ev = run(FIXTURES["evidence"], "name_ev.html")
    _, ec = run(FIXTURES["eval"], "name_ec.html")
    label = "Cell-count-weighted cluster-level concordance with the modal reference annotation"
    assert label in ev and label in ec
    assert "Cell-weighted top-1 candidate concordance" not in ec, "old ambiguous label still present"


# ---------------------------------------------------------------- contract + safety

def test_schema_declares_the_two_modes():
    schema = json.loads((ROOT / "schema.json").read_text(encoding="utf-8"))
    assert schema["modes"]["evidence"] and schema["modes"]["evaluation"]
    csv = schema["files"]["comparison_table.csv"]
    assert csv["required"] is False
    assert csv["required_in_mode"] == "evaluation"
    assert "concordance_pct" not in schema["derived_measures"]
    assert "comparison_concordance_pct" in schema["derived_measures"]


def test_rendering_does_not_write_into_the_result_directory():
    ensure_fixtures()
    for name in ("eval", "evidence"):
        before = tree_digest(FIXTURES[name])
        run(FIXTURES[name], f"ro_{name}.html")
        after = tree_digest(FIXTURES[name])
        assert before == after, f"{name}: the result directory was modified"


def test_language_gate_still_clean():
    ensure_fixtures()
    for name in ("eval", "evidence"):
        proc, _ = run(FIXTURES[name], f"lang_{name}.html")
        assert "cjk/fullwidth : 0 (visible text) / 0 (whole document)" in proc.stdout, proc.stdout
        assert "disallowed    : 0 (visible text) / 0 (whole document)" in proc.stdout, proc.stdout


def main():
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("PASS", name)
        except AssertionError as exc:
            failed += 1
            print("FAIL", name, "->", str(exc)[:800])
    if OUT.is_dir():
        shutil.rmtree(OUT, ignore_errors=True)
    print("\n%d/%d passed" % (len(tests) - failed, len(tests)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())