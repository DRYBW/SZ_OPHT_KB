#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build a small synthetic result directory so the renderer can be exercised without CX04.

Two fixtures are produced from the same evidence file:

  fixture_eval/       evidence + comparison_table.csv   -> evaluation mode
  fixture_evidence/   evidence only                     -> evidence mode

The cluster shapes are taken from what the pipeline actually emits (candidate ranking with the
library path per entry, confidence rules, tissue composition block), including the defect this
round is about: a concept repeated across three libraries.
"""
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent

CLUSTERS = [
    {"cluster": "0", "n_cells": 1200, "fraction_pct": 40.0,
     "top_genes": ["RHO", "GNAT1", "NRL", "PDE6A"],
     "kb_marker": {"celltype_ranking": [
         {"cell_type": "Rod", "n_shared": 3, "shared_genes": ["RHO", "GNAT1", "NRL"],
          "library": "/kb/markers/markers_v4.1_clean.json"},
         {"cell_type": "retina_interneuron::Rod", "n_shared": 3, "shared_genes": ["RHO", "GNAT1", "NRL"],
          "library": "/kb/markers/markers_v5_retina_interneuron.json"},
         {"cell_type": "retina_v6::Rod", "n_shared": 3, "shared_genes": ["RHO", "GNAT1", "NRL"],
          "library": "/kb/markers/markers_v6_retina_repair.json"}],
         "unranked_candidates": []},
     "tissue_composition": {"baseline_entry_id": "baseline_human_retina",
                            "observed_vs_baseline": {"flag": "within_iqr", "observed_pct": 40.0,
                                                     "donor_iqr_pct": [30.0, 55.0],
                                                     "donor_median_pct": 42.0,
                                                     "donor_range_pct": [20.0, 70.0],
                                                     "candidate": "Rod"}},
     "literature": {"per_celltype": {"Rod": {"results": [
         {"pmid": "31712411", "journal": "PNAS", "year": "2019",
          "snippet": "RHO and GNAT1 mark rod photoreceptors in the human retina."}]}}},
     "confidence": "evidence_consistent",
     "confidence_rules_fired": [
         "marker_candidate+within_baseline+literature_present",
         "same_concept_multiple_sources: Rod is carried by 3 libraries "
         "(markers_v4.1_clean, markers_v5_retina_interneuron, markers_v6_retina_repair); "
         "provenance, not a competing candidate"]},

    {"cluster": "1", "n_cells": 900, "fraction_pct": 30.0,
     "top_genes": ["BC", "HC", "GRIK1", "ONECUT1"],
     "kb_marker": {"celltype_ranking": [
         {"cell_type": "BC", "n_shared": 2, "shared_genes": ["GRIK1", "WFDC1"],
          "library": "/kb/markers/markers_v4.1_clean.json"},
         {"cell_type": "HC", "n_shared": 2, "shared_genes": ["ONECUT1", "CALB1"],
          "library": "/kb/markers/markers_v4.1_clean.json"}],
         "unranked_candidates": []},
     "tissue_composition": {"baseline_entry_id": "baseline_human_retina",
                            "observed_vs_baseline": {"flag": "within_range_outside_iqr",
                                                     "observed_pct": 30.0,
                                                     "donor_iqr_pct": [8.0, 14.0],
                                                     "donor_median_pct": 11.0,
                                                     "donor_range_pct": [4.0, 35.0],
                                                     "candidate": "BC"}},
     "literature": {"per_celltype": {"BC": {"results": [
         {"pmid": "34006945", "journal": "Sci Rep", "year": "2021",
          "snippet": "Bipolar cells were annotated using GRIK1 and WFDC1."}]}}},
     "confidence": "mixed_or_insufficient",
     "confidence_rules_fired": ["candidate_tie: top1/top2 tied on shared-gene count"]},

    {"cluster": "2", "n_cells": 900, "fraction_pct": 30.0,
     "top_genes": ["PECAM1", "VWF"],
     "kb_marker": {"celltype_ranking": [], "unranked_candidates": ["Endo"]},
     "tissue_composition": {"baseline_entry_id": "baseline_human_retina",
                            "observed_vs_baseline": {"flag": "no_baseline_row"}},
     "literature": {"per_celltype": {}},
     "confidence": "needs_review",
     "confidence_rules_fired": ["no_named_marker_candidates", "no_literature_results"]},
]

CSV = """cluster,n_cells,verdict,ref_cell_type,ref_cell_type_top3,ref_author,pred_top1,pred_n_shared,ref_family,pred_family
0,1200,✅一致,rod photoreceptor cell,rod photoreceptor cell(1200),Author A,Rod,3,rod,rod
1,900,❌不一致,bipolar cell,bipolar cell(700);horizontal cell(200),Author A,BC,2,bipolar,bipolar
2,900,❓混合/低信息,endothelial cell,endothelial cell(900),Author A,,,endothelial,
"""


def build(name, with_csv):
    d = ROOT / name
    if d.exists():
        shutil.rmtree(d)
    (d / "figures").mkdir(parents=True)
    ev = {"schema": "eyekb-annotation-evidence/1.0", "generated_at": "2026-11-16T00:00:00",
          "inputs": {"species": "human", "tissue": "retina"}, "clusters": CLUSTERS}
    (d / "annotation_evidence_report.json").write_text(
        json.dumps(ev, ensure_ascii=False, indent=1), encoding="utf-8")
    if with_csv:
        (d / "comparison_table.csv").write_text(CSV, encoding="utf-8")
    # two tiny placeholder figures: the renderer only trims and embeds them
    from PIL import Image, ImageDraw
    for stem, size in (("umap_compare", (400, 500)), ("cluster_composition", (400, 240))):
        im = Image.new("RGB", size, "white")
        dr = ImageDraw.Draw(im)
        dr.rectangle([40, 40, size[0] - 40, size[1] // 2 - 20], outline="black")
        dr.rectangle([40, size[1] // 2 + 20, size[0] - 40, size[1] - 40], outline="black")
        im.save(d / "figures" / (stem + ".png"))
    print("built", d)


if __name__ == "__main__":
    build("fixture_eval", True)
    build("fixture_evidence", False)