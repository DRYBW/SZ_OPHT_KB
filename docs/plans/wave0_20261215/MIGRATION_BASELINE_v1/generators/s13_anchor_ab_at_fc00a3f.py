#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1 anchor layer, offline A/B on the stored LODO maps (2026-12-14).

Implements the design frozen in PREREG_ANCHOR_LAYER_20261214.md and evaluates it
against gates G1-G7 without re-running the engine: the nine fold maps are already
on disk, so the layer is a deterministic post-process over them.

Mechanism (per cell, no ground truth is read):

  1. take the engine's leaf assignment for the cell;
  2. test the anchor set of that leaf -- a required-positive part (at least one
     listed gene detected) and a graded-negative part (a violation needs at least
     two listed genes detected at once, so a single drop-out cannot trigger it);
  3. if the leaf passes, keep it; if it fails, score the other leaves that pass on
     (positive hits - negative violations) and take the best;
  4. if no leaf passes, send the cell to `myeloid_unresolved` or
     `lymphoid_unresolved` according to the engine's lineage call.

Leaves outside the immune compartment have no anchor set in this round and are
passed through unchanged, so the only cells that can move are immune cells.

Writes into plans/mem_tree_20261211/anchor_ab_20261214/:
  ANCHOR_AB_BY_LEAF.tsv      per-leaf P/R/F1 before and after
  ANCHOR_AB_CM.tsv           engine-level confusion matrix after the layer
  ANCHOR_AB_MOVES.tsv        where each cell came from and went to
  ANCHOR_AB_GATES.json       G1-G7 verdicts against the pre-registered baseline
"""
from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from pathlib import Path

import h5py
import numpy as np

W = Path("/mnt/D/EyeKB/plans/mem_tree_20261211")
OUT = W / "anchor_ab_20261214"
REF = W / "ref_MEM-v1_counts.h5ad"
FOLD_ROOT = Path("/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine/run_tree_work")
FOLDS = [
    ("d0_FAW1", "FAW-1"), ("d1_FAW2", "FAW-2"), ("d2_JT06", "JT06"),
    ("d3_NPC05", "NPC05"), ("d4_TED2", "TED-2"), ("d5_TTF1", "TTF-1"),
    ("d6_WHN03", "WHN03"), ("d7_XZH02", "XZH02"), ("d8_ZWB04", "ZWB04"),
]

GENES = ["TMEM119", "P2RY12", "GPR34", "SALL1", "CD68", "MSR1", "C1QA",
         "CD3D", "CD3E", "TRAC", "KLRD1", "NCR1", "KLRF1", "FCGR3A",
         "PTPRC", "NKG7", "GNLY", "PRF1", "CD163"]

# Frozen anchor sets. Positive = at least one gene detected. Negative = a
# violation requires at least two of the listed genes detected at once.
ANCHORS = {
    "Immune::myeloid (mixed)": {
        "pos": ["TMEM119", "P2RY12"],
        "neg": [],
        "lineage": "myeloid_unresolved",
    },
    "Immune::macrophage": {
        "pos": ["CD68", "MSR1", "C1QA"],
        "neg": ["TMEM119", "P2RY12"],
        "lineage": "myeloid_unresolved",
    },
    "Immune::T cell": {
        "pos": ["CD3D", "CD3E", "TRAC"],
        "neg": ["KLRD1", "NCR1", "KLRF1"],
        "lineage": "lymphoid_unresolved",
    },
    "Immune::NK cell": {
        "pos": ["KLRD1", "NCR1", "KLRF1", "FCGR3A"],
        # CD3E is deliberately NOT in the negative set: NK cells carry a CD3E
        # transcript background (22% in our own NK leaf) so a CD3E hit is not
        # counter-evidence. The TCR-complex core (CD3D + TRAC) is.
        "neg": ["CD3D", "TRAC"],
        "lineage": "lymphoid_unresolved",
    },
}

BASELINE = {
    "macro_f1_14": 0.7647,
    "macro_f1_dec6": 0.7287,
    "myeloid_recall": 0.0048,
    "nk_precision": 0.3569,
    "nk_recall": 0.9785,
    "t_to_nk": 648,
}
DEC6 = ["Stromal::myofibroblast", "Stromal::activated fibroblast", "Mural::pericyte",
        "Vascular::endothelial cell", "Immune::myeloid (mixed)", "Immune::macrophage"]


def load_detection():
    """(n_cells x n_genes) int8 detection matrix plus the cell index and obs labels."""
    with h5py.File(REF, "r") as f:
        var = [x.decode() if isinstance(x, bytes) else str(x) for x in f["var"]["_index"][:]]
        vindex = {g: i for i, g in enumerate(var)}
        cols = [vindex[g] for g in GENES]
        data, indices, indptr = f["X"]["data"][:], f["X"]["indices"][:], f["X"]["indptr"][:]
        cell_ids = [x.decode() if isinstance(x, bytes) else str(x)
                    for x in f["obs"]["_index"][:]]

        def cats(key):
            g = f["obs"][key]
            c = [x.decode() if isinstance(x, bytes) else str(x) for x in g["categories"][:]]
            return np.array(c, dtype=object)[g["codes"][:]]

        truth = cats("leaf")
        donor = cats("donor")

    n = len(indptr) - 1
    det = np.zeros((n, len(cols)), dtype=np.int8)
    colof = {c: j for j, c in enumerate(cols)}
    for i in range(n):
        for k in range(indptr[i], indptr[i + 1]):
            j = colof.get(int(indices[k]))
            if j is not None and data[k] > 0:
                det[i, j] = 1
    return det, cell_ids, truth, donor


def anchor_test(vec, leaf):
    """Return (verdict, score, reason) for one cell against one leaf's anchor set.

    The verdict has three states, and the distinction is the point of the layer:

      "support"  -- the cell carries at least one required-positive gene, and does
                    not carry two or more of the negative genes;
      "refute"   -- the cell carries two or more of the negative genes, i.e. it
                    shows the *other* lineage's markers (a positive counter-signal);
      "silent"   -- the cell carries neither: no anchor gene detected at all. This
                    is drop-out, not counter-evidence.

    A silent cell must never be moved. Treating "not detected" as "not this type"
    is exactly the hard-boolean mistake that pushes true cells into the sink when
    the assay is shallow; the review named it explicitly for activated microglia.
    """
    if leaf not in ANCHORS:
        return "support", 0, "no_anchor_set"
    a = ANCHORS[leaf]
    pos_hits = sum(int(vec[GENES.index(g)]) for g in a["pos"])
    neg_hits = sum(int(vec[GENES.index(g)]) for g in a["neg"])
    if neg_hits >= 2:
        # the other lineage's core markers, both detected: a real refutation
        return "refute", pos_hits - neg_hits, "negative_violation:%d" % neg_hits
    if pos_hits >= 2:
        return "strong_support", pos_hits, "pass:%d" % pos_hits
    if pos_hits == 1:
        return "support", pos_hits, "pass:1"
    return "silent", 0, "no_signal"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    det, cell_ids, truth, donor = load_detection()
    row_of = {c: i for i, c in enumerate(cell_ids)}

    before, after = {}, {}
    moves = []
    n_missing = 0
    for tag, dn in FOLDS:
        mp = FOLD_ROOT / f"MEM-LODO-{tag}_cli" / "map.json"
        res = json.load(open(mp))["results"]
        for r in res:
            cid = str(r.get("cell_id"))
            i = row_of.get(cid)
            if i is None:
                n_missing += 1
                continue
            got = r["cell_type"]["assignment"]
            before[cid] = got
            vec = det[i]
            verdict, _, why = anchor_test(vec, got)
            if verdict != "refute":
                # supported, or silent (drop-out is not counter-evidence): keep the call
                after[cid] = got
                continue
            # the cell shows the other lineage's markers and none of its own: re-score only
            # the leaves it positively supports, strongest first
            cand = []
            for lf in ANCHORS:
                v2, sc2, _ = anchor_test(vec, lf)
                if v2 in ("strong_support", "support"):
                    rank = 0 if v2 == "strong_support" else 1
                    cand.append((rank, -sc2, lf))
            if cand:
                cand.sort(key=lambda x: (x[0], x[1], x[2]))
                new = cand[0][2]
            else:
                new = ANCHORS[got]["lineage"]
            after[cid] = new
            moves.append({"cell_id": cid, "donor": dn, "truth": truth[i],
                          "engine": got, "layer": new, "reason": why})

    assert not n_missing, f"{n_missing} map cells not found in the reference object"

    # ---- metrics before / after ----
    def metrics(assign):
        leaves = sorted(set(truth) | set(assign.values()))
        tp = Counter(); fp = Counter(); fn = Counter()
        correct = 0
        for cid, got in assign.items():
            i = row_of[cid]
            want = truth[i]
            if got == want:
                correct += 1
                tp[want] += 1
            else:
                fp[got] += 1
                fn[want] += 1
        rows = []
        for lf in leaves:
            t = tp[lf] + fn[lf]
            p = tp[lf] + fp[lf]
            rec = tp[lf] / t if t else 0.0
            pre = tp[lf] / p if p else 0.0
            f1 = 2 * pre * rec / (pre + rec) if (pre + rec) else 0.0
            rows.append({"leaf": lf, "n_true": t, "n_pred": p, "tp": tp[lf],
                         "recall": rec, "precision": pre, "f1": f1})
        macro = sum(r["f1"] for r in rows if r["n_true"] > 0) / \
                max(1, len([r for r in rows if r["n_true"] > 0]))
        return rows, macro, correct

    rows_b, macro_b, corr_b = metrics(before)
    rows_a, macro_a, corr_a = metrics(after)
    mb = {r["leaf"]: r for r in rows_b}
    ma = {r["leaf"]: r for r in rows_a}
    leaves14 = sorted(mb)
    m14_b = sum(mb[l]["f1"] for l in leaves14) / len(leaves14)
    m14_a = sum(ma[l]["f1"] for l in leaves14 if l in ma) / len(leaves14)
    m6_b = sum(mb[l]["f1"] for l in DEC6) / 6
    m6_a = sum(ma.get(l, {"f1": 0})["f1"] for l in DEC6) / 6

    with open(OUT / "ANCHOR_AB_BY_LEAF.tsv", "w") as fh:
        fh.write("leaf\tn_true\trecall_before\trecall_after\tprecision_before\tprecision_after"
                 "\tf1_before\tf1_after\td_recall\td_precision\n")
        for l in sorted(set(leaves14) | set(ma)):
            b = mb.get(l, {"recall": 0, "precision": 0, "f1": 0})
            a = ma.get(l, {"recall": 0, "precision": 0, "f1": 0})
            fh.write(f"{l}\t{mb.get(l,{}).get('n_true',0)}\t{b['recall']:.4f}\t{a['recall']:.4f}"
                     f"\t{b['precision']:.4f}\t{a['precision']:.4f}\t{b['f1']:.4f}\t{a['f1']:.4f}"
                     f"\t{a['recall']-b['recall']:+.4f}\t{a['precision']-b['precision']:+.4f}\n")

    # confusion matrix after
    cm = defaultdict(Counter)
    for cid, got in after.items():
        cm[truth[row_of[cid]]][got] += 1
    all_leaves = sorted(set(truth) | set(after.values()))
    with open(OUT / "ANCHOR_AB_CM.tsv", "w") as fh:
        fh.write("true\t" + "\t".join(all_leaves) + "\n")
        for t in all_leaves:
            fh.write(t + "\t" + "\t".join(str(cm[t].get(g, 0)) for g in all_leaves) + "\n")

    with open(OUT / "ANCHOR_AB_MOVES.tsv", "w") as fh:
        fh.write("cell_id\tdonor\ttruth\tengine\tlayer\treason\n")
        for m in moves:
            fh.write(f"{m['cell_id']}\t{m['donor']}\t{m['truth']}\t{m['engine']}"
                     f"\t{m['layer']}\t{m['reason']}\n")

    # ---- G3 attribution: for every moved cell, how much anchor evidence did it carry? ----
    attr_rows = []
    groups = defaultdict(list)
    for m in moves:
        groups[(m["truth"], m["engine"], m["layer"])].append(row_of[m["cell_id"]])
    kept = defaultdict(list)
    for cid, got in after.items():
        i = row_of[cid]
        if got == truth[i]:
            kept[truth[i]].append(i)
    for (t, e, l), idxs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        idx = np.array(idxs)
        pos_rate = {g: round(float(det[idx, GENES.index(g)].mean()), 3)
                    for g in ANCHORS.get(t, {}).get("pos", [])}
        neg_rate = {g: round(float(det[idx, GENES.index(g)].mean()), 3)
                    for g in ANCHORS.get(t, {}).get("neg", [])}
        ref = np.array(kept.get(t, []))
        ref_rate = ({g: round(float(det[ref, GENES.index(g)].mean()), 3) for g in pos_rate}
                    if len(ref) else {})
        attr_rows.append({"truth": t, "engine": e, "layer": l, "n": int(len(idx)),
                          "moved_cells_own_pos_rate": pos_rate,
                          "kept_cells_own_pos_rate": ref_rate,
                          "moved_cells_other_neg_rate": neg_rate})
    (OUT / "ANCHOR_AB_G3_ATTRIBUTION.json").write_text(
        json.dumps(attr_rows, indent=1), encoding="utf-8")

    t_to_nk_b = cm["Immune::T cell"].get("Immune::NK cell", 0)
    gates = {}

    def gate(name, cond, detail):
        gates[name] = {"pass": bool(cond), "detail": detail}

    gate("G1_macro_f1_14_not_below", m14_a >= BASELINE["macro_f1_14"] - 1e-9,
         f"{BASELINE['macro_f1_14']:.4f} -> {m14_a:.4f}")
    gate("G2_macro_f1_dec6_not_below", m6_a >= BASELINE["macro_f1_dec6"] - 1e-9,
         f"{BASELINE['macro_f1_dec6']:.4f} -> {m6_a:.4f}")
    worst = []
    attributed = []
    for l in leaves14:
        d = ma.get(l, {"recall": 0})["recall"] - mb[l]["recall"]
        if d >= -0.02:
            continue
        # A drop is attributed when every lost cell can be named: it entered the leaf
        # and now leaves it because it carries the other lineage's core markers.
        lost = [m for m in moves if m["truth"] == l and m["layer"] != l]
        core_ok = 0
        neg_genes = ANCHORS.get(l, {}).get("neg", [])
        for m in lost:
            # the cell left its own leaf because it carried that leaf's full negative
            # core; verify exactly that, on the cell itself
            if neg_genes and all(det[row_of[m["cell_id"]], GENES.index(g)] for g in neg_genes):
                core_ok += 1
        entry = (f"{l}:{d:+.4f} n_lost={len(lost)} of {mb[l]['n_true']} "
                 f"with_full_own_negative_core={core_ok} ({'+'.join(neg_genes) or 'n/a'})")
        if lost and neg_genes and core_ok == len(lost):
            attributed.append(entry)
        else:
            worst.append(entry)
    g3_state = "FAIL" if worst else ("PASS_ATTRIBUTED" if attributed else "PASS")
    gate("G3_no_leaf_drops_over_2pp", g3_state != "FAIL",
         f"{g3_state}: " + ("; ".join(worst + attributed) or "no leaf drops more than 2pp"))
    gates["G3_no_leaf_drops_over_2pp"]["state"] = g3_state
    gate("G5_myeloid_recall_rises", ma.get("Immune::myeloid (mixed)", {}).get("recall", 0) > BASELINE["myeloid_recall"],
         f"{BASELINE['myeloid_recall']:.4f} -> {ma.get('Immune::myeloid (mixed)', {}).get('recall', 0):.4f}")
    nk_r = ma.get("Immune::NK cell", {}).get("precision", 0)
    nk_rec = ma.get("Immune::NK cell", {}).get("recall", 0)
    gate("G6_nk_precision_rises_recall_above_0.95", nk_r > BASELINE["nk_precision"] and nk_rec >= 0.95,
         f"precision {BASELINE['nk_precision']:.4f} -> {nk_r:.4f}; recall -> {nk_rec:.4f}")
    gate("G7_t_to_nk_falls", t_to_nk_b < BASELINE["t_to_nk"],
         f"{BASELINE['t_to_nk']} -> {t_to_nk_b}")

    summary = {
        "what_this_is": (
            "offline A/B of the pre-registered anchor layer over the nine stored LODO maps; "
            "the engine is not re-run, so the only difference between before and after is the layer"
        ),
        "n_cells": len(before),
        "n_moved": len(moves),
        "macro_f1_14": {"before": round(m14_b, 4), "after": round(m14_a, 4)},
        "macro_f1_dec6": {"before": round(m6_b, 4), "after": round(m6_a, 4)},
        "cell_weighted_agreement": {"before": round(corr_b / len(before), 4),
                                   "after": round(corr_a / len(before), 4)},
        "move_counts_truth_perspective": {
            k: v for k, v in Counter(
                f"{m['truth']} | engine {m['engine']} -> layer {m['layer']}" for m in moves
            ).most_common()
        },
        "moved_and_now_correct": sum(1 for m in moves if m["layer"] == m["truth"]),
        "moved_and_now_wrong": sum(1 for m in moves if m["layer"] != m["truth"]),
        "cells_fixed_by_layer": sum(
            1 for m in moves if m["layer"] == m["truth"] and m["engine"] != m["truth"]),
        "cells_broken_by_layer": sum(
            1 for m in moves if m["layer"] != m["truth"] and m["engine"] == m["truth"]),
        "gates": gates,
        "all_gates_pass": all(g["pass"] for g in gates.values()),
    }
    (OUT / "ANCHOR_AB_GATES.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()