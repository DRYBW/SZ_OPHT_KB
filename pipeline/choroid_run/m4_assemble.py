#!/usr/bin/env python3
"""Independent run · step 3 (v2) — two-channel tables, figures, report result-dir.

KB channel (project method, scType-style, as used for the earlier choroid report):
    per-class marker panel -> per-gene mean expression per cluster on the
    mouse->human ortholog matrix -> z-score across clusters -> class score = mean z.
    CALL if score > 0 and (top1 - top2) >= 0.20, else ABSTAIN (tie / low information).
    n_shared (top-30 marker overlap) is carried alongside as secondary evidence only.

Tree channel: RPE-v7 (human chorioretinal, 18 leaves) and M-RET-v1 (mouse retina, 26 leaves),
    run separately on the same 240-cells-per-cluster subsample; per cluster the arm with the
    higher vote is quoted, vote < 0.50 -> tree abstains (leaf missing on that tree).

Relation: Cell Ontology structure - same C / ancestor-or-descendant R / off-branch D / missing M.
Arbitration: C or R -> channels agree; D -> not adjudicated (empty, human review);
    one side silent -> single-channel reading, flagged.
"""
from __future__ import annotations
import _paths as _P  # noqa: E402  (local path resolver)

import collections
import csv
import json
import os
import sys

import anndata as ad
import numpy as np
import pandas as pd

KB_DIR = _P.KB_DIR
sys.path.insert(0, os.path.join(KB_DIR, "mcp_server"))
sys.path.insert(0, os.path.join(KB_DIR, "plans", "eye_merge_20261207", "s0_baseline", "scripts"))
import eyekb_core as ec  # noqa: E402
from s0_common import ontology, OBO_BASE  # noqa: E402

RUN = os.environ.get("CHOROID_RUN", "/mnt/D/CHOROID_CB_20261103/out/indep_20261208/run1")
TREES = os.environ.get("CHOROID_TREES", "/mnt/D/CHOROID_CB_20261103/out/indep_20261208/trees")
OUT = os.environ.get("CHOROID_REPORT", "/mnt/D/CHOROID_CB_20261103/out/indep_20261208/report_case")
MIN_MARGIN = 0.20
MIN_TREE_VOTE = 0.50
CAP_PER_CLUSTER = 240
SCOPE = {
    "RPE-v7": "human choroid / RPE, built from three independent studies",
    "M-RET-v1": "mouse retinal atlas",
}


def class_panels():
    merged = {}
    for n in ec.query_marker().get("cell_types", []):
        raw = n.split("::")[-1]
        try:
            mk = ec.query_marker(cell_type=n).get("markers", {}).get(n, [])
        except Exception:
            mk = []
        gs = {str(g).upper() for g in mk if g}
        if gs:
            merged.setdefault(raw, set()).update(gs)
    return {k: sorted(v) for k, v in merged.items()}


def panel_scores(h5, panels):
    a = ad.read_h5ad(h5)
    X = np.asarray(a.X.todense() if hasattr(a.X, "todense") else a.X, dtype="float64")
    lib = X.sum(axis=1, keepdims=True)
    lib[lib == 0] = 1.0
    X = np.log2(X / lib * 1e4 + 1.0)
    cl = a.obs["cluster"].astype(str).values
    var = [str(v).upper() for v in a.var_names]
    gi = {g: i for i, g in enumerate(var)}
    clusters = sorted(set(cl), key=int)
    n = len(clusters)
    # per-gene mean per cluster
    gene_mean = np.zeros((n, X.shape[1]))
    for k, c in enumerate(clusters):
        gene_mean[k] = X[cl == c].mean(axis=0)
    # z across clusters
    mu = gene_mean.mean(axis=0)
    sd = gene_mean.std(axis=0)
    sd[sd < 1e-9] = np.nan
    Z = (gene_mean - mu) / sd
    rows, detail = [], {}
    for name, gs in panels.items():
        idx = [gi[g] for g in gs if g in gi]
        if len(idx) < 3:
            continue
        s = np.nanmean(Z[:, idx], axis=1)
        for k, c in enumerate(clusters):
            rows.append({"cluster": c, "cell_type": name, "score": float(s[k]),
                         "n_genes_used": len(idx), "n_genes_panel": len(gs)})
        detail[name] = len(idx)
    return pd.DataFrame(rows), detail, clusters


def kb_call_per_cluster(sc, clusters):
    out = {}
    for c in clusters:
        d = sc[sc.cluster == c].sort_values("score", ascending=False)
        top = d.iloc[0]
        second = d.iloc[1] if len(d) > 1 else None
        margin = float(top.score - second.score) if second is not None else 9.9
        if top.score <= 0:
            call, why = "", f"panel score {top.score:.2f} <= 0"
        elif margin < MIN_MARGIN:
            call, why = "", f"tie {top.cell_type} vs {second.cell_type} (margin {margin:.2f})"
        else:
            call, why = top.cell_type, ""
        out[c] = {"call": call, "why": why, "top3": [(r.cell_type, round(float(r.score), 2))
                                                    for r in d.head(3).itertuples()],
                  "margin": round(margin, 3), "top1_score": round(float(top.score), 3)}
    return out


def main():
    os.makedirs(os.path.join(OUT, "figures"), exist_ok=True)
    ev = json.load(open(os.path.join(RUN, "annotation_evidence_report.json")))
    by_cl = {str(c["cluster"]): c for c in ev["clusters"]}
    total = sum(int(c["n_cells"]) for c in ev["clusters"])

    # ---- KB channel
    panels = class_panels()
    sc, used, clusters = panel_scores(os.path.join(TREES, "subsample_counts_human.h5ad"), panels)
    sc.to_csv(os.path.join(OUT, "kb_panel_scores.tsv"), sep="\t", index=False)
    kbc = kb_call_per_cluster(sc, clusters)
    # Publish the KB calls as their own artifact.  The report generator consumes this
    # file so that the shipped comparison_table and the report body cannot diverge.
    pd.DataFrame([{"cluster": c, "call": v["call"], "why": v["why"],
                   "margin": v["margin"], "top1_score": v["top1_score"],
                   "top3": "; ".join(f"{n}({s})" for n, s in v["top3"])}
                  for c, v in sorted(kbc.items(), key=lambda x: int(x[0]))]
                 ).to_csv(os.path.join(OUT, "kb_calls.csv"), index=False)
    print(f"[kb] classes={len(panels)} scored={len(set(sc.cell_type))} genes_used_median="
          f"{int(np.median(list(used.values())))}")

    # ---- tree channel
    tabs = {}
    for t in ("RPE-v7", "M-RET-v1"):
        p = os.path.join(TREES, f"tree_clusters_{t}.tsv")
        if os.path.exists(p):
            tabs[t] = pd.read_csv(p, sep="\t", dtype={"cluster": str}).set_index("cluster")

    # ---- CL relation
    ont = ontology(OBO_BASE)
    memo = {}

    def anc(t):
        if t in memo:
            return memo[t]
        seen, st = set(), list(ont.get(t, {}).get("parents", []))
        while st:
            p = st.pop()
            if p in seen or p not in ont:
                continue
            seen.add(p)
            st.extend(ont[p].get("parents", []))
        memo[t] = seen
        return seen

    def rel(a, b):
        if not a or not b:
            return "M"
        if a == b:
            return "C"
        if a in anc(b) or b in anc(a):
            return "R"
        return "D"

    rows, clusters_doc = [], []
    tree_per_cluster = []
    for cl in sorted(by_cl, key=int):
        e = by_cl[cl]
        n = int(e["n_cells"])
        k = kbc[cl]
        arms = []
        for t, tab in tabs.items():
            if cl in tab.index:
                r = tab.loc[cl]
                arms.append((t, str(r["tree_top1"]), float(r["tree_vote_frac"]),
                             float(r["tree_p_top1"]), int(r["n_cells_judged"])))
        arms.sort(key=lambda x: -x[2])
        if arms and arms[0][2] >= MIN_TREE_VOTE:
            t_arm, t_leaf, t_vote, t_p, t_n = arms[0]
            t_alt = "; ".join(f"{x[0]}:{x[1]} (vote {x[2]:.2f})" for x in arms[1:])
        else:
            t_arm, t_leaf = (arms[0][0], "") if arms else ("", "")
            t_vote = arms[0][2] if arms else 0.0
            t_p = arms[0][3] if arms else 0.0
            t_n = arms[0][4] if arms else 0
            t_alt = "; ".join(f"{x[0]}:{x[1]} (vote {x[2]:.2f})" for x in arms) + \
                    ("  [below 0.50: leaf missing on this tree]" if arms else "")

        kb_cl_id = kb_cl_of(k["call"])
        tr_cl_id = LEAF_CL.get((t_arm, t_leaf)) if t_leaf else None
        v = rel(kb_cl_id, tr_cl_id) if (k["call"] and t_leaf) else "M"
        if v == "C":
            fused, why = k["call"], "both channels give the same Cell Ontology term"
        elif v == "R":
            fused, why = f"{k['call']} / {t_leaf}", "same Cell Ontology lineage, one side coarser"
        elif v == "D":
            fused, why = "not adjudicated", "the channels disagree - left for human review"
        else:
            fused = k["call"] or t_leaf
            why = "single channel only (the other side abstained)"

        rows.append({
            "cluster": cl, "n_cells": n, "verdict": v,
            "ref_cell_type": t_leaf or "no call",
            "ref_cell_type_top3": f"tree arm {t_arm} vote {t_vote:.2f} (n={t_n}); other arm: {t_alt or 'n/a'}",
            "ref_author": "reference tree channel (RPE-v7 human / M-RET-v1 mouse); no author-level truth for this dataset",
            "pred_top1": k["call"] or "",
            "pred_n_shared": "",
            "pred_top3": "; ".join(f"{a}({b})" for a, b in k["top3"]),
            "grade": e["confidence"],
            "ref_family": tr_cl_id or "", "pred_family": kb_cl_id or "",
            "tissue_scope_status": "not_applied", "tissue_scope_mode": "disabled",
            "antseg_guard_status": "not_applicable", "antseg_demoted": "", "antseg_demoted_n": "",
            "tree_top1": t_leaf, "tree_cl": tr_cl_id or "",
            "arb_fused": fused, "arb_verdict": why, "arb_note": k["why"],
            "ref_provenance": "clean - reference trees come from three independent human studies and one "
                              "mouse atlas; zero donor overlap with this dataset",
        })
        tree_per_cluster.append({
            "cluster": cl, "n_cells": n, "arm": t_arm or "none",
            "leaf": t_leaf or "", "vote": round(float(t_vote), 4),
            "alt": t_alt or "", "abstained": not t_leaf,
        })
        clusters_doc.append({
            "cluster": cl, "n_cells": n, "fraction_pct": round(n / total * 100, 3),
            "confidence": e["confidence"],
            "confidence_rules_fired": e.get("confidence_rules_fired", []),
            "top_genes": e.get("top_genes", [])[:10],
            "kb_marker": {"mode": "panel z-score across clusters (k2 method)",
                          "top1": k["call"] or None, "top1_score": k["top1_score"],
                          "margin_over_second": k["margin"],
                          "top3": [{"cell_type": a, "score": b} for a, b in k["top3"]],
                          "abstain_reason": k["why"]},
            "tree": {"arm": t_arm, "leaf": t_leaf, "vote": t_vote, "p": t_p,
                     "n_cells": t_n, "other_arm": t_alt},
            "relation": v, "arbitration": why, "fused": fused,
        })

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "comparison_table.csv"), index=False)

    # Tree-channel manifest, consumed by the report's 01B section.  Everything is read
    # back from disk (tree_runs.json, the leaf ledger) rather than typed in, so the
    # section cannot drift from the numbers the tree channel actually produced.
    try:
        truns = json.load(open(os.path.join(TREES, "tree_runs.json")))
    except Exception:
        truns = {}
    leaf_tot = {}
    try:
        with open(_P.LEAF_LEDGER) as _fh:
            for _r in csv.DictReader(_fh, delimiter="\t"):
                leaf_tot[_r["tree_id"]] = leaf_tot.get(_r["tree_id"], 0) + 1
    except Exception:
        pass
    arm_counts = {}
    for _r in tree_per_cluster:
        if _r["abstained"]:
            continue
        arm_counts[_r["arm"]] = arm_counts.get(_r["arm"], 0) + 1
    tree_doc = {
        "min_vote": MIN_TREE_VOTE,
        "cap_per_cluster": CAP_PER_CLUSTER,
        "trees": {
            t: {"scope": SCOPE.get(t, ""),
                "leaves": leaf_tot.get(t),
                "n_cells_judged": truns.get(t, {}).get("n_cells"),
                "result_hash": truns.get(t, {}).get("result_hash")}
            for t in tabs
        },
        "arm_counts": arm_counts,
        "abstained_clusters": [r["cluster"] for r in tree_per_cluster if r["abstained"]],
        "per_cluster": tree_per_cluster,
    }
    json.dump(tree_doc, open(os.path.join(OUT, "tree_arms.json"), "w"),
              ensure_ascii=False, indent=1)
    doc = {
        "schema": "eyekb-annotation-evidence/1.0",
        "generated_at": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "inputs": {"species": "mouse", "tissue": "choroid",
                   "processed_h5ad": os.path.join(RUN, "stage_a", "processed.h5ad"),
                   "group_col_enabled": False,
                   "disease_queried": "none - no disease prior covers this dataset",
                   "top_genes_n": 10, "n_cells_input": total},
        "redlines": ev.get("redlines", {}),
        "clusters": clusters_doc,
        "channel_contract": {
            "kb": "class marker panels scored per cluster on the mouse-to-human ortholog matrix, "
                  "z across clusters, call needs positive score and >=0.20 margin over the runner-up",
            "tree": "RPE-v7 (human chorioretinal, 18 leaves) and M-RET-v1 (mouse retina, 26 leaves) run "
                    "separately; higher-vote arm quoted per cluster, vote<0.50 -> abstain",
            "relation": "Cell Ontology structure: same=C, ancestor/descendant=R, off-branch=D, missing=M",
            "arbitration": "C/R agree; D not adjudicated (left empty for human review); single channel flagged",
        },
    }
    json.dump(doc, open(os.path.join(OUT, "annotation_evidence_report.json"), "w"),
              ensure_ascii=False, indent=1)
    print(df[["cluster", "n_cells", "pred_top1", "ref_cell_type", "verdict", "arb_fused"]].to_string(index=False))
    print("[write]", OUT)


LEGACY_FALLBACK_CL = {
    "B cell": "CL:0000236", "T cell": "CL:0000084", "dendritic cell": "CL:0000451",
    "fibroblast": "CL:0000057", "macrophage": "CL:0000235", "mast cell": "CL:0000097",
    "melanocyte": "CL:0000148", "monocyte": "CL:0000576", "natural killer cell": "CL:0000623",
    "plasma cell": "CL:0000786", "pericyte": "CL:0000669", "RPE": "CL:0002586",
    "Endo": "CL:0000115", "endothelial cell": "CL:0000115", "SMC": "CL:0000192",
    "AC": "CL:0000561", "BC": "CL:0000748", "Rod": "CL:0000604", "Cone": "CL:0000573",
    "HC": "CL:0000745", "RGC": "CL:0000740",
    "oligodendrocyte": "CL:0000128", "oligodendrocyte precursor cell": "CL:0002453",
    "Schwann": "CL:0002573", "fibroblast_choroid": "CL:0000057",
}

# [SINGLE-SOURCE 2026-12-10] The literal above is a fallback for names the alignment
# table does not carry.  It is never allowed to win over the table.  Before this fix the
# two were merged with setdefault() on the fallback, so the hand-typed rows won: MG was
# bound to CL:0000129 (microglial cell) while the table binds it to CL:0000636 (Mueller
# cell), and SMC to CL:0000359 while the table says CL:0000192.
# pipeline/checks/check_cl_mapping_sources.py fails if this regresses.
# The rows MG (CL:0000636) and SMC (CL:0000192) therefore live only in the table.
LEAF_CL = {}
KB_MAP = {}


def _load_labelmap():
    p = _P.MARKER_ALIGNMENT
    try:
        lab = json.load(open(p))["labels"]
    except Exception:
        lab = {}
    for name, v in lab.items():
        if v.get("cl_id"):
            KB_MAP[name] = v["cl_id"]
            KB_MAP[name.upper()] = v["cl_id"]
    for name, cid in LEGACY_FALLBACK_CL.items():
        if name in KB_MAP or name.upper() in KB_MAP:
            continue                      # the table is authoritative
        KB_MAP[name] = cid
        KB_MAP.setdefault(name.upper(), cid)


_load_labelmap()
LEAF_LABEL_CL = {}
for _r in csv.DictReader(open(_P.LEAF_LEDGER),
                         delimiter="\t"):
    if _r.get("cl_id"):
        LEAF_CL[(_r["tree_id"], _r["leaf"])] = _r["cl_id"]
        LEAF_LABEL_CL.setdefault(_r["cl_label"], _r["cl_id"])


def kb_cl_of(name):
    if not name:
        return None
    for key in (name, name.upper(), name.strip()):
        if key in KB_MAP:
            return KB_MAP[key]
    return LEAF_LABEL_CL.get(name)

if __name__ == "__main__":
    raise SystemExit(main())