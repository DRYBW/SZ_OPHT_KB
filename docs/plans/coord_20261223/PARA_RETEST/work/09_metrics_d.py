#!/usr/bin/env python3
"""KB-PARA-RETEST step 09: score D-panel (Part 2) and compute the v1.0 vs NEW comparison metrics."""
import collections
import csv
import json
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P2 = OUT / "part2_dpanel"
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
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
    rows = list(csv.DictReader(open(P2 / "dpanel_units_new.tsv", encoding="utf-8"), delimiter="\t"))
    idmap = json.load(open(P2 / "id_map_d.json"))
    items = {json.loads(l)["anon_id"]: json.loads(l)
             for l in open(P2 / "review_items_d.jsonl", encoding="utf-8")}
    A = load_last(P2 / "reviewer_A_d.jsonl")
    B = load_last(P2 / "reviewer_B_d.jsonl")
    AD = load_last(P2 / "adjudication_d.jsonl")
    scored = []
    dis = 0
    for r in rows:
        uid = r["unit_id"]
        anon = next(a for a, v in idmap.items() if v["unit_id"] == uid)
        a, b = A[anon]["parsed"], B[anon]["parsed"]
        disagree = (a["verdict"] != b["verdict"]) or (a.get("scope") != b.get("scope"))
        if disagree:
            dis += 1
            assert anon in AD, f"missing adjudication {anon}"
            fin, src = AD[anon]["parsed"], "adjudicated"
        else:
            fin, src = a, "agreed"
        scored.append({
            "unit_id": uid, "anon_id": anon, "claim_id": r["claim_id"], "rank_old": r["rank_old"],
            "rank_new_used": r["rank_new_used"], "r0_promoted": r["r0_promoted"],
            "gene": r["gene"], "cell_type": r["cell_type"], "tissue": r["tissue"], "stage": r["stage"],
            "rarity": r["rarity"], "availability_v1": r["availability_v1"], "stratum_v1": r["stratum_v1"],
            "weight_v1": r["weight_v1"], "found_new": r["found_new"],
            "n_citations_new": r["n_citations_new"], "n_citations_v1": r["n_citations_v1"],
            "has_paragraph_new": r["has_paragraph_new"], "snippet_len_new": r["snippet_len_new"],
            "pmid_new": r["pmid_new"], "pmid_v1": r["pmid_v1"], "pmid_same_as_v1": r["pmid_same_as_v1"],
            "verdict_A": a["verdict"], "scope_A": a.get("scope"),
            "verdict_B": b["verdict"], "scope_B": b.get("scope"),
            "final_verdict": fin["verdict"], "final_scope": fin.get("scope"), "final_source": src,
            "v1_final_verdict": r["v1_final_verdict"], "v1_final_scope": r["v1_final_scope"],
            "claim_text": r["claim_text"],
        })
    cols = list(scored[0].keys())
    with open(P2 / "scored_d.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in scored:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    n = len(scored)
    R_new = [r for r in scored if r["has_paragraph_new"] == "1"]
    R_v1 = [r for r in scored if (r["rank_old"] != "0") and r["v1_final_verdict"] is not None]
    # v1.0 has_paragraph = 70 units; identify via v1 snippet non-empty -> store from sample file
    v1sample = {r["unit_id"]: r for r in csv.DictReader(
        open(V1 / "sample_100_units.tsv", encoding="utf-8"), delimiter="\t")}
    R_v1_text = [r for r in scored if (v1sample[r["unit_id"]]["snippet"] or "").strip()]

    def block(name, sel, denom_rows=None, w="weight_v1"):
        denom_rows = denom_rows if denom_rows is not None else sel
        k = sum(1 for r in sel if r["final_verdict"] == "Direct")
        return {"numerator": k, "denominator": len(denom_rows),
                "unweighted": round(k / len(denom_rows), 4) if denom_rows else None,
                "cp_two_sided_95": M.cp_two_sided(k, len(denom_rows)),
                "cp_upper_one_sided_95": M.cp_upper_one_sided(k, len(denom_rows)),
                "weighted": round(M.wratio(denom_rows, lambda r: r["final_verdict"] == "Direct", w), 4),
                "weighted_boot": M.strat_bootstrap(denom_rows, lambda r: r["final_verdict"] == "Direct",
                                                   w=w, stratum="stratum_v1")}

    out = {"panel": "D-panel (v1.0's 100 sampled units replayed on NEW release)", "n_units": n}
    out["mechanical"] = json.load(open(P2 / "D_PRE_MECH.json"))
    out["mechanical"]["v1_n_has_paragraph_text"] = len(R_v1_text)
    out["mechanical"]["v1_direct_units"] = sum(1 for r in scored if r["v1_final_verdict"] == "Direct")

    out["end_to_end_direct_support_rate"] = block("e2e_new", scored, scored)
    out["conditional_direct_support_rate_given_returned_text"] = block("cond_new", R_new, R_new)
    out["contradictory_rate_all"] = {
        "numerator": sum(1 for r in scored if r["final_verdict"] == "Contradictory"), "denominator": n,
        "unweighted": round(sum(1 for r in scored if r["final_verdict"] == "Contradictory") / n, 4),
    }
    out["verdict_distribution_new"] = dict(collections.Counter(r["final_verdict"] for r in scored))
    out["verdict_distribution_v1"] = dict(collections.Counter(r["v1_final_verdict"] for r in scored))
    out["v1_end_to_end_direct_support_rate"] = {
        "numerator": sum(1 for r in scored if r["v1_final_verdict"] == "Direct"), "denominator": n,
        "unweighted": round(sum(1 for r in scored if r["v1_final_verdict"] == "Direct") / n, 4),
        "cp_two_sided_95": M.cp_two_sided(sum(1 for r in scored if r["v1_final_verdict"] == "Direct"), n),
    }
    out["v1_conditional_direct_support_rate"] = {
        "numerator": sum(1 for r in scored if r["v1_final_verdict"] == "Direct"),
        "denominator": len(R_v1_text),
        "unweighted": round(sum(1 for r in scored if r["v1_final_verdict"] == "Direct") / len(R_v1_text), 4),
    }
    out["unit_level_change_v1_to_new"] = {
        "n_changed_verdict": sum(1 for r in scored if r["final_verdict"] != r["v1_final_verdict"]),
        "n_direct_new": sum(1 for r in scored if r["final_verdict"] == "Direct"),
        "n_direct_v1": sum(1 for r in scored if r["v1_final_verdict"] == "Direct"),
        "n_direct_gain": sum(1 for r in scored if r["final_verdict"] == "Direct" and r["v1_final_verdict"] != "Direct"),
        "n_direct_loss": sum(1 for r in scored if r["final_verdict"] != "Direct" and r["v1_final_verdict"] == "Direct"),
    }
    out["transition_matrix_v1_to_new"] = {}
    for r in scored:
        k = f'{r["v1_final_verdict"]} -> {r["final_verdict"]}'
        out["transition_matrix_v1_to_new"][k] = out["transition_matrix_v1_to_new"].get(k, 0) + 1
    out["agreement"] = {
        "raw_agreement_verdict": round(sum(1 for r in scored if r["verdict_A"] == r["verdict_B"]) / n, 4),
        "cohen_kappa_verdict": round(M.kappa([r["verdict_A"] for r in scored],
                                             [r["verdict_B"] for r in scored]), 4),
        "n_disagreements": dis,
        "adjudication_rate": round(dis / n, 4),
        "verdict_distribution_A": dict(collections.Counter(r["verdict_A"] for r in scored)),
        "verdict_distribution_B": dict(collections.Counter(r["verdict_B"] for r in scored)),
    }
    out["subsets"] = {
        "rank0_promoted": {"n": sum(1 for r in scored if r["r0_promoted"] == "1"),
                           "verdicts": dict(collections.Counter(r["final_verdict"] for r in scored
                                                                 if r["r0_promoted"] == "1"))},
        "rank_ge1_pmid_same": {"n": sum(1 for r in scored if r["pmid_same_as_v1"] == "1"),
                               "verdicts": dict(collections.Counter(r["final_verdict"] for r in scored
                                                                     if r["pmid_same_as_v1"] == "1"))},
        "rank_ge1_pmid_changed": {"n": sum(1 for r in scored if r["rank_old"] != "0" and r["pmid_same_as_v1"] == "0"),
                                  "verdicts": dict(collections.Counter(r["final_verdict"] for r in scored
                                                                        if r["rank_old"] != "0" and r["pmid_same_as_v1"] == "0"))},
    }
    (P2 / "DPANEL_METRICS.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("end_to_end_direct_support_rate",
                                          "conditional_direct_support_rate_given_returned_text")},
                     ensure_ascii=False, indent=1)[:2000])
    print("verdict dist new:", out["verdict_distribution_new"], "v1:", out["verdict_distribution_v1"])


if __name__ == "__main__":
    main()
