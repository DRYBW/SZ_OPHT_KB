#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 9: build the evaluation-version registry (8-tuple per reading)
and its JSON schema.

Writes:
  tables/01_EVAL_VERSION_MATRIX_REGISTRY.tsv
  01_EVAL_VERSION_MATRIX_SCHEMA_v1.json
"""
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

TAB = os.path.join(HERE, "tables")

CL_VER = "cl/releases/2026-06-08|cl-base.obo|c6274fb65cdf740b983a06b74cb678814249d7f8e580c2ec9de54bf204a2b1c7"
PRED_MAP_V2 = "CN-v2__leaf_to_cl.json sha256:d2ec0244"
PRED_MAP_R1 = "CN-v4_R1 = same CN-v2 leaf->CL map, 3 new leaves unresolved (name-resolution program) sha256:d2ec0244"
PRED_MAP_R2 = "CN-v4_R2 = CN-v2 leaf->CL map + 3 new corneal leaves -> CL:0000575 (dev concept fallback)"
PROD_ALIGN = "production_alignment_v1.3 (markers_cl_alignment_v2_unified.json sha256:cd05ad71)"
EVALMAP_V1 = "markers_cl_eval_mapping_v1.0 sha256:e73b1ec6"
TRUTH_A4 = "LABEL_MAP_A4_v1.tsv (sha256:e4e44309) / eval_truth_map_A4_v1.0.tsv (sha256:2061e86f, values identical)"
TRUTH_REG8 = "W7_BEFORE_AFTER_PER_CLUSTER.tsv truth_cl (sha256:dff42f18)"
TRUTH_REG28 = "CL exact-name map from cl-base.obo (no separate file)"
REL = "atomic six-way + wide_v1 = exact+predicted_ancestor+predicted_descendant; strict_exact_only_v1 = exact"


def rd(name):
    return list(csv.DictReader(open(os.path.join(TAB, name), encoding="utf-8"), delimiter="\t"))


def main():
    rows = []
    # --- A4 frozen, cluster + cell ---
    for r in rd("02_A4_ATOMIC_DECOMP.tsv"):
        rows.append(dict(eval_id=f"A4/FROZEN/{r['arm']}/cluster", corpus="A4 (GSE299152)",
                         arm=r["arm"], predictor_version=r["arm"],
                         reference_tree_version="CN-v2 (ref sha 9bfe7467)" if r["arm"].startswith("tree") else "none",
                         predicted_label_mapping_version=PROD_ALIGN if r["arm"] in ("kb", "baseline") else PRED_MAP_V2,
                         truth_label_mapping_version=TRUTH_A4, cl_version=CL_VER,
                         relation_criterion=REL, evaluation_unit="cluster (N=18)",
                         denominator_policy="all 18 clusters; abstain+unmappable in denominator",
                         wide_reading=r["wide_n"], wide_pct=r["wide_pct"],
                         strict_exact_only=r["strict_exact_only_n"],
                         strict_same_plus_pred_ancestor=r["strict_same_plus_pred_ancestor_n"],
                         is_main_track="YES", source="p0_4_external_run/08_score/FIVE_CATEGORY.tsv"))
    for r in rd("02_A4_CELL_ATOMIC_DECOMP.tsv"):
        rows.append(dict(eval_id=f"A4/FROZEN/{r['arm']}/cell", corpus="A4 (GSE299152)",
                         arm=r["arm"], predictor_version=r["arm"],
                         reference_tree_version="CN-v2 (ref sha 9bfe7467)" if r["arm"].startswith("tree") else "none",
                         predicted_label_mapping_version=PROD_ALIGN if r["arm"] in ("kb", "baseline") else PRED_MAP_V2,
                         truth_label_mapping_version=TRUTH_A4, cl_version=CL_VER,
                         relation_criterion=REL, evaluation_unit="cell (N=22042)",
                         denominator_policy="22,042 author-labelled QC-passed cells; abstain+unmappable in denominator",
                         wide_reading=r["wide_n"], wide_pct=r["wide_pct"],
                         strict_exact_only=r["strict_exact_only_n"],
                         strict_same_plus_pred_ancestor="",
                         is_main_track="YES", source="p0_4_external_run/08_score/FIVE_CATEGORY.tsv"))

    # --- A4 posthoc EVAL_MAPPING_v1 ---
    for r in rd("02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv"):
        rows.append(dict(eval_id=f"A4/EVALMAPv1/{r['arm']}/{r['unit']}", corpus="A4 (GSE299152)",
                         arm=r["arm"], predictor_version=r["arm"],
                         reference_tree_version="CN-v2 (ref sha 9bfe7467)" if r["arm"].startswith("tree") else "none",
                         predicted_label_mapping_version=EVALMAP_V1 if r["arm"] in ("kb", "baseline") else PRED_MAP_V2,
                         truth_label_mapping_version=TRUTH_A4, cl_version=CL_VER,
                         relation_criterion=REL, evaluation_unit=f"{r['unit']} (N={r['denominator']})",
                         denominator_policy="all inputs; abstain+unmappable in denominator",
                         wide_reading=r["wide_n"], wide_pct=r["wide_pct"],
                         strict_exact_only=r["strict_exact_only_n"],
                         strict_same_plus_pred_ancestor="",
                         is_main_track="NO (post-hoc single column)",
                         source="evalmap_land/05_A4_POSTHOC_EVALMAP_V1_READINGS.tsv"))

    # --- A4 CN-v4 R1/R2 (cluster) ---
    t04 = list(csv.DictReader(open(
        "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/tables/T04_A4_CN_V4_PER_CLUSTER_DEV.tsv",
        encoding="utf-8"), delimiter="\t"))
    for tag, col, pmap in (("CN-v4_R1", "cnv4_pred_cl_R1_namemap", PRED_MAP_R1),
                           ("CN-v4_R2", "cnv4_pred_cl_R2_conceptfallback", PRED_MAP_R2)):
        c = collections.Counter()
        for r in t04:
            rel, _ = LA.atomic_relation(r["truth_cl"], (r[col] or ""), has_prediction=bool(r["cnv4_leaf"]))
            c[rel] += 1
        w = c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"]
        rows.append(dict(eval_id=f"A4/CNv4/{tag}/cluster", corpus="A4 (GSE299152)",
                         arm="CN-v4", predictor_version="CN-v4",
                         reference_tree_version="CN-v4 (cn_ref_v4.h5ad sha256:5545ae1c)",
                         predicted_label_mapping_version=pmap,
                         truth_label_mapping_version=TRUTH_A4, cl_version=CL_VER,
                         relation_criterion=REL, evaluation_unit="cluster (N=18)",
                         denominator_policy="all 18 clusters; abstain+unmappable in denominator",
                         wide_reading=w, wide_pct=round(100 * w / 18, 2),
                         strict_exact_only=c["exact"],
                         strict_same_plus_pred_ancestor=c["exact"] + c["predicted_ancestor"],
                         is_main_track="NO (dev/post-hoc single column)",
                         source="cn_v4_dev/tables/T04_A4_CN_V4_PER_CLUSTER_DEV.tsv"))

    # --- reg8 ---
    for r in rd("02_REG8_ATOMIC_DECOMP.tsv"):
        rows.append(dict(eval_id=f"REG8/{r['arm']}/cluster", corpus="8-volume 150-cluster surface (7 human volumes)",
                         arm=r["arm"], predictor_version=r["arm"],
                         reference_tree_version="CN-v2 (ref sha 9bfe7467)" if r["arm"] != "CN-v4_R1" and r["arm"] != "CN-v4_R2" else "CN-v4 (sha256:5545ae1c)",
                         predicted_label_mapping_version={"CN-v2": PRED_MAP_V2, "CN-v4_R1": PRED_MAP_R1, "CN-v4_R2": PRED_MAP_R2}[r["arm"]],
                         truth_label_mapping_version=TRUTH_REG8, cl_version=CL_VER,
                         relation_criterion=REL + "; strict_same_plus_pred_ancestor_v1 is the historical 8-vol strict",
                         evaluation_unit="cluster (N=150)",
                         denominator_policy="all 150 clusters; abstain+unmappable in denominator",
                         wide_reading=r["wide_n"], wide_pct=r["wide_pct"],
                         strict_exact_only=r["strict_exact_only_n"],
                         strict_same_plus_pred_ancestor=r["strict_same_plus_pred_ancestor_n"],
                         is_main_track="regression-only",
                         source="cn_v4_dev/tables/T05_REG8_PER_CLUSTER_CNV4_VS_CNV2.tsv"))

    # --- reg28 ---
    r28 = rd("03_REG28_ATOMIC_PER_VOL.tsv")
    for arm in ("CN-v2", "CN-v4_R1", "CN-v4_R2"):
        rs = [x for x in r28 if x["arm"] == arm]
        n = sum(int(x["n_cells"]) for x in rs)
        ex = sum(int(x["exact"]) for x in rs)
        pa = sum(int(x["predicted_ancestor"]) for x in rs)
        pd = sum(int(x["predicted_descendant"]) for x in rs)
        rows.append(dict(eval_id=f"REG28/{arm}/cell", corpus="28-volume corpus (1,511,831 cells)",
                         arm=arm, predictor_version=arm,
                         reference_tree_version="CN-v2 (ref sha 9bfe7467)" if arm == "CN-v2" else "CN-v4 (sha256:5545ae1c)",
                         predicted_label_mapping_version={"CN-v2": PRED_MAP_V2, "CN-v4_R1": PRED_MAP_R1, "CN-v4_R2": PRED_MAP_R2}[arm],
                         truth_label_mapping_version=TRUTH_REG28, cl_version=CL_VER,
                         relation_criterion=REL, evaluation_unit="cell (N=1,511,831)",
                         denominator_policy="all cells; abstain+unmappable in denominator",
                         wide_reading=ex + pa + pd, wide_pct=round(100 * (ex + pa + pd) / n, 2),
                         strict_exact_only=ex, strict_same_plus_pred_ancestor=ex + pa,
                         is_main_track="regression-only",
                         source="cn_v4_dev/tables/T06_REG28_PER_VOLUME_PAIRED.tsv + 03_REG28_ATOMIC_PER_VOL.tsv"))

    cols = ["eval_id", "corpus", "arm", "predictor_version", "reference_tree_version",
            "predicted_label_mapping_version", "truth_label_mapping_version", "cl_version",
            "relation_criterion", "evaluation_unit", "denominator_policy",
            "wide_reading", "wide_pct", "strict_exact_only", "strict_same_plus_pred_ancestor",
            "is_main_track", "source"]
    with open(os.path.join(TAB, "01_EVAL_VERSION_MATRIX_REGISTRY.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})
    print("[registry] rows", len(rows))

    schema = {
        "schema": "eyekb-eval-version-matrix/1.0",
        "created": "2026-12-23",
        "card": "t_711dffd2 (AGENT_ROLE)",
        "rule": "every reported number must carry the full 8-tuple (or an eval_id from the registry)",
        "fields": {
            "predictor_version": "which annotator produced the call (KB default annotator / CN-v2 / CN-v4 / fair marker-overlap baseline / CN-v3 diagnostic)",
            "reference_tree_version": "which reference tree the predictor used (none for KB/baseline)",
            "predicted_label_mapping_version": "how predicted labels are turned into CL ids (leaf->CL map for trees; label->CL alignment / EVAL_MAPPING_v1 for label-name predictors)",
            "truth_label_mapping_version": "how truth labels are turned into CL ids (per-corpus truth map)",
            "cl_version": "frozen Cell Ontology release + sha256",
            "relation_criterion": "atomic relation taxonomy + metric definition (and any guard / hop cap)",
            "evaluation_unit": "cluster / cell / (volume/stratum descriptive only)",
            "denominator_policy": "what N is and whether abstain/unmappable stay in N"
        },
        "non_comparable_examples": [
            "A4/EVALMAPv1/KB/cluster vs A4/FROZEN/KB/cluster (truth same, evaluation label mapping differs)",
            "A4/CNv4/CN-v4_R1/cluster vs A4/CNv4/CN-v4_R2/cluster (predicted leaf->CL mapping differs)"
        ],
        "two_distinct_interventions": {
            "EVAL_MAPPING_v1": {
                "side": "evaluation side (label -> CL alignment used when scoring a label-name predictor)",
                "affects": "KB arm and fair marker-overlap baseline (their predictions are label names)",
                "does_not_affect": "tree arms (they predict CL ids via leaf->CL map)",
                "scope": "91-label candidate universe; 1 production kept_separate label resolved (conjunctival epithelial cell -> CL:1000432); truth map unchanged",
                "sha256": "e73b1ec681febafd43e722d6ab7243ef5ad68d2d1f7dc88127a148dbda00bf8f"
            },
            "CNv4_R1_R2": {
                "side": "predicted side (reference leaf -> CL id)",
                "affects": "CN-v4 tree arm only",
                "scope": "3 new corneal epithelial leaves (Corneal_superficial_TDC / Corneal_suprabasal_PMC / Corneal_basal_lTAC)",
                "R1": "name-resolution program, same build as CN-v2 leaf map -> the 3 new leaves unresolved (no CL)",
                "R2": "dev concept fallback: 3 new leaves -> CL:0000575 (declared post-hoc, not a frozen eval mapping)",
                "truth_map_changed": False
            }
        },
        "forbidden_phrasings": [
            "unqualified 'strict accuracy' for any of the three historical definitions",
            "treating EVAL_MAPPING_v1 and CN-v4 R1/R2 as one intervention or adding their effects",
            "comparing numbers whose 8-tuples differ without saying so"
        ]
    }
    json.dump(schema, open(os.path.join(HERE, "01_EVAL_VERSION_MATRIX_SCHEMA_v1.json"), "w",
                           encoding="utf-8"), ensure_ascii=False, indent=2)
    print("[schema] written")


if __name__ == "__main__":
    main()
