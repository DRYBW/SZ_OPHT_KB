#!/usr/bin/env python3
"""Regression tests for the EyeKB HTML report template.

Run with the project interpreter (unittest, no extra dependency):

    /mnt/data/ZJY/Project/OPHT_KB/SZ_OPHT_KB/.venv/bin/python tests/test_render.py -v

The tests read the CX04 result directory (read-only) and the committed example.
Every mutating test copies the inputs into a temporary directory.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

import render_eyekb_report as R  # noqa: E402

RESULT_DIR = Path(
    os.environ.get("EYEKB_CX04_DIR", "/mnt/data/ZJY/Project/EyeKb/results/CX04_cowan_fovea")
)
# The CX04 fixture lives outside the repository.  Without it every test below
# would raise FileNotFoundError, which reads as a code failure; the classes are
# skipped with the variable that points at a real result directory instead.
NO_FIXTURE = not RESULT_DIR.is_dir()
NO_FIXTURE_WHY = (f"no result directory at {RESULT_DIR}; set EYEKB_CX04_DIR "
                  f"to a CX04 result directory to run these tests")

EXAMPLE = ROOT / "examples" / "CX04_fovea_annotation_report_template.html"
SCHEMA = R.load_json(ROOT / "schema.json")
PYTHON = sys.executable


def run_cli(result_dir, out_path, strict=False, extra=()):
    cmd = [PYTHON, str(ROOT / "render_eyekb_report.py"),
           "--result-dir", str(result_dir), "--out", str(out_path)]
    if strict:
        cmd.append("--strict")
    cmd.extend(extra)
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300)


def file_digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_digest(root: Path):
    return {
        str(p.relative_to(root)): (file_digest(p), p.stat().st_mtime_ns)
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


@unittest.skipUnless(not NO_FIXTURE, NO_FIXTURE_WHY)
class ExampleReportTests(unittest.TestCase):
    """The committed example must carry every required report element."""

    @classmethod
    def setUpClass(cls):
        cls.html = EXAMPLE.read_text(encoding="utf-8")
        cls.text = R.visible_text(cls.html)

    def test_example_exists(self):
        self.assertTrue(EXAMPLE.is_file(), f"missing example: {EXAMPLE}")
        self.assertGreater(len(self.html), 400_000, "example is suspiciously small")

    def test_25_cluster_evidence_panels(self):
        self.assertEqual(self.html.count('class="cluster-panel"'), 25)
        for cluster in range(25):
            self.assertIn(f'id="cluster-{cluster}"', self.html)

    def test_total_cell_count_from_json(self):
        evidence = R.load_json(RESULT_DIR / "annotation_evidence_report.json")
        total = sum(c["n_cells"] for c in evidence["clusters"])
        self.assertEqual(total, 19_753)
        self.assertIn("19,753", self.text)

    def test_concordance_from_csv(self):
        with (RESULT_DIR / "comparison_table.csv").open(encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        concordant = sum(int(r["n_cells"]) for r in rows if r["verdict"] == "\u2705\u4e00\u81f4")
        total = sum(int(r["n_cells"]) for r in rows)
        self.assertEqual(concordant, 13_387)
        self.assertEqual(f"{100 * concordant / total:.1f}", "67.8")
        self.assertIn("67.8%", self.text)
        self.assertIn("13,387", self.text)

    def test_three_embedded_base64_images(self):
        self.assertEqual(self.html.count('src="data:image/'), 3)
        for alt in ("Upper source UMAP panel", "Lower source UMAP panel", "Supplied cluster composition figure"):
            self.assertIn(alt, self.html)

    def test_at_least_fifteen_inline_svgs(self):
        self.assertGreaterEqual(self.html.count("<svg"), 15)

    def test_required_sections_present(self):
        for anchor, kicker in (
            ("overview", "Dataset-level summary"),
            ("comparison", "REFERENCE COMPARISON"),
            ("priority", "CURATION PRIORITY"),
            ("map", "CLUSTER INDEX"),
            ("composition", "COMPOSITION CONTEXT"),
            ("umap-upper", "UMAP CONTEXT"),
            ("umap-lower", "UMAP CONTEXT"),
            ("panels-0", "CLUSTER EVIDENCE"),
            ("design", "REPORT ORGANIZATION"),
            ("batch", "BATCH NOTES"),
            ("sources", "PROVENANCE AND LIMITS"),
        ):
            self.assertIn(f'id="{anchor}"', self.html)
            self.assertIn(kicker, self.text)

    def test_zero_cjk_or_fullwidth_characters(self):
        hits = R.scan_cjk(self.text)
        self.assertEqual(hits, [], f"CJK/full-width characters in the rendered report: {hits[:5]}")
        raw = re.sub(r"data:[a-z/+.-]+;base64,[A-Za-z0-9+/=\s]+", " ", self.html)
        self.assertEqual(R.scan_cjk(raw), [])

    def test_zero_disallowed_vocabulary(self):
        hits = R.scan_banned(self.text, SCHEMA["disallowed_patterns"], SCHEMA.get("allowed_phrases", []))
        self.assertEqual(hits, [], f"disallowed vocabulary present: {hits[:5]}")

    def test_no_external_references(self):
        self.assertNotRegex(self.html, r'(?:href|src)="https?://')
        self.assertNotIn("<link", self.html.lower())
        self.assertNotIn("@import", self.html)
        self.assertIsNone(re.search(r"url\(\s*['\"]?https?://", self.html))

    def test_verdicts_are_the_four_english_categories(self):
        row = re.findall(r'data-verdict="([^"]+)"', self.html)
        self.assertEqual(len(row), 25)
        self.assertTrue(set(row) <= {"C", "R", "D", "M"}, set(row))
        for label in ("Concordance", "Related annotation", "Discordance", "Mixed or insufficient evidence"):
            self.assertIn(label, self.text)

    def test_no_placeholder_leaks(self):
        for token in ("{{", "{%", "Undefined", "&amp;gt;", "TemplateNotFound"):
            self.assertNotIn(token, self.text, f"unrendered token {token!r} in the report")

    def test_a4_print_rules_present(self):
        self.assertIn("@page", self.html)
        self.assertIn("size:A4", self.html.replace(" ", ""))
        self.assertIn("@media print", self.html)


@unittest.skipUnless(not NO_FIXTURE, NO_FIXTURE_WHY)
class ModelTests(unittest.TestCase):
    """The merged model must reproduce the supplied records exactly."""

    @classmethod
    def setUpClass(cls):
        cls.model = R.build_model(RESULT_DIR, SCHEMA)
        cls.evidence = R.load_json(RESULT_DIR / "annotation_evidence_report.json")

    def test_merge_by_cluster(self):
        self.assertEqual(len(self.model["clusters"]), 25)
        with_row = [c for c in self.model["clusters"] if c["has_row"]]
        self.assertEqual(len(with_row), 25)

    def test_each_cluster_cell_count_matches_json(self):
        expected = {str(c["cluster"]): c["n_cells"] for c in self.evidence["clusters"]}
        for c in self.model["clusters"]:
            self.assertEqual(c["n_cells"], expected[c["id"]])

    def test_priority_is_cell_count_times_triggers(self):
        for c in self.model["clusters"]:
            self.assertEqual(c["priority"], c["n_cells"] * c["u"])
            self.assertEqual(c["u"], len(c["triggers"]))
        ranked = self.model["ranked"]
        self.assertEqual([c["priority"] for c in ranked], sorted(
            [c["priority"] for c in ranked], reverse=True))
        self.assertEqual(ranked[0]["id"], "16")
        self.assertEqual(ranked[0]["priority"], 11_691)

    def test_full_candidate_list_comes_from_json(self):
        for model_cluster, json_cluster in zip(self.model["clusters"], self.evidence["clusters"]):
            ranking = (json_cluster.get("kb_marker") or {}).get("celltype_ranking") or []
            self.assertEqual(len(model_cluster["candidates"]), len(ranking))

    def test_absent_optional_field_is_labelled_not_invented(self):
        tmp = Path(tempfile.mkdtemp(prefix="eyekb-model-test-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        case = tmp / "case"
        shutil.copytree(RESULT_DIR, case)
        path = case / "annotation_evidence_report.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["clusters"][4].pop("literature")
        data["clusters"][4].pop("tissue_composition")
        path.write_text(json.dumps(data), encoding="utf-8")

        model = R.build_model(case, SCHEMA)
        cluster = next(c for c in model["clusters"] if c["id"] == "4")
        self.assertEqual(cluster["lit"]["total"], 0)
        self.assertIsNone(cluster["lit"]["selected"])
        self.assertFalse(cluster["tc"]["present"])
        self.assertTrue(any("literature absent" in w for w in model["warnings"]), model["warnings"][:5])
        self.assertTrue(any("tissue_composition absent" in w for w in model["warnings"]))
        html = R.render(model, SCHEMA)
        text = R.visible_text(html)
        self.assertIn("no composition record supplied", text)


@unittest.skipUnless(not NO_FIXTURE, NO_FIXTURE_WHY)
class CliTests(unittest.TestCase):
    """CLI behaviour: exit codes, missing-field policy, read-only inputs."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="eyekb-report-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.case = self.tmp / "case"
        shutil.copytree(RESULT_DIR, self.case)

    # -- helpers ---------------------------------------------------------
    def mutate_json(self, fn):
        path = self.case / "annotation_evidence_report.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        fn(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    # -- tests -----------------------------------------------------------
    def test_strict_passes_on_complete_inputs(self):
        out = self.tmp / "ok.html"
        proc = run_cli(self.case, out, strict=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(out.is_file())

    def test_result_directory_is_not_modified(self):
        before = tree_digest(self.case)
        run_cli(self.case, self.tmp / "ro.html", strict=True)
        self.assertEqual(before, tree_digest(self.case))

    def test_missing_required_field_fails_strict(self):
        self.mutate_json(lambda d: d["clusters"][2].pop("n_cells"))
        strict = run_cli(self.case, self.tmp / "req.html", strict=True)
        self.assertEqual(strict.returncode, 3, strict.stderr)
        self.assertIn("n_cells", strict.stderr)
        relaxed = run_cli(self.case, self.tmp / "req2.html")
        self.assertEqual(relaxed.returncode, 0)
        self.assertIn("Not available", (self.tmp / "req2.html").read_text(encoding="utf-8"))

    def test_missing_optional_field_renders_not_available(self):
        def strip(data):
            data["clusters"][5].pop("literature", None)
            data["clusters"][5].pop("tissue_composition", None)
        self.mutate_json(strip)
        out = self.tmp / "opt.html"
        proc = run_cli(self.case, out, strict=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Not available", proc.stdout)
        text = R.visible_text(out.read_text(encoding="utf-8"))
        self.assertIn("no candidate-specific snippet was returned", text)
        self.assertIn("no composition record supplied", text)

    def test_cjk_in_data_fails_strict_only(self):
        self.mutate_json(lambda d: d["clusters"][0]["top_genes"].__setitem__(0, "RHO\u7ec6\u80de"))
        strict = run_cli(self.case, self.tmp / "cjk.html", strict=True)
        self.assertEqual(strict.returncode, 3, strict.stderr)
        self.assertIn("U+7EC6", strict.stdout)
        relaxed = run_cli(self.case, self.tmp / "cjk2.html")
        self.assertEqual(relaxed.returncode, 0)
        self.assertIn("cjk/fullwidth : 2", relaxed.stdout)

    def test_disallowed_vocabulary_fails_strict_only(self):
        self.mutate_json(
            lambda d: d["clusters"][0]["literature"]["per_celltype"]["Rod"]["results"][0]
            .__setitem__("snippet", "This workflow is actionable.")
        )
        strict = run_cli(self.case, self.tmp / "bad.html", strict=True)
        self.assertEqual(strict.returncode, 3, strict.stderr)
        self.assertRegex(strict.stdout, r"disallowed\s+:\s+[1-9]")
        relaxed = run_cli(self.case, self.tmp / "bad2.html")
        self.assertEqual(relaxed.returncode, 0)

    def test_missing_comparison_table_is_reported(self):
        (self.case / "comparison_table.csv").unlink()
        strict = run_cli(self.case, self.tmp / "nocsv.html", strict=True)
        self.assertEqual(strict.returncode, 3, strict.stderr)
        self.assertIn("comparison_table.csv", strict.stderr)
        relaxed = run_cli(self.case, self.tmp / "nocsv2.html")
        self.assertEqual(relaxed.returncode, 0)
        text = R.visible_text((self.tmp / "nocsv2.html").read_text(encoding="utf-8"))
        self.assertIn("Not available", text)

    def test_missing_figure_is_replaced_by_a_placeholder(self):
        shutil.rmtree(self.case / "figures")
        relaxed = run_cli(self.case, self.tmp / "nofig.html")
        self.assertEqual(relaxed.returncode, 0)
        html = (self.tmp / "nofig.html").read_text(encoding="utf-8")
        self.assertEqual(html.count('src="data:image/'), 0)
        self.assertIn("Figure not available", html)
        strict = run_cli(self.case, self.tmp / "nofig2.html", strict=True)
        self.assertEqual(strict.returncode, 3)

    def test_render_is_reproducible_except_for_the_render_timestamp(self):
        a = self.tmp / "a.html"
        b = self.tmp / "b.html"
        run_cli(self.case, a, strict=True)
        run_cli(self.case, b, strict=True)
        strip = lambda p: re.sub(r"rendered at [0-9: -]+UTC by renderer", "rendered at X UTC by renderer",
                                 p.read_text(encoding="utf-8"))
        self.assertEqual(strip(a), strip(b))


if __name__ == "__main__":
    unittest.main(verbosity=2)