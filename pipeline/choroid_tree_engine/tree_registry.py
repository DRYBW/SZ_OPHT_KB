#!/usr/bin/env python3
"""Tree registry and asset-path resolution.

Every reference tree in this project is described by two files that sit next to
this module:

  TREE_REGISTRY.tsv   one row per tree — scope, species, stage, role, sizes
  TREE_REGISTRY.json  per-tree precomputed-statistics descriptor, including the
                      leaf names the tree can express

Large assets (precomputed statistics, per-tree marker files) are *not* in this
repository. Their locations are resolved as follows:

  * a relative path in the registry is resolved against ``EYEKB_TREE_HOME``
  * an absolute path is used as given
  * ``EYEKB_REFMARKERS_INDEX`` — if set, points at a JSON file mapping
    ``{tree_id: relative-dir}`` whose entries take precedence over the built-in
    mapping. When unset, ``refmarkers/index.json`` next to this module is used
    if it exists. This is how a checkout runs with the two shipped marker sets.

Environment variables
  EYEKB_TREE_HOME        root of the tree asset tree (default /mnt/D/EyeKB)
  EYEKB_TREE_PYTHON      interpreter that has cell_type_mapper installed
  EYEKB_REFMARKERS_INDEX override file for the per-tree marker directories
  EYEKB_TREE_REGISTRY_TSV / EYEKB_TREE_REGISTRY_JSON
                         override the registry file locations

Nothing here decides which tree to use for a tissue. Callers name the tree by
``tree_id``; the tissue-routing layer is a separate component and is not part of
this pipeline.
"""
from __future__ import annotations

import json
import os

import pandas as pd

W = os.path.dirname(os.path.abspath(__file__))

TREE_HOME = os.environ.get("EYEKB_TREE_HOME") or "/mnt/D/EyeKB"
TREE_PYTHON = os.environ.get("EYEKB_TREE_PYTHON") or os.path.join(
    TREE_HOME, "envs", "ctm_venv", "bin", "python")

REG = os.environ.get("EYEKB_TREE_REGISTRY_TSV") or os.path.join(W, "TREE_REGISTRY.tsv")
REGD = os.environ.get("EYEKB_TREE_REGISTRY_JSON") or os.path.join(W, "TREE_REGISTRY.json")


def resolve_path(path):
    """Absolute paths pass through; relative paths are rooted at TREE_HOME."""
    if not path:
        return path
    path = str(path)
    return path if os.path.isabs(path) else os.path.join(TREE_HOME, path)


# Per-tree marker directories, relative to TREE_HOME. A tree listed here without
# a directory, or one whose directory is absent on disk, is reported as
# markers_missing by the caller rather than silently skipped.
_MARKERS_REL = {
    "RET-v1": "plans/refmap_plan_20261201/ret_ref_markers_v1",
    "RET-HRCA-800pc-v1": "plans/eye_tree_20261201",
    "RET-HRCA-prop-v2": "plans/eye_tree_20261201/prop",
    "ON-v1": "plans/refmap_plan_20261201/on_ref_markers_v1",
    "ON-v3": "plans/cornea_on_gap_20261207/on_v3_refmarkers",
    "ON-v4": "plans/eye_merge_20261207/onv4/refmarkers_ON-v4",
    "AS-v1": "plans/refmap_plan_20261201/as_ref_markers_v1",
    "AS-v2": "plans/cornea_on_gap_20261207/asv2/refmarkers",
    "TM-v1": "plans/refmap_plan_20261201/tm_ref_markers_v1",
    "CN-v1": "plans/refmap_plan_20261201/cn_ref_markers_v1",
    "CN-v2": "plans/refmap_plan_20261201/cn_ref_markers_v2",
    "CN-v3": "plans/cornea_on_gap_20261207/cn_v3_refmarkers",
    "DEV-ORG-v1": "plans/refmap_plan_20261201/dev_org_ref_markers_v1",
    "DEV-RET-v1": "plans/refmap_plan_20261201/dev_ret_ref_markers_v1",
    "M-RET-v1": "plans/refmap_plan_20261201/m_ret_ref_markers_v1",
    "RPE-v1": "plans/refmap_plan_20261201/ref_markers_v1",
    "RPE-v2": "plans/refmap_plan_20261201/ref_markers_v2",
    "RPE-v3": "plans/refmap_plan_20261201/ref_markers_v3",
    "RPE-v4": "plans/refmap_plan_20261201/ref_markers_v4",
    "RPE-v5": "plans/refmap_plan_20261201/ref_markers_v5",
    "RPE-v6": "plans/refmap_plan_20261201/ref_markers_v6",
    "RPE-v7": "plans/refmap_plan_20261201/ref_markers_v7",
    "ON-v2-A0": "plans/refmap_plan_20261201/on_ref_markers_v2_A0",
    "ON-v2-A1": "plans/refmap_plan_20261201/on_ref_markers_v2_A1",
    "ON-v2-A2": "plans/refmap_plan_20261201/on_ref_markers_v2_A2",
    "ON-v2-A3": "plans/refmap_plan_20261201/on_ref_markers_v2_A3",
    "ON-v2-A4": "plans/refmap_plan_20261201/on_ref_markers_v2_A4",
    "EXP-Lukowski2019-ref": "plans/eye_mapmycells_20261201",
    "EXP-GSE155288-ref": "plans/eye_mapmycells_20261201/reverse",
    "M3-v1": "plans/tree_expand_20261203/refmarkers_M3-v1",
    "DEV-EYE-v1": "plans/tree_expand_20261203/refmarkers_DEV-EYE-v1",
    # Reference tree (not ground truth): leaf labels come from our own
    # adjudication of two membrane cohorts; runs only with an explicit tree_id.
    "MEM-v1": "plans/mem_tree_20261211/refmarkers_MEM-v1",
}

MARKERS_DIR = {tid: resolve_path(rel) for tid, rel in _MARKERS_REL.items()}


def _apply_marker_index():
    """Let a checkout point individual trees at its own marker directories."""
    idx = os.environ.get("EYEKB_REFMARKERS_INDEX") or os.path.join(
        W, "refmarkers", "index.json")
    if not idx or not os.path.exists(idx):
        return {}
    with open(idx) as fh:
        entries = json.load(fh)
    applied = {}
    for tid, rel in entries.items():
        target = rel if os.path.isabs(rel) else os.path.join(os.path.dirname(idx), rel)
        MARKERS_DIR[tid] = target
        applied[tid] = target
    return applied


MARKERS_FROM_INDEX = _apply_marker_index()


def load_registry():
    """Return registry rows with the precomputed-statistics path attached.

    ``precomp`` and ``hierarchy`` come from the JSON descriptor; the path is
    resolved through :func:`resolve_path` so a relative entry works from any
    checkout.
    """
    rows = list(pd.read_csv(REG, sep="\t", dtype=str).to_dict("records"))
    with open(REGD) as fh:
        detail = json.load(fh)
    for row in rows:
        block = (detail.get(row["tree_id"]) or {}).get("precomp") or {}
        row["precomp"] = resolve_path(block.get("file"))
        row["hierarchy"] = block.get("hierarchy")
        row["precomp_declared_size"] = block.get("size")
        row["leaf_names"] = block.get("leaf_names")
    return rows


def tree_ids():
    return [r["tree_id"] for r in load_registry()]