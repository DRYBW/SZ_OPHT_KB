#!/usr/bin/env python3
"""KB-PARA-RETEST step 17: score the supplementary ceiling scan (rest 45 units) and combine with
Part 1 (n=25) into the full-70 sensitivity view. Supplementary only (not the pre-registered primary)."""
import collections
import csv
import json
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
S1 = OUT / "part1_ceiling_supp"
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
    admin = list(csv.DictReader(open(S1 / "diag_subset_rest45_admin.tsv", encoding="utf-8"), delimiter="\t"))
    cands = json.load(open(S1 / "ceiling_candidates_rest45.json"))
    structural = {x["anon_id"] for x in json.load(open(S1 / "ceiling_structural_rest45.json"))}
    A = load_last(S1 / "reviewer_A_ceil_supp.jsonl")
    B = load_last(S1 / "reviewer_B_ceil_supp.jsonl")
    AD = load_last(S1 / "adjudication_ceil_supp.jsonl")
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
        fin, src = (AD[a]["parsed"], "adjudicated") if dis else (aa, "agreed")
        v, sc = fin["verdict"], fin.get("scope")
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
                     "verdict_A": aa["verdict"], "verdict_B": bb["verdict"], "final_verdict": v,
                     "final_scope": sc, "final_source": src,
                     "any_direct": str(fin.get("any_direct", "")).lower(),
                     "best_passage": fin.get("best_passage", ""), "bottleneck": bn})
    cols = list(rows[0].keys())
    with open(S1 / "ceiling_supp_scored.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    p1 = list(csv.DictReader(open(P1 / "ceiling_scored.tsv", encoding="utf-8"), delimiter="\t"))
    all70 = p1 + rows
    k70 = sum(1 for r in all70 if r["final_verdict"] == "Direct")
    out = {
        "note": "SUPPLEMENTARY (not pre-registered primary): remaining 45 of the 70 v1.0 returned-text units",
        "n": len(rows),
        "verdict_distribution": dict(collections.Counter(r["final_verdict"] for r in rows)),
        "bottleneck_distribution": dict(collections.Counter(r["bottleneck"] for r in rows)),
        "combined70": {
            "n": len(all70),
            "verdict_distribution": dict(collections.Counter(r["final_verdict"] for r in all70)),
            "bottleneck_distribution": dict(collections.Counter(r["bottleneck"] for r in all70)),
            "ceiling_estimate_direct_exists": {
                "numerator": k70, "denominator": len(all70),
                "unweighted": round(k70 / len(all70), 4),
                "cp_two_sided_95": M.cp_two_sided(k70, len(all70)),
                "weighted_v1_weights": round(M.wratio(all70, lambda r: r["final_verdict"] == "Direct",
                                                     w="weight_v1"), 4),
            },
        },
    }
    (S1 / "CEILING_SUPP_SUMMARY.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1)[:2500])


if __name__ == "__main__":
    main()
