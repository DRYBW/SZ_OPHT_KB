#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 10: taxonomy / metric catalog / historical strict crosswalk
machine-readable files.

Writes:
  tables/02_HISTORICAL_STRICT_TRANSLATION.tsv
  tables/02_METRIC_CATALOG.tsv
  02_ATOMIC_RELATION_TAXONOMY_v1.json
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(HERE, "tables")

ATOMIC = [
    ("exact", "truth_cl == pred_cl (identical Cell Ontology term)",
     "counts in wide_v1 and in strict_exact_only_v1"),
    ("predicted_ancestor", "pred_cl is an is_a ancestor of truth_cl (prediction is the coarser term)",
     "counts in wide_v1; counts in strict_same_plus_pred_ancestor_v1; NOT in strict_exact_only_v1"),
    ("predicted_descendant", "pred_cl is an is_a descendant of truth_cl (prediction is the finer term)",
     "counts in wide_v1 only"),
    ("incompatible_branch", "both sides carry a CL term but no is_a relationship either way",
     "not counted in any concordance metric"),
    ("abstain", "the system returned no prediction at all (no candidate / no leaf)",
     "kept in the denominator N; not counted in wide/strict"),
    ("unmappable", "a prediction exists but cannot be resolved to a CL id, and/or the truth label has no CL id (side recorded separately: pred / truth / both)",
     "kept in the denominator N; not counted in wide/strict"),
]

STRICT_ROWS = [
    {"place": "8卷 150 簇 tree 臂（含 7 卷 CN-v2 重放）",
     "historical_label": "严",
     "definition_as_written": "strict = same | pred_ancestor",
     "source": "cn_v4_dev/scripts/04_score_reg8.py L14; all_trees_all_volumes_20261208/score_all.py docstring",
     "atomic_components": "exact + predicted_ancestor",
     "machine_readable_name": "strict_same_plus_pred_ancestor_v1",
     "example": {"CN-v2": "47/150 = 31.33%", "CN-v4_R2": "48/150 = 32.00%"},
     "note": "asymmetric: ancestor counts, descendant does NOT"},
    {"place": "A4 冻结主表（KB / tree_cnv2 / baseline / tree_cnv3 四臂）",
     "historical_label": "严（same）",
     "definition_as_written": "strict = same_cl only",
     "source": "coord_20261221/EVAL_PROTOCOL_M1_20261221.md §3.2 严格档 = same_cl / N; p0_4_external_run/08_score/FIVE_CATEGORY.tsv strict_n",
     "atomic_components": "exact",
     "machine_readable_name": "strict_exact_only_v1",
     "example": {"CN-v2": "11/18 = 61.11%", "kb": "7/18 = 38.89%"},
     "note": "same name '严' as 8-volume but a STRICTER set (same only)"},
    {"place": "28 卷 1,511,831 细胞（CN-v2 重放 / CN-v4 R1 / R2）",
     "historical_label": "严（材料未给完整定义）",
     "definition_as_written": "not stated in the material; in the implementation strict = same_cl only",
     "source": "cn_v4_dev/scripts/06_score_reg28.py L94 strict = lambda v: v == 'same_cl'",
     "atomic_components": "exact",
     "machine_readable_name": "strict_exact_only_v1",
     "example": {"CN-v2": "297,321 = 19.67%", "CN-v4_R2": "312,007 = 20.64%"},
     "note": "recovered from code, not from the material; matches eval protocol strict"},
]

METRICS = [
    {"metric_name": "wide_v1", "status": "carrying (主轨)",
     "atomic_components": "exact + predicted_ancestor + predicted_descendant",
     "notes": "IDENTICAL in all three places historically ('宽' = same+subsumed / same+anc+desc). Safe to combine across corpora only when the 8-tuple is otherwise identical.",
     "forbidden": "calling it plain 'accuracy'"},
    {"metric_name": "strict_exact_only_v1", "status": "parallel only (并列；不得承重/不得判阴性)",
     "atomic_components": "exact",
     "notes": "the A4 and 28-volume historical '严'", "forbidden": "'strict accuracy' without qualifier"},
    {"metric_name": "strict_same_plus_pred_ancestor_v1", "status": "parallel only (并列；不得承重/不得判阴性)",
     "atomic_components": "exact + predicted_ancestor",
     "notes": "the 8-volume historical '严'; asymmetric (predicted_descendant excluded)",
     "forbidden": "comparing it to strict_exact_only_v1 as if they were the same metric"},
    {"metric_name": "coverage_v1", "status": "mandatory companion",
     "atomic_components": "exact + predicted_ancestor + predicted_descendant + incompatible_branch = N - abstain - unmappable",
     "notes": "from EVAL_PROTOCOL §3.2 Coverage", "forbidden": ""},
    {"metric_name": "conditional_concordance_v1", "status": "optional companion",
     "atomic_components": "wide_v1 / coverage_v1",
     "notes": "must always be reported together with the raw five/six-way breakdown and the full-input denominator N",
     "forbidden": "reporting it alone as the main number"},
]

TAXONOMY = {
    "schema": "eyekb-atomic-cl-relation/1.0",
    "created": "2026-12-23",
    "card": "t_711dffd2",
    "precedence": ["if pred has no CL -> abstain (no prediction) or unmappable(side=pred) if a prediction exists",
                   "elif truth has no CL -> unmappable (side=truth; both if also pred missing)",
                   "elif truth_cl == pred_cl -> exact",
                   "elif pred_cl is an is_a ancestor of truth_cl -> predicted_ancestor (hops = shortest is_a distance)",
                   "elif pred_cl is an is_a descendant of truth_cl -> predicted_descendant (hops)",
                   "else incompatible_branch"],
    "atomic_relations": [{"name": n, "definition": d, "metric_role": r} for n, d, r in ATOMIC],
    "crosswalk": {
        "A4_5bucket": {"same_cl": "exact", "subsumed": "predicted_ancestor|predicted_descendant",
                       "mismatch": "incompatible_branch", "abstain": "abstain",
                       "unmappable": "unmappable (side=truth or pred)"},
        "28vol_relate": {"same_cl": "exact", "subsumed": "predicted_ancestor|predicted_descendant",
                         "mismatch": "incompatible_branch",
                         "abstain (relate: pred CL missing)": "unmappable (side=pred) [note: NOT no-prediction]",
                         "unmappable (truth missing)": "unmappable (side=truth)"},
        "reg8_kind": {"same": "exact", "pred_ancestor": "predicted_ancestor",
                      "pred_descendant": "predicted_descendant", "off_branch": "incompatible_branch",
                      "no_answer (leaf has no CL)": "unmappable (side=pred)",
                      "unmappable_truth": "unmappable (side=truth)"},
    },
    "naming_fix": "the three historical vocabularies disagreed on whether a prediction-carrying-no-CL is called 'abstain'/'no_answer'/'unmappable'; the new taxonomy calls it unmappable(side=pred) and reserves abstain for 'no prediction at all'",
}


def main():
    with open(os.path.join(TAB, "02_HISTORICAL_STRICT_TRANSLATION.tsv"), "w",
              encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["place", "historical_label", "definition_as_written",
                                          "source", "atomic_components", "machine_readable_name",
                                          "example", "note"], delimiter="\t")
        w.writeheader()
        for r in STRICT_ROWS:
            rr = dict(r)
            rr["example"] = json.dumps(r["example"], ensure_ascii=False)
            w.writerow(rr)

    with open(os.path.join(TAB, "02_METRIC_CATALOG.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["metric_name", "status", "atomic_components", "notes", "forbidden"],
                           delimiter="\t")
        w.writeheader()
        w.writerows(METRICS)

    json.dump(TAXONOMY, open(os.path.join(HERE, "02_ATOMIC_RELATION_TAXONOMY_v1.json"), "w",
                             encoding="utf-8"), ensure_ascii=False, indent=2)
    print("written: 02_HISTORICAL_STRICT_TRANSLATION.tsv, 02_METRIC_CATALOG.tsv, 02_ATOMIC_RELATION_TAXONOMY_v1.json")


if __name__ == "__main__":
    main()
