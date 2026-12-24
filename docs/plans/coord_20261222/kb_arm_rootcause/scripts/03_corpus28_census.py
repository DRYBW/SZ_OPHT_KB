#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-A4-KBARM-ROOTCAUSE / step 3 (READ-ONLY).

28-volume / 721-cluster regression corpus census + counterfactual.

Question answered: does the "a cross-tissue (scope-less) incumbent raises the increment
admission bar" mechanism fire only on the ocular surface, or in other tissues too — and what
would each candidate incumbent policy do to the frozen 28-volume readings?

Read-only: every input is a recorded production artefact (the 28 evidence reports + the
frozen JOINT_28VOL truth table); nothing on disk is modified. The KB arm is re-evaluated by
calling the shipped `eyekb_core.query_marker` on the recorded top-10 gene panels (the same
queries the production reports ran), in-process only.

Outputs (under ../tables and ../work):
  05_corpus28_guard_census.tsv        per-cluster census row (one per cluster)
  05_corpus28_summary.json            per-tissue + per-variant aggregates
  06_corpus28_counterfactual.tsv      per-cluster changed rows (all variants)
"""
import collections
import csv
import json
import os
import sys

REPO = "/home/ubuntu/EYEKB_REPO"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/kb_arm_rootcause"
CORPUS = "/mnt/D/EyeKB/plans/oss_check_20261019/dl/results"
JOINT = "/mnt/D/EyeKB/plans/retina_deep_20261020/out/JOINT_28VOL.json"
ALIGN = REPO + "/kb/markers/markers_cl_alignment_v2_unified.json"
ANTSEG = REPO + "/kb/markers/markers_v10_antseg_increment.json"
CROSSWALK = REPO + "/kb/baselines/_tissue_class_crosswalk_v1.json"

sys.path.insert(0, REPO + "/mcp_server")
sys.path.insert(0, "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts")
import eyekb_core as core  # noqa: E402
import s0_common as SC  # noqa: E402

TERMS = SC.load_cl(SC.OBO_BASE)
MEMO = {}


def load_paths():
    sys.path.insert(0, OUT + "/scripts")
    import importlib
    m = importlib.import_module("02_a4_repro_and_counterfactual")
    return m


def main():
    mod = load_paths()
    cf = mod  # guard_replay lives in script 02 and is imported, not re-implemented

    um = json.load(open(ALIGN, encoding="utf-8"))["labels"]
    for e in json.load(open(ANTSEG, encoding="utf-8"))["entries"]:
        if e.get("cl_id") and e["class_name"] not in um:
            um[e["class_name"]] = {"cl_id": e["cl_id"], "label": e["class_name"]}
    cw = json.load(open(CROSSWALK, encoding="utf-8"))
    xw = {t: {str(c.get("kb_class")).strip() for c in (rec.get("classes") or [])}
          for t, rec in (cw.get("tissues") or {}).items()}
    xw_avail = {t: (rec.get("inventory_status") == "available" and bool(xw.get(t)))
                for t, rec in (cw.get("tissues") or {}).items()}
    det = json.load(open(JOINT, encoding="utf-8"))["detail"]
    truth = {(o["vol"], str(o["cluster"])): o for o in det}

    dbs = core._load_marker_dbs("all")
    scope_by_id = {core._lib_id_of(p, db): tuple(core._declared_scope(db)) for _, p, db in dbs}
    path_by_id = {core._lib_id_of(p, db): str(p) for _, p, db in dbs}

    cap = {}
    orig = core._antseg_guard_split

    def wrapped(rank_full, owner_map, tissue, scope_tissues, is_state_entry, **kw):
        res = orig(rank_full, owner_map, tissue, scope_tissues, is_state_entry, **kw)
        cap.clear()
        cap.update(rank_full=rank_full, owner_map=dict(owner_map), tissue=tissue,
                   scope_map=kw.get("scope_map"), libs=kw.get("libs", (core.ANTSEG_LIB_ID,)),
                   is_state_entry=is_state_entry)
        return res

    core._antseg_guard_split = wrapped

    variants = ["shipped", "S1_scope_covered_incumbent", "S2_incumbent_floor",
                "S3_crosswalk_row", "S4_floor_and_crosswalk",
                "S5_crosswalk_row_failopen", "S6_floor_or_crosswalk_failopen"]
    census_rows, cf_rows = [], []
    state_km = core._x4b_state_map()

    def cl_of(name):
        base = str(name).split("::")[-1]
        rec = um.get(base) or um.get(name) or {}
        return rec.get("cl_id") or None

    vols = sorted({o["vol"] for o in det})
    lim = os.environ.get("CORPUS28_LIMIT")
    if lim:
        vols = vols[:int(lim)]
    for vol in vols:
        rep = json.load(open(f"{CORPUS}/{vol}/annotation_evidence_report.json", encoding="utf-8"))
        tissue = ((rep.get("inputs") or {}).get("tissue") or "").strip().lower() or None
        sp = ((rep.get("inputs") or {}).get("species") or "human").strip().lower()
        tkey = core._tissue_key(tissue or "")
        xw_t = xw.get(tissue or "", set())
        avail_t = bool(xw_avail.get(tissue or "", False))
        for c in rep["clusters"]:
            cid = str(c["cluster"])
            key = (vol, cid)
            o = truth.get(key)
            if o is None:
                continue
            genes = list(c["top_genes"] or (c["kb_marker"] or {}).get("query") or [])
            if not genes:
                continue
            cap.clear()
            r = core.query_marker(genes=genes, library="all", species=sp,
                                  volume_species=sp, volume_id=vol, tissue=tissue)
            ag = r.get("antseg_guard")
            kept_rec = r.get("celltype_ranking") or []
            shipped_top = kept_rec[0]["cell_type"] if kept_rec else ""
            shipped_cl = cl_of(shipped_top)
            shipped_v = ("abstain" if not kept_rec
                         else ("unmappable" if (not o["truth_cl"] or not shipped_cl)
                               else SC.relate(o["truth_cl"], shipped_cl, TERMS, MEMO)))
            # incumbent reconstruction from the shipped response's own ranking
            best = (ag or {}).get("best_incumbent_n_shared")
            inc_rows = []
            for rr in kept_rec:
                if best is not None and rr["n_shared"] == best:
                    lid = core._lib_id_of(str(rr.get("library") or ""))
                    sc = scope_by_id.get(lid, ())
                    base = rr["cell_type"].split("::")[-1]
                    inc_rows.append({
                        "cell_type": base, "n_shared": rr["n_shared"],
                        "library_id": lid, "library_file": os.path.basename(path_by_id.get(lid, "")),
                        "library_declares_scope": "yes" if sc else "no",
                        "library_scope_covers_tissue": ("yes" if (sc and not
                                                          core._inc_scope_excludes(sc, tkey))
                                                         else ("no" if sc else "n/a")),
                        "in_tissue_crosswalk_classes": "yes" if base in xw_t else "no",
                        "shared_genes": ";".join(rr.get("shared_genes") or []),
                    })
            census_rows.append({
                "vol": vol, "tissue": tissue or "", "cluster": cid, "n_cells": o["n"],
                "truth": o.get("truth", ""), "truth_cl": o.get("truth_cl", ""),
                "guard_status": (ag or {}).get("status", ""),
                "best_incumbent_n_shared": "" if best is None else best,
                "bar_raised": "yes" if (best or 0) > 0 else "no",
                "incumbent_celltypes": " | ".join(f'{x["cell_type"]}(n={x["n_shared"]})' for x in inc_rows),
                "incumbent_library_ids": " | ".join(sorted({x["library_id"] for x in inc_rows})),
                "incumbent_lib_scope_covers_tissue": " | ".join(sorted({x["library_scope_covers_tissue"] for x in inc_rows})),
                "incumbent_in_tissue_crosswalk": " | ".join(sorted({x["in_tissue_crosswalk_classes"] for x in inc_rows})),
                "n_demoted_below_incr": len([d for d in (r.get("antseg_guard_demoted") or [])
                                             if d.get("reason") == "below_increment_eligibility"]),
                "shipped_top1": shipped_top.split("::")[-1] if shipped_top else "",
                "shipped_verdict": shipped_v,
            })
            # counterfactuals (only when the guard ran with an incumbent bar)
            if ag is None or not cap or not kept_rec:
                for v in variants:
                    cf_rows.append({"vol": vol, "tissue": tissue or "", "cluster": cid,
                                    "variant": v, "guard_ran": "no", "best_incumbent_n_shared": "",
                                    "shipped_top1": shipped_top.split("::")[-1] if shipped_top else "",
                                    "new_top1": shipped_top.split("::")[-1] if shipped_top else "",
                                    "shipped_verdict": shipped_v, "new_verdict": shipped_v,
                                    "changed": "no"})
                continue
            for v in variants:
                kept, dem, status = cf.guard_replay(
                    cap["rank_full"], cap["owner_map"], cap["tissue"], cap["scope_map"],
                    cap["libs"], cap["is_state_entry"], v, scope_by_id, xw_t, avail_t)
                if status is None:
                    kept2, dem2 = kept, dem
                else:
                    kept2 = kept
                rk, _ = core._x4b_split_state_ranking(kept2, state_km)
                top = rk[0]["cell_type"] if rk else ""
                pcl = cl_of(top) if top else None
                vd = ("abstain" if not rk else ("unmappable" if (not o["truth_cl"] or not pcl)
                                                else SC.relate(o["truth_cl"], pcl, TERMS, MEMO)))
                cf_rows.append({"vol": vol, "tissue": tissue or "", "cluster": cid,
                                "variant": v, "guard_ran": "yes",
                                "best_incumbent_n_shared": (status or {}).get("best_incumbent_n_shared", ""),
                                "shipped_top1": shipped_top.split("::")[-1] if shipped_top else "",
                                "new_top1": top.split("::")[-1] if top else "",
                                "shipped_verdict": shipped_v, "new_verdict": vd,
                                "changed": "yes" if (vd != shipped_v) else
                                           ("top1" if (top != shipped_top) else "no")})
    core._antseg_guard_split = orig

    with open(OUT + "/tables/05_corpus28_guard_census.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(census_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(census_rows)
    with open(OUT + "/tables/06_corpus28_counterfactual.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cf_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(cf_rows)

    # ---- aggregates
    per_tissue = collections.defaultdict(lambda: collections.Counter())
    for r in census_rows:
        t = r["tissue"] or "(none)"
        a = per_tissue[t]
        a["clusters"] += 1
        a["cells"] += int(r["n_cells"])
        a["guard_ran"] += 1 if r["guard_status"] in ("in_scope", "in_scope_partial") else 0
        a["bar_raised"] += 1 if r["bar_raised"] == "yes" else 0
        a["bar_raised_by_scope_less_lib"] += 1 if (r["bar_raised"] == "yes"
                                                   and r["incumbent_lib_scope_covers_tissue"] == "n/a") else 0
        a["bar_raised_by_out_of_tissue_lib"] += 1 if (r["bar_raised"] == "yes"
                                                      and r["incumbent_lib_scope_covers_tissue"] == "no") else 0
        a["bar_raised_by_in_tissue_lib"] += 1 if (r["bar_raised"] == "yes"
                                                  and r["incumbent_lib_scope_covers_tissue"] == "yes") else 0
        a["bar_raised_by_unenumerated_class"] += 1 if (r["bar_raised"] == "yes"
                                                       and r["incumbent_in_tissue_crosswalk"] == "no") else 0
        a["demoted_below_incr"] += int(r["n_demoted_below_incr"])
        a["shipped_" + r["shipped_verdict"]] += 1

    overall = {}
    for v in variants:
        sub = [x for x in cf_rows if x["variant"] == v]
        c = collections.Counter()
        c_cells = collections.Counter()
        for x in sub:
            c[x["new_verdict"]] += 1
            c_cells[x["new_verdict"]] += int(truth[(x["vol"], x["cluster"])]["n"])
        ch = [x for x in sub if x["changed"] in ("yes", "top1")]
        overall[v] = {
            "clusters": len(sub),
            "verdicts": dict(c),
            "cells_verdicts": dict(c_cells),
            "n_changed_top1": sum(1 for x in sub if x["changed"] in ("yes", "top1")),
            "n_changed_verdict": sum(1 for x in sub if x["changed"] == "yes"),
            "same_cl_pct_cluster": round(100.0 * c["same_cl"] / max(len(sub), 1), 2),
            "wide_pct_cluster": round(100.0 * (c["same_cl"] + c["subsumed"]) / max(len(sub), 1), 2),
            "same_cl_pct_cell": round(100.0 * c_cells["same_cl"] / max(sum(c_cells.values()), 1), 2),
            "wide_pct_cell": round(100.0 * (c_cells["same_cl"] + c_cells["subsumed"])
                                   / max(sum(c_cells.values()), 1), 2),
            "changed_by_tissue": dict(collections.Counter(x["tissue"] or "(none)" for x in ch)),
        }
    # harm / gain vs shipped, per variant, cell-weighted and cluster-weighted
    ship = {x["vol"] + "|" + x["cluster"]: x["new_verdict"] for x in cf_rows if x["variant"] == "shipped"}
    for v in variants:
        harm = gain = harm_c = gain_c = 0
        for x in [y for y in cf_rows if y["variant"] == v]:
            k = x["vol"] + "|" + x["cluster"]
            b, a = ship[k], x["new_verdict"]
            n = int(truth[(x["vol"], x["cluster"])]["n"])
            if b == "same_cl" and a != "same_cl":
                harm += 1; harm_c += n
            if b != "same_cl" and a == "same_cl":
                gain += 1; gain_c += n
        overall[v]["harm_clusters"] = harm
        overall[v]["gain_clusters"] = gain
        overall[v]["harm_cells"] = harm_c
        overall[v]["gain_cells"] = gain_c
    summary = {"n_clusters": len(census_rows),
               "n_volumes": len(vols),
               "tissues": {t: dict(a) for t, a in sorted(per_tissue.items())},
               "overall": overall}
    json.dump(summary, open(OUT + "/work/corpus28_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps({"tissues": summary["tissues"],
                      "overall": {k: {kk: vv for kk, vv in v.items() if kk != "cells_verdicts"}
                                  for k, v in overall.items()}}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
