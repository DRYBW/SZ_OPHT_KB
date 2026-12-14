#!/usr/bin/env python3
"""Apply the QC rule layer to GSE165784 (demo_gse165784) and write machine evidence.

This runner is the "measured effect" half of the rule delivery: every gate in
``qc_rules.py`` is executed against the real dataset (and, where the incident produced
the bad number, against that bad number as a regression probe), and each outcome is
written as a table or JSON under ``<demo>/logs/qc_rules_20261210/``.

Nothing here changes data labels or re-issues a report -- it only reads the h5ad files,
recomputes, and writes logs.

Usage
-----
    python pipeline/checks/run_qc_rules_demo.py --skip-r6      # fast pass
    python pipeline/checks/run_qc_rules_demo.py                # full pass (R6 is heavy)
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import scipy.sparse as sp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qc_rules as q  # noqa: E402

DEMO = Path("/mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784")
H5AD = DEMO / "result/stage_a/processed.h5ad"
SUB_H5AD = DEMO / "result/stage_a/c00_subcluster.h5ad"
PER_CELL = DEMO / "data/per_cell.tsv.gz"
EVIDENCE = DEMO / "result/annotation_evidence_report.json"
MAP_CSV = DEMO / "tree_work/map.csv"
LEAF_CL = q.REPO / "pipeline/choroid_tree_engine/leaf_to_cl_unified.tsv"
OBO = q.REPO / "kb/ontology/cl/releases/2026-06-08/cl-base.obo"
ALIGN = q.KB_ALIGN
OUT = DEMO / "logs/qc_rules_20261210"

LOG_LINES: list[str] = []


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    LOG_LINES.append(line)


def write_tsv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_per_cell() -> dict[str, dict[str, str]]:
    import gzip
    rows: dict[str, dict[str, str]] = {}
    with gzip.open(PER_CELL, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            rows[r["cell"]] = r
    return rows


# ---------------------------------------------------------------------------------
# A1
# ---------------------------------------------------------------------------------
def run_a1(obs) -> dict:
    # The real denominator is decided in stage A: 11,492 raw cells -> 10,067 analysed.
    # Those 1,425 removed cells must each cite a technical reason code, which is exactly
    # what this gate audits (reading the stage's own metrics file, not a prose claim).
    metrics = json.load(open(Path(DEMO) / "result/stage_a/stage_a_metrics.json",
                             encoding="utf-8"))
    pre = int(metrics["qc_pre"]["n_cells"])
    post = int(metrics["qc_post"]["n_cells"])
    exclusions = [{"code": "low_quality",
                   "n_cells": int(metrics["qc_post"]["removed_lowquality"]),
                   "where": "stage_a_metrics.json qc_post.removed_lowquality "
                            "(min_genes 200 / max_pct_mt 20)"},
                  {"code": "doublet",
                   "n_cells": int(metrics["qc_post"]["removed_doublets"]),
                   "where": "stage_a_metrics.json qc_post.removed_doublets (scrublet)"}]
    report = q.check_denominator_integrity(pre, exclusions)
    assert report.retained_cells == post, (
        f"denominator does not close: {pre} - {report.excluded_cells} != {post}")

    # Regression probe: the round-1 disposition on the same commit.
    fired = None
    try:
        q.check_denominator_integrity(len(obs), exclusions + [
            {"code": "sample_confounded", "n_cells": 1803,
             "where": "QC_C00_integrity_and_codetection_20261210.md section E"}])
    except q.RuleFailure as exc:
        fired = {"code": exc.code, "detail": exc.detail}
    log(f"A1 current data PASS (retained {report.retained_cells}); "
        f"regression probe fired={fired['code'] if fired else None}")
    return {"current": report.as_dict(), "regression_probe": fired}


# ---------------------------------------------------------------------------------
# A2
# ---------------------------------------------------------------------------------
def run_a2_thinning(counts, var_names, samples, target="PDR-ERM-210630", p=0.6344,
                    seed=20261210) -> dict:
    idx = np.where(samples == target)[0]
    subx = counts[idx]
    n = subx.shape[0]
    before = np.asarray((subx > 0).sum(0)).ravel() / n
    rng = np.random.default_rng(seed)
    coo = subx.tocoo()
    draws = rng.binomial(coo.data.astype(np.int64), p)
    keep = draws > 0
    after_hits = np.zeros(subx.shape[1])
    np.add.at(after_hits, coo.col[keep], 1)
    after = after_hits / n
    genes = list(var_names)
    before_d = {g: float(before[i]) for i, g in enumerate(genes)}
    after_d = {g: float(after[i]) for i, g in enumerate(genes)}
    rep = q.assert_detection_monotone(before_d, after_d)
    rep.detail["target_library"] = target
    rep.detail["cells"] = int(n)
    rep.detail["p"] = p
    rep.detail["mean_delta"] = float(np.mean(after - before))
    # probe: the round-2 table as submitted
    fired = None
    try:
        q.assert_detection_monotone({"CD68": 60.04, "C1QA": 82.53},
                                    {"CD68": 60.75, "C1QA": 83.29})
    except q.RuleFailure as exc:
        fired = {"code": exc.code, "detail": exc.detail}
    rep.detail["regression_probe"] = fired
    # the two genes that matter for the incident, measured
    rep.detail["measured"] = {g: {"before_pct": 100 * before_d[g],
                                  "after_pct": 100 * after_d[g]}
                              for g in ("CD68", "C1QA", "CD163") if g in before_d}
    log(f"A2.3 monotone assertion PASS on {n} cells x {subx.shape[1]} genes, "
        f"violations={rep.detail['n_violations']}, max_delta={rep.detail['max_delta']:+.3e}; "
        f"regression probe fired={fired['code'] if fired else None}")
    return rep.as_dict()


def run_a2_contingency(counts, var_names, clusters) -> dict:
    """Recompute three of the round-1 co-detection pairs in C00 and check margins."""
    vn = {g: i for i, g in enumerate(var_names)}
    rows = np.where(clusters == "0")[0]
    sub = counts[rows]
    results = []
    pairs = [("S100A8", "C1QA", 1313), ("S100A8", "CD68", 29), ("C1QA", "CD68", 27)]
    for a_gene, b_gene, declared_n11 in pairs:
        if a_gene not in vn or b_gene not in vn:
            results.append({"pair": f"{a_gene}+{b_gene}", "skipped": "gene absent"})
            continue
        a_det = np.asarray((sub[:, vn[a_gene]] > 0).todense()).ravel()
        b_det = np.asarray((sub[:, vn[b_gene]] > 0).todense()).ravel()
        n11 = int((a_det & b_det).sum())
        table = {"n11": n11, "n10": int((a_det & ~b_det).sum()),
                 "n01": int((~a_det & b_det).sum()), "n00": int((~a_det & ~b_det).sum())}
        rep = q.check_contingency_margins(table)
        rep.detail.update(pair=f"{a_gene}+{b_gene}",
                          declared_round1_n11=declared_n11,
                          matches_round1=n11 == declared_n11)
        results.append(rep.as_dict())
        log(f"A2.4 {a_gene}+{b_gene} margins PASS: n11={n11} "
            f"(round-1 wrote {declared_n11}, match={n11 == declared_n11})")
    return {"checks": results}


# ---------------------------------------------------------------------------------
# A3
# ---------------------------------------------------------------------------------
def lineage_assign(counts, var_names, samples, clusters):
    panels = q.load_kb_panels()
    lin_cats = q.lineage_panel_genes(panels)
    genes = sorted({g for cats in lin_cats.values() for panel in cats.values()
                    for g in panel})
    pos = {g: i for i, g in enumerate(var_names)}
    present = [g for g in genes if g in pos]
    cols = [pos[g] for g in present]
    sub = counts[:, cols] > 0
    scores: dict[str, np.ndarray] = {}
    for lin, cats in lin_cats.items():
        best = np.zeros(sub.shape[0])
        for _cat, panel in cats.items():
            idx = [present.index(g) for g in panel if g in present]
            if not idx:
                continue
            best = np.maximum(best, np.asarray(sub[:, idx].sum(1)).ravel() / len(panel))
        scores[lin] = best
    lins = sorted(scores)
    mat = np.vstack([scores[l] for l in lins]).T
    top = mat.argmax(1)
    best = mat.max(1)
    assigned = [lins[i] if best[j] >= q.LINEAGE_MIN_SCORE else "unassigned"
                for j, i in enumerate(top)]
    return assigned, best, lins


def run_a3(counts, var_names, obs, sub) -> dict:
    samples = obs["sample"].astype(str).to_numpy()
    clusters = obs["leiden"].astype(str).to_numpy()
    cells = list(obs.index)
    assigned, best, lins = lineage_assign(counts, var_names, samples, clusters)
    mapping = {c: a for c, a in zip(cells, assigned)}
    decl = {"method": "marker_panel", "claimed_n": len(mapping), "assignment": mapping,
            "clusters": {c: cl for c, cl in zip(cells, clusters)},
            "threshold": q.LINEAGE_MIN_SCORE, "lineages": lins}
    ok = q.assert_marker_defined(decl)
    rows = q.three_way_table(mapping, {c: cl for c, cl in zip(cells, clusters)},
                             {c: s for c, s in zip(cells, samples)})
    # the round-2 definition that must be rejected
    fired = None
    try:
        q.assert_marker_defined({"method": "cluster_complement",
                                 "minus_clusters": ["6", "4", "12"], "claimed_n": 2804})
    except q.RuleFailure as exc:
        fired = {"code": exc.code, "detail": exc.detail}
    counts_lin = Counter(assigned)
    log(f"A3 marker-defined compartment PASS: {dict(counts_lin.most_common(6))}; "
        f"regression probe fired={fired['code'] if fired else None}")
    return {"declared": {k: v for k, v in decl.items() if k != "assignment"},
            "accepted": ok, "lineage_counts": dict(counts_lin),
            "regression_probe": fired, "three_way_rows": rows,
            "assignment": dict(mapping)}


# ---------------------------------------------------------------------------------
# R1 / R2 / R5
# ---------------------------------------------------------------------------------
def panel_size_for(entry: dict) -> int:
    lib = entry.get("library")
    name = entry.get("cell_type")
    if not lib or not name:
        return 0
    try:
        with open(lib, encoding="utf-8") as f:
            doc = json.load(f)
        return len((doc.get("markers") or {}).get(name) or [])
    except Exception:                                    # noqa: BLE001
        return 0


def run_adjudication(evidence: dict, per_cell: dict) -> list[dict]:
    """R1 + R2 + R5 composed per cluster, using the single shared implementation."""
    align = json.load(open(ALIGN, encoding="utf-8"))["labels"]
    _terms, parents = q.parse_obo(OBO)
    leaf_cl = {}
    with open(LEAF_CL, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r.get("tree_id") == "RPE-v7" and r.get("is_mapped") == "True":
                leaf_cl[r["leaf"]] = (r["cl_id"], r["cl_label"])
    share: dict[str, Counter] = defaultdict(Counter)
    for r in per_cell.values():
        share[r["cluster"]][r["tree_leaf"]] += 1
    rows = []
    for cl in evidence["clusters"]:
        cid = str(cl["cluster"])
        leaf, n = share[cid].most_common(1)[0]
        frac = n / sum(share[cid].values())
        tcl, tlabel = leaf_cl.get(leaf, ("", leaf))
        adj = q.adjudicate_cluster(cl, tcl, frac, parents, align)
        ident = adj.identity
        rows.append({
            "cluster": cid, "n_cells": cl["n_cells"],
            "kb_label": ident.label, "identity_source": ident.source,
            "kb_cl": ident.cl_id, "r1_accept": bool(ident.r1 and ident.r1.accept),
            "n_shared": ident.r1.n_shared if ident.r1 else 0,
            "panel_size": ident.r1.panel_size if ident.r1 else 0,
            "coverage": round(ident.r1.coverage, 4) if ident.r1 else 0.0,
            "margin": ident.r1.margin if ident.r1 else "",
            "r1_reasons": "; ".join(ident.r1.reasons) if ident.r1 else "",
            "state": ident.state,
            "tree_leaf": leaf, "tree_cl": tcl, "leaf_share": round(frac, 3),
            "verdict": adj.verdict, "label": adj.label, "label_cl": adj.label_cl,
            "in_numerator": adj.in_numerator,
            "kb_error_class": adj.kb_error_class, "reason": adj.reason,
        })
    log("R1/R2/R5 adjudication: " + ", ".join(
        f"C{int(r['cluster']):02d}={r['verdict']}" for r in rows))
    return rows


def run_r5(evidence: dict) -> dict:
    align = json.load(open(ALIGN, encoding="utf-8"))["labels"]
    used = []
    for cl in evidence["clusters"]:
        ranking = cl["kb_marker"].get("celltype_ranking") or []
        if ranking:
            used.append(ranking[0]["cell_type"])
    fired = None
    try:
        q.check_label_vocabulary(align, sorted(set(used)))
    except q.RuleFailure as exc:
        fired = {"code": exc.code, "detail": exc.detail}
    axes = [{"label": n, **q.label_axes(n, align).as_dict()} for n in sorted(set(used))]
    clean_axis = [a["label"] for a in axes if a["cell_type"]]
    out = q.check_label_vocabulary(align, clean_axis)
    log(f"R5: old top-1 vocabulary fired={fired['code'] if fired else None}; "
        f"after the axis split {len(clean_axis)} label(s) are on the cell-type axis")
    return {"regression_probe": fired, "axes": axes, "post_split": out}


# ---------------------------------------------------------------------------------
# R6
# ---------------------------------------------------------------------------------
def r6_mask(counts, var_names, samples, lineages) -> tuple[list[dict], list[dict]]:
    """Compute gene x library decidability with a gene-aware matched compartment.

    The matched compartment is the lineage whose own knowledge-base panel contains the
    gene (a gene is only judged dead where its panel says it should be measurable).  A
    gene in no panel (CD68, MIF, MT-TW ...) falls back to the library's dominant matched
    lineage.  This is what separates IGKC from CD68 without a hand-typed dictionary:
    IGKC belongs to the B/plasma panel and RRD-ERM1 has no B/plasma compartment, so its
    absence there is "no matched context", not capture loss.
    """
    genes = list(var_names)
    libs = sorted(set(samples))
    lin = np.asarray(lineages)
    ncount = np.asarray(counts.sum(1)).ravel()
    panels = q.load_kb_panels()
    lin_cats = q.lineage_panel_genes(panels)
    gene_lines: dict[str, set[str]] = defaultdict(set)
    for lineage, cats in lin_cats.items():
        for panel in cats.values():
            for g in panel:
                gene_lines[g].add(lineage)
    stats: dict[str, dict[str, dict[str, np.ndarray]]] = {}
    for lib in libs:
        cells_l = np.where(samples == lib)[0]
        q_depth = float(np.median(ncount[cells_l]))
        per_lin: dict[str, dict[str, np.ndarray]] = {}
        for t in sorted(set(lin) - {"unassigned"}):
            idx_t = np.where((samples == lib) & (lin == t))[0]
            idx_o = np.where((samples != lib) & (lin == t))[0]
            if len(idx_t) < 50 or len(idx_o) < 50:
                continue
            p_o = np.minimum(1.0, q_depth / ncount[idx_o])
            C_o = counts[idx_o].tocsr().copy()
            logs = np.log1p(-p_o)
            for i in range(C_o.shape[0]):
                a, b = C_o.indptr[i], C_o.indptr[i + 1]
                if b > a:
                    C_o.data[a:b] = C_o.data[a:b] * logs[i]
            nnz = np.asarray((counts[idx_o] > 0).sum(0)).ravel()
            S = np.exp(np.asarray(C_o.sum(0)).ravel())
            expected = 1.0 - (S + (len(idx_o) - nnz)) / len(idx_o)
            C_t = counts[idx_t].tocsr()
            per_lin[t] = {
                "n_target": np.array(len(idx_t)), "n_other": np.array(len(idx_o)),
                "expected": expected,
                "observed": np.asarray((C_t > 0).sum(0)).ravel() / len(idx_t),
                "max": np.asarray(C_t.max(0).todense()).ravel(),
                "ge2": np.asarray((C_t >= 2).sum(0)).ravel(),
            }
        stats[lib] = per_lin
        log(f"R6 {lib}: depth {q_depth:.0f}, matched compartments "
            f"{sorted(per_lin)} (cells {[(t, int(v['n_target'])) for t, v in per_lin.items()]})")
    long_rows: list[dict] = []
    for gi, g in enumerate(genes):
        want = gene_lines.get(g, set())
        for lib in libs:
            per_lin = stats.get(lib) or {}
            matched = list(per_lin)
            cand = [t for t in matched if t in want] if want else matched
            if not cand:
                d = q.R6Decision(g, lib, "undecidable_no_matched_context",
                                 ("the gene's own knowledge-base compartment "
                                  f"({','.join(sorted(want))}) has <50 cells in this "
                                  "library; absence here is context, not capture loss")
                                 if want else "no matched compartment at all")
                long_rows.append({"gene": g, "library": lib, "compartment": "",
                                  **d.as_dict()})
                continue
            t = max(cand, key=lambda k: int(per_lin[k]["n_target"]))
            s = per_lin[t]
            d = q.r6_decide(g, lib, risk_cells=int(s["n_target"]),
                            max_count=int(s["max"][gi]), n_ge2=int(s["ge2"][gi]),
                            observed=float(s["observed"][gi]),
                            expected=float(s["expected"][gi]),
                            n_other_cells=int(s["n_other"]))
            long_rows.append({"gene": g, "library": lib, "compartment": t, **d.as_dict()})
    return long_rows, []


R6_CODE = {"usable": "U", "mask_capture_deficiency": "M", "mask_zero_count_ambiguous": "Z",
           "excluded_sex_linked_control": "S", "undecidable_no_matched_context": "N",
           "undecidable_low_risk_cells": "L"}


def r6_stability(counts, var_names, samples, clusters, mask_rows) -> dict:
    """Recompute C00's top-1 immune label with and without the masked (gene, library)
    pairs.  If nothing moves, R6's contribution to this dataset's labels is zero and
    the report must say so."""
    align = json.load(open(ALIGN, encoding="utf-8"))["labels"]
    lib_doc = json.load(open(q.KB_MARKERS / "markers_membrane_v1.json", encoding="utf-8"))
    cats = {k: v for k, v in (lib_doc.get("markers") or {}).items()
            if k in ("Mono_Classical", "Mono_Nonclassical", "Mac_Tissue", "Mac_DAM_LAM",
                     "Microglia", "APC_MHCII_high", "cDC1", "cDC2", "pDC")}
    masked = {(r["gene"], r["library"]) for r in mask_rows if r.get("masked")}
    vn = {g: i for i, g in enumerate(var_names)}
    cells = np.where(clusters == "0")[0]
    sub = counts[cells]
    sam = samples[cells]
    out = {"masked_pairs": len(masked)}
    for tag, drop in (("before", False), ("after", True)):
        scores = {}
        for cat, panel in cats.items():
            hits = 0.0
            for g in panel:
                if g not in vn:
                    continue
                col = np.asarray((sub[:, vn[g]] > 0).todense()).ravel()
                if drop and masked:
                    keep = np.array([(g, s) not in masked for s in sam])
                    col = col & keep
                hits += col.sum() / len(cells)
            scores[cat] = hits / len(panel)
        best = max(scores.items(), key=lambda kv: kv[1])
        lin: dict[str, float] = {}
        for cat, sc in scores.items():
            for lineage, pairs in q.LINEAGE_PANELS.items():
                if any(c == cat for _f, c in pairs):
                    lin[lineage] = max(lin.get(lineage, 0.0), sc)
        lin_best = max(lin.items(), key=lambda kv: kv[1])
        out[tag] = {"label": best[0], "score": round(best[1], 4),
                    "ranking": {k: round(v, 4) for k, v in
                                sorted(scores.items(), key=lambda kv: -kv[1])[:4]},
                    "lineage": lin_best[0], "lineage_score": round(lin_best[1], 4),
                    "lineage_ranking": {k: round(v, 4) for k, v in
                                        sorted(lin.items(), key=lambda kv: -kv[1])[:4]}}
        cl = align.get(best[0]) or {}
        out[tag]["cl_label"] = cl.get("cl_label")
    same = (out["before"]["lineage"] == out["after"]["lineage"]
            and out["before"]["label"] == out["after"]["label"])
    out["changed_labels"] = [] if same else ["0"]
    out["contribution_to_labels"] = len(out["changed_labels"])
    out["note"] = ("masked genes that are not members of any immune panel cannot move "
                   "the panel-based label; this is reported as a zero contribution "
                   "rather than sold as a fix")
    return out


# ---------------------------------------------------------------------------------
# R7
# ---------------------------------------------------------------------------------
def run_r7(per_cell: dict) -> list[dict]:
    total_by_sample = Counter(r["sample"] for r in per_cell.values())
    total_cells = len(per_cell)
    by_cluster: dict[str, Counter] = defaultdict(Counter)
    for r in per_cell.values():
        by_cluster[r["cluster"]][r["sample"]] += 1
    rows = []
    all_pairs = []
    for cid in sorted(by_cluster, key=int):
        out = q.r7_cluster_sample(cid, by_cluster[cid], total_by_sample, total_cells)
        rows.append(out)
        for e in out["enriched_pairs"]:
            all_pairs.append((cid, e["sample"], e["p"]))
    qvals = q.bh_adjust([p for _c, _s, p in all_pairs])
    qmap = {(c, s): qv for (c, s, _p), qv in zip(all_pairs, qvals)}
    for r in rows:
        for e in r["enriched_pairs"]:
            e["q"] = qmap[(r["cluster"], e["sample"])]
            e["enriched_q01"] = e["q"] < 0.01
        r["n_enriched_q01"] = sum(1 for e in r["enriched_pairs"] if e["enriched_q01"])
        r.pop("veto_check", None)
    log("R7 claim scope: " + ", ".join(
        f"C{int(r['cluster']):02d}={r['claim_scope']}(N2={r['hill_n2']})" for r in rows))
    return rows


# ---------------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", default=str(DEMO))
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--skip-r6", action="store_true")
    args = ap.parse_args(argv)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    demo = Path(args.demo)

    import anndata as ad
    t0 = time.time()
    log(f"loading {demo/'result/stage_a/processed.h5ad'}")
    a = ad.read_h5ad(demo / "result/stage_a/processed.h5ad", backed="r")
    obs = a.obs
    var_names = list(a.var_names)
    layer = a.layers["counts"]
    counts = sp.csr_matrix(getattr(layer, "to_memory", lambda: layer)())
    samples = obs["sample"].astype(str).to_numpy()
    clusters = obs["leiden"].astype(str).to_numpy()
    log(f"counts {counts.shape} nnz={counts.nnz}")
    per_cell = read_per_cell()
    evidence = json.load(open(demo / "result/annotation_evidence_report.json",
                              encoding="utf-8"))
    summary: dict = {"dataset": str(demo), "n_cells": int(counts.shape[0]),
                     "n_genes": int(counts.shape[1]), "rules": {}}

    summary["rules"]["A1"] = run_a1(obs)

    sub = ad.read_h5ad(demo / "result/stage_a/c00_subcluster.h5ad", backed="r")
    a2 = run_a2_thinning(counts, var_names, samples)
    a2c = run_a2_contingency(counts, var_names, clusters)
    lab = sub.obs["l0.4"].astype(str).to_numpy()
    children = {k: int(v) for k, v in Counter(lab).items()}
    closure = q.check_subcluster_closure(int(sub.n_obs), children)
    sub_samples = sub.obs["sample"].astype(str).to_numpy()
    sub3 = None
    for k, v in children.items():
        members = sub_samples[lab == k]
        # round-1 sub3: the 128-cell group with no RRD-ERM1 cells at all
        if v == 128 and "RRD-ERM1" not in set(members):
            sub3 = k
    observed: dict[str, Counter] = defaultdict(Counter)
    for k in children:
        unit = "sub3" if k == sub3 else "sub0+1+2+4"
        observed[unit].update(sub_samples[lab == k].tolist())
    attr_fired = None
    try:
        q.check_sample_attribution({"sub0+1+2+4": {"n": 1675, "all_from": "RRD-ERM1"}},
                                   observed)
    except q.RuleFailure as exc:
        attr_fired = {"code": exc.code, "detail": exc.detail}
    attr_ok = q.check_sample_attribution(
        {"sub0+1+2+4": {"n": sum(observed["sub0+1+2+4"].values())}}, observed)
    log(f"A2.1 closure PASS ({len(children)} children, sub3={sub3}); "
        f"A2.2 probe fired={attr_fired['code'] if attr_fired else None}; "
        f"recomputed {dict(observed['sub0+1+2+4'])}")
    summary["rules"]["A2"] = {
        "subcluster_closure": closure.as_dict(),
        "sample_attribution": {"regression_probe": attr_fired,
                               "recomputed": attr_ok.as_dict(),
                               "observed": {k: dict(v) for k, v in observed.items()}},
        "monotone_detection": a2,
        "contingency": a2c,
    }
    write_tsv(out_dir / "a2_observed_subcluster_sample.tsv",
              [{"unit": k, "sample": s, "n_cells": v}
               for k, c in observed.items() for s, v in c.items()])

    a3 = run_a3(counts, var_names, obs, sub)
    write_tsv(out_dir / "a3_three_way.tsv", a3["three_way_rows"])
    json.dump(a3["declared"], open(out_dir / "a3_audit_unit_declaration.json", "w",
                                   encoding="utf-8"), ensure_ascii=False, indent=2)
    # persist the per-cell marker-defined lineage so the comparison table can read it
    write_tsv(out_dir / "a3_lineage_per_cell.tsv",
              [{"cell": c, "lineage": l} for c, l in a3["assignment"].items()])
    summary["rules"]["A3"] = {k: v for k, v in a3.items()
                              if k not in ("three_way_rows", "assignment")}

    adj_rows = run_adjudication(evidence, per_cell)
    write_tsv(out_dir / "adjudication_report.tsv", adj_rows)
    r5 = run_r5(evidence)
    json.dump(r5, open(out_dir / "r5_report.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    r7_rows = run_r7(per_cell)
    write_tsv(out_dir / "r7_report.tsv",
              [{k: v for k, v in r.items() if k != "enriched_pairs"} for r in r7_rows])
    write_tsv(out_dir / "r7_enriched_pairs.tsv",
              [{"cluster": r["cluster"], **e} for r in r7_rows for e in r["enriched_pairs"]])
    summary["rules"]["R1"] = [{k: r[k] for k in ("cluster", "n_cells", "kb_label",
                                                "identity_source", "n_shared",
                                                "panel_size", "coverage", "margin",
                                                "r1_accept", "r1_reasons")}
                              for r in adj_rows]
    summary["rules"]["R2"] = adj_rows
    summary["rules"]["R5"] = r5
    summary["rules"]["R7"] = {r["cluster"]: {k: v for k, v in r.items()
                                             if k != "enriched_pairs"} for r in r7_rows}

    if args.skip_r6:
        summary["rules"]["R6"] = {"skipped": True}
        log("R6 skipped (--skip-r6)")
    else:
        lineages = [a3["assignment"][c] for c in obs.index]
        long_rows, _ = r6_mask(counts, var_names, samples, lineages)
        write_tsv(out_dir / "r6_mask_long.tsv", long_rows)
        wide: dict[str, dict] = {}
        for r in long_rows:
            wide.setdefault(r["gene"], {"gene": r["gene"]})
            wide[r["gene"]][r["library"]] = R6_CODE.get(r["verdict"], "?")
        write_tsv(out_dir / "r6_mask_matrix.tsv",
                  [wide[g] for g in sorted(wide)])
        stab = r6_stability(counts, var_names, samples, clusters, long_rows)
        json.dump(stab, open(out_dir / "r6_stability.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        c = Counter(r["verdict"] for r in long_rows)
        log(f"R6 verdicts over {len(long_rows)} gene x library pairs: {dict(c)}")
        must = {g: {r["library"]: r["verdict"] for r in long_rows if r["gene"] == g}
                for g in ("CD68", "MIF", "MT-TW", "IGKC", "XIST")}
        log(f"R6 incident genes: {must}")
        summary["rules"]["R6"] = {"verdict_counts": dict(c), "incident_genes": must,
                                  "stability": stab,
                                  "n_pairs": len(long_rows)}

    summary["elapsed_s"] = round(time.time() - t0, 1)
    json.dump(summary, open(out_dir / "gate_summary.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    (out_dir / "run.log").write_text("\n".join(LOG_LINES) + "\n", encoding="utf-8")
    log(f"done in {summary['elapsed_s']}s -> {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())