#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-K1-ABLATION / step 2: 28-volume / 721-cluster paired shadow regression (READ-ONLY).

Same four guard policies (K0/K1a/K1b/K1ab) replayed on the 28-volume regression corpus the
frozen 28VOL table was built from (evidence reports + cluster_markers.csv top-10 panels, same
query call as the production KB arm). Nothing on disk is modified; the shipped core is
monkey-patched in-process only.

Scoring convention = the 28-volume frozen convention (eval_antseg_guard.py):
  align = markers_cl_alignment_v2_unified.json + antseg_v10 cl_id injection
  verdict = relate(truth_cl, pred_cl) via SC.relate on cl-base.obo ; abstain if no candidates

Outputs: ../tables/T07..T12 + T13_CORPUS28 + T14 (K1a permissive sensitivity),
         ../work/corpus28_2x2_summary.json
"""
import collections
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util as _ilu  # noqa: E402

_spec = _ilu.spec_from_file_location("k1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                              "00_common.py"))
K1 = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(K1)
sys.modules["k1_common"] = K1
import pandas as pd  # noqa: E402

core = K1.core
OUT, T, W = K1.ROOT, K1.ROOT + "/tables", K1.ROOT + "/work"

CORONA_FAMILY = {
    "corneal epithelial cell", "conjunctival epithelial cell", "goblet cell", "basal cell",
    "transit amplifying cell", "lens epithelial cell", "lens fiber cell",
    "corneal endothelial cell", "pigmented ciliary epithelial cell",
    "non-pigmented ciliary epithelial cell", "iris pigment epithelial cell",
}
IMMUNE_KEYS = ("immune", "leukocyte", "macrophage", "monocyte", "granulocyte", "pdc",
               "mast cell", "t cell", "b cell", "dendritic", "neutrophil", "nk cell",
               "plasma cell", "microglia")
VASCULAR_KEYS = ("endothel", "vascular", "choriocapillaris", "pericyte", "smc",
                 "artery", "vein", "smooth muscle", "lymphatic")
STROMAL_KEYS = ("fibroblast", "stroma", "keratocyte", "myofibroblast", "mesenchymal",
                "fibrocyte")
ANTSEG_TISSUES = ("ocular_surface", "cornea", "conjunctiv", "lens", "iris", "ciliary",
                  "trabecular")


def family_of(name):
    n = str(name).casefold()
    if any(k in n for k in IMMUNE_KEYS):
        return "immune"
    if any(k in n for k in VASCULAR_KEYS):
        return "vascular"
    if any(k in n for k in STROMAL_KEYS):
        return "stromal"
    return ""


def main():
    K1.env_forced_defaults()
    print("[env]", K1.env_clean())
    t0 = time.time()

    um = K1.align_loader(inject_antseg=True)   # 28-volume frozen convention
    sbi, bmap = K1.scope_by_id()
    det = json.load(open(K1.JOINT28, encoding="utf-8"))["detail"]
    truth = {(o["vol"], str(o["cluster"])): o for o in det}
    vols = sorted({o["vol"] for o in det})

    qgenes = {}
    tissue_by_vol = {}
    for vol in vols:
        m = pd.read_csv(f"{K1.CORPUS}/{vol}/stage_a/cluster_markers.csv")
        rep = json.load(open(f"{K1.CORPUS}/{vol}/annotation_evidence_report.json",
                             encoding="utf-8"))
        tis = str(((rep.get("inputs") or {}).get("tissue") or "")).strip().lower() or None
        tissue_by_vol[vol] = tis
        for cl, sub in m.groupby("cluster"):
            g = [str(x).upper() for x in sub.sort_values("rank")["gene"].tolist()]
            qgenes[(vol, str(cl))] = g[:10]

    state_km = core._x4b_state_map()
    variants_all = list(K1.VARIANTS) + list(K1.VARIANTS_SENS)

    ledger, det_rows, byte_rows = [], [], []
    top1_by, verdict_by = {v: {} for v in variants_all}, {v: {} for v in variants_all}
    exposure = collections.defaultdict(collections.Counter)

    for n, vol in enumerate(vols, 1):
        tis = tissue_by_vol[vol]
        ana = [o for o in det if o["vol"] == vol]
        for o in ana:
            key = (vol, str(o["cluster"]))
            genes = qgenes.get((vol, str(o["cluster"])))
            if not genes:
                continue
            tcl = o.get("truth_cl", "")
            for v in variants_all:
                with K1.PatchedGuard(v, sbi) as pg:
                    r = core.query_marker(genes=genes, library="all", species="human",
                                          volume_species="human", volume_id="k1_ablation",
                                          tissue=tis)
                cap = pg.cap
                kept = cap.get("kept") or []
                dem = cap.get("demoted") or []
                status = cap.get("status")
                rk, _ = core._x4b_split_state_ranking(kept, state_km)
                top1 = rk[0]["cell_type"] if rk else ""
                bare = top1.split("::")[-1] if top1 else ""
                pcl, _st = K1.align_cl(um, top1 or None)
                vd = K1.rel(tcl, pcl, bool(top1))
                top1_by[v][key] = bare
                verdict_by[v][key] = vd
                def _h(x):
                    return K1.sha_text(json.dumps(x, sort_keys=True, ensure_ascii=False))
                byte_rows.append({"vol": vol, "cluster": str(o["cluster"]), "variant": v,
                                  "ranking_sha": _h(r.get("celltype_ranking")),
                                  "demoted_sha": _h(r.get("antseg_guard_demoted")),
                                  "guard_sha": _h(r.get("antseg_guard"))})

                # candidate detail for changed rows only (keep T-size bounded)
                if v == "K0":
                    pass
                _libs = cap.get("libs") or (core.ANTSEG_LIB_ID,)
                _om = cap.get("owner_map") or {}
                _prod = core._production_lib_ids()
                inc_pool, prod_pool = [], []
                for x in (cap.get("rank_full") or []):
                    _p = _om.get(x["cell_type"], "")
                    if not _p:
                        continue
                    if core._lib_id_of(_p) in _libs:
                        inc_pool.append((x["cell_type"], x["n_shared"]))
                    elif core._lib_id_of(_p) in _prod:
                        prod_pool.append((x["cell_type"], x["n_shared"],
                                          x["cell_type"] in {y["cell_type"] for y in kept}))
                ledger.append({
                    "variant": v, "dataset": vol, "cluster": str(o["cluster"]),
                    "tissue": tis or "", "n_cells": o["n"],
                    "reference_truth": o.get("truth", ""), "truth_cl": tcl,
                    "top1": bare, "verdict": vd, "status": status,
                    "kept_names": [x["cell_type"] for x in kept],
                    "inc_pool": inc_pool, "prod_pool": prod_pool,
                    "dem": dem,
                })
            # ---- exposure census per volume (K0)
            k0 = ledger[-(len(variants_all))]
            st = k0["status"] or {}
            c = exposure[vol]
            c["n_clusters"] += 1
            c["guard_ran"] += 1 if st.get("status") in ("in_scope", "in_scope_partial") else 0
            c["bar_raised"] += 1 if (st.get("best_incumbent_n_shared") or 0) > 0 else 0
            c["bar_raised_by_ge2"] += 1 if (st.get("best_incumbent_n_shared") or 0) >= 2 else 0
            c["demoted_below_elig_K0"] += len([d for d in k0["dem"]
                                               if d.get("reason") == "below_increment_eligibility"])
        if n % 5 == 0:
            print(f"[{time.time()-t0:6.1f}s] vol {n}/{len(vols)} {vol} "
                  f"clusters={len(ana)}", flush=True)

    idx = {(r["variant"], r["dataset"], r["cluster"]): r for r in ledger}
    del ledger

    # ---------------------------------------------------------------- ledger rows
    out_rows = []
    harm_rows, fp_rows, fam_rows = [], [], []
    byte_map = {(r["vol"], r["cluster"], r["variant"]): r for r in byte_rows}
    byte_out, byte_summary = [], collections.Counter()

    for o in det:
        vol, cid = o["vol"], str(o["cluster"])
        k0 = idx[("K0", vol, cid)]
        k0_st = k0["status"] or {}
        k0_best = k0_st.get("best_incumbent_n_shared", "")
        rk0 = k0["inc_pool"]
        cand0 = sorted([{"cell_type": ct, "n_shared": ns} for ct, ns in rk0],
                       key=lambda x: -x["n_shared"])
        # incumbents at K0
        inc_names = []
        if k0_best not in ("", None):
            for ct, ns, in_kept in k0["prod_pool"]:
                if ns == k0_best and in_kept:
                    inc_names.append(ct)
        for v in variants_all:
            r = idx[(v, vol, cid)]
            st = r["status"] or {}
            kept = set(r["kept_names"])
            dem = {d["cell_type"]: d.get("reason") for d in r["dem"]}
            k0_kept, k0_dem = set(k0["kept_names"]), {d["cell_type"]: d.get("reason")
                                                      for d in k0["dem"]}
            cand = cand0[0] if cand0 else None
            if cand is None:
                old_el = new_el = ""
            else:
                old_el = ("eligible" if cand["cell_type"] in k0_kept
                          else "demoted:" + str(k0_dem.get(cand["cell_type"], "?")))
                new_el = ("eligible" if cand["cell_type"] in kept
                          else "demoted:" + str(dem.get(cand["cell_type"], "?")))
            old_pred, new_pred = k0["top1"], r["top1"]
            old_sc, new_sc = k0["verdict"], r["verdict"]
            if r["status"] is None:
                reason = "guard_not_run:no_increment_candidate"
            elif v == "K0":
                reason = "K0_shipped_baseline"
            elif new_pred != old_pred or new_sc != old_sc:
                reason = ("change:best_incumbent %s->%s; threshold %s->%s; %s %s->%s; top1 %s->%s"
                          % (k0_best, st.get("best_incumbent_n_shared", ""),
                             (max([d.get("needs_n_shared") for d in k0["dem"]
                                   if d.get("needs_n_shared") is not None] or [""])),
                             (max([d.get("needs_n_shared") for d in r["dem"]
                                   if d.get("needs_n_shared") is not None] or [""])),
                             (cand["cell_type"] if cand else ""), old_el, new_el,
                             old_pred or "(none)", new_pred or "(none)"))
            else:
                reason = "no_change:guard_fired_but_top1_and_scoring_identical"
            out_rows.append({
                "variant": v, "dataset": vol, "cluster": cid,
                "reference_truth": o.get("truth", ""),
                "baseline_prediction": old_pred,
                "baseline_guard_incumbent": " | ".join(sorted(set(inc_names))),
                "incumbent_n_shared": k0_best,
                "candidate_n_shared": cand["n_shared"] if cand else "",
                "old_eligibility": old_el, "new_eligibility": new_el,
                "new_prediction": new_pred,
                "old_scoring_status": old_sc, "new_scoring_status": new_sc,
                "change_reason": reason,
                "tissue": r.get("tissue", ""), "n_cells": o["n"],
                "truth_cl": o.get("truth_cl", ""),
                "candidate_class": cand["cell_type"] if cand else "",
                "guard_status_K0": k0_st.get("status", ""),
                "guard_status_this_variant": st.get("status", ""),
                "best_incumbent_n_shared_K0": k0_best,
                "best_incumbent_n_shared_this_variant": st.get("best_incumbent_n_shared", ""),
                "top1_changed": "yes" if new_pred != old_pred else "no",
                "scoring_changed": "yes" if new_sc != old_sc else "no",
            })

            # ---- harm / gain bookkeeping (variant != K0)
            if v != "K0":
                if old_sc == "same_cl" and new_sc != "same_cl":
                    harm_rows.append({"vol": vol, "tissue": r.get("tissue", ""), "cluster": cid,
                                      "variant": v, "kind": "K0_correct_to_new_wrong",
                                      "n_cells": o["n"], "truth": o.get("truth", ""),
                                      "truth_cl": o.get("truth_cl", ""),
                                      "K0_prediction": old_pred, "new_prediction": new_pred,
                                      "K0_status": old_sc, "new_status": new_sc})
                if old_sc != "same_cl" and new_sc == "same_cl":
                    harm_rows.append({"vol": vol, "tissue": r.get("tissue", ""), "cluster": cid,
                                      "variant": v, "kind": "K0_wrong_to_new_correct",
                                      "n_cells": o["n"], "truth": o.get("truth", ""),
                                      "truth_cl": o.get("truth_cl", ""),
                                      "K0_prediction": old_pred, "new_prediction": new_pred,
                                      "K0_status": old_sc, "new_status": new_sc})
                # new cornea/conj-family false positives outside the anterior segment
                if new_pred != old_pred and new_pred in CORONA_FAMILY \
                        and (o.get("truth", "") not in CORONA_FAMILY) \
                        and not any(k in (r.get("tissue") or "").casefold()
                                    for k in ANTSEG_TISSUES):
                    fp_rows.append({"vol": vol, "tissue": r.get("tissue", ""), "cluster": cid,
                                    "variant": v, "n_cells": o["n"],
                                    "truth": o.get("truth", ""),
                                    "K0_prediction": old_pred, "new_prediction": new_pred,
                                    "K0_status": old_sc, "new_status": new_sc})
                # immune / vascular / stromal affected
                fams = {family_of(old_pred), family_of(new_pred)} - {""}
                if new_pred != old_pred and fams:
                    fam_rows.append({"vol": vol, "tissue": r.get("tissue", ""), "cluster": cid,
                                     "variant": v, "n_cells": o["n"],
                                     "family": ",".join(sorted(fams)),
                                     "truth": o.get("truth", ""),
                                     "K0_prediction": old_pred, "new_prediction": new_pred,
                                     "K0_status": old_sc, "new_status": new_sc})

        # ---- byte identity (all variants)
        b0 = byte_map[(vol, cid, "K0")]
        for v in variants_all:
            bv = byte_map[(vol, cid, v)]
            ranking_same = (bv["ranking_sha"] == b0["ranking_sha"])
            demoted_same = (bv["demoted_sha"] == b0["demoted_sha"])
            guard_same = (bv["guard_sha"] == b0["guard_sha"])
            full_same = ranking_same and demoted_same and guard_same
            ch = (top1_by[v][(vol, cid)] != top1_by["K0"][(vol, cid)]
                  or verdict_by[v][(vol, cid)] != verdict_by["K0"][(vol, cid)])
            tier = ("A_byte_identical" if full_same else
                    ("B_ranking_identical_audit_fields_only" if ranking_same else
                     "C_ranking_changed"))
            byte_out.append({"vol": vol, "cluster": cid, "variant": v,
                             "tier": tier,
                             "response_payload_identical_to_K0": "yes" if full_same else "no",
                             "ranking_identical_to_K0": "yes" if ranking_same else "no",
                             "demoted_list_identical_to_K0": "yes" if demoted_same else "no",
                             "guard_record_identical_to_K0": "yes" if guard_same else "no",
                             "ledger_marks_change": "yes" if ch else "no"})
            byte_summary[(v, tier, ch)] += 1

    K1.write_tsv(T + "/T07_CORPUS28_LEDGER_K1_2X2.tsv", out_rows)
    K1.write_tsv(T + "/T10_CORPUS28_HARM_GAIN.tsv", harm_rows)
    K1.write_tsv(T + "/T11_CORPUS28_NEW_FP_CORNEA_CONJ_NON_ANTSEG.tsv", fp_rows,
                 fieldnames=["vol", "tissue", "cluster", "variant", "n_cells", "truth",
                             "K0_prediction", "new_prediction", "K0_status", "new_status"])
    K1.write_tsv(T + "/T12_CORPUS28_IMMUNE_VASCULAR_STROMAL.tsv", fam_rows)
    K1.write_tsv(T + "/T13_CORPUS28_PAYLOAD_IDENTITY.tsv", byte_out)

    # ---------------------------------------------------------------- summaries
    keys = sorted(verdict_by["K0"])
    summ = []
    for v in variants_all:
        c = collections.Counter(verdict_by[v][k] for k in keys)
        c0 = collections.Counter(verdict_by["K0"][k] for k in keys)
        cells = collections.Counter()
        for k in keys:
            cells[verdict_by[v][k]] += truth[k]["n"]
        cells0 = collections.Counter()
        for k in keys:
            cells0[verdict_by["K0"][k]] += truth[k]["n"]
        n = len(keys)
        tot = sum(truth[k]["n"] for k in keys)
        summ.append({
            "variant": v, "n_clusters": n, "denom_cells": tot,
            "same_cl": c["same_cl"], "subsumed": c["subsumed"], "mismatch": c["mismatch"],
            "abstain": c["abstain"], "unmappable": c["unmappable"],
            "same_cl_pct": round(100.0 * c["same_cl"] / n, 2),
            "wide_pct": round(100.0 * (c["same_cl"] + c["subsumed"]) / n, 2),
            "strict_pct": round(100.0 * c["same_cl"] / n, 2),
            "coverage_pct": round(100.0 * (n - c["abstain"] - c["unmappable"]) / n, 2),
            "same_cl_pct_cell": round(100.0 * cells["same_cl"] / tot, 2),
            "wide_pct_cell": round(100.0 * (cells["same_cl"] + cells["subsumed"]) / tot, 2),
            "delta_same_cl_pp_vs_K0": round(100.0 * (c["same_cl"] - c0["same_cl"]) / n, 2),
            "delta_wide_pp_vs_K0": round(100.0 * ((c["same_cl"] + c["subsumed"])
                                                  - (c0["same_cl"] + c0["subsumed"])) / n, 2),
            "delta_abstain_pp_vs_K0": round(100.0 * (c["abstain"] - c0["abstain"]) / n, 2),
            "delta_coverage_pp_vs_K0": round(100.0 * ((c["abstain"] + c["unmappable"])
                                                      - (c0["abstain"] + c0["unmappable"])) / n, 2),
            "n_top1_changed_vs_K0": sum(1 for k in keys
                                        if top1_by[v][k] != top1_by["K0"][k]),
            "n_scoring_changed_vs_K0": sum(1 for k in keys
                                           if verdict_by[v][k] != verdict_by["K0"][k]),
            "K0_correct_to_new_wrong": sum(1 for k in keys
                                           if verdict_by["K0"][k] == "same_cl"
                                           and verdict_by[v][k] != "same_cl"),
            "K0_wrong_to_new_correct": sum(1 for k in keys
                                           if verdict_by["K0"][k] != "same_cl"
                                           and verdict_by[v][k] == "same_cl"),
            "K0_strict_correct_to_new_wide_only": sum(1 for k in keys
                                                      if verdict_by["K0"][k] == "same_cl"
                                                      and verdict_by[v][k] == "subsumed"),
            "K0_not_wide_to_new_subsumed": sum(1 for k in keys
                                               if verdict_by["K0"][k] not in ("same_cl", "subsumed")
                                               and verdict_by[v][k] == "subsumed"),
            "harm_cells": sum(truth[k]["n"] for k in keys
                              if verdict_by["K0"][k] == "same_cl"
                              and verdict_by[v][k] != "same_cl"),
            "gain_cells": sum(truth[k]["n"] for k in keys
                              if verdict_by["K0"][k] != "same_cl"
                              and verdict_by[v][k] == "same_cl"),
        })
    K1.write_tsv(T + "/T08_CORPUS28_SUMMARY.tsv", summ)

    # per-volume exposure + change
    exp_rows = []
    for vol in vols:
        c = exposure[vol]
        row = {"vol": vol, "tissue": tissue_by_vol[vol] or "", "n_clusters": c["n_clusters"],
               "guard_ran": c["guard_ran"], "bar_raised": c["bar_raised"],
               "bar_raised_incumbent_ge2": c["bar_raised_by_ge2"],
               "demoted_below_eligibility_K0": c["demoted_below_elig_K0"]}
        for v in variants_all:
            ks = [k for k in keys if k[0] == vol]
            row["changed_top1_" + v] = sum(1 for k in ks
                                           if top1_by[v][k] != top1_by["K0"][k])
            row["changed_verdict_" + v] = sum(1 for k in ks
                                              if verdict_by[v][k] != verdict_by["K0"][k])
            row["same_cl_" + v] = sum(1 for k in ks if verdict_by[v][k] == "same_cl")
        exp_rows.append(row)
    K1.write_tsv(T + "/T09_CORPUS28_PER_VOLUME_EXPOSURE.tsv", exp_rows)

    summary = {
        "variants": variants_all,
        "n_clusters": len(keys),
        "n_volumes": len(vols),
        "overall": summ,
        "byte_identity": {"%s|%s|changed=%s" % k: v for k, v in byte_summary.items()},
        "exposure": {vol: dict(exposure[vol]) for vol in vols},
        "harm_gain_rows": {"%s|%s" % k: v for k, v in collections.Counter((r["variant"], r["kind"]) for r in harm_rows).items()},
        "new_fp_cornea_conj_non_antseg": dict(collections.Counter(r["variant"] for r in fp_rows)),
        "immune_vascular_stromal_changed": dict(collections.Counter(r["variant"]
                                                                     for r in fam_rows)),
        "inputs": {
            "core_sha256": K1.sha(K1.REPO + "/mcp_server/eyekb_core.py"),
            "align_sha256": K1.sha(K1.ALIGN),
            "joint28_sha256": K1.sha(K1.JOINT28),
        },
    }
    json.dump(summary, open(W + "/corpus28_2x2_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("\n=== overall ===")
    for s in summ:
        print("%-14s same=%3d (%.2f%%) wide=%.2f%% cov=%.2f%% abstain=%.2f%% "
              "d_same=%+.2fpp chg_top1=%d harm=%d gain=%d cells_harm=%d cells_gain=%d"
              % (s["variant"], s["same_cl"], s["same_cl_pct"], s["wide_pct"],
                 s["coverage_pct"], 100.0 * s["abstain"] / s["n_clusters"],
                 s["delta_same_cl_pp_vs_K0"], s["n_top1_changed_vs_K0"],
                 s["K0_correct_to_new_wrong"], s["K0_wrong_to_new_correct"],
                 s["harm_cells"], s["gain_cells"]))
    print("\n=== byte identity ===", summary["byte_identity"])
    print("\n=== per-volume exposure (first 8 cols) ===")
    for r in exp_rows[:40]:
        print("%-28s %-20s n=%3d guard=%2d bar=%2d" % (r["vol"], r["tissue"], r["n_clusters"],
                                                       r["guard_ran"], r["bar_raised"]))
    print("\nelapsed %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
