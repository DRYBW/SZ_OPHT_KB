#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-A4-KBARM-ROOTCAUSE / step 2 (READ-ONLY).

(a) Reproduce the recorded A4 KB-arm response for all 18 clusters by calling the shipped
    `eyekb_core.query_marker` with the recorded query genes (identity check, no re-running of
    the evaluation main table: the queries are the recorded top-10 gene lists).
(b) Capture the exact argument tuple that reaches `_antseg_guard_split` so the incumbent bar
    can be recomputed under candidate fix policies;
    the shipped policy is first replayed through the same local replay to prove the replay
    is byte-faithful (kept / demoted / status / best_incumbent identical).
(c) Counterfactual: three candidate incumbent policies + the shipped one, scored with the
    frozen label map + CL relatedness (same verdict logic as 08_score).

Outputs (all under ../tables and ../work):
  03_a4_repro_check.tsv            per-cluster identity check vs recorded response
  04_a4_counterfactual_clusters.tsv
  04_a4_counterfactual_summary.json
"""
import collections
import copy
import csv
import json
import os
import sys

REPO = "/home/ubuntu/EYEKB_REPO"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/kb_arm_rootcause"
REPORT = "/mnt/D/EyeKB/plans/p0_4_external_run/05_kb/A4_run1/annotation_evidence_report.json"
PERCL = "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/PER_CLUSTER.tsv"
LMAP = "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv"
ALIGN = REPO + "/kb/markers/markers_cl_alignment_v2_unified.json"

sys.path.insert(0, REPO + "/mcp_server")
sys.path.insert(0, "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts")
import eyekb_core as core  # noqa: E402
import s0_common as SC  # noqa: E402

TERMS = SC.load_cl(SC.OBO_BASE)
MEMO = {}

ALIGN_D = json.load(open(ALIGN, encoding="utf-8"))["labels"]


def align_cl(name):
    if not name:
        return None, "no_candidate"
    base = name.split("::")[-1]
    rec = ALIGN_D.get(base) or ALIGN_D.get(name)
    if rec is None:
        return None, "not_in_alignment"
    if rec.get("status") == "mapped" and rec.get("cl_id"):
        return rec["cl_id"], "mapped"
    return None, rec.get("status") or "unmapped"


def verdict(tcl, pred_name, present=True):
    if not present:
        return "abstain", ""
    pcl, st = align_cl(pred_name)
    if not tcl or not pcl:
        return "unmappable", st
    return SC.relate(tcl, pcl, TERMS, MEMO), st


# ---------------------------------------------------------------- guard replay
def incumbent_predicate_factory(variant, owner_map, libs, key, scope_by_id, tissue_key,
                                crosswalk_classes, is_state_entry=None,
                                inventory_available=True):
    """Return a predicate `is_incumbent(candidate_dict)` under a named policy."""
    inc_of = lambda r: core._antseg_is_increment(r, owner_map, libs)
    _se = is_state_entry or (lambda e: False)

    def base_pred(x):
        p = owner_map.get(x["cell_type"], "")
        return (bool(p) and core._lib_id_of(p) in core._production_lib_ids()
                and not inc_of(x) and not _se(x))

    if variant == "shipped":
        return lambda x: base_pred(x)

    if variant == "S1_scope_covered_incumbent":
        # incumbent must come from a library that declares a scope_tissues set covering
        # this tissue (any library with no declaration can never be an incumbent)
        def f(x):
            if not base_pred(x):
                return False
            p = owner_map.get(x["cell_type"], "")
            sc = scope_by_id.get(core._lib_id_of(p), ())
            return bool(sc) and not core._inc_scope_excludes(sc, tissue_key)
        return f

    if variant == "S2_incumbent_floor":
        # an incumbent must itself clear the admission floor (n_shared >= ANTSEG_MIN_SHARED)
        return lambda x: base_pred(x) and x["n_shared"] >= core.ANTSEG_MIN_SHARED

    if variant == "S3_crosswalk_row":
        # the incumbent class must be a class this tissue's inventory actually enumerates
        def f(x):
            if not base_pred(x):
                return False
            base = str(x["cell_type"]).split("::")[-1]
            return base in crosswalk_classes
        return f

    if variant == "S5_crosswalk_row_failopen":
        # S3 but FAIL-OPEN when the tissue has no usable inventory (mirrors _tissue_scope_split:
        # a tissue whose inventory_status != 'available' must not narrow anything)
        if not inventory_available:
            return lambda x: base_pred(x)
        return incumbent_predicate_factory("S3_crosswalk_row", owner_map, libs, key,
                                          scope_by_id, tissue_key, crosswalk_classes, _se)

    if variant == "S6_floor_or_crosswalk_failopen":
        if not inventory_available:
            return lambda x: base_pred(x)
        f2 = incumbent_predicate_factory("S2_incumbent_floor", owner_map, libs, key,
                                         scope_by_id, tissue_key, crosswalk_classes, _se)
        f3 = incumbent_predicate_factory("S3_crosswalk_row", owner_map, libs, key,
                                         scope_by_id, tissue_key, crosswalk_classes, _se)
        return lambda x: f2(x) or f3(x)

    if variant == "S4_floor_and_crosswalk":
        f2 = incumbent_predicate_factory("S2_incumbent_floor", owner_map, libs, key,
                                         scope_by_id, tissue_key, crosswalk_classes, _se)
        f3 = incumbent_predicate_factory("S3_crosswalk_row", owner_map, libs, key,
                                         scope_by_id, tissue_key, crosswalk_classes, _se)
        return lambda x: f2(x) and f3(x)

    raise ValueError(variant)


def guard_replay(rank_full, owner_map, tissue, scope_map, libs, is_state_entry, variant,
                 scope_by_id, crosswalk_classes, inventory_available=True):
    """Local replay of `_antseg_guard_split` with a pluggable incumbent policy.

    Steps 1 and 2 of the shipped function are copied verbatim; only the `_is_incumbent`
    predicate and the `best_inc` aggregation are parameterised.
    """
    key = core._tissue_key(tissue)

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
    is_inc = incumbent_predicate_factory(variant, owner_map, libs, key, scope_by_id,
                                         key, crosswalk_classes, is_state_entry,
                                         inventory_available)
    best_inc = max([r["n_shared"] for r in kept0 if is_inc(r)] or [0])
    kept = []
    for r in kept0:
        if _inc_of(r) and (r["n_shared"] < core.ANTSEG_MIN_SHARED
                           or r["n_shared"] < best_inc + core.ANTSEG_MARGIN):
            demoted.append({"cell_type": r["cell_type"], "n_shared": r["n_shared"],
                            "reason": "below_increment_eligibility",
                            "best_incumbent_n_shared": best_inc,
                            "needs_n_shared": max(core.ANTSEG_MIN_SHARED,
                                                  best_inc + core.ANTSEG_MARGIN)})
            continue
        kept.append(r)
    status["status"] = "in_scope" if not _out else "in_scope_partial"
    status["tissue"] = tissue
    status["best_incumbent_n_shared"] = best_inc
    return kept, demoted, status


def main():
    rep = json.load(open(REPORT, encoding="utf-8"))
    per = {r["cluster"]: r for r in csv.DictReader(open(PERCL, encoding="utf-8"), delimiter="\t")}
    lmap = {r["label"]: (r["cl_id"] or "") for r in csv.DictReader(open(LMAP, encoding="utf-8"),
                                                                   delimiter="\t")}
    cw = json.load(open(REPO + "/kb/baselines/_tissue_class_crosswalk_v1.json", encoding="utf-8"))
    xw_classes = {str(c.get("kb_class")).strip() for c in
                  ((cw.get("tissues") or {}).get("ocular_surface") or {}).get("classes") or []}
    dbs = core._load_marker_dbs("all")
    scope_by_id = {core._lib_id_of(p, db): tuple(core._declared_scope(db)) for _, p, db in dbs}

    cap = {}
    orig = core._antseg_guard_split

    def wrapped(rank_full, owner_map, tissue, scope_tissues, is_state_entry, **kw):
        res = orig(rank_full, owner_map, tissue, scope_tissues, is_state_entry, **kw)
        cap.clear()
        cap.update(rank_full=copy.deepcopy(rank_full), owner_map=dict(owner_map),
                   tissue=tissue, scope_map=kw.get("scope_map"),
                   libs=kw.get("libs", (core.ANTSEG_LIB_ID,)),
                   is_state_entry=is_state_entry, out=copy.deepcopy(res))
        return res

    core._antseg_guard_split = wrapped
    variants = ["shipped", "S1_scope_covered_incumbent", "S2_incumbent_floor",
                "S3_crosswalk_row", "S4_floor_and_crosswalk",
                "S5_crosswalk_row_failopen", "S6_floor_or_crosswalk_failopen"]
    repro_rows = []
    cf_rows = []
    cf_agg = {v: collections.Counter() for v in variants}
    state_km = core._x4b_state_map()

    for c in rep["clusters"]:
        cid = c["cluster"]
        kb = c["kb_marker"]
        genes = c["top_genes"]
        rec_rank = kb.get("celltype_ranking") or []
        rec_guard = kb.get("antseg_guard")
        rec_dem = kb.get("antseg_guard_demoted") or []

        r = core.query_marker(genes=list(genes), library="all", species="human",
                              tissue="ocular_surface")
        same_rank = ([x["cell_type"] for x in (r.get("celltype_ranking") or [])]
                     == [x["cell_type"] for x in rec_rank])
        same_ns = ([x["n_shared"] for x in (r.get("celltype_ranking") or [])]
                   == [x["n_shared"] for x in rec_rank])
        same_guard = (r.get("antseg_guard") == rec_guard)
        same_dem = (r.get("antseg_guard_demoted") or []) == rec_dem
        repro_rows.append({"cluster": cid, "recorded_top1": rec_rank[0]["cell_type"] if rec_rank else "",
                           "reproduced_top1": (r.get("celltype_ranking") or [{}])[0].get("cell_type", ""),
                           "same_ranking_names": same_rank, "same_n_shared": same_ns,
                           "same_antseg_guard": same_guard, "same_antseg_demoted": same_dem,
                           "n_recorded_candidates": len(rec_rank),
                           "n_reproduced_candidates": len(r.get("celltype_ranking") or [])})

        # guard replay on the captured argument tuple (if the guard ran at all)
        if not cap:
            for v in variants:
                cf_rows.append({"cluster": cid, "variant": v, "guard_ran": "no",
                                "best_incumbent_n_shared": "", "new_top1": "",
                                "new_top1_verdict": per[cid]["kb_verdict"],
                                "verdict_changed": "no"})
                cf_agg[v][per[cid]["kb_verdict"]] += 1
            continue
        for v in variants:
            kept, dem, status = guard_replay(cap["rank_full"], cap["owner_map"], cap["tissue"],
                                            cap["scope_map"], cap["libs"],
                                            cap["is_state_entry"], v,
                                            scope_by_id, xw_classes)
            if status is None:
                # all increment candidates were already removed by the tissue-scope filter
                # before the guard ran -> nothing for the guard to do (recorded as such)
                cf_rows.append({"cluster": cid, "variant": v, "guard_ran": "no_inc_left",
                                "best_incumbent_n_shared": "", "new_top1": "",
                                "new_top1_verdict": per[cid]["kb_verdict"],
                                "verdict_changed": "no"})
                cf_agg[v][per[cid]["kb_verdict"]] += 1
                continue
            # post-guard: state split only (CL-key merge and specificity re-ranking are
            # default-OFF in this release; verified in 12 §3 of the report)
            rank_kept, _ = core._x4b_split_state_ranking(kept, state_km)
            top1 = rank_kept[0]["cell_type"] if rank_kept else ""
            vd, st = verdict(per[cid]["truth_cl"], top1, present=bool(rank_kept))
            cf_rows.append({"cluster": cid, "variant": v, "guard_ran": "yes",
                            "best_incumbent_n_shared": status.get("best_incumbent_n_shared", ""),
                            "new_top1": top1.split("::")[-1] if top1 else "",
                            "new_top1_n_shared": rank_kept[0]["n_shared"] if rank_kept else "",
                            "new_top1_verdict": vd, "align_status": st,
                            "shipped_top1": (rec_rank[0]["cell_type"].split("::")[-1] if rec_rank else ""),
                            "shipped_verdict": per[cid]["kb_verdict"],
                            "verdict_changed": "yes" if vd != per[cid]["kb_verdict"] else "no",
                            "n_demoted_below": len([d for d in dem
                                                    if d.get("reason") == "below_increment_eligibility"])})
            cf_agg[v][vd] += 1
            if v == "shipped":
                # replay must be byte-faithful to the shipped tuple
                assert [x["cell_type"] for x in kept] == [x["cell_type"] for x in cap["out"][0]], \
                    f"replay mismatch on cluster {cid} kept"
                assert status == cap["out"][2], f"replay mismatch on cluster {cid} status"

    core._antseg_guard_split = orig

    def dump(path, rows):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
            w.writeheader()
            w.writerows(rows)

    dump(OUT + "/tables/03_a4_repro_check.tsv", repro_rows)
    dump(OUT + "/tables/04_a4_counterfactual_clusters.tsv", cf_rows)

    summary = {
        "repro": {
            "n": len(repro_rows),
            "all_same_ranking_names": all(r["same_ranking_names"] for r in repro_rows),
            "all_same_n_shared": all(r["same_n_shared"] for r in repro_rows),
            "all_same_antseg_guard": all(r["same_antseg_guard"] for r in repro_rows),
            "all_same_antseg_demoted": all(r["same_antseg_demoted"] for r in repro_rows),
        },
        "counterfactual_cluster_level_N18": {
            v: {"verdicts": dict(cf_agg[v]),
                "same_cl": cf_agg[v].get("same_cl", 0),
                "wide_pct": round(100.0 * (cf_agg[v].get("same_cl", 0)
                                           + cf_agg[v].get("subsumed", 0)) / 18, 2),
                "strict_pct": round(100.0 * cf_agg[v].get("same_cl", 0) / 18, 2),
                "coverage_pct": round(100.0 * (18 - cf_agg[v].get("abstain", 0)
                                               - cf_agg[v].get("unmappable", 0)) / 18, 2)}
            for v in variants},
    }
    json.dump(summary, open(OUT + "/work/A4_counterfactual_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    # show what changes
    for row in cf_rows:
        if row.get("verdict_changed") == "yes" or (row.get("variant") == "S2_incumbent_floor"
                                                   and row.get("shipped_top1", "") != row.get("new_top1", "")):
            print(row)


if __name__ == "__main__":
    main()
