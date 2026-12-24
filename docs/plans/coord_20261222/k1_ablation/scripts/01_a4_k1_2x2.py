#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-K1-ABLATION / step 1: A4 (GSE299152) 18-cluster 2x2 guard ablation (READ-ONLY).

K0 shipped / K1a incumbent-scope filter / K1b weak-incumbent floor / K1ab both.
Everything else (marker tables, candidate set, top-10 queries, clustering, ranking, tie-break,
frozen label map) is untouched: the queries replayed are the recorded A4 top-10 gene panels.

Identity gate: K0 replay must reproduce the frozen A4 KB-arm response for all 18 clusters
(ranking names, n_shared, antseg_guard, antseg_guard_demoted) and the frozen PER_CLUSTER
kb_verdict. Any mismatch aborts.

Outputs: ../tables/T01..T05, ../tables/T13_A4 (byte-identity rows), ../work/a4_2x2_summary.json
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("k1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                              "00_common.py"))
K1 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(K1)
sys.modules["k1_common"] = K1

core = K1.core
OUT = K1.ROOT
T = OUT + "/tables"
W = OUT + "/work"


def eligibility_map(kept, demoted):
    m = {}
    for r in kept:
        m[r["cell_type"]] = "eligible"
    for d in demoted:
        m[d["cell_type"]] = "demoted:" + d.get("reason", "?")
    return m


def main():
    K1.env_forced_defaults()
    bad = K1.env_clean()
    print("[env] EYEKB_* set after forcing defaults:", bad or "none (only EYEKB_ACT_ANTSEG=1)")

    rep = json.load(open(K1.A4 + "/05_kb/A4_run1/annotation_evidence_report.json", encoding="utf-8"))
    per = {r["cluster"]: r for r in K1.read_tsv(K1.A4 + "/08_score/PER_CLUSTER.tsv")}
    um = K1.align_loader(inject_antseg=False)     # frozen A4 scoring convention
    sbi, bmap = K1.scope_by_id()
    state_km = core._x4b_state_map()

    rep_by_cl = {str(c["cluster"]): c for c in rep["clusters"]}
    clusters = sorted(rep_by_cl, key=int)

    ledger, det_rows, byte_rows = [], [], []
    summary = {v: collections.Counter() for v in K1.VARIANTS}
    top1_by = {v: {} for v in K1.VARIANTS}
    verdict_by = {v: {} for v in K1.VARIANTS}

    for cid in clusters:
        c = rep_by_cl[cid]
        genes = list(c["top_genes"])
        rec_rank = ((c.get("kb_marker") or {}).get("celltype_ranking") or [])
        rec_guard = (c.get("kb_marker") or {}).get("antseg_guard")
        rec_dem = (c.get("kb_marker") or {}).get("antseg_guard_demoted") or []
        tcl = per[cid]["truth_cl"]

        for v in K1.VARIANTS:
            with K1.PatchedGuard(v, sbi) as pg:
                r = core.query_marker(genes=genes, library="all", species="human",
                                      tissue="ocular_surface")
            cap = dict(pg.cap)
            kept = cap.get("kept") or []
            dem = cap.get("demoted") or []
            status = cap.get("status")
            rk, _state = core._x4b_split_state_ranking(kept, state_km)
            top1 = rk[0]["cell_type"] if rk else ""
            bare = top1.split("::")[-1] if top1 else ""
            pcl, _st = K1.align_cl(um, top1 or None)
            vd = K1.rel(tcl, pcl, bool(top1))
            top1_by[v][cid] = bare
            verdict_by[v][cid] = vd
            summary[v][vd] += 1

            # ---- identity gate (K0 only) against the frozen A4 response
            if v == "K0":
                assert [x["cell_type"] for x in (r.get("celltype_ranking") or [])] == \
                       [x["cell_type"] for x in rec_rank], f"K0 ranking mismatch cluster {cid}"
                assert [x["n_shared"] for x in (r.get("celltype_ranking") or [])] == \
                       [x["n_shared"] for x in rec_rank], f"K0 n_shared mismatch cluster {cid}"
                assert (r.get("antseg_guard") == rec_guard), f"K0 guard mismatch cluster {cid}"
                assert ((r.get("antseg_guard_demoted") or []) == rec_dem), \
                    f"K0 demoted mismatch cluster {cid}"
                assert vd == per[cid]["kb_verdict"], \
                    f"K0 verdict mismatch cluster {cid}: {vd} vs {per[cid]['kb_verdict']}"

            elig = eligibility_map(kept, dem)
            inc_cls = [x["cell_type"] for x in (cap.get("rank_full") or [])
                       if core._antseg_is_increment(x, cap["owner_map"], cap["libs"])]
            inc_left = [x for x in (cap.get("rank_full") or [])
                        if x["cell_type"] in elig or x["cell_type"] in
                        [d["cell_type"] for d in dem]]

            # representative candidate = highest n_shared increment candidate after scope filter
            cand_pool = [x for x in (cap.get("rank_full") or []) if x["cell_type"] in
                         {y["cell_type"] for y in kept} | {d["cell_type"] for d in dem}]
            inc_cand = [x for x in cand_pool
                        if core._antseg_is_increment(x, cap["owner_map"], cap["libs"])]
            inc_cand.sort(key=lambda x: -x["n_shared"])
            cand = inc_cand[0] if inc_cand else None

            # incumbent(s) at K0 that set the bar
            k0_best = None
            if v == "K0" and status:
                k0_best = status.get("best_incumbent_n_shared")
            ledger.append(None)  # placeholder, filled after the loop sees K0

            # candidate detail rows for this (cluster, variant)
            for x in sorted(cap.get("rank_full") or [], key=lambda y: -y["n_shared"]):
                p = cap["owner_map"].get(x["cell_type"], "")
                lid = core._lib_id_of(p) if p else ""
                det_rows.append({
                    "cluster": cid, "variant": v,
                    "candidate_class": x["cell_type"],
                    "n_shared": x["n_shared"],
                    "shared_genes": ";".join(x.get("shared_genes") or []),
                    "library": bmap.get(lid, ""), "library_id": lid,
                    "is_increment_class": "yes" if core._antseg_is_increment(x, cap["owner_map"], cap["libs"]) else "no",
                    "is_top1_under_variant": "yes" if x["cell_type"] == top1 else "no",
                    "eligibility": elig.get(x["cell_type"], "(removed_before_eligibility_layer)"),
                    "in_ranking_after_guard": "yes" if x["cell_type"] in
                    {y["cell_type"] for y in kept} else "no",
                })

            byte_rows.append({
                "dataset": "A4_GSE299152", "cluster": cid, "variant": v,
                "payload_sha256": None,  # filled below
                "ranking_names_equal_K0": None,
                "guard_fields_equal_K0": None,
            })
            # stash for final assembly
            ledger[-1] = {
                "variant": v, "cluster": cid,
                "top1": bare, "verdict": vd, "status": status,
                "cand": cand, "elig": elig, "kept_names": [x["cell_type"] for x in kept],
                "dem": dem,
                "payload": json.dumps({"ranking": r.get("celltype_ranking"),
                                       "demoted": r.get("antseg_guard_demoted"),
                                       "guard": r.get("antseg_guard")},
                                      sort_keys=True, ensure_ascii=False),
            }

    # ---------------------------------------------------------------- assemble ledger
    idx = {(row["variant"], row["cluster"]): row for row in ledger}
    elig_inc = collections.Counter()
    for d in det_rows:
        if d["is_increment_class"] == "yes" and d["eligibility"] == "eligible":
            elig_inc[(d["cluster"], d["variant"])] += 1
    out_rows = []
    for cid in clusters:
        k0 = idx[("K0", cid)]
        k0_status = k0["status"] or {}
        k0_best = k0_status.get("best_incumbent_n_shared", "")
        # incumbent class names at K0 achieving best (from candidate detail of K0)
        inc_names = [d["candidate_class"] for d in det_rows
                     if d["cluster"] == cid and d["variant"] == "K0"
                     and d["is_increment_class"] == "no"
                     and d["eligibility"] == "eligible"
                     and str(d["n_shared"]) == str(k0_best)
                     and k0_best not in ("", None)]
        inc_libs = sorted({d["library"] for d in det_rows
                           if d["cluster"] == cid and d["variant"] == "K0"
                           and d["candidate_class"] in inc_names})
        for v in K1.VARIANTS:
            row = idx[(v, cid)]
            st = row["status"] or {}
            cand = row["cand"]
            cand_cls = cand["cell_type"] if cand else ""
            cand_ns = cand["n_shared"] if cand else ""
            old_elig = idx[("K0", cid)]["elig"].get(cand_cls, "") if cand else ""
            new_elig = row["elig"].get(cand_cls, "") if cand else ""
            old_pred = idx[("K0", cid)]["top1"]
            new_pred = row["top1"]
            old_sc = per[cid]["kb_verdict"]
            new_sc = row["verdict"]
            if row["status"] is None:
                reason = "guard_not_run:no_increment_candidate"
            elif v == "K0":
                reason = "K0_shipped_baseline"
            elif new_pred != old_pred or new_sc != old_sc:
                reason = ("change:threshold %s->%s (best_incumbent %s->%s); %s %s->%s; top1 %s->%s" % (
                    idx[("K0", cid)]["status"].get("best_incumbent_n_shared"),
                    st.get("best_incumbent_n_shared"), k0_best,
                    st.get("best_incumbent_n_shared"), cand_cls, old_elig, new_elig,
                    old_pred or "(none)", new_pred or "(none)"))
            else:
                reason = "no_change:guard_fired_but_top1_and_scoring_identical"
            out_rows.append({
                "variant": v, "dataset": "A4_GSE299152", "cluster": cid,
                "reference_truth": per[cid]["modal_author_label"],
                "baseline_prediction": old_pred,
                "baseline_guard_incumbent": " | ".join(inc_names),
                "incumbent_n_shared": k0_best,
                "candidate_n_shared": cand_ns,
                "old_eligibility": old_elig,
                "new_eligibility": new_elig,
                "new_prediction": new_pred,
                "old_scoring_status": old_sc,
                "new_scoring_status": new_sc,
                "change_reason": reason,
                # ---- extras (provenance / audit)
                "truth_cl": per[cid]["truth_cl"],
                "incumbent_library": ";".join(inc_libs),
                "candidate_class": cand_cls,
                "candidate_library": (bmap.get(core._lib_id_of(row["cand"]["library"]), "")
                                      if cand and cand.get("library") else ""),
                "n_cells": per[cid]["n_cells"],
                "guard_status_K0": (k0["status"] or {}).get("status", ""),
                "guard_status_this_variant": st.get("status", ""),
                "best_incumbent_n_shared_K0": k0_best,
                "best_incumbent_n_shared_this_variant": st.get("best_incumbent_n_shared", ""),
                "threshold_K0": (None if not k0["dem"] else
                                 max([d.get("needs_n_shared") for d in k0["dem"]
                                      if d.get("needs_n_shared") is not None] or [""])),
                "threshold_this_variant": (None if not row["dem"] else
                                           max([d.get("needs_n_shared") for d in row["dem"]
                                                if d.get("needs_n_shared") is not None] or [""])),
                "n_eligible_increment_candidates_K0": elig_inc[(cid, "K0")],
                "n_eligible_increment_candidates_this_variant": elig_inc[(cid, v)],
                "top1_changed": "yes" if new_pred != old_pred else "no",
                "scoring_changed": "yes" if new_sc != old_sc else "no",
            })

    K1.write_tsv(T + "/T01_A4_LEDGER_K1_2X2.tsv", out_rows)
    K1.write_tsv(T + "/T02_A4_CANDIDATE_DETAIL.tsv", det_rows)

    # ---------------------------------------------------------------- summary
    summ_rows = []
    for v in K1.VARIANTS:
        cc = summary[v]
        n = len(clusters)
        wide = cc.get("same_cl", 0) + cc.get("subsumed", 0)
        cov = n - cc.get("abstain", 0) - cc.get("unmappable", 0)
        summ_rows.append({
            "variant": v, "denom": n,
            "same_cl": cc.get("same_cl", 0), "subsumed": cc.get("subsumed", 0),
            "mismatch": cc.get("mismatch", 0), "abstain": cc.get("abstain", 0),
            "unmappable": cc.get("unmappable", 0),
            "wide_n": wide, "wide_pct": round(100.0 * wide / n, 2),
            "strict_n": cc.get("same_cl", 0),
            "strict_pct": round(100.0 * cc.get("same_cl", 0) / n, 2),
            "coverage_pct": round(100.0 * cov / n, 2),
            "n_top1_changed_vs_K0": sum(1 for c in clusters if top1_by[v][c] != top1_by["K0"][c]),
            "n_scoring_changed_vs_K0": sum(1 for c in clusters
                                           if verdict_by[v][c] != verdict_by["K0"][c]),
            "K0_correct_to_new_wrong": sum(1 for c in clusters
                                           if verdict_by["K0"][c] == "same_cl"
                                           and verdict_by[v][c] != "same_cl"),
            "K0_wrong_to_new_correct": sum(1 for c in clusters
                                           if verdict_by["K0"][c] != "same_cl"
                                           and verdict_by[v][c] == "same_cl"),
            "K0_strict_correct_to_new_wide_only": sum(1 for c in clusters
                                                      if verdict_by["K0"][c] == "same_cl"
                                                      and verdict_by[v][c] == "subsumed"),
            "K0_not_wide_to_new_subsumed": sum(1 for c in clusters
                                               if verdict_by["K0"][c] not in ("same_cl", "subsumed")
                                               and verdict_by[v][c] == "subsumed"),
        })
    K1.write_tsv(T + "/T03_A4_2X2_SUMMARY.tsv", summ_rows)

    # ---------------------------------------------------------------- byte-identity (K0 vs variant)
    bytes_rows = []
    for cid in clusters:
        p0 = idx[("K0", cid)]["payload"]
        for v in K1.VARIANTS:
            same = (idx[(v, cid)]["payload"] == p0)
            changed = (idx[(v, cid)]["top1"] != idx[("K0", cid)]["top1"]
                       or idx[(v, cid)]["verdict"] != idx[("K0", cid)]["verdict"])
            bytes_rows.append({
                "dataset": "A4_GSE299152", "cluster": cid, "variant": v,
                "response_payload_identical_to_K0": "yes" if same else "no",
                "ledger_marks_change": "yes" if changed else "no",
                "K0_kept_n": len(idx[("K0", cid)]["kept_names"]),
                "variant_kept_n": len(idx[(v, cid)]["kept_names"]),
                "K0_demoted_n": len(idx[("K0", cid)]["dem"]),
                "variant_demoted_n": len(idx[(v, cid)]["dem"]),
            })
    K1.write_tsv(T + "/T13_A4_PAYLOAD_IDENTITY.tsv", bytes_rows)

    meta = {
        "core_sha256": K1.sha(K1.REPO + "/mcp_server/eyekb_core.py"),
        "align_sha256": K1.sha(K1.ALIGN),
        "antseg_lib_sha256": K1.sha(K1.ANTSEG),
        "a4_report_sha256": K1.sha(K1.A4 + "/05_kb/A4_run1/annotation_evidence_report.json"),
        "a4_per_cluster_sha256": K1.sha(K1.A4 + "/08_score/PER_CLUSTER.tsv"),
        "identity_gate": "K0 replay == frozen A4 response (18/18 ranking+n_shared+guard+demoted+verdict)",
        "variants": list(K1.VARIANTS),
        "summary": summ_rows,
        "top1_by_variant": top1_by,
        "verdict_by_variant": verdict_by,
        "changed_clusters": {v: [c for c in clusters
                                 if verdict_by[v][c] != verdict_by["K0"][c]
                                 or top1_by[v][c] != top1_by["K0"][c]] for v in K1.VARIANTS},
    }
    json.dump(meta, open(W + "/a4_2x2_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summ_rows, ensure_ascii=False, indent=1))
    print("changed:", json.dumps(meta["changed_clusters"], ensure_ascii=False))
    print("payload identical counts:", collections.Counter(x["response_payload_identical_to_K0"]
                                                          for x in bytes_rows))


if __name__ == "__main__":
    main()
