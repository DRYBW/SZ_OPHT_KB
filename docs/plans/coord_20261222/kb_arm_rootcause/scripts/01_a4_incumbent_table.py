#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-A4-KBARM-ROOTCAUSE / step 1 (READ-ONLY).

Build the per-cluster incumbent table for the A4 external ocular-surface volume
(GSE299152, 18 Leiden clusters) from the recorded production evidence report plus the
frozen per-cluster score table, and annotate every guard incumbent with the library that
owns it and whether that library declares a tissue scope.

Nothing is modified: inputs are opened read-only; outputs go to
  ../tables/01_a4_cluster_incumbent_table.tsv
  ../tables/02_default_route_library_scope.tsv
  ../work/A4_incumbent_summary.json
"""
import csv
import json
import os
import sys

REPO = "/home/ubuntu/EYEKB_REPO"
REPORT = "/mnt/D/EyeKB/plans/p0_4_external_run/05_kb/A4_run1/annotation_evidence_report.json"
PERCL = "/mnt/D/EyeKB/plans/p0_4_external_run/08_score/PER_CLUSTER.tsv"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/kb_arm_rootcause"

sys.path.insert(0, REPO + "/mcp_server")
import eyekb_core as core  # noqa: E402


def lib_meta():
    """{abs path: {lib_name, library_id, declared_scope}} for the default `all` route."""
    out = {}
    for name, path, db in core._load_marker_dbs("all"):
        out[str(path)] = {"lib_name": name,
                          "library_id": core._lib_id_of(path, db),
                          "declared_scope": list(core._declared_scope(db))}
    return out


def main():
    rep = json.load(open(REPORT, encoding="utf-8"))
    per = {r["cluster"]: r for r in csv.DictReader(open(PERCL, encoding="utf-8"), delimiter="\t")}
    lm = lib_meta()
    prod_ids = core._production_lib_ids()
    inc_ids = set(core.SCOPED_INC_LIB_IDS)
    tissue_key = core._tissue_key("ocular_surface")

    rows = []
    for c in rep["clusters"]:
        cid = c["cluster"]
        kb = c["kb_marker"]
        q = kb["query"]
        gtc = kb["gene_to_celltypes"]
        ag = kb.get("antseg_guard")
        dem = kb.get("antseg_guard_demoted") or []
        rank = kb.get("celltype_ranking") or []
        best = (ag or {}).get("best_incumbent_n_shared")
        # incumbent candidates = surviving (kept) candidates whose n_shared == best_inc
        incumb = [r for r in rank if best is not None and r["n_shared"] == best]
        inc_meta = []
        for r in incumb:
            p = str(r.get("library") or "")
            m = lm.get(p, {})
            scope = m.get("declared_scope") or []
            in_scope = bool(scope) and any(t in tissue_key for t in scope)
            inc_meta.append({
                "cell_type": r["cell_type"],
                "n_shared": r["n_shared"],
                "shared_genes": ";".join(r.get("shared_genes") or []),
                "library_file": os.path.basename(p),
                "library_id": m.get("library_id", ""),
                "library_declares_scope_tissues": "yes" if scope else "no",
                "library_declared_scope": ",".join(scope),
                "library_scope_covers_tissue": "yes" if in_scope else "no",
                "library_in_production_set": "yes" if m.get("library_id") in prod_ids else "no",
                "library_is_guarded_increment": "yes" if m.get("library_id") in inc_ids else "no",
            })
        below = [d for d in dem if d.get("reason") == "below_increment_eligibility"]
        below_sorted = sorted(below, key=lambda d: -d["n_shared"])
        truth = per[cid]["kb_top_candidate"] and None  # placeholder, unused
        truth_label = per[cid]["modal_author_label"]
        truth_cl = per[cid]["truth_cl"]
        # the alignment canonical name of the truth (LABEL_MAP cl_name) where mapped
        truth_ns = ""
        truth_demoted = "no"
        truth_dem_need = ""
        if truth_cl:
            for d in below:
                # match by CL name is done downstream in the report (truth_cl_name column);
                pass
        rows.append({
            "cluster": cid,
            "n_cells_report": c["n_cells"],
            "n_cells_author_label": per[cid]["n_cells"],
            "modal_author_label": truth_label,
            "truth_cl": truth_cl,
            "truth_cl_name": "",
            "guard_status": (ag or {}).get("status", ""),
            "guard_tissue": (ag or {}).get("tissue", ""),
            "best_incumbent_n_shared": "" if best is None else best,
            "needs_n_shared_max": (max([d.get("needs_n_shared", 0) for d in below] or [0]) or ""),
            "bar_raised_by_incumbent": ("yes" if (best or 0) > 0 else "no"),
            "incumbent_celltypes": " | ".join(f'{x["cell_type"]}(n={x["n_shared"]})' for x in inc_meta),
            "incumbent_library_file": " | ".join(sorted({x["library_file"] for x in inc_meta})),
            "incumbent_library_id": " | ".join(sorted({x["library_id"] for x in inc_meta})),
            "incumbent_lib_declares_scope_tissues": " | ".join(sorted({x["library_declares_scope_tissues"] for x in inc_meta})),
            "incumbent_lib_scope_covers_tissue": " | ".join(sorted({x["library_scope_covers_tissue"] for x in inc_meta})),
            "incumbent_shared_genes": " | ".join(f'{x["cell_type"]}:{x["shared_genes"]}' for x in inc_meta),
            "n_demoted_below_increment_eligibility": len(below),
            "demoted_below_increment_eligibility": " | ".join(
                f'{d["cell_type"]}(n={d["n_shared"]},needs={d.get("needs_n_shared")})' for d in below_sorted),
            "kb_top1": rank[0]["cell_type"] if rank else "",
            "kb_top1_n_shared": rank[0]["n_shared"] if rank else "",
            "kb_verdict": per[cid]["kb_verdict"],
            "truth_class_demoted_below_incr": truth_demoted,
        })
    # fill truth_cl_name from the frozen label map (cl_name column)
    lm_rows = {r["cl_id"]: r["cl_name"] for r in
               csv.DictReader(open("/mnt/D/EyeKB/plans/p0_4_external_run/08_score/LABEL_MAP_A4_v1.tsv",
                                   encoding="utf-8"), delimiter="\t") if r.get("cl_id")}
    for r in rows:
        r["truth_cl_name"] = lm_rows.get(r["truth_cl"], "")
        if r["truth_cl_name"]:
            hit = [d for d in (r["demoted_below_increment_eligibility"] or "").split(" | ")
                   if d.startswith(r["truth_cl_name"] + "(")]
            if hit:
                r["truth_class_demoted_below_incr"] = "yes"
                r["truth_class_demoted_need"] = hit[0]
    cols = list(rows[0].keys())
    with open(OUT + "/tables/01_a4_cluster_incumbent_table.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    # library scope table for the 10 default-route libraries
    lib_rows = []
    for name, path, db in core._load_marker_dbs("all"):
        scope = list(core._declared_scope(db))
        lid = core._lib_id_of(path, db)
        lib_rows.append({
            "lib_name": name, "file": os.path.basename(str(path)), "library_id": lid,
            "n_classes": len(db.get("markers") or {}),
            "declares_scope_tissues": "yes" if scope else "no",
            "declared_scope_tissues": ",".join(scope),
            "scope_covers_ocular_surface": ("yes" if (scope and any(t in tissue_key for t in scope))
                                            else ("no" if scope else "n/a(no declaration)")),
            "in_production_incumbent_set": "yes" if lid in prod_ids else "no",
            "policed_by_antseg_guard": "yes" if lid in inc_ids else "no",
        })
    with open(OUT + "/tables/02_default_route_library_scope.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lib_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(lib_rows)

    # summary
    def cnt(key, val):
        return sum(1 for r in rows if r[key] == val)
    guarded = [r for r in rows if r["guard_status"] not in ("", "out_of_scope")]
    summary = {
        "n_clusters": len(rows),
        "n_guard_ran": len(guarded),
        "n_guard_status_counts": {k: sum(1 for r in rows if r["guard_status"] == k)
                                  for k in sorted({r["guard_status"] for r in rows})},
        "n_bar_raised": cnt("bar_raised_by_incumbent", "yes"),
        "n_bar_raised_by_lib_whose_scope_covers_tissue": sum(
            1 for r in rows if r["bar_raised_by_incumbent"] == "yes"
            and "yes" in r["incumbent_lib_scope_covers_tissue"].split(" | ")),
        "n_bar_raised_by_lib_with_no_scope_declaration": sum(
            1 for r in rows if r["bar_raised_by_incumbent"] == "yes"
            and r["incumbent_lib_declares_scope_tissues"] == "no"),
        "n_bar_raised_by_incumbent_library_ids": {},
        "n_truth_class_demoted_below_incr": cnt("truth_class_demoted_below_incr", "yes"),
        "clusters_truth_demoted": [r["cluster"] for r in rows if r["truth_class_demoted_below_incr"] == "yes"],
        "n_demoted_below_incr_total": sum(int(r["n_demoted_below_increment_eligibility"]) for r in rows),
        "kb_verdict_counts": {k: sum(1 for r in rows if r["kb_verdict"] == k)
                              for k in sorted({r["kb_verdict"] for r in rows})},
    }
    for r in rows:
        if r["bar_raised_by_incumbent"] == "yes":
            for lid in r["incumbent_library_id"].split(" | "):
                summary["n_bar_raised_by_incumbent_library_ids"][lid] = \
                    summary["n_bar_raised_by_incumbent_library_ids"].get(lid, 0) + 1
    json.dump(summary, open(OUT + "/work/A4_incumbent_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
