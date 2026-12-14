#!/usr/bin/env python3
"""Both-direction tests for the judgement/assertion rules in ``qc_rules.py``.

Every rule gets a **must-fire** case and a **must-not-fire** case.  A rule with only
the must-fire case fires on every dataset the day it ships; a rule with only the
must-not-fire case is decorative.  Where the incident produced a real number, the real
number is used as the must-fire input so the regression is the incident itself:

  * "C00 does not enter the denominator" (round-1 section E)        -> A1 must-fire
  * "1,675 cells, all from RRD-ERM1" (round-1 section C)           -> A2.2 must-fire
  * "CD68 60.04% -> 60.75% after down-sampling" (round-2 section 0.1) -> A2.3 must-fire
  * "myeloid 2,804 = 2,930 - C06 - C04 - C12" (round-2 section 0.2)  -> A3 must-fire
  * "Microglia on n_shared=2 / 16.7% coverage" (C00 as submitted)   -> R1 must-fire
  * "microglia vs macrophage scored as agreement"                   -> R2 must-fire
  * "Proliferating used as a cell type"                             -> R5 must-fire
  * "CD68 dead in RRD-ERM1; IGKC absent; XIST male donor"           -> R6 three cases
  * "C00 92.8% one donor, hard 0.80 share threshold missed C01"     -> R7 must-fire

Run:  python pipeline/checks/test_qc_rules.py        (exit 0 = all pass)
"""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import qc_rules as q  # noqa: E402

# Real per-sample cell counts for this dataset (data/per_cell.tsv.gz, 10,067 cells).
CLUS_SAMPLES = {
    "0": {"RRD-ERM1": 1674, "PDR-ERM-51": 91, "PDR-FM-0609": 21, "F47-PDR-ERM": 7,
          "PDR-ERM-59": 6, "PDR-ERM-210630": 4},
    "1": {"RRD-ERM1": 190, "PDR-ERM-210630": 48, "F47-PDR-ERM": 7, "PDR-FM-0609": 4,
          "PDR-ERM-51": 1},
    "11": {"RRD-ERM1": 186, "PDR-ERM-210630": 48, "PDR-FM-0609": 48,
           "PDR-ERM-51": 18, "F47-PDR-ERM": 8, "PDR-ERM-59": 7},
    "cyc41": {"RRD-ERM1": 41},
}
TOTALS = {"RRD-ERM1": 2930, "PDR-ERM-210630": 2450, "PDR-ERM-59": 1316,
          "PDR-ERM-51": 1229, "PDR-FM-0609": 1175, "F47-PDR-ERM": 967}
N_CELLS = 10067

ALIGN = {
    "Microglia": {"cl_id": "CL:0000129", "cl_label": "microglial cell", "status": "mapped"},
    "Mac_DAM_LAM": {"cl_id": "CL:0000235", "cl_label": "macrophage", "status": "mapped",
                    "reason": None,
                    "qualifier": "lipid-associated (DAM/LAM) state of macrophage"},
    "Proliferating": {"cl_id": None, "cl_label": None, "status": "no_match",
                      "reason": "cell-cycle state, not a CL cell type"},
    "APC_MHCII_high": {"cl_id": None, "cl_label": None, "status": "no_match",
                       "reason": "marker-defined antigen-presenting phenotype, not a CL "
                                 "cell type"},
}

# Two-node synthetic CL slice: microglial cell -> CNS macrophage -> macrophage.
PARENTS = {"CL:0000129": {"CL:0002476"}, "CL:0002476": {"CL:0000235"}}


class TestA1Denominator(unittest.TestCase):
    def test_must_fire_round1_c00_disposition(self):
        with self.assertRaises(q.RuleFailure) as ctx:
            q.check_denominator_integrity(10067, [
                {"code": "doublet", "n_cells": 421},
                {"code": "sample_confounded", "n_cells": 1803,
                 "where": "QC_C00_integrity_20261210.md section E"},
            ])
        self.assertEqual(ctx.exception.code, "A1_NON_ALLOWLIST_EXCLUSION")
        self.assertEqual(ctx.exception.detail["offenders"][0]["code"], "sample_confounded")

    def test_must_not_fire_true_doublet_exclusion(self):
        rep = q.check_denominator_integrity(10067, [
            {"code": "doublet", "n_cells": 421}, {"code": "low_quality", "n_cells": 12},
            {"code": "empty", "n_cells": 3}])
        self.assertTrue(rep.accepted)
        self.assertEqual(rep.retained_cells, 10067 - 436)
        self.assertEqual(rep.by_code["doublet"], 421)

    def test_forbidden_codes_are_not_silently_allowlisted(self):
        for code in q.FORBIDDEN_EXCLUSION_CODES:
            if code in q.ALLOWED_EXCLUSION_CODES:
                self.fail(f"{code} must not be an allowed exclusion")


class TestA2NumericalInvariants(unittest.TestCase):
    def test_subcluster_sum_must_fire(self):
        with self.assertRaises(q.RuleFailure) as ctx:
            q.check_subcluster_closure(1803, {"sub0": 665, "sub1": 603, "sub2": 366,
                                              "sub3": 128, "sub4": 40})
        self.assertEqual(ctx.exception.code, "A2_SUBCLUSTER_SUM_MISMATCH")
        self.assertEqual(ctx.exception.detail["children_sum"], 1802)

    def test_subcluster_sum_must_not_fire(self):
        rep = q.check_subcluster_closure(1803, {"sub0": 665, "sub1": 603, "sub2": 366,
                                                "sub3": 128, "sub4": 41})
        self.assertTrue(rep.checks["subcluster_closure"])

    def test_sample_attribution_must_fire_on_1675_all_from_rrd(self):
        with self.assertRaises(q.RuleFailure) as ctx:
            q.check_sample_attribution(
                {"sub0-4": {"n": 1675, "all_from": "RRD-ERM1"}},
                {"sub0-4": {"RRD-ERM1": 1674, "PDR-ERM-51": 1}})
        self.assertEqual(ctx.exception.code, "A2_SAMPLE_ATTRIBUTION_MISMATCH")
        # the total 1,675 does add up (665+603+366+41); what is false is "all from RRD":
        # the per-cell table puts 1,674 in RRD-ERM1 and 1 in PDR-ERM-51.
        kinds = {p["kind"] for p in ctx.exception.detail["problems"]}
        self.assertEqual(kinds, {"all_from_false"})

    def test_sample_attribution_must_not_fire(self):
        rep = q.check_sample_attribution(
            {"sub3": {"n": 128, "all_from": "PDR-ERM-210630"}},
            {"sub3": {"PDR-ERM-210630": 128}})
        self.assertTrue(rep.checks["sample_attribution"])
        rep2 = q.check_sample_attribution(
            {"sub0-4": {"n": 1675, "all_from": "RRD-ERM1"}},
            {"sub0-4": {"RRD-ERM1": 1675}})
        self.assertTrue(rep2.checks["sample_attribution"])

    def test_monotonicity_must_fire_on_round2_table(self):
        before = {"CD68": 60.04, "C1QA": 82.53, "TUBA1C": 52.98, "SLC40A1": 57.67}
        after = {"CD68": 60.75, "C1QA": 83.29, "TUBA1C": 53.43, "SLC40A1": 57.90}
        with self.assertRaises(q.RuleFailure) as ctx:
            q.assert_detection_monotone(before, after)
        self.assertEqual(ctx.exception.code, "A2_NON_MONOTONE_DETECTION")
        self.assertEqual(ctx.exception.detail["n_violations"], 4)

    def test_monotonicity_must_not_fire_on_round3_table(self):
        before = {"CD68": 60.04, "MIF": 32.16, "MT-TW": 40.00, "TUBA1C": 52.98,
                  "CD163": 70.04, "C1QA": 82.53}
        after = {"CD68": 50.45, "MIF": 23.10, "MT-TW": 29.06, "TUBA1C": 43.22,
                 "CD163": 62.61, "C1QA": 79.43}
        rep = q.assert_detection_monotone(before, after)
        self.assertTrue(rep.checks["detection_monotone"])
        self.assertLessEqual(rep.detail["max_delta"], 0.0)

    def test_contingency_margin_must_fire(self):
        with self.assertRaises(q.RuleFailure) as ctx:
            q.check_contingency_margins({"n11": 1313, "n10": 490, "n01": 29, "n00": -29})
        self.assertEqual(ctx.exception.code, "A2_CONTINGENCY_MARGIN_MISMATCH")

    def test_contingency_margin_must_not_fire(self):
        rep = q.check_contingency_margins({"n11": 10, "n10": 5, "n01": 7, "n00": 8,
                                           "row1": 15, "row2": 15, "total": 30})
        self.assertTrue(rep.checks["contingency_margins"])


class TestA3AuditUnit(unittest.TestCase):
    def test_must_fire_on_cluster_complement(self):
        with self.assertRaises(q.RuleFailure) as ctx:
            q.assert_marker_defined({"method": "cluster_complement",
                                     "minus_clusters": ["6", "4", "12"],
                                     "claimed_n": 2804})
        self.assertEqual(ctx.exception.code, "A3_CIRCULAR_DEFINITION")

    def test_must_fire_when_assignment_is_the_cluster_label(self):
        cells = [f"c{i}" for i in range(6)]
        assignment = {c: "myeloid" for c in cells}
        clusters = {c: "0" for c in cells}
        with self.assertRaises(q.RuleFailure) as ctx:
            q.assert_marker_defined({"method": "marker_panel", "claimed_n": 6,
                                     "assignment": assignment, "clusters": clusters})
        self.assertEqual(ctx.exception.code, "A3_ASSIGNMENT_IS_CLUSTER_LABEL")

    def test_must_not_fire_on_marker_panel(self):
        decl = {"method": "marker_panel", "claimed_n": 6,
                "assignment": {"a": "myeloid", "b": "myeloid", "c": "T",
                               "d": "fibroblast", "e": "myeloid", "f": "endothelial"},
                "clusters": {"a": "0", "b": "0", "c": "0", "d": "6", "e": "6", "f": "6"}}
        out = q.assert_marker_defined(decl)
        self.assertTrue(out["accepted"])
        self.assertEqual(out["n_assigned"], 6)

    def test_three_way_table_counts(self):
        rows = q.three_way_table(
            {"a": "myeloid", "b": "T", "c": "T"},
            {"a": "0", "b": "0", "c": "4"},
            {"a": "RRD-ERM1", "b": "RRD-ERM1", "c": "PDR-ERM-51"})
        got = {(r["cluster"], r["sample"], r["lineage"]): r["count"] for r in rows}
        self.assertEqual(got[("0", "RRD-ERM1", "myeloid")], 1)
        self.assertEqual(got[("0", "RRD-ERM1", "T")], 1)
        self.assertEqual(got[("4", "PDR-ERM-51", "T")], 1)


class TestR1MinEvidence(unittest.TestCase):
    def test_must_fire_on_c00_as_submitted(self):
        res = q.r1_min_evidence(n_shared=2, panel_size=12, n_shared_top2=1)
        self.assertFalse(res.accept)
        self.assertAlmostEqual(res.coverage, 2 / 12, places=6)
        self.assertEqual(len(res.reasons), 2)          # n_shared and coverage
        self.assertTrue(any("n_shared=2" in r for r in res.reasons))

    def test_must_fire_on_tied_top2(self):
        res = q.r1_min_evidence(n_shared=5, panel_size=12, n_shared_top2=5)
        self.assertFalse(res.accept)
        self.assertTrue(any("margin" in r for r in res.reasons))

    def test_must_not_fire_on_supported_candidate(self):
        res = q.r1_min_evidence(n_shared=8, panel_size=12, n_shared_top2=7)
        self.assertTrue(res.accept)
        self.assertEqual(res.margin, 1)


class TestR2Specificity(unittest.TestCase):
    def test_must_fire_over_specified_kb_label(self):
        out = q.r2_specificity("CL:0000129", "CL:0000235", PARENTS,
                               kb_r1_accept=False, tree_leaf_share=0.61)
        self.assertEqual(out["verdict"], "under_specified")
        self.assertEqual(out["label_cl"], "CL:0000235")

    def test_must_fire_unstable_tree_leaf(self):
        out = q.r2_specificity("CL:0000235", "CL:0000129", PARENTS,
                               kb_r1_accept=True, tree_leaf_share=0.61)
        self.assertEqual(out["verdict"], "under_specified")
        self.assertEqual(out["label_cl"], "CL:0000235")

    def test_must_not_fire_when_specific_label_is_supported(self):
        out = q.r2_specificity("CL:0000129", "CL:0000235", PARENTS,
                               kb_r1_accept=True, tree_leaf_share=0.61)
        self.assertEqual(out["verdict"], "exact")
        out2 = q.r2_specificity("CL:0000235", "CL:0000129", PARENTS,
                                kb_r1_accept=False, tree_leaf_share=0.95)
        self.assertEqual(out2["verdict"], "exact")
        self.assertEqual(out2["label_cl"], "CL:0000129")

    def test_same_term_is_exact(self):
        out = q.r2_specificity("CL:0000235", "CL:0000235", PARENTS, True, 0.9)
        self.assertEqual(out["verdict"], "exact")

    def test_microglia_is_a_descendant_of_macrophage_in_the_real_obo(self):
        obo = q.REPO / "kb/ontology/cl/releases/2026-06-08/cl-base.obo"
        if not obo.exists():
            self.skipTest(f"CL OBO not present at {obo}")
        _terms, parents = q.parse_obo(obo)
        self.assertIn("CL:0000235", q.ancestors("CL:0000129", parents),
                      "microglial cell must be a descendant of macrophage")


class TestR5LabelAxes(unittest.TestCase):
    def test_must_fire_state_used_as_cell_type(self):
        with self.assertRaises(q.RuleFailure) as ctx:
            q.check_label_vocabulary(ALIGN, ["macrophage", "Proliferating"])
        self.assertEqual(ctx.exception.code, "R5_STATE_ON_CELLTYPE_AXIS")
        self.assertEqual(ctx.exception.detail["offenders"][0]["label"], "Proliferating")

    def test_must_not_fire_state_qualifier(self):
        ax = q.label_axes("Mac_DAM_LAM", ALIGN)
        self.assertEqual(ax.cell_type, "macrophage")
        self.assertEqual(ax.state, "Mac_DAM_LAM")
        out = q.check_label_vocabulary(ALIGN, ["macrophage", "microglial cell"])
        self.assertTrue(out["accepted"])
        self.assertFalse(q.label_axes("Proliferating", ALIGN).cell_type)


class TestR6GeneLibrary(unittest.TestCase):
    def test_must_fire_cd68_in_rrd_erm1(self):
        d = q.r6_decide("CD68", "RRD-ERM1", risk_cells=2794, max_count=1, n_ge2=0,
                        observed=9 / 2794, expected=0.45, n_other_cells=5000)
        self.assertEqual(d.verdict, "mask_capture_deficiency")
        self.assertTrue(d.masked)

    def test_must_fire_mif_zero_count_in_rrd_erm1(self):
        d = q.r6_decide("MIF", "RRD-ERM1", risk_cells=2794, max_count=0, n_ge2=0,
                        observed=0.0, expected=0.32, n_other_cells=5000)
        self.assertEqual(d.verdict, "mask_zero_count_ambiguous")
        self.assertTrue(d.masked)

    def test_must_not_fire_igkc_no_matched_context(self):
        d = q.r6_decide("IGKC", "RRD-ERM1", risk_cells=0, max_count=0, n_ge2=0,
                        observed=0.0, expected=0.0, n_other_cells=190)
        self.assertEqual(d.verdict, "undecidable_no_matched_context")
        self.assertFalse(d.masked)

    def test_must_not_fire_xist_sex_linked(self):
        d = q.r6_decide("XIST", "RRD-ERM1", risk_cells=2794, max_count=0, n_ge2=0,
                        observed=0.0, expected=0.35, n_other_cells=5000)
        self.assertEqual(d.verdict, "excluded_sex_linked_control")
        self.assertFalse(d.masked)

    def test_must_not_fire_cd68_in_other_libraries(self):
        d = q.r6_decide("CD68", "PDR-ERM-210630", risk_cells=1200, max_count=6, n_ge2=210,
                        observed=0.60, expected=0.55, n_other_cells=5000)
        self.assertEqual(d.verdict, "usable")
        self.assertFalse(d.masked)

    def test_must_not_fire_lowly_expressed_but_compatible(self):
        d = q.r6_decide("GENE", "LIB", risk_cells=800, max_count=1, n_ge2=0,
                        observed=0.21, expected=0.22, n_other_cells=4000)
        self.assertEqual(d.verdict, "usable")

    def test_label_stability_reports_zero_contribution(self):
        out = q.label_stability({"0": "macrophage"}, {"0": "macrophage"})
        self.assertEqual(out["contribution_to_labels"], 0)
        self.assertEqual(out["changed_labels"], [])


class TestR7ClusterSample(unittest.TestCase):
    def test_must_fire_c00_donor_bound(self):
        out = q.r7_cluster_sample("0", CLUS_SAMPLES["0"], TOTALS, N_CELLS)
        self.assertEqual(out["claim_scope"], "donor_bound")
        self.assertLess(out["hill_n2"], 2.0)
        self.assertAlmostEqual(out["max_sample_share"], 0.928, places=3)
        self.assertFalse(out["veto"])                  # reporting layer: no veto
        self.assertEqual(out["denominator_effect"], "none")

    def test_must_fire_c01_that_the_old_share_threshold_missed(self):
        out = q.r7_cluster_sample("1", CLUS_SAMPLES["1"], TOTALS, N_CELLS)
        self.assertLess(out["max_sample_share"], 0.80)  # old gate would have passed it
        self.assertEqual(out["claim_scope"], "donor_bound")   # N2 gate catches it
        self.assertLess(out["hill_n2"], 2.0)

    def test_must_fire_c11_donor_limited(self):
        out = q.r7_cluster_sample("11", CLUS_SAMPLES["11"], TOTALS, N_CELLS)
        self.assertEqual(out["claim_scope"], "donor_limited")
        self.assertTrue(2.0 <= out["hill_n2"] < 3.0)

    def test_must_not_fire_single_donor_cycling_group_keeps_its_name(self):
        out = q.r7_cluster_sample("cyc41", CLUS_SAMPLES["cyc41"], TOTALS, N_CELLS)
        self.assertEqual(out["claim_scope"], "donor_bound")
        self.assertFalse(out["veto"])                  # a name is still allowed
        self.assertNotIn("naming_blocked", out)

    def test_cross_sample_supported(self):
        counts = {s: max(1, int(v / 3)) for s, v in TOTALS.items()}
        out = q.r7_cluster_sample("x", counts, TOTALS, N_CELLS)
        self.assertEqual(out["claim_scope"], "cross_sample_supported")

    def test_bh_adjust_known_values(self):
        p = [0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216]
        qv = q.bh_adjust(p)
        self.assertAlmostEqual(qv[0], 0.01, places=10)
        self.assertAlmostEqual(qv[9], 0.216, places=10)
        for i in range(1, len(qv)):
            self.assertLessEqual(qv[i - 1], qv[i] + 1e-12)


class TestAdjudicationComposition(unittest.TestCase):
    """R1 x R2 x R5 composed -- the layer that produces the comparison-table verdict."""

    @classmethod
    def setUpClass(cls):
        obo = q.REPO / "kb/ontology/cl/releases/2026-06-08/cl-base.obo"
        if not obo.exists():
            raise unittest.SkipTest(f"CL OBO not present at {obo}")
        cls.terms, cls.parents = q.parse_obo(obo)
        cls.align = json.load(open(q.KB_ALIGN, encoding="utf-8"))["labels"]
        cls.lib = str(q.KB_MARKERS / "markers_membrane_v1.json")

    def _rec(self, cell_type, n_shared, n_top2, library=None, states=None):
        return {"kb_marker": {
            "celltype_ranking": [
                {"cell_type": cell_type, "n_shared": n_shared,
                 "library": library or self.lib, "shared_genes": []},
                {"cell_type": "Fibroblast", "n_shared": n_top2,
                 "library": library or self.lib, "shared_genes": []}],
            "state_annotations": states or []}}

    def test_c00_path_downgrades_to_macrophage_and_records_the_error(self):
        adj = q.adjudicate_cluster(self._rec("Microglia", 2, 1), "CL:0000235", 0.607,
                                   self.parents, self.align)
        self.assertEqual(adj.verdict, "under_specified")
        self.assertEqual(adj.label_cl, "CL:0000235")
        self.assertEqual(adj.kb_error_class, "over_specification_unsupported+tissue_unverified")
        self.assertFalse(adj.in_numerator)
        adj_v = q.adjudicate_cluster(self._rec("Microglia", 2, 1), "CL:0000235", 0.607,
                                     self.parents, self.align, tissue_state="verified")
        self.assertEqual(adj_v.kb_error_class, "over_specification_tissue_incompatible")

    def test_supported_microglia_would_be_exact(self):
        adj = q.adjudicate_cluster(self._rec("Microglia", 8, 1), "CL:0000235", 0.607,
                                   self.parents, self.align)
        self.assertEqual(adj.verdict, "exact")
        self.assertEqual(adj.label_cl, "CL:0000129")

    def test_tree_more_specific_unstable_is_under_specified_without_kb_error(self):
        adj = q.adjudicate_cluster(self._rec("Endo", 8, 1), "CL:1000414", 0.608,
                                   self.parents, self.align)
        self.assertEqual(adj.verdict, "under_specified")
        self.assertEqual(adj.label_cl, "CL:0000115")
        self.assertEqual(adj.kb_error_class, "")

    def test_state_program_supplies_identity_and_keeps_the_qualifier(self):
        rec = {"kb_marker": {"celltype_ranking": [], "state_annotations": [
            {"cell_type": "Mac_DAM_LAM", "n_shared": 7,
             "library": str(q.KB_MARKERS / "markers_membrane_v1.json"),
             "shared_genes": ["GPNMB", "TREM2"]}]}}
        adj = q.adjudicate_cluster(rec, "CL:0000235", 0.96, self.parents, self.align)
        self.assertEqual(adj.verdict, "exact")
        self.assertEqual(adj.identity.source, "state_program_parent")
        self.assertEqual(adj.identity.state, "Mac_DAM_LAM")
        self.assertIn("state: Mac_DAM_LAM", adj.reason)

    def test_state_only_cluster_abstains_on_the_type_axis(self):
        rec = {"kb_marker": {"celltype_ranking": [
            {"cell_type": "Proliferating", "n_shared": 7,
             "library": str(q.KB_MARKERS / "markers_membrane_v1.json"),
             "shared_genes": []}]}}
        adj = q.adjudicate_cluster(rec, "CL:0000235", 0.79, self.parents, self.align)
        self.assertEqual(adj.verdict, "abstain")
        self.assertEqual(adj.identity.source, "phenotype_no_cl")

    def test_unsupported_top1_without_ancestor_relation_abstains(self):
        adj = q.adjudicate_cluster(self._rec("Mono_Classical", 2, 2), "CL:0000235", 0.932,
                                   self.parents, self.align)
        self.assertEqual(adj.verdict, "abstain")
        self.assertEqual(adj.kb_error_class, "unsupported_name")


class TestInventory(unittest.TestCase):
    def test_every_rule_documented(self):
        for code in ("A1", "A2.1", "A2.2", "A2.3", "A2.4", "A3", "R1", "R2", "R5",
                     "R6", "R7"):
            self.assertIn(code, q.RULES)


if __name__ == "__main__":
    unittest.main(verbosity=2)