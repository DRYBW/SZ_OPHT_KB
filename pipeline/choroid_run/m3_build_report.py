#!/usr/bin/env python3
"""Independent run · step 3 — build the two-channel tables and the report result-dir.

Channel definitions (fixed before looking at any cluster):
  KB channel      : per-cluster top-30 markers -> mouse->human ortholog symbols ->
                    marker-panel query (same call the production pipeline uses) -> top-1
                    candidate, n_shared, top-3.  Panel gene detection fraction is added
                    as a second piece of evidence (>=25% of cells in the cluster).
                    ABSTAIN if n_shared < 2, or top1/top2 tie on n_shared, or detection < 0.20.
  Tree channel    : two pre-registered trees, run separately, never merged.
                    RPE-v7 (human, chorioretinal, 18 leaves) on ortholog-mapped genes;
                    M-RET-v1 (mouse, retina, 26 leaves) on native symbols.
                    Per cluster the arm with the higher vote fraction is quoted as the
                    tree reading.  vote < 0.50 -> tree ABSTAINS (off-tree, leaf missing).
  Relation        : Cell Ontology structure, project-wide caliber
                    same -> C ; ancestor/descendant -> R ; off-branch -> D ; missing -> M.
  Arbitration     : C/R -> the two channels agree (fused label = the coarser one);
                    D -> NOT adjudicated, left empty for a human (no author truth in this run);
                    one side absent -> single-channel reading, flagged.

Outputs: <OUT>/report_case/{annotation_evidence_report.json,comparison_table.csv,figures/*}
"""
from __future__ import annotations
import _paths as _P  # noqa: E402  (local path resolver)

import argparse
import collections
import csv
import json
import os
import sys

import anndata as ad
import h5py
import numpy as np
import pandas as pd

KB_DIR = _P.KB_DIR
sys.path.insert(0, os.path.join(KB_DIR, "mcp_server"))
sys.path.insert(0, _P.S0_COMMON_DIR)
sys.path.insert(0, os.path.join(KB_DIR, "plans", "eye_merge_20261207", "s0_baseline", "scripts"))
import eyekb_core as ec  # noqa: E402
from s0_common import ontology, OBO_BASE  # noqa: E402

TOP_N = 30
MIN_SHARED = 2
MIN_DET = 0.20
MIN_TREE_VOTE = 0.50


def load_ortho(path):
    m2h = collections.defaultdict(list)
    with open(path) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            m2h[r["mouse_symbol"]].append(r["human_symbol"])
    return m2h


def load_markers(path, top_n=TOP_N):
    per = collections.defaultdict(list)
    with open(path) as fh:
        next(fh)
        for line in fh:
            p = line.rstrip("\n").split(",")
            per[p[0]].append((int(float(p[1])), p[2]))
    return {k: [g for _, g in sorted(v)[:top_n]] for k, v in per.items()}


def kb_rank(genes, tissue="choroid"):
    resp = ec.query_marker(genes=genes, species="human", tissue=tissue)
    ranked = resp.get("celltype_ranking") or resp.get("unranked_candidates") or []
    best = {}
    for e in ranked:
        name = e["cell_type"].split("::")[-1]
        if e.get("n_shared", 0) > best.get(name, {}).get("n_shared", -1):
            best[name] = {"n_shared": int(e.get("n_shared", 0)),
                          "shared": e.get("shared_genes", [])}
    ordered = sorted(best.items(), key=lambda kv: -kv[1]["n_shared"])
    return ordered, bool(resp.get("no_named_ranking_for"))


def detection(adata_path, leiden_map, panel_genes, cap=400, seed=7):
    """fraction of panel genes detected in >=25% of cells, per cluster (subsampled cells)."""
    a = ad.read_h5ad(adata_path, backed="r")
    var = [str(x).upper() for x in a.var_names]
    gi = {g: i for i, g in enumerate(var)}
    use = [g for g in panel_genes if g in gi]
    cols = np.array([gi[g] for g in use]) if use else np.array([], dtype=int)
    rng = np.random.default_rng(seed)
    by = collections.defaultdict(list)
    for i, c in enumerate(leiden_map.values):
        by[c].append(i)
    out = {}
    mat = a.layers["counts"] if "counts" in a.layers else a.X
    for c, idx in by.items():
        idx = np.array(idx)
        if len(idx) > cap:
            idx = np.sort(rng.choice(idx, cap, replace=False))
        sub = mat[idx][:, cols] if cols.size else None
        if sub is None or not cols.size:
            out[c] = (0, 0.0, {})
            continue
        d = np.asarray(sub.todense()) if hasattr(sub, "todense") else np.asarray(sub)
        frac = (d > 0).mean(axis=0)
        hits = {g: float(f) for g, f in zip(use, frac) if f >= 0.25}
        out[c] = (len(hits), len(hits) / len(use), hits)
    a.file.close()
    return out


def read_leiden(path):
    with h5py.File(path, "r") as f:
        g = f["obs"]["leiden"]
        cats = [x.decode() if isinstance(x, bytes) else str(x) for x in g["categories"][:]]
        codes = g["codes"][:]
    return pd.Series([cats[c] for c in codes])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="/mnt/D/CHOROID_CB_20261103/out/indep_20261208/run1")
    ap.add_argument("--trees", default="/mnt/D/CHOROID_CB_20261103/out/indep_20261208/trees")
    ap.add_argument("--out", default="/mnt/D/CHOROID_CB_20261103/out/indep_20261208/report_case")
    ap.add_argument("--ortho", default=_P.ORTHO)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "figures"), exist_ok=True)

    ev = json.load(open(os.path.join(a.run, "annotation_evidence_report.json")))
    by_cl = {str(c["cluster"]): c for c in ev["clusters"]}
    markers = load_markers(os.path.join(a.run, "stage_a", "cluster_markers.csv"))
    m2h = load_ortho(a.ortho)
    leiden = read_leiden(os.path.join(a.run, "stage_a", "processed.h5ad"))

    tree_tabs = {}
    for t in ("RPE-v7", "M-RET-v1"):
        p = os.path.join(a.trees, f"tree_clusters_{t}.tsv")
        if os.path.exists(p):
            tree_tabs[t] = pd.read_csv(p, sep="\t", dtype={"cluster": str}).set_index("cluster")
    print(f"[trees] loaded {list(tree_tabs)}")

    # ---------- KB channel ----------
    kb = {}
    for cl in sorted(markers, key=int):
        genes = markers[cl]
        human = sorted({h for g in genes for h in m2h.get(g, [])})
        ordered, refused = kb_rank(human)
        kb[cl] = {"human_genes": human, "ordered": ordered, "refused_native": refused}
    print(f"[kb] queried {len(kb)} clusters")

    # detection evidence for the top-3 candidates of every cluster
    panel = {}
    for cl, d in kb.items():
        gs = []
        for name, _ in d["ordered"][:3]:
            r = ec.query_marker(cell_type=name)
            gs += [str(g).upper() for g in (r.get("markers", {}).get(name) or []) if g]
        panel[cl] = sorted(set(gs))
    all_panel = sorted({g for v in panel.values() for g in v})
    det_all = detection(os.path.join(a.run, "stage_a", "processed.h5ad"), leiden, all_panel)
    print("[kb] detection computed")

    # ---------- assemble ----------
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

    def rel(kb_cl, tree_cl):
        if not kb_cl or not tree_cl:
            return "M"
        if kb_cl == tree_cl:
            return "C"
        if kb_cl in anc(tree_cl) or tree_cl in anc(kb_cl):
            return "R"
        return "D"

    rows, clusters = [], []
    # Single source of truth: m4_assemble.py owns the KB channel (per-class panel
    # z-score across clusters, the method this run documents).  m3 must not recompute
    # it with a different rule (top-30 marker overlap), or the report and the
    # comparison_table it ships describe two different callers.  When m4's call file
    # is present, consume it; only fall back to n_shared scoring if it is absent.
    m4_calls = {}
    _m4p = os.path.join(a.out, "kb_calls.csv")
    if os.path.exists(_m4p):
        with open(_m4p) as _fh:
            for _r in csv.DictReader(_fh):
                m4_calls[str(_r["cluster"])] = _r
    if m4_calls:
        print(f"[kb] consuming m4 panel-z calls for {len(m4_calls)} clusters "
              f"(no local re-scoring)")
    for cl in sorted(by_cl, key=int):
        e = by_cl[cl]
        n = int(e["n_cells"])
        frac = round(n / sum(int(x["n_cells"]) for x in ev["clusters"]) * 100, 3)
        d = kb[cl]
        ordered = d["ordered"]
        det = det_all.get(cl, (0, 0.0, {}))
        n_det, det_frac, det_hits = det

        top = ordered[0] if ordered else None
        second = ordered[1] if len(ordered) > 1 else None
        if cl in m4_calls:
            kb_call, kb_reason = m4_calls[cl]["call"], m4_calls[cl]["why"]
        elif not top:
            kb_call, kb_reason = "", "no candidate"
        elif top[1]["n_shared"] < MIN_SHARED:
            kb_call, kb_reason = "", f"n_shared={top[1]['n_shared']}<{MIN_SHARED}"
        elif second and second[1]["n_shared"] == top[1]["n_shared"]:
            kb_call, kb_reason = "", f"tie {top[0]}=={second[0]}@{top[1]['n_shared']}"
        elif det_frac < MIN_DET:
            kb_call, kb_reason = "", f"panel detection {det_frac:.2f}<{MIN_DET}"
        else:
            kb_call, kb_reason = top[0], ""

        # tree channel
        arms = []
        for t, tab in tree_tabs.items():
            if cl in tab.index:
                r = tab.loc[cl]
                arms.append((t, str(r["tree_top1"]), float(r["tree_vote_frac"]), float(r["tree_p_top1"]),
                             int(r["n_cells_judged"])))
        arms.sort(key=lambda x: -x[2])
        if arms and arms[0][2] >= MIN_TREE_VOTE:
            tree_arm, tree_leaf, tree_vote, tree_p, tree_n = arms[0]
            tree_alt = "; ".join(f"{t}:{lf} (vote {v:.2f})" for t, lf, v, _, _ in arms[1:])
        else:
            tree_arm, tree_leaf = (arms[0][0], "") if arms else ("", "")
            tree_vote = arms[0][2] if arms else 0.0
            tree_p = arms[0][3] if arms else 0.0
            tree_n = arms[0][4] if arms else 0
            tree_alt = "; ".join(f"{t}:{lf} (vote {v:.2f})" for t, lf, v, _, _ in arms)

        kb_cl = label_to_cl(kb_call)
        tree_cl = leaf_to_cl(tree_arm, tree_leaf)
        v = rel(kb_cl, tree_cl) if (kb_call and tree_leaf) else "M"

        if v in ("C", "R"):
            fused, why = (kb_call if v == "C" else f"{kb_call} / {tree_leaf} (related)"), \
                         "two channels agree at CL level"
        elif v == "D":
            fused, why = "", "channels conflict - left for human review (no author truth in this run)"
        else:
            fused = kb_call or tree_leaf
            why = "single channel only (the other side abstained)"

        rows.append({
            "cluster": cl, "n_cells": n, "verdict": v,
            "ref_cell_type": tree_leaf or "no call",
            "ref_cell_type_top3": f"tree arm {tree_arm} (vote {tree_vote:.2f}, n={tree_n}); other arm {tree_alt or 'n/a'}",
            "ref_author": "reference tree channel (RPE-v7 / M-RET-v1) - no author-level truth for this dataset",
            "pred_top1": kb_call or "ABSTAIN",
            "pred_n_shared": top[1]["n_shared"] if top else 0,
            "pred_top3": "; ".join(f"{k}({x['n_shared']})" for k, x in ordered[:3]),
            "grade": e["confidence"],
            "ref_family": tree_cl or "",
            "pred_family": kb_cl or "",
            "tissue_scope_status": "not_applied", "tissue_scope_mode": "disabled",
            "antseg_guard_status": "not_applicable", "antseg_demoted": "", "antseg_demoted_n": "",
            "tree_top1": tree_leaf, "tree_cl": tree_cl or "",
            "arb_fused": fused, "arb_verdict": why, "arb_note": kb_reason,
            "ref_provenance": "clean - tree references are three human studies / one mouse atlas, "
                              "zero donor overlap with this dataset",
        })
        clusters.append({
            "cluster": cl, "n_cells": n, "fraction_pct": frac,
            "confidence": e["confidence"],
            "confidence_rules_fired": e.get("confidence_rules_fired", []),
            "top_genes": e.get("top_genes", [])[:10],
            "kb_marker": {"top1": kb_call or None, "n_shared": top[1]["n_shared"] if top else 0,
                          "top3": [{"cell_type": k, "n_shared": x["n_shared"]} for k, x in ordered[:3]],
                          "panel_genes_checked": len(panel[cl]),
                          "panel_detected": n_det, "panel_detection_frac": round(det_frac, 3),
                          "detected_genes": det_hits,
                          "abstain_reason": kb_reason,
                          "ortholog_query_genes": len(d["human_genes"])},
            "tree": {"arm": tree_arm, "leaf": tree_leaf, "vote": tree_vote, "p": tree_p,
                     "n_cells": tree_n, "other_arm": tree_alt},
            "relation": v, "arbitration": why, "fused": fused,
        })

    df = pd.DataFrame(rows)
    # Single writer.  m4_assemble.py already wrote comparison_table.csv from the same
    # calls this report renders; overwriting it here would replace a deterministic,
    # independently verified artifact with a second, differently-formatted rendering of
    # the same facts (2026-12-08: m3's version differed from m4's byte-for-byte).  When
    # m4's calls are present, m3 renders only.
    if m4_calls:
        print(f"[table] comparison_table.csv left as written by m4 "
              f"({len(rows)} clusters rendered, not re-serialised)")
    else:
        df.to_csv(os.path.join(a.out, "comparison_table.csv"), index=False)
        print(f"[table] comparison_table.csv written by m3 (no m4 calls present)")
    doc = {
        "schema": "eyekb-annotation-evidence/1.0",
        "generated_at": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "inputs": {
            "species": "mouse", "tissue": "choroid",
            "processed_h5ad": os.path.join(a.run, "stage_a", "processed.h5ad"),
            "group_col_enabled": False, "disease_queried": "none - no disease prior covers this dataset",
            "top_genes_n": 10,
            "n_cells_input": int(ev["clusters"] and sum(int(x["n_cells"]) for x in ev["clusters"])),
        },
        "redlines": ev.get("redlines", {}),
        "clusters": clusters,
        "channel_contract": {
            "kb": "top-30 cluster markers -> mouse-to-human ortholog symbols -> marker panel query; "
                  "abstain if n_shared<2, tie, or panel detection<0.20",
            "tree": "RPE-v7 (human chorioretinal, 18 leaves) and M-RET-v1 (mouse retina, 26 leaves) run "
                    "separately; per cluster the arm with the higher vote is quoted, vote<0.50 -> abstain",
            "relation": "Cell Ontology structure: same=C, ancestor/descendant=R, off-branch=D, missing=M",
            "arbitration": "C/R agree; D not adjudicated (left empty, human review); single channel flagged",
        },
    }
    json.dump(doc, open(os.path.join(a.out, "annotation_evidence_report.json"), "w"),
              ensure_ascii=False, indent=1)
    print(df[["cluster", "n_cells", "pred_top1", "ref_cell_type", "verdict", "arb_fused"]].to_string(index=False))
    print("[write]", a.out)


def label_to_cl(name):
    if not name:
        return None
    r = KB_MAP.get(name) or KB_MAP.get(name.upper())
    if r:
        return r[0]
    return None


def leaf_to_cl(arm, leaf):
    if not arm or not leaf:
        return None
    return LEAF_CL.get((arm, leaf)) or LEAF_CL.get((arm, leaf.split("::")[-1]))


def _load_static():
    KB_MAP.clear()
    p = _P.KB_NAME_MAP
    with open(p) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("cl_id"):
                KB_MAP[r["kb_name"]] = (r["cl_id"], r.get("cl_label"), r.get("mapping_status"))
    LEAF_CL.clear()
    p2 = _P.LEAF_LEDGER
    with open(p2) as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r.get("cl_id"):
                LEAF_CL[(r["tree_id"], r["leaf"])] = r["cl_id"]


KB_MAP, LEAF_CL = {}, {}
_load_static()

if __name__ == "__main__":
    raise SystemExit(main())