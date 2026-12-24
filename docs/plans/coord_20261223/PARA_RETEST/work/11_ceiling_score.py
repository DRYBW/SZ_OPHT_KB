#!/usr/bin/env python3
"""KB-PARA-RETEST step 11: score the ceiling diagnosis (Part 1) — final verdict, three-bottleneck
classification, ceiling estimate (unweighted + v1 design-weighted)."""
import collections
import csv
import json
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P1 = OUT / "part1_ceiling"
sys.path.insert(0, str(OUT / "work"))
import metrics_lib as M  # noqa: E402


def load_last(path):
    d = {}
    for ln in open(path, encoding="utf-8"):
        r = json.loads(ln)
        if r.get("parsed"):
            d[r["anon_id"]] = r
    return d


def main():
    admin = list(csv.DictReader(open(P1 / "diag_subset_admin.tsv", encoding="utf-8"), delimiter="\t"))
    cands = json.load(open(P1 / "ceiling_candidates.json"))
    structural = {x["anon_id"] for x in json.load(open(P1 / "ceiling_structural.json"))}
    A = load_last(P1 / "reviewer_A_ceiling.jsonl")
    B = load_last(P1 / "reviewer_B_ceiling.jsonl")
    AD = load_last(P1 / "adjudication_ceiling.jsonl")

    rows = []
    for r in admin:
        a = r["anon_id"]
        c = cands[a]
        if a in structural:
            rows.append({**{k: r[k] for k in ("anon_id", "unit_id", "claim_id", "tissue", "gene",
                                              "cell_type", "stage", "pmid", "weight_v1", "stratum_v1",
                                              "v1_final_verdict", "v1_final_scope")},
                         "n_chunks_total": c["n_chunks_total"], "n_gene_chunks": 0,
                         "verdict_A": "", "verdict_B": "", "final_verdict": "Unverifiable",
                         "final_scope": "not_applicable", "final_source": "structural:gene_absent",
                         "any_direct": "no", "best_passage": "none",
                         "bottleneck": "B3_claim_source_no_correspondence"})
            continue
        aa, bb = A[a]["parsed"], B[a]["parsed"]
        dis = (aa["verdict"] != bb["verdict"]) or (aa.get("scope") != bb.get("scope"))
        if dis:
            fin, src = AD[a]["parsed"], "adjudicated"
            assert a in AD, f"missing adjudication {a}"
        else:
            fin, src = aa, "agreed"
        v = fin["verdict"]
        sc = fin.get("scope")
        if v == "Direct":
            bn = "B1a_source_has_direct_but_not_detected" if r["v1_final_verdict"] != "Direct" else "B1b_direct_already_detected"
        elif v == "Partial":
            bn = "B2_expression_only_or_partial" if sc == "expression_only" else "B2b_partial_other"
        elif v == "Context only":
            bn = "B2c_context_only"
        else:
            bn = "B3_claim_source_no_correspondence"
        rows.append({**{k: r[k] for k in ("anon_id", "unit_id", "claim_id", "tissue", "gene",
                                          "cell_type", "stage", "pmid", "weight_v1", "stratum_v1",
                                          "v1_final_verdict", "v1_final_scope")},
                     "n_chunks_total": c["n_chunks_total"], "n_gene_chunks": c["n_gene_chunks"],
                     "verdict_A": aa["verdict"], "verdict_B": bb["verdict"],
                     "final_verdict": v, "final_scope": sc, "final_source": src,
                     "any_direct": str(fin.get("any_direct", "")).lower(),
                     "best_passage": fin.get("best_passage", ""),
                     "bottleneck": bn})

    cols = list(rows[0].keys())
    with open(P1 / "ceiling_scored.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    n = len(rows)
    k_dir = sum(1 for r in rows if r["final_verdict"] == "Direct")
    gene_absent = sum(1 for r in rows if r["bottleneck"] == "B3_claim_source_no_correspondence"
                      and r["n_gene_chunks"] == 0)
    summary = {
        "panel": "Part 1 ceiling diagnosis (n=25, stratified by tissue from the 70 v1.0 returned-text units)",
        "n": n,
        "verdict_distribution": dict(collections.Counter(r["final_verdict"] for r in rows)),
        "bottleneck_distribution": dict(collections.Counter(r["bottleneck"] for r in rows)),
        "n_gene_absent_structural": gene_absent,
        "ceiling_estimate_direct_exists": {
            "numerator": k_dir, "denominator": n,
            "unweighted": round(k_dir / n, 4),
            "cp_two_sided_95": M.cp_two_sided(k_dir, n),
            "cp_upper_one_sided_95": M.cp_upper_one_sided(k_dir, n),
            "weighted_v1_weights": round(M.wratio(rows, lambda r: r["final_verdict"] == "Direct",
                                                 w="weight_v1"), 4),
        },
        "ceiling_obj": "P(the linked paper's full text contains a passage meeting the frozen Direct rubric) on the diagnostic subset; larger interval width because n=25",
        "detail_by_tissue": {t: {"n": sum(1 for r in rows if r["tissue"] == t),
                                 "verdicts": dict(collections.Counter(r["final_verdict"] for r in rows
                                                                       if r["tissue"] == t))}
                             for t in sorted({r["tissue"] for r in rows})},
    }
    (P1 / "CEILING_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(summary["verdict_distribution"], ensure_ascii=False),
          json.dumps(summary["bottleneck_distribution"], ensure_ascii=False))
    print("ceiling", summary["ceiling_estimate_direct_exists"])


if __name__ == "__main__":
    main()
