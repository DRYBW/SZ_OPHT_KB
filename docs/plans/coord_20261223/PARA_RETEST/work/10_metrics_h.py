#!/usr/bin/env python3
"""KB-PARA-RETEST step 10: score H-panel (Part 3) — both arms, blinding map, locatability,
metrics per arm (unweighted CP two-sided + design-weighted bootstrap) and paired comparisons."""
import collections
import csv
import json
import sys
from pathlib import Path

import re

import pyarrow.dataset as ds

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
HP = OUT / "part3_hpanel"
DB = "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/chunks.parquet"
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
    paired = list(csv.DictReader(open(HP / "paired_units.tsv", encoding="utf-8"), delimiter="\t"))
    pmeta = {r["unit_id"]: r for r in paired}
    idmap = json.load(open(HP / "id_map_h.json"))
    A = load_last(HP / "reviewer_A_h.jsonl")
    B = load_last(HP / "reviewer_B_h.jsonl")
    AD = load_last(HP / "adjudication_h.jsonl")

    rows = []
    dis = 0
    for anon, m in idmap.items():
        uid, arm = m["unit_id"], m["arm"]
        p = pmeta[uid]
        a, b = A[anon]["parsed"], B[anon]["parsed"]
        disagree = (a["verdict"] != b["verdict"]) or (a.get("scope") != b.get("scope"))
        if disagree:
            dis += 1
            assert anon in AD, f"missing adjudication {anon}"
            fin, src = AD[anon]["parsed"], "adjudicated"
        else:
            fin, src = a, "agreed"
        snip = p[f"{arm}_snippet"]
        rows.append({
            "unit_id": uid, "anon_id": anon, "arm": arm, "claim_id": p["claim_id"], "rank": p["rank"],
            "gene": p["gene"], "cell_type": p["cell_type"], "tissue": p["tissue"], "stage": p["stage"],
            "rarity": p["rarity"], "availability": p["availability"], "stratum": p["stratum"],
            "N_h_pool": p["N_h_pool"], "n_h": p["n_h"], "weight": p["weight"],
            "has_paragraph": int(bool(snip.strip())), "snippet_len": len(snip.strip()),
            "pmid": p[f"{arm}_pmid"], "journal": p[f"{arm}_journal"], "year": p[f"{arm}_year"],
            "section": p[f"{arm}_section"], "snippet": snip,
            "verdict_A": a["verdict"], "scope_A": a.get("scope"),
            "verdict_B": b["verdict"], "scope_B": b.get("scope"),
            "final_verdict": fin["verdict"], "final_scope": fin.get("scope"), "final_source": src,
            "claim_text": p["claim_text"],
        })

    # locatability (both arms' returned paragraphs against corpus v3.1, same rule as v1.0 05_locatability)
    pmids = sorted({r["pmid"] for r in rows if r["has_paragraph"] == 1 and r["pmid"]})
    dataset = ds.dataset(DB, format="parquet")
    tbl = dataset.to_table(columns=["paper_id", "section", "text"],
                           filter=ds.field("paper_id").isin(pmids))
    by_paper = collections.defaultdict(list)
    for pid, sec, txt in zip(tbl["paper_id"].to_pylist(), tbl["section"].to_pylist(),
                             tbl["text"].to_pylist()):
        by_paper[str(pid)].append(txt or "")
    def _norm(x):
        return re.sub(r"\s+", " ", x or "").strip()

    loc = {}
    for r in rows:
        if r["has_paragraph"] != 1:
            loc[r["anon_id"]] = {"locatable": None, "reason": "no paragraph returned"}
            continue
        snip = r["snippet"].strip()
        chunks = by_paper.get(str(r["pmid"]), [])
        raw_hit = any(snip[:120] in t for t in chunks)
        # P-1 documented whitespace folding (single spaces) -> compare whitespace-normalised text
        nh = _norm(snip)[:120]
        norm_hit = any(nh and nh in _norm(t) for t in chunks)
        loc[r["anon_id"]] = {"locatable": bool(chunks) and (norm_hit or raw_hit),
                             "raw_hit": bool(raw_hit), "norm_hit": bool(norm_hit),
                             "pmid_in_library": bool(chunks), "n_chunks_paper": len(chunks)}
    for r in rows:
        r["locatable"] = loc[r["anon_id"]].get("locatable")
    (HP / "locatability_h.json").write_text(json.dumps(loc, ensure_ascii=False, indent=0) + "\n")

    cols = [k for k in rows[0].keys() if k != "snippet"]
    with open(HP / "scored_h.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    def arm_metrics(rows_arm, arm):
        n = len(rows_arm)
        assert n == 100, n
        R = [r for r in rows_arm if r["has_paragraph"] == 1]
        out = {"arm": arm, "n": n, "n_returned_text": len(R)}
        out["text_return_rate"] = {
            "numerator": len(R), "denominator": n, "unweighted": round(len(R) / n, 4),
            "cp_two_sided_95": M.cp_two_sided(len(R), n),
            "weighted": round(M.wratio(rows_arm, lambda r: r["has_paragraph"] == 1), 4),
            "weighted_boot": M.strat_bootstrap(rows_arm, lambda r: r["has_paragraph"] == 1),
        }
        loc_ok = [r for r in R if r["locatable"] is True]
        out["locatability_detail_raw_vs_norm"] = {
            "n": len(R), "raw_hit": sum(1 for r in R if loc[r["anon_id"]].get("raw_hit")),
            "norm_hit": sum(1 for r in R if loc[r["anon_id"]].get("norm_hit")),
            "rule": "snippet head (120 chars) found in a chunk of the same PMID in v3.1_2026-12; primary = whitespace-normalised (P-1 folds whitespace to single spaces), raw as secondary"}
        out["locatability_rate_given_text"] = {
            "numerator": len(loc_ok), "denominator": len(R),
            "unweighted": round(len(loc_ok) / len(R), 4) if R else None,
            "cp_two_sided_95": M.cp_two_sided(len(loc_ok), len(R)) if R else None,
            "weighted": round(M.wratio(R, lambda r: r["locatable"] is True), 4) if R else None,
            "weighted_boot": M.strat_bootstrap(R, lambda r: r["locatable"] is True) if R else None,
        }
        k_dir_R = sum(1 for r in R if r["final_verdict"] == "Direct")
        out["conditional_direct_support_rate_given_text"] = {
            "numerator": k_dir_R, "denominator": len(R),
            "unweighted": round(k_dir_R / len(R), 4) if R else None,
            "cp_two_sided_95": M.cp_two_sided(k_dir_R, len(R)) if R else None,
            "weighted": round(M.wratio(R, lambda r: r["final_verdict"] == "Direct"), 4) if R else None,
            "weighted_boot": M.strat_bootstrap(R, lambda r: r["final_verdict"] == "Direct") if R else None,
        }
        k_dir = sum(1 for r in rows_arm if r["final_verdict"] == "Direct")
        out["end_to_end_direct_support_rate"] = {
            "numerator": k_dir, "denominator": n, "unweighted": round(k_dir / n, 4),
            "cp_two_sided_95": M.cp_two_sided(k_dir, n),
            "cp_upper_one_sided_95": M.cp_upper_one_sided(k_dir, n),
            "weighted": round(M.wratio(rows_arm, lambda r: r["final_verdict"] == "Direct"), 4),
            "weighted_boot": M.strat_bootstrap(rows_arm, lambda r: r["final_verdict"] == "Direct"),
        }
        k_con = sum(1 for r in rows_arm if r["final_verdict"] == "Contradictory")
        out["contradictory_rate_all"] = {
            "numerator": k_con, "denominator": n, "unweighted": round(k_con / n, 4),
            "cp_two_sided_95": M.cp_two_sided(k_con, n),
            "weighted": round(M.wratio(rows_arm, lambda r: r["final_verdict"] == "Contradictory"), 4),
        }
        out["contradictory_rate_given_text"] = {
            "numerator": k_con, "denominator": len(R),
            "unweighted": round(k_con / len(R), 4) if R else None,
        }
        out["verdict_distribution"] = {v: sum(1 for r in rows_arm if r["final_verdict"] == v) for v in M.VERDICTS}
        out["verdict_distribution_weighted"] = {
            v: round(M.wratio(rows_arm, lambda r, vv=v: r["final_verdict"] == vv), 4) for v in M.VERDICTS}
        out["scope_distribution"] = dict(collections.Counter(str(r["final_scope"]) for r in rows_arm))
        out["agreement"] = {
            "raw_agreement_verdict": round(sum(1 for r in rows_arm if r["verdict_A"] == r["verdict_B"]) / n, 4),
            "cohen_kappa_verdict": round(M.kappa([r["verdict_A"] for r in rows_arm],
                                                 [r["verdict_B"] for r in rows_arm]), 4),
            "adjudicated": sum(1 for r in rows_arm if r["final_source"] == "adjudicated"),
            "adjudication_rate": round(sum(1 for r in rows_arm if r["final_source"] == "adjudicated") / n, 4),
        }
        out["with_at_least_partial"] = {
            "numerator": sum(1 for r in rows_arm if r["final_verdict"] in ("Direct", "Partial")),
            "denominator": n,
            "unweighted": round(sum(1 for r in rows_arm if r["final_verdict"] in ("Direct", "Partial")) / n, 4),
        }
        return out

    new = [r for r in rows if r["arm"] == "new"]
    old = [r for r in rows if r["arm"] == "old"]
    res = {"panel": "H-panel (independent re-test sample, n=100 units, paired OLD vs NEW arms)",
           "sampling": json.load(open(HP / "sample_100_allocation_h.json")),
           "pre_mechanical": json.load(open(HP / "H_PRE_MECH.json")),
           "new": arm_metrics(new, "new"), "old": arm_metrics(old, "old")}

    # paired comparison (unit level)
    oldv = {r["unit_id"]: r for r in old}
    bw = {"new_direct_old_not": 0, "both_direct": 0, "old_direct_new_not": 0, "both_not_direct": 0}
    bp = {"new_pos_old_neg": 0, "new_neg_old_pos": 0, "both_pos": 0, "both_neg": 0}
    trans = {}
    for r in new:
        o = oldv[r["unit_id"]]
        dn, do = r["final_verdict"] == "Direct", o["final_verdict"] == "Direct"
        if dn and not do:
            bw["new_direct_old_not"] += 1
        elif dn and do:
            bw["both_direct"] += 1
        elif do and not dn:
            bw["old_direct_new_not"] += 1
        else:
            bw["both_not_direct"] += 1
        pn = r["final_verdict"] in ("Direct", "Partial")
        po = o["final_verdict"] in ("Direct", "Partial")
        if pn and not po:
            bp["new_pos_old_neg"] += 1
        elif po and not pn:
            bp["new_neg_old_pos"] += 1
        elif pn and po:
            bp["both_pos"] += 1
        else:
            bp["both_neg"] += 1
        k = f'{o["final_verdict"]} -> {r["final_verdict"]}'
        trans[k] = trans.get(k, 0) + 1
    res["paired_direct"] = bw
    res["paired_direct_mcnemar_exact_p"] = M.mcnemar_exact(bw["new_direct_old_not"], bw["old_direct_new_not"])
    res["paired_at_least_partial"] = bp
    res["paired_at_least_partial_mcnemar_exact_p"] = M.mcnemar_exact(bp["new_pos_old_neg"], bp["new_neg_old_pos"])
    res["transition_old_to_new"] = trans
    res["snippet_identity"] = {
        "same_snippet_units": sum(1 for r in new if pmeta[r["unit_id"]]["same_snippet"] == "1"),
        "same_pmid_units": sum(1 for r in new if pmeta[r["unit_id"]]["same_pmid"] == "1"),
    }
    (HP / "HPANEL_METRICS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    for arm in ("new", "old"):
        m = res[arm]
        print(arm, "text", m["text_return_rate"]["unweighted"], "e2e_direct", m["end_to_end_direct_support_rate"],
              "cond_direct", m["conditional_direct_support_rate_given_text"])
    print("paired direct", bw, "p", res["paired_direct_mcnemar_exact_p"])
    print("paired any partial", bp, "p", res["paired_at_least_partial_mcnemar_exact_p"])


if __name__ == "__main__":
    main()
