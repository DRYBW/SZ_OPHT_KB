#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-leaf anchor layer: a post-process over tree calls that forbids silent sinks.

Caliber: the same standard used by comparable published work in this field. No
stricter threshold is applied here.

What problem this solves
------------------------
The tree engine assigns every cell to the nearest leaf centre of mass, and nothing
in it forbids a cell from landing in a leaf whose defining lineage markers it does
not carry. Measured on MEM-v1 (see plans/mem_tree_20261211/): 648 of 2,486 true T
cells were assigned to the NK leaf, and 1,201 of 1,250 myeloid cells went to the
macrophage leaf. Both are silent sinks -- a name the evidence does not support,
with no report that the decision was forced.

Three verdicts, and the distinction is the whole point
------------------------------------------------------
``refute``   the cell carries at least two of the leaf's negative-core genes. A
             positive counter-signal, and the only thing that may overrule the
             engine.
``support``  the cell carries at least one required-positive gene and no refuting
             evidence.
``silent``   no anchor gene of either kind is detected. This is drop-out, NOT
             counter-evidence, and a silent cell is never moved. Treating absence
             of detection as absence of identity is the hard-boolean mistake that
             pushes true cells into a sink on shallow assays; on MEM-v1 it drove
             true NK recall from 0.98 to 0.50.

The layer also carries the shared-programme distinction: genes that mark a function
rather than a lineage (NKG7/GNLY/PRF1 for cytotoxicity, ACTA2/TAGLN for contraction)
must not appear in either anchor set, because they are high in both lineages that
share the programme.

Usage
-----
    from anchor_layer import ANCHORS, classify, apply_layer

    verdict, score, reason = classify(detection_vector, leaf, genes)
    new_leaves, moves = apply_layer(engine_leaves, detection, genes, cell_index)

``apply_layer`` is pure: it reads no ground truth and mutates nothing.
"""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

# Frozen anchor sets (MEM-v1, 2026-12-14). A leaf absent from this table is passed
# through untouched, so the layer can be enabled on a tree where only some leaves
# have curated anchors.
ANCHORS = {
    "Immune::myeloid (mixed)": {
        "pos": ["TMEM119", "P2RY12"],
        "neg": [],
        "sink": "myeloid_unresolved",
    },
    "Immune::macrophage": {
        "pos": ["CD68", "MSR1", "C1QA"],
        "neg": ["TMEM119", "P2RY12"],
        "sink": "myeloid_unresolved",
    },
    "Immune::T cell": {
        "pos": ["CD3D", "CD3E", "TRAC"],
        "neg": ["KLRD1", "NCR1", "KLRF1"],
        "sink": "lymphoid_unresolved",
    },
    "Immune::NK cell": {
        "pos": ["KLRD1", "NCR1", "KLRF1", "FCGR3A"],
        # CD3E is deliberately excluded: NK cells carry a CD3E transcript background
        # (22% in our own NK leaf), so a CD3E hit is not counter-evidence.
        "neg": ["CD3D", "TRAC"],
        "sink": "lymphoid_unresolved",
    },
}

NEG_MIN_HITS = 2

# Reference positive-detection rate per leaf, measured on the MEM-v1 reference
# object (the cells the leaf was BUILT from). A cluster whose positive-anchor
# detection falls below half of this is not the leaf's population, whatever the
# engine's centre-of-mass says.
REFERENCE_POS_RATE = {
    "Immune::myeloid (mixed)": {"TMEM119": 0.41, "P2RY12": 0.21},
    "Immune::macrophage": {"CD68": 0.36, "MSR1": 0.57, "C1QA": 0.72},
    "Immune::T cell": {"CD3D": 0.57, "CD3E": 0.85, "TRAC": 0.81},
    "Immune::NK cell": {"KLRD1": 0.52, "NCR1": 0.23, "KLRF1": 0.33, "FCGR3A": 0.32},
}
# A cluster must lose at least half of the leaf's own detection to be demoted, and
# must be dominated by one leaf call for the demotion to be a cluster-level verdict
# rather than a cell-level one.
CLUSTER_DEMOTE_RATIO = 0.5
CLUSTER_DOMINANCE = 0.5


def classify(vec, leaf, genes):
    """Return (verdict, score, reason) for one cell against one leaf's anchors.

    ``vec`` is an indexable detection vector in the same gene order as ``genes``.
    """
    a = ANCHORS.get(leaf)
    if a is None:
        return "support", 0, "no_anchor_set"
    pos_hits = sum(int(vec[genes.index(g)]) for g in a["pos"])
    neg_hits = sum(int(vec[genes.index(g)]) for g in a["neg"])
    if neg_hits >= NEG_MIN_HITS:
        return "refute", pos_hits - neg_hits, f"negative_violation:{neg_hits}"
    if pos_hits >= 2:
        return "strong_support", pos_hits, f"pass:{pos_hits}"
    if pos_hits == 1:
        return "support", 1, "pass:1"
    return "silent", 0, "no_signal"


def apply_layer(engine_leaves, detection, genes, row_of):
    """Re-decide every cell. Returns (new_leaves, moves, unchanged_silent).

    ``engine_leaves`` maps cell_id -> leaf; ``detection`` is the per-cell detection
    matrix; ``row_of`` maps cell_id -> row in ``detection``. No ground truth is read.
    """
    new_leaves = {}
    moves = []
    silent = 0
    for cid, got in engine_leaves.items():
        vec = detection[row_of[cid]]
        verdict, _, why = classify(vec, got, genes)
        if verdict != "refute":
            new_leaves[cid] = got
            if verdict == "silent":
                silent += 1
            continue
        cand = []
        for lf in ANCHORS:
            v2, sc2, _ = classify(vec, lf, genes)
            if v2 in ("strong_support", "support"):
                cand.append((0 if v2 == "strong_support" else 1, -sc2, lf))
        if cand:
            cand.sort()
            new = cand[0][2]
        else:
            new = ANCHORS[got]["sink"]
        new_leaves[cid] = new
        moves.append({"cell_id": cid, "engine": got, "layer": new, "reason": why})
    return new_leaves, moves, silent


def demote_weak_clusters(leaves, detection, genes, row_of, cluster_of):
    """Cluster-level guard: a whole cluster that lacks the leaf's own anchor signal
    is demoted to that leaf's sink, even though each individual cell may be silent.

    Cell-level silence cannot tell "this cell is drop-out" from "this entire cluster
    is not that type". At cluster level it can: if a cluster dominated by one leaf
    call carries the leaf's required-positive genes at less than half the rate the
    leaf's own reference cells do, the cluster is not that population.

    Returns (new_leaves, demotions) where demotions is a list of dicts.
    """
    demotions = []
    new = dict(leaves)
    clusters = defaultdict(lambda: defaultdict(list))
    for cid, lf in leaves.items():
        clusters[str(cluster_of[cid])][lf].append(cid)
    for cl, by_leaf in clusters.items():
        total = sum(len(v) for v in by_leaf.values())
        if total < 20:
            continue  # too small to make a cluster-level judgment
        lf, ids = max(by_leaf.items(), key=lambda kv: len(kv[1]))
        if len(ids) / total < CLUSTER_DOMINANCE:
            continue
        ref = REFERENCE_POS_RATE.get(lf)
        if not ref:
            continue
        idx = np.array([row_of[c] for c in ids])
        observed = {g: float(detection[idx, genes.index(g)].mean()) for g in ref}
        # Judge on the mean across the leaf's positive anchors rather than requiring
        # every single gene to be low: CD68 detection is only 36% even in the leaf's
        # own cells, so a per-gene bar on it rejects nothing.
        obs_mean = sum(observed.values()) / len(observed)
        ref_mean = sum(ref.values()) / len(ref)
        bar = CLUSTER_DEMOTE_RATIO * ref_mean
        weak = [g for g in ref if observed[g] < CLUSTER_DEMOTE_RATIO * ref[g]]
        if obs_mean >= bar or len(weak) < 2:
            continue  # the leaf's own anchor signal is present at cluster level
        sink = ANCHORS[lf]["sink"]
        for cid in ids:
            new[cid] = sink
        demotions.append({
            "cluster": cl, "leaf": lf, "n_cells": len(ids),
            "cluster_share_of_cluster": round(len(ids) / total, 3),
            "observed_pos_rate": {g: round(v, 3) for g, v in observed.items()},
            "observed_mean": round(obs_mean, 3),
            "bar_mean": round(bar, 3),
            "below_bar_on": weak, "to": sink,
        })
    return new, demotions


def summarize(moves):
    """Counts by (engine -> layer) and by sink receipt."""
    by_move = Counter(f"{m['engine']} -> {m['layer']}" for m in moves)
    sinks = Counter(m["layer"] for m in moves if m["layer"].endswith("_unresolved"))
    return {"n_moved": len(moves), "by_move": dict(by_move.most_common()),
            "into_sinks": dict(sinks)}


__all__ = ["ANCHORS", "NEG_MIN_HITS", "classify", "apply_layer", "summarize"]