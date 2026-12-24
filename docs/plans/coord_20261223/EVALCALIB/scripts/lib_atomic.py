#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB · shared library: atomic CL-relation taxonomy + hop distance.

Read-only.  No writes to frozen artifacts.

Caliber: 与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；
严格档只作并列，不得用于承重或判阴性。

Atomic relations (six-way, mutually exclusive, exhaustive):
    exact                 truth_cl == pred_cl
    predicted_ancestor    pred_cl is an is_a ancestor of truth_cl   (prediction coarser)
    predicted_descendant  pred_cl is an is_a descendant of truth_cl (prediction finer)
    incompatible_branch   neither is_a relationship holds
    abstain               predicted side carries no CL term (no candidate / leaf not
                          resolvable in this mapping version)
    unmappable            truth side carries no CL term in this truth-mapping version

Precedence when both sides are missing follows the frozen `relate()` implementation
(cl_compare_high_error.relate): pred missing -> abstain first; else truth missing ->
unmappable.  The overlap count is reported separately (see `both_missing`).
"""
import json
import os
import sys

S0 = "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts"
SG = "/mnt/D/EyeKB/plans/oss_check_20261019/scorer_guard_20261020"
if S0 not in sys.path:
    sys.path.insert(0, S0)
if SG not in sys.path:
    sys.path.insert(0, SG)

from cl_cl_audit import load_cl  # noqa: E402

OBO = "/mnt/D/OcularKB/ocularkb/rag/ontology/cl-base.obo"
V2MAP = "/mnt/D/EyeKB/plans/w7_leaf_cl_20261206/CN-v2__leaf_to_cl.json"
CNV4_NEW_LEAVES = ["Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"]
CNV4_FALLBACK_CL = "CL:0000575"

ATOMIC6 = ["exact", "predicted_ancestor", "predicted_descendant",
           "incompatible_branch", "abstain", "unmappable"]

# Historical five-bucket vocabularies -> atomic six-way
# NOTE: 8-volume "no_answer" means the predicted LEAF has no CL term (leaf exists) —
# that is atomic `unmappable` with side=pred, NOT `abstain` (which = no prediction at all).
KIND8_MAP = {
    "same": "exact",
    "pred_ancestor": "predicted_ancestor",
    "pred_descendant": "predicted_descendant",
    "off_branch": "incompatible_branch",
    "no_answer": "unmappable",
    "unmappable_truth": "unmappable",
}
BUCKET5_MAP = {
    "same_cl": "exact",
    "subsumed": None,          # needs direction split via hops
    "mismatch": "incompatible_branch",
    "abstain": "abstain",
    "unmappable": "unmappable",
}

_TERMS = None
_ANC = {}
_HOPS = {}


def get_terms():
    global _TERMS
    if _TERMS is None:
        _TERMS = load_cl(OBO)
    return _TERMS


def ancestors(tid, terms=None):
    """All is_a ancestors of tid."""
    if tid in _ANC:
        return _ANC[tid]
    terms = terms or get_terms()
    seen, stack = set(), list(terms.get(tid, {}).get("parents", []))
    while stack:
        p = stack.pop()
        if p in seen or p not in terms:
            continue
        seen.add(p)
        stack.extend(terms[p].get("parents", []))
    _ANC[tid] = seen
    return seen


def isa_distance(child, ancestor, terms=None, max_depth=12):
    """Shortest is_a path length from `child` up to `ancestor` (None if not an ancestor)."""
    key = (child, ancestor)
    if key in _HOPS:
        return _HOPS[key]
    terms = terms or get_terms()
    if child == ancestor:
        _HOPS[key] = 0
        return 0
    if child not in terms or ancestor not in terms:
        _HOPS[key] = None
        return None
    # BFS upward
    frontier = {child}
    seen = {child}
    d = 0
    found = None
    while frontier and d < max_depth:
        d += 1
        nxt = set()
        for x in frontier:
            for p in terms.get(x, {}).get("parents", []):
                if p == ancestor:
                    found = d
                    break
                if p in terms and p not in seen:
                    seen.add(p)
                    nxt.add(p)
            if found is not None:
                break
        if found is not None:
            break
        frontier = nxt
    _HOPS[key] = found
    return found


def atomic_relation(truth_cl, pred_cl, has_prediction=True):
    """Return (relation, hops). hops is None unless ancestor/descendant.

    has_prediction=False means the system returned NO answer at all -> `abstain`.
    has_prediction=True with pred_cl empty means an answer exists but carries no
    CL term -> `unmappable` (side='pred', see unmappable_side).
    """
    if not pred_cl:
        return ("abstain", None) if not has_prediction else ("unmappable", None)
    if not truth_cl:
        return ("unmappable", None)
    if truth_cl == pred_cl:
        return ("exact", 0)
    d_up = isa_distance(truth_cl, pred_cl)      # pred is ancestor of truth
    d_dn = isa_distance(pred_cl, truth_cl)      # pred is descendant of truth
    if d_up is not None and (d_dn is None or d_up <= d_dn):
        return ("predicted_ancestor", d_up)
    if d_dn is not None:
        return ("predicted_descendant", d_dn)
    return ("incompatible_branch", None)


def unmappable_side(truth_cl, pred_cl, has_prediction=True):
    """Which side lacks a CL term: 'pred' / 'truth' / 'both' / '' (not unmappable)."""
    p = not pred_cl
    t = not truth_cl
    if not p and not t:
        return ""
    if p and t:
        return "both"
    return "pred" if p else "truth"


def split_subsumed(truth_cl, pred_cl):
    """Direction split for a historical `subsumed` pair.

    Returns ('we_coarser' if pred is ancestor of truth else 'we_finer', hops).
    Terminology follows the frozen A4 guard check table (we_coarser = prediction
    is the coarser term, i.e. predicted_ancestor).
    """
    d_up = isa_distance(truth_cl, pred_cl)
    if d_up is not None:
        return ("we_coarser", d_up)
    d_dn = isa_distance(pred_cl, truth_cl)
    if d_dn is not None:
        return ("we_finer", d_dn)
    return (None, None)


def load_leaf_maps():
    """Return (R1, R2) leaf->CL dicts for CN-v2 / CN-v4."""
    l2c = json.load(open(V2MAP, encoding="utf-8"))["map"]
    r1 = {k: (v or {}).get("cl_id") for k, v in l2c.items()}
    r2 = dict(r1)
    for lf in CNV4_NEW_LEAVES:
        r2[lf] = CNV4_FALLBACK_CL
    return r1, r2


def cl_name_index():
    """lower(strip) preferred name -> CL id (same construction as 06_score_reg28.py)."""
    terms = get_terms()
    idx = {}
    for k, v in terms.items():
        nm = (v.get("name") or "").strip().lower()
        if nm:
            idx.setdefault(nm, k)
    return idx
