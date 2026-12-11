#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 5: registration (four registry files + sidecar + in-repo unified
CL table).

The four registry files use different schemas; each is written in its own
format and none may overwrite another:
  1. live  plans/tree_expand_20261203/TREE_REGISTRY.tsv   <- the MCP reads this one (21 columns, scoring columns included)
  2. live  plans/tree_expand_20261203/TREE_REGISTRY.json  <- {"tree_id": {"row": ..., "precomp": ...}}
  3. repo  pipeline/choroid_tree_engine/TREE_REGISTRY.tsv <- portable slim version (13 columns, no scoring columns)
  4. repo  pipeline/choroid_tree_engine/TREE_REGISTRY.json

Separately, the service side needs leaf->CL to emit a CL id; it reads
plans/w7_leaf_cl_20261206/<tid>__leaf_to_cl.json.

Hard constraint: existing rows and keys must stay byte-for-byte (value-for-value)
unchanged. Every write is read back immediately; any inconsistency rolls the
whole step back.
"""
from __future__ import annotations
import csv, hashlib, json, shutil, sys
from pathlib import Path

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
LIVE_DIR = Path("/mnt/D/EyeKB/plans/tree_expand_20261203")
REPO_DIR = Path("/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine")
SIDECAR_DIR = Path("/mnt/D/EyeKB/plans/w7_leaf_cl_20261206")
TID = "MEM-v1"
PRECOMP_REL = "plans/mem_tree_20261211/precomp_MEM-v1.h5"

LEAVES = [
    ("Stromal::myofibroblast", "CL:0000186", "myofibroblast cell", "high",
     "cl_lexicon(preferred name) + in-house seed (ACTA2 69.3-98.8 / POSTN 55.2-100 / CTHRC1 34.7-95.7 / MYH11 4.0-17.2)"),
    ("Stromal::activated fibroblast", "CL:0000057", "fibroblast", "medium",
     "in-house seed (ACTA2 3.4 / DCN 21.0 / PDGFRA 15.3 / LOX 59.7); CL has no \"activated fibroblast\" term, folded to the parent class"),
    ("Mural::pericyte", "CL:0000669", "pericyte", "high",
     "cl_lexicon(preferred name) + in-house seed (RGS5 80.2 / NOTCH3 69.2 / PDGFRB 72.5 / MYH11 15.0)"),
    ("Vascular::endothelial cell", "CL:0000115", "endothelial cell", "high",
     "cl_lexicon(preferred name) + in-house seed (PECAM1 86.8-89.1 / VWF 91.6-93.5 / CLDN5 78.4-91.8)"),
    ("Immune::myeloid (mixed)", "CL:0000763", "myeloid cell", "high",
     "in-house seed, relabelled after audit: the source cluster is mixed myeloid (TMEM119+/CD163+ co-expression 36.92%, 51.99% TMEM119-negative/CD163-positive, 3.30% clean microglial profile); CL:0000763 myeloid cell, not microglial cell"),
    ("Immune::macrophage", "CL:0000235", "macrophage", "high",
     "cl_lexicon(preferred name) + in-house seed (CD68 96.2-97.3 / MSR1 98.0-98.8 / C1QA 97.3-99.5)"),
    ("Immune::T cell", "CL:0000084", "T cell", "high",
     "cl_lexicon(preferred name) + in-house seed (CD3E 78.7-89.5 / CD2 74.7-90.8 / TRAC 77.8-87.3)"),
    ("Immune::NK cell", "CL:0000623", "natural killer cell", "high",
     "cl_lexicon(EXACT synonym \"NK cell\") + in-house seed (NKG7 50.8 / GNLY 56.1 / KLRD1 51.9)"),
    ("Immune::B cell", "CL:0000236", "B cell", "high",
     "cl_lexicon(preferred name) + in-house seed (CD79A 68.4 / MS4A1 48.1 / IGKC 54.4)"),
    ("Immune::dendritic cell", "CL:0000451", "dendritic cell", "high",
     "cl_lexicon(preferred name) + in-house seed (FCER1A 80.0 / CD1C 34.4 / HLA-DRA 100)"),
    ("Neural::retinal rod cell", "CL:0000604", "retinal rod cell", "high",
     "cl_lexicon(preferred name) + in-house seed (RP1 81.9-97.4 / PDE6A 83.8-92.5 / GNAT1 92.1)"),
    ("Neural::retinal cone cell", "CL:0000573", "retinal cone cell", "high",
     "cl_lexicon(preferred name) + in-house seed (PDE6H 97.4 / GUCA1B 97.4 / ARR3 85.9)"),
    ("Neural::Mueller cell", "CL:0000636", "Mueller cell", "high",
     "cl_lexicon(preferred name) + in-house seed (SLC1A3 66.7-97.4 / SOX9 94.4-97.8 / GLUL 92.8-97.3)"),
    ("Pigmented::retinal pigment epithelial cell", "CL:0002586", "retinal pigment epithelial cell", "high",
     "cl_lexicon(preferred name) + in-house seed (RPE65 62.4 / BEST1 73.2 / TYRP1 89.1 / SERPINF1 95.9)"),
]

NOTE = ("Reference tree, not ground truth: leaf labels come from our own adjudication of "
        "GSE245561 (PDR fibrovascular membrane, 4 donors) and GSE294329 (PVR epiretinal "
        "membrane, 5 donors); there are no author per-cell annotations. Must not be used to "
        "report accuracy and must not be used to re-score our own adjudication. Not selected "
        "by tissue auto-routing; requires an explicit tree_id=MEM-v1. The myeloid leaf is a "
        "mixed-myeloid bucket, not a microglial reference: its source cluster failed a "
        "pre-registered co-expression test on 2026-12-11 and the earlier microglial label was "
        "withdrawn (see DECISION_C3_identity_20261211.md). Measured status after the relabel: "
        "engine unreachable (LODO recall 0.0048, precision 0.0455; 1201 of 1250 cells are called "
        "macrophage). Keep it as the acceptance target for the graded-anchor repair; do not read it "
        "as evidence that the cluster was assigned correctly.")

ROW = {
    "tree_id": TID,
    "tissue": "fibrovascular_membrane_and_PVR_membrane",
    "species": "human",
    "stage": "adult(pathological)",
    "n_ref_cells": "15783",
    "n_leaf": "14",
    "n_major": "6",
    "ref_source": "ref_MEM-v1_counts.h5ad (GSE245561 4 donors + GSE294329 5 donors; each donor capped at 250 cells per leaf)",
    "counting_mode": "log2CPM",
    "split_type": "none",
    "evidence_file": "/mnt/D/EyeKB/plans/mem_tree_20261211/DECLARATION_MEM-v1_reference_only.md + leaf_manifest.tsv + marker_evidence.tsv + rejected_clusters.tsv",
    "macro_f1_leaf": "not computed (no author-level per-cell truth; this tree is a reference only and yields no accuracy figure)",
    "macro_f1_major": "not computed (same as above)",
    "status": "REFERENCE_ONLY",
    "score_arm": "",
    "scope_key": "membrane_reference_only",
    "split_basis": "not applicable: no ground truth to hold out; cross-donor transferability is reported as a leave-one-donor-out (LODO) self-consistency rate in LODO_REPORT.md",
    "notes": NOTE,
    "rng_seed": "0",
    "node_marker_export": "refmarkers_MEM-v1/reference_markers.h5",
    "hierarchy_depth": "2",
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def append_tsv(path: Path, row: dict):
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    header = lines[0].rstrip("\n").split("\t")
    missing = [c for c in header if c not in row]
    assert not missing, f"{path.name} missing columns: {missing}"
    if any(l.split("\t")[0] == TID for l in lines[1:]):
        raise SystemExit(f"{path}: {TID} already present, refusing to append twice")
    newline = "\t".join(str(row.get(c, "")) for c in header) + "\n"
    before = len(lines)
    out = raw if raw.endswith("\n") else raw + "\n"
    out = out + newline
    path.write_text(out, encoding="utf-8")
    # Read-back check: existing lines unchanged byte for byte, new line parses
    after = path.read_text(encoding="utf-8").splitlines(keepends=True)
    assert len(after) == before + 1, (len(after), before)
    assert after[:before] == lines, "existing rows were modified"
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    got = [r for r in rows if r["tree_id"] == TID]
    assert len(got) == 1 and got[0]["status"] == "REFERENCE_ONLY", got
    return len(rows)


def add_json(path: Path, block: dict):
    old = json.load(open(path, encoding="utf-8"))
    assert TID not in old, f"{path}: {TID} already present"
    merged = dict(old)
    merged[TID] = block
    shutil.copy2(path, str(path) + ".bak-pre-memv1-20261211")
    path.write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8")
    new = json.load(open(path, encoding="utf-8"))
    assert TID in new
    for k, v in old.items():
        assert new[k] == v, f"{path}: existing key {k} was modified"
    return len(new)


def main() -> int:
    log = {"tsv_rows": {}, "json_keys": {}, "sha_before_after": {}}

    live_tsv = LIVE_DIR / "TREE_REGISTRY.tsv"
    repo_tsv = REPO_DIR / "TREE_REGISTRY.tsv"
    live_json = LIVE_DIR / "TREE_REGISTRY.json"
    repo_json = REPO_DIR / "TREE_REGISTRY.json"

    for p in (live_tsv, repo_tsv, live_json, repo_json):
        log["sha_before_after"][str(p)] = {"before": sha(p)}
    log["pre_existing_id_sets"] = {
        "live": sorted({r["tree_id"] for r in csv.DictReader(open(live_tsv, encoding="utf-8"), delimiter="\t")}),
        "repo": sorted({r["tree_id"] for r in csv.DictReader(open(repo_tsv, encoding="utf-8"), delimiter="\t")}),
    }

    log["tsv_rows"]["live"] = append_tsv(live_tsv, ROW)
    log["tsv_rows"]["repo"] = append_tsv(repo_tsv, ROW)

    precomp = {
        "built_at": "2026-12-11-11-37-xx",
        "engine_version": "1.7.5",
        "file": PRECOMP_REL,
        "hierarchy": ["lineage", "cell_type"],
        "layer": "X",
        "leaf_names": [l[0] for l in LEAVES],
        "levels": ["lineage", "cell_type"],
        "n_leaf": len(LEAVES),
        "n_major": 6,
        "normalization": "log2CPM",
        "single_level": False,
        "size": (W / "precomp_MEM-v1.h5").stat().st_size,
        "role": "reference_only",
        "not_ground_truth": True,
    }
    log["json_keys"]["live"] = add_json(live_json, {"row": ROW, "precomp": precomp})
    log["json_keys"]["repo"] = add_json(repo_json, {"precomp": precomp})

    # sidecar: service-side leaf->CL
    sc = {
        "tree_id": TID,
        "generated": "2026-12-11",
        "source_note": ("Leaf names are taken from obs lineage::cell_type in ref_MEM-v1_counts.h5ad; "
                        "CL ids are resolved literally against cl-base.obo (2026-06-08) preferred names "
                        "and EXACT synonyms. No author truth was used (none exists)."),
        "tree_meta": {"species": "human",
                      "tissue": "fibrovascular_membrane(PDR) + preretinal_membrane(PVR)",
                      "hierarchy": ["lineage", "cell_type"],
                      "src": str(W / "ref_MEM-v1_counts.h5ad"),
                      "role": "reference_only_not_truth"},
        "n_leaves": len(LEAVES),
        "n_resolved": sum(1 for l in LEAVES if l[1]),
        "n_unresolved": sum(1 for l in LEAVES if not l[1]),
        "map": {l[0]: {"cl_id": l[1], "label": l[2], "confidence": l[3],
                       "evidence": l[4], "query_term": l[2]} for l in LEAVES},
    }
    SIDECAR_DIR.mkdir(parents=True, exist_ok=True)
    sp = SIDECAR_DIR / f"{TID}__leaf_to_cl.json"
    if sp.exists():
        raise SystemExit(f"{sp} already exists, refusing to overwrite")
    sp.write_text(json.dumps(sc, ensure_ascii=False, indent=1), encoding="utf-8")
    back = json.load(open(sp, encoding="utf-8"))
    assert len(back["map"]) == len(LEAVES)
    log["sidecar"] = str(sp)

    # In-repo unified CL table (append rows only, never touch existing rows)
    unified = REPO_DIR / "leaf_to_cl_unified.tsv"
    raw = unified.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    hdr = lines[0].rstrip("\n").split("\t")
    assert hdr == ["tree_id", "tree_status", "leaf", "cl_id", "cl_label",
                   "confidence", "evidence", "is_mapped", "unmapped_reason"], hdr
    assert not any(l.startswith(f"{TID}\t") for l in lines[1:])
    add = "".join(
        "\t".join([TID, "REFERENCE_ONLY", l[0], l[1], l[2], l[3],
                   l[4].replace("\t", " "), "True", "", ]) + "\n" for l in LEAVES)
    unified.write_text(raw + add, encoding="utf-8")
    after = unified.read_text(encoding="utf-8").splitlines(keepends=True)
    assert after[:len(lines)] == lines
    assert len(after) == len(lines) + len(LEAVES)
    log["unified_rows_added"] = len(LEAVES)

    for p in (live_tsv, repo_tsv, live_json, repo_json):
        log["sha_before_after"][str(p)]["after"] = sha(p)

    (W / "S5_REGISTER.json").write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in log.items() if k != "pre_existing_id_sets"}, ensure_ascii=False, indent=1))
    print("\nlive trees:", len(log["pre_existing_id_sets"]["live"]), "->", log["tsv_rows"]["live"])
    print("repo trees:", len(log["pre_existing_id_sets"]["repo"]), "->", log["tsv_rows"]["repo"])
    return 0


if __name__ == "__main__":
    sys.exit(main())