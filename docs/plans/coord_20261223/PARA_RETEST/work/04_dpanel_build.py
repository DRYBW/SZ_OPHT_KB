#!/usr/bin/env python3
"""KB-PARA-RETEST step 04 (Part 2,D-panel): replay the 100 v1.0 sampled units on the NEW release
(repo edd9582 / live), rank-preserving.

Rule (PROTOCOL §2):
  - for a unit with v1.0 rank r>=1: take the NEW explain_annotation's r-th returned citation
    (entry matched by library, rule F-3); if the new list has < r items -> no citation.
  - for a unit with v1.0 rank 0 (no citation returned then): if the NEW response returns >=1
    citation, take the 1st as the returned paragraph and flag rank_old=0 -> rank_new=1.
Writes part2_dpanel/dpanel_units_new.tsv (+ mechanical counts D_PRE_MECH.json).
"""
import collections
import csv
import json
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P2 = OUT / "part2_dpanel"
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
import eyekb_core as core  # noqa: E402


def pick_entry(resp, lib):
    ent = None
    if resp.get("found"):
        for e in resp.get("entries", []):
            if e.get("library") == lib:
                ent = e
                break
        if ent is None and len(resp.get("entries", [])) == 1:
            ent = resp["entries"][0]
    return ent


def main():
    units = list(csv.DictReader(open(V1 / "sample_100_units.tsv", encoding="utf-8"), delimiter="\t"))
    scored = {r["unit_id"]: r for r in csv.DictReader(open(V1 / "scored_100.tsv", encoding="utf-8"),
                                                      delimiter="\t")}
    keys = sorted({(u["library"], u["cell_type"], u["tissue"], u["stage"]) for u in units})
    resp_cache = {}
    for lib, ct, T, S in keys:
        resp = core.explain_annotation(ct, tissue=T, top_k=5)
        resp_cache[(lib, ct, T, S)] = (resp, pick_entry(resp, lib))

    rows = []
    for u in units:
        lib, ct, T, S = u["library"], u["cell_type"], u["tissue"], u["stage"]
        resp, ent = resp_cache[(lib, ct, T, S)]
        cites = (ent or {}).get("citations", [])
        r_old = int(u["rank"])
        p = None
        if r_old >= 1:
            p = cites[r_old - 1] if r_old <= len(cites) else None
        else:
            p = cites[0] if cites else None
        new_rank_used = (r_old if r_old >= 1 else 1) if p is not None else 0
        snip = ((p or {}).get("snippet") or "").replace("\t", " ").replace("\n", " ")
        rows.append({
            "unit_id": u["unit_id"], "claim_id": u["claim_id"], "rank_old": r_old,
            "rank_new_used": new_rank_used, "r0_promoted": int(r_old == 0 and p is not None),
            "gene": u["gene"], "cell_type": ct, "tissue": T, "stage": S, "library": lib,
            "rarity": u["rarity"], "availability_v1": u["availability"], "stratum_v1": u["stratum"],
            "weight_v1": u["weight"], "claim_text": u["claim_text"],
            "found_new": int(bool(resp.get("found"))), "n_matches_new": resp.get("n_matches", ""),
            "n_citations_new": len(cites), "n_citations_v1": u["n_citations_entry"],
            "has_citation_new": int(p is not None), "has_paragraph_new": int(bool(snip.strip())),
            "snippet_len_new": len(snip), "pmid_new": (p or {}).get("pmid", "") or "",
            "journal_new": (p or {}).get("journal", "") or "", "year_new": (p or {}).get("year", "") or "",
            "section_new": (p or {}).get("evidence_locator", "") or "" if p else "",
            "snippet_new": snip,
            "pmid_v1": u["pmid"], "pmid_same_as_v1": int(bool(p) and str((p or {}).get("pmid", "")) == str(u["pmid"])),
            "v1_final_verdict": scored[u["unit_id"]]["final_verdict"],
            "v1_final_scope": scored[u["unit_id"]]["final_scope"],
            "v1_snippet": u["snippet"],
        })

    cols = list(rows[0].keys())
    with open(P2 / "dpanel_units_new.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    mech = {
        "n_units": len(rows),
        "n_v1_found_and_citations": sum(1 for r in rows if r["rank_old"] != 0),
        "n_v1_rank0": sum(1 for r in rows if r["rank_old"] == 0),
        "n_new_found": sum(r["found_new"] for r in rows),
        "n_new_has_citation": sum(r["has_citation_new"] for r in rows),
        "n_new_has_paragraph": sum(r["has_paragraph_new"] for r in rows),
        "n_new_empty_paragraph": sum(r["has_citation_new"] and not r["has_paragraph_new"] for r in rows),
        "n_pmid_same_as_v1": sum(r["pmid_same_as_v1"] for r in rows if r["rank_old"] != 0),
        "n_rank_ge1_total": sum(1 for r in rows if r["rank_old"] != 0),
        "n_r0_promoted": sum(r["r0_promoted"] for r in rows),
        "n_new_citations_lt_rank": sum(1 for r in rows if r["rank_old"] != 0 and not r["has_citation_new"]),
        "empty_rate_new_among_citation": round(
            sum(1 for r in rows if r["has_citation_new"] and not r["has_paragraph_new"]) /
            max(1, sum(r["has_citation_new"] for r in rows)), 4),
        "v1_empty_rate_among_citation": round(
            sum(1 for r in rows if r["rank_old"] != 0 and not (r["v1_snippet"] or "").strip()) / 92, 4),
    }
    (P2 / "D_PRE_MECH.json").write_text(json.dumps(mech, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(mech, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
