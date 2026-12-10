#!/usr/bin/env python3
"""Build kb/baselines/membrane.json — composition reference for PDR fibrovascular membrane.

WHY THIS FILE IS MARKED "single_cohort"
---------------------------------------
The only human fibrovascular-membrane scRNA-seq counts available locally are GSE165784
(6 libraries: 5 PDR + 1 PVR).  That cohort is also the object being assessed on this line,
so its composition cannot be used as an independent population prior without circularity.
This file therefore stores the numbers, labels them `single_cohort_reference`, and refuses
to emit any interval that could be mistaken for a donor-population envelope.

Every number below is computed from two on-disk tables; nothing is typed in.
    data/cluster_meta.tsv      <- per-cluster verdict + identity after the 2026-12-10 fixes
    data/donor_composition.tsv <- per-donor per-cluster cell counts

Recompute:  python3 build_membrane_baseline.py
"""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT_JSON = Path("/mnt/D/EyeKB/kb/baselines/membrane.json")
OUT_MD = Path("/mnt/D/EyeKB/kb/baselines/membrane.md")

STATE_QUALIFIER = " (Mac_DAM_LAM state)"


def identity_of(pred_top1) -> str:
    """Strip the state qualifier: a state is never a cell type.
    An empty prediction (the proliferation cluster) becomes 'unresolved', never NaN."""
    if pred_top1 is None or (isinstance(pred_top1, float) and pred_top1 != pred_top1):
        return "unresolved"
    s = str(pred_top1).strip()
    if not s or s.lower() == "nan":
        return "unresolved"
    return s[: -len(STATE_QUALIFIER)] if s.endswith(STATE_QUALIFIER) else s


def main() -> int:
    meta = pd.read_csv(DATA / "cluster_meta.tsv", sep="\t")
    comp = pd.read_csv(DATA / "donor_composition.tsv", sep="\t")

    need = {"cluster", "n_cells", "pred_top1", "verdict"}
    if not need.issubset(meta.columns):
        print(f"FAIL: cluster_meta.tsv missing {need - set(meta.columns)}")
        return 1
    if not {"sample", "cluster", "n", "donor_n"}.issubset(comp.columns):
        print("FAIL: donor_composition.tsv missing columns")
        return 1

    meta["identity"] = meta["pred_top1"].map(identity_of)
    id_by_cluster = dict(zip(meta["cluster"], meta["identity"]))
    verdict_by_cluster = dict(zip(meta["cluster"], meta["verdict"]))

    comp["identity"] = comp["cluster"].map(id_by_cluster)
    if comp["identity"].isna().any():
        print("FAIL: some donor rows map to no cluster meta")
        return 1

    samples = sorted(comp["sample"].unique())
    n_donors = len(samples)

    # per donor x identity percentage, then summarise across donors
    per_donor = (
        comp.groupby(["sample", "identity"], as_index=False)["n"]
        .sum()
        .merge(comp.groupby("sample", as_index=False)["donor_n"].first(), on="sample")
    )
    per_donor["pct"] = 100.0 * per_donor["n"] / per_donor["donor_n"]

    classes = []
    for ident, g in per_donor.groupby("identity"):
        present = g[g["n"] > 0]
        cells = int(comp.loc[comp["identity"] == ident, "n"].sum())
        clusters = sorted(
            int(c) for c in meta.loc[meta["identity"] == ident, "cluster"]
        )
        verdicts = sorted({verdict_by_cluster[c] for c in clusters})
        classes.append(
            {
                "class": ident,
                "n_cells": cells,
                "clusters": clusters,
                "verdicts_across_clusters": verdicts,
                "n_donors_detected": int(len(present)),
                "donor_median_pct": round(float(g["pct"].median()), 2),
                "donor_iqr_pct": [
                    round(float(g["pct"].quantile(0.25)), 2),
                    round(float(g["pct"].quantile(0.75)), 2),
                ],
                "donor_range_pct": [
                    round(float(g["pct"].min()), 2),
                    round(float(g["pct"].max()), 2),
                ],
                "detection_note": (
                    f"{len(present)}/{n_donors} donors"
                    + ("; absent in at least one donor" if len(present) < n_donors else "")
                ),
            }
        )
    classes.sort(key=lambda d: -d["n_cells"])

    total = int(comp["n"].sum())
    if total != int(meta["n_cells"].sum()):
        print(f"FAIL: donor table sums to {total} but cluster meta sums to {int(meta['n_cells'].sum())}")
        return 1

    payload = {
        "schema": "eyekb-baseline/1.1",
        "entry_id": "baseline_human_pdr_fibrovascular_membrane",
        "tissue": "fibrovascular membrane",
        "tissue_aliases": [
            "PDR fibrovascular membrane",
            "epiretinal membrane (PDR)",
            "fibrous membrane (GSE165784 title wording)",
            "preretinal membrane",
        ],
        "species": "human",
        "organism_stage": "adult",
        "title": "Human PDR fibrovascular membrane composition reference (single cohort, data-driven; not a population prior)",
        "status": "single_cohort_reference",
        "status_meaning": (
            "one cohort, N donors from one study; no independent donor set is available locally. "
            "Usable as a sanity reference when annotating a membrane sample, NOT as a population "
            "envelope and NOT as truth."
        ),
        "generated": "2026-12-11",
        "generator": "scripts/baselines/build_membrane_baseline.py (repo copy of the assessment-side script; input tables are local artefacts of the GSE165784 run, sha256 recorded in data/extract_manifest.json)",
        "source_cohort": {
            "accession": "GSE165784",
            "n_libraries": n_donors,
            "libraries": samples,
            "disease_arm": sorted({d for d in comp.get("disease", pd.Series(dtype=str)).dropna().unique().tolist()}),
            "annotation_state": "no author-level per-cell annotation; cluster identities are this project's own verdicts",
        },
        "circularity_disclosure": (
            "This cohort is simultaneously the object being assessed on the annotation line. "
            "Using it as a prior while evaluating it is circular. Only independent cohorts "
            "(e.g. GSE245561, GSE294329, GSE353371) can turn these numbers into a genuine "
            "population baseline; until then this file is a workbench artefact."
        ),
        "totals": {"n_cells": total, "n_clusters": int(len(meta)), "n_donors": n_donors},
        "classes": classes,
        "contested_identities": [
            {
                "class": "Microglia",
                "n_cells_here": int(meta.loc[meta["identity"] == "Microglia", "n_cells"].sum()),
                "dispute": "GSE245561 (PMID 37917183) directly challenges the microglia-dominant reading of "
                           "GSE165784 (PMID 35061025), reporting that most of those cells are macrophages and "
                           "that canonical microglia markers TMEM119/P2RY12 are near-absent.",
                "consequence": "This cohort's myeloid clusters are held as macrophage-lineage by default on this "
                               "line. A Microglia label here is a KB-vs-tree agreement, not independent evidence.",
            },
        ],
        "known_absent_classes": [
            {
                "class": "Hyalocyte",
                "cl_id": "CL:0000142",
                "why": "vitreous-resident; reported to transdifferentiate into myofibroblasts in PDR membranes "
                       "(PMID 34795670). No markers registered in the KB yet and none detected as a separate "
                       "cluster here, which does not prove absence.",
            },
            {
                "class": "lens epithelial cell",
                "cl_id": "CL:0002224",
                "why": "only relevant when lens capsule is included in the specimen; not expected here.",
            },
        ],
        "layer_hooks": {
            "marker_panel": "kb/markers/markers_membrane_v1.json (23 classes)",
            "state_layer": "kb/markers/markers_states_v2.9_disease.json -> DR_PDR x9 + ERM x2 entries "
                           "scoped to fibrovascular membrane",
            "reference_tree": "NONE — RPE-v7 has 18 leaves with no membrane leaf; myofibroblast/hyalocyte absent",
            "eval_set": "NONE — no membrane volume with author-level truth",
        },
        "how_to_use": [
            "Compare a new membrane sample's per-class percentage against donor_median_pct and dossier IQR.",
            "A class outside donor_range_pct is worth a second look, never an automatic error.",
            "Never quote these percentages as 'expected composition of PDR membrane' in a paper "
            "without a second independent cohort.",
        ],
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = [
        "# Human PDR fibrovascular membrane composition reference (single cohort)",
        "",
        f"Source {payload['source_cohort']['accession']} · {n_donors} libraries · {total:,} cells · "
        f"{len(meta)} clusters",
        "",
        "> Status: **single_cohort_reference**. The cohort is also the object under assessment, so it is circular;",
        "> not a population prior and not truth.",
        "",
        "| identity | cells | clusters | verdict | donors detected | donor median % | IQR | range |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for c in classes:
        lines.append(
            f"| {c['class']} | {c['n_cells']:,} | {','.join('C%02d' % x for x in c['clusters'])} | "
            f"{'/'.join(c['verdicts_across_clusters'])} | {c['detection_note']} | "
            f"{c['donor_median_pct']} | {c['donor_iqr_pct'][0]}–{c['donor_iqr_pct'][1]} | "
            f"{c['donor_range_pct'][0]}–{c['donor_range_pct'][1]} |"
        )
    lines += ["", "## Known-absent classes", ""]
    for a in payload["known_absent_classes"]:
        lines.append(f"- **{a['class']}** ({a['cl_id']}): {a['why']}")
    lines += ["", "## Layer hooks", ""]
    for k, v in payload["layer_hooks"].items():
        lines.append(f"- `{k}`: {v}")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"OK {OUT_JSON}")
    print(f"OK {OUT_MD}")
    print(f"total cells {total} | classes {len(classes)} | donors {n_donors}")
    for c in classes:
        print(f"  {c['class']:<42} {c['n_cells']:>6}  median {c['donor_median_pct']:>6}%  "
              f"{c['detection_note']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())