#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-K1-ABLATION / shared module (READ-ONLY w.r.t. the shipped repo & all frozen artefacts).

Four guard policies on the SAME everything else (marker tables, candidate set, inputs,
clustering, ranking, tie-break, alignment):

    K0    shipped                       : incumbent = production-lib non-increment candidate
    K1a   + incumbent scope filter      : incumbent must come from a library that DECLARES a
                                          scope_tissues covering the query tissue (fail closed
                                          when undeclared -- the repo's single scope decision
                                          function `core._inc_scope_excludes`, never a second copy)
    K1b   + weak-incumbent floor        : when best incumbent n_shared < ANTSEG_MIN_SHARED the
                                          margin (+2) is NOT applied; admission bar = MIN_SHARED
                                          (effective 3 -> 2)
    K1ab  both

Nothing here writes to /home/ubuntu/EYEKB_REPO or to any frozen artefact. The shipped core is
imported read-only; `_antseg_guard_split` is monkey-patched in-process only.
"""
import csv
import json
import os
import sys

REPO = "/home/ubuntu/EYEKB_REPO"
ROOT = "/mnt/D/EyeKB/plans/coord_20261222/k1_ablation"
A4 = "/mnt/D/EyeKB/plans/p0_4_external_run"
CORPUS = "/mnt/D/EyeKB/plans/oss_check_20261019/dl/results"
JOINT28 = "/mnt/D/EyeKB/plans/retina_deep_20261020/out/JOINT_28VOL.json"
ALIGN = REPO + "/kb/markers/markers_cl_alignment_v2_unified.json"
ANTSEG = REPO + "/kb/markers/markers_v10_antseg_increment.json"
CROSSWALK = REPO + "/kb/baselines/_tissue_class_crosswalk_v1.json"

VARIANTS = ("K0", "K1a", "K1b", "K1ab")
# non-primary sensitivity probe (documented, NOT one of the four arms): K1a read loosely --
# only incumbents whose library DECLARES a scope that contradicts the query tissue are removed.
VARIANTS_SENS = ("K1a_permissive",)

sys.path.insert(0, REPO + "/mcp_server")
sys.path.insert(0, "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts")
import eyekb_core as core  # noqa: E402
import s0_common as SC  # noqa: E402

TERMS = SC.load_cl(SC.OBO_BASE)
MEMO = {}


# --------------------------------------------------------------------------- scope / owners
def scope_by_id():
    dbs = core._load_marker_dbs("all")
    return ({core._lib_id_of(p, db): tuple(core._declared_scope(db)) for _, p, db in dbs},
            {core._lib_id_of(p, db): os.path.basename(str(p)) for _, p, db in dbs})


def lib_id_of_path(path):
    return core._lib_id_of(str(path or ""))


# --------------------------------------------------------------------------- guard replay
def guard_replay(rank_full, owner_map, tissue, scope_map, libs, is_state_entry, variant,
                 scope_by_id_map):
    """Replay of the shipped `_antseg_guard_split` under a named policy.

    Steps 1 (scope filter of the increment candidates itself) and the status record are copied
    verbatim from the shipped function; only the incumbent predicate (K1a) and the admission
    bar (K1b) are parameterised. Returns (kept, demoted, status).
    """
    key = core._tissue_key(tissue)
    scope_map = scope_map or {}

    def _inc_of(r):
        return core._antseg_is_increment(r, owner_map, libs)

    def _scopes_of(r):
        p = owner_map.get(r["cell_type"], "")
        return scope_map.get(core._lib_id_of(p), ()) if p else ()

    inc = [r for r in rank_full if _inc_of(r)]
    if not inc:
        return rank_full, [], None
    status = {"library": ",".join(core.SCOPED_INC_LIB_LABELS.get(x, x) for x in libs),
              "min_shared": core.ANTSEG_MIN_SHARED, "margin": core.ANTSEG_MARGIN,
              "applies_to": "increment_classes_only"}
    _unscoped = [r for r in inc if not _scopes_of(r)]
    if _unscoped:
        status["status"] = "no_declared_scope"
        kept = [r for r in rank_full if not _inc_of(r)]
        demoted = [{"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                    "reason": "no_declared_scope"} for r in rank_full if _inc_of(r)]
        return kept, demoted, status
    _out = [r for r in inc if core._inc_scope_excludes(_scopes_of(r), key)]
    _out_ids = {id(r) for r in _out}
    kept0 = [r for r in rank_full if (not _inc_of(r)) or (id(r) not in _out_ids)]
    demoted = [{"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                "reason": "out_of_declared_tissue_scope"} for r in _out]
    _inc_left = [r for r in kept0 if _inc_of(r)]
    if not _inc_left:
        status["status"] = "out_of_scope"
        status["tissue"] = tissue
        return kept0, demoted, status

    prod = core._production_lib_ids()
    scope_filter_incumbent = variant in ("K1a", "K1ab")
    permissive = variant == "K1a_permissive"

    def _is_incumbent(x):
        p = owner_map.get(x["cell_type"], "")
        if not (bool(p) and core._lib_id_of(p) in prod
                and not _inc_of(x) and not is_state_entry(x)):
            return False
        if not (scope_filter_incumbent or permissive):
            return True
        sc = scope_by_id_map.get(core._lib_id_of(p), ())
        if permissive:
            # loose reading: declared-and-contradicting ONLY (undeclared stays incumbent)
            return not (sc and core._inc_scope_excludes(sc, key))
        # K1a (primary, fail closed): the repo's single scope decision, undeclared => excluded
        return bool(sc) and not core._inc_scope_excludes(sc, key)

    best_inc = max([r["n_shared"] for r in kept0 if _is_incumbent(r)] or [0])

    weak_floor = variant in ("K1b", "K1ab")
    if weak_floor and best_inc < core.ANTSEG_MIN_SHARED:
        need = core.ANTSEG_MIN_SHARED
    else:
        need = max(core.ANTSEG_MIN_SHARED, best_inc + core.ANTSEG_MARGIN)

    kept = []
    for r in kept0:
        if _inc_of(r) and (r["n_shared"] < core.ANTSEG_MIN_SHARED or r["n_shared"] < need):
            demoted.append({"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                            "reason": "below_increment_eligibility",
                            "best_incumbent_n_shared": best_inc,
                            "needs_n_shared": need})
            continue
        kept.append(r)
    status["status"] = "in_scope" if not _out else "in_scope_partial"
    status["tissue"] = tissue
    status["best_incumbent_n_shared"] = best_inc
    return kept, demoted, status


class PatchedGuard(object):
    """Context manager: route `core._antseg_guard_split` through `guard_replay` for one variant.

    Also records the captured argument tuple of the last guard call so the per-candidate
    evidence table can be reconstructed without re-running the whole pipeline.
    """

    def __init__(self, variant, scope_by_id_map):
        self.variant = variant
        self.sbm = scope_by_id_map
        self.cap = {}
        self._orig = None

    def __enter__(self):
        self._orig = core._antseg_guard_split
        cap = self.cap

        def wrapped(rank_full, owner_map, tissue, scope_tissues, is_state_entry, **kw):
            cap.clear()
            cap.update(rank_full=[dict(r) for r in rank_full], owner_map=dict(owner_map),
                       tissue=tissue, scope_map=kw.get("scope_map"),
                       libs=tuple(kw.get("libs", (core.ANTSEG_LIB_ID,))),
                       is_state_entry=is_state_entry)
            res = guard_replay(rank_full, owner_map, tissue, kw.get("scope_map"),
                               cap["libs"], is_state_entry, self.variant, self.sbm)
            cap["kept"] = [dict(r) for r in res[0]]
            cap["demoted"] = [dict(d) for d in res[1]]
            cap["status"] = res[2]
            return res

        core._antseg_guard_split = wrapped
        return self

    def __exit__(self, *exc):
        core._antseg_guard_split = self._orig
        return False


def env_clean():
    """The A4 run recorded a 0-byte ENV_LOG (no EYEKB_* switches). Assert the same here."""
    bad = {k: v for k, v in os.environ.items() if k.startswith("EYEKB_")}
    return bad


def env_forced_defaults():
    """Force every feature switch to its shipped default so the replay is the production bytes."""
    for k in list(os.environ):
        if k.startswith("EYEKB_"):
            os.environ.pop(k, None)
    os.environ["EYEKB_ACT_ANTSEG"] = "1"       # shipped default ON since 2026-10-20
    os.environ.pop("EYEKB_KB_ANTIUNION", None)  # shipped default OFF
    os.environ.pop("EYEKB_CL_KEY", None)        # shipped default OFF
    os.environ.pop("EYEKB_SPECIFICITY_RANK", None)


def sha(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rel(tcl, pcl, present):
    if not present:
        return "abstain"
    if not tcl or not pcl:
        return "unmappable"
    return SC.relate(tcl, pcl, TERMS, MEMO)


def align_loader(inject_antseg=False):
    um = json.load(open(ALIGN, encoding="utf-8"))["labels"]
    if inject_antseg:
        for e in json.load(open(ANTSEG, encoding="utf-8"))["entries"]:
            if e.get("cl_id") and e["class_name"] not in um:
                um[e["class_name"]] = {"cl_id": e["cl_id"], "label": e["class_name"]}
    return um


def align_cl(um, name):
    if not name:
        return None, "no_candidate"
    base = name.split("::")[-1]
    rec = um.get(base) or um.get(name)
    if rec is None:
        return None, "not_in_alignment"
    if rec.get("status") == "mapped" and rec.get("cl_id"):
        return rec["cl_id"], "mapped"
    return None, rec.get("status") or "unmapped"


def read_tsv(p):
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write_tsv(p, rows, fieldnames=None):
    if not rows:
        open(p, "w").write("")
        return
    fn = fieldnames or list(rows[0].keys())
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fn, delimiter="\t")
        w.writeheader()
        w.writerows(rows)


def sha_text(s):
    import hashlib
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()
