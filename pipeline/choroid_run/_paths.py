#!/usr/bin/env python3
"""Path resolution for the choroid reference run.

Every path the pipeline needs can be overridden through an environment variable, so a
different checkout, data location or ontology file does not require editing code. The
defaults are the paths the reference run used on the workstation (2026-12-08); they
document what the published numbers were produced from.

Nothing here is data: the dataset, the ontology dump and the ortholog table stay outside
the repository (see README.md, "What is not in this repository").
"""
from __future__ import annotations

import os

_HERE = os.path.dirname(os.path.abspath(__file__))


def _p(env: str, default: str | None = None) -> str:
    value = os.environ.get(env)
    if value:
        return value
    if default is None:
        raise RuntimeError(
            f"{env} is not set and has no default. Set it to the path this run should use.")
    return default


# --- interpreter -------------------------------------------------------------------
# Pinned, not inherited: the first run used this environment, and a different one
# changes Leiden cluster counts even with the same seed.
#   EYEKB_PYTHON
PYTHON = _p("EYEKB_PYTHON", "/home/ubuntu/.conda/envs/pipeline_env/bin/python")

# --- repository --------------------------------------------------------------------
#   EYEKB_REPO
REPO = _p("EYEKB_REPO", os.path.dirname(os.path.dirname(_HERE)))

# --- inputs (not in the repository) -------------------------------------------------
# Raw CellBender objects, one .h5ad per library.
#   CHOROID_RAW
RAW_GLOB = _p("CHOROID_RAW", "/mnt/D/CHOROID_CB_20261103/raw/h5ad/*.h5ad")

# Mouse-to-human ortholog table (mouse_symbol, human_symbol).
#   CHOROID_ORTHO
ORTHO = _p("CHOROID_ORTHO",
           "/mnt/D/CHOROID_CB_20261103/out/ortholog_bridge_20261121/ortholog_human_mouse_v1.tsv")

# --- shared knowledge-base assets ----------------------------------------------------
# The KB tree that the pipeline, the marker panels and the ontology helpers read from.
#   EYEKB_KB_DIR
KB_DIR = _p("EYEKB_KB_DIR", "/mnt/D/EyeKB")

# Leaf-to-Cell-Ontology ledger shared by every tree in the registry.
#   CHOROID_LEAF_LEDGER
LEAF_LEDGER = _p("CHOROID_LEAF_LEDGER",
                 os.path.join(KB_DIR, "plans", "eye_merge_20261207", "s1_cl_base",
                              "leaf_to_cl_unified.tsv"))

# Display-name to Cell Ontology mapping used when the KB channel answers with a name.
#   CHOROID_KB_NAME_MAP
KB_NAME_MAP = _p("CHOROID_KB_NAME_MAP",
                 os.path.join(KB_DIR, "plans", "arbitration_design_20261208",
                              "KB_NAME_TO_CL_MAP_v1.tsv"))

# Unified marker alignment consumed by m4.
#   CHOROID_MARKER_ALIGNMENT
MARKER_ALIGNMENT = _p("CHOROID_MARKER_ALIGNMENT",
                      os.path.join(KB_DIR, "kb", "markers",
                                   "markers_cl_alignment_v2_unified.json"))

# Where s0_common.py lives (ontology loader + relation helper).
#   CHOROID_S0_COMMON_DIR
S0_COMMON_DIR = _p("CHOROID_S0_COMMON_DIR",
                   os.path.join(KB_DIR, "plans", "eye_merge_20261207", "s0_baseline",
                                "scripts"))

# --- tree engine ---------------------------------------------------------------------
# Reference-tree engine and its precomputed human RPE-v7 object.
#   CHOROID_TREE_DIR
TREE_DIR = _p("CHOROID_TREE_DIR", os.path.join(KB_DIR, "plans", "tree_expand_20261203"))
#   CHOROID_PRECOMP_V7
PRECOMP_V7 = _p("CHOROID_PRECOMP_V7",
                os.path.join(KB_DIR, "plans", "refmap_plan_20261201",
                             "precomputed_scrna_v7.h5"))

# --- reproducibility pins -------------------------------------------------------------
SEED = int(_p("CHOROID_SEED", "20260929"))
TREE_SEED = int(_p("CHOROID_TREE_SEED", "20261201"))
TREE_CELL_CAP = int(_p("CHOROID_TREE_CAP", "240"))
TREE_MIN_VOTE = float(_p("CHOROID_TREE_MIN_VOTE", "0.5"))
KB_MIN_MARGIN = float(_p("CHOROID_KB_MIN_MARGIN", "0.2"))