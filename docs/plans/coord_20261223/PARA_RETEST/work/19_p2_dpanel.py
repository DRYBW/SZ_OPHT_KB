#!/usr/bin/env python3
"""KB-PARA-RETEST step 19: P-2 (search_literature gene=) descriptive reading on the D-panel's 89
distinct claims (the 100 sampled units' claims). NOT part of the primary metrics (REVIEWER_LLM §4.1: P-2 is
a retrieval intervention, not a support rate); reported as a separate descriptive table.

Default arm baseline = v1.0 frozen frame_claims.tsv `n_mention` (the default query template, which
EVIDCH_FIX regression gates showed is byte-identical in the new version).
Gene arm = new search_literature(cell_type, tissue, top_k=5, dev_stage=..., gene=G).
Metric: number of returned top-5 snippets containing G (word boundary, case-insensitive), the same
definition as the v1.0 frame F-5.
"""
import csv
import json
import re
import sys
import time
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P2 = OUT / "part2_dpanel"
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
import eyekb_core as core  # noqa: E402


def main():
    units = list(csv.DictReader(open(V1 / "sample_100_units.tsv", encoding="utf-8"), delimiter="\t"))
    v1frame = {r["claim_id"]: r for r in csv.DictReader(open(V1 / "frame_claims.tsv", encoding="utf-8"),
                                                        delimiter="\t")}
    claims = {}
    for u in units:
        claims.setdefault(u["claim_id"], {"claim_id": u["claim_id"], "library": u["library"],
                                          "cell_type": u["cell_type"], "tissue": u["tissue"],
                                          "stage": u["stage"], "gene": u["gene"], "claim_text": u["claim_text"]})
    rows = []
    t0 = time.time()
    for i, (cid, c) in enumerate(sorted(claims.items()), 1):
        g = c["gene"]
        resp = core.search_literature(c["cell_type"], tissue=c["tissue"], top_k=5,
                                      dev_stage=(None if c["stage"] == "adult" else c["stage"]), gene=g)
        res = resp.get("results") or []
        pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(g) + r"(?![A-Za-z0-9])", flags=re.I)
        nm = sum(1 for r in res if pat.search(r.get("snippet") or ""))
        base = v1frame.get(cid, {})
        rows.append({**c, "default_n_mention_v1": base.get("n_mention", ""),
                     "default_availability_v1": base.get("availability", ""),
                     "gene_arm_n_returned": len(res), "gene_arm_n_mention": nm,
                     "gene_arm_availability": "adequate" if nm >= 2 else ("little" if nm == 1 else "none"),
                     "gene_arm_query": resp.get("query", ""), "gene_arm_retrieval_mode": resp.get("retrieval_mode"),
                     "gene_echo": resp.get("gene", "")})
        if i % 15 == 0:
            print(f"{i}/{len(claims)} elapsed {time.time()-t0:.0f}s", flush=True)
    cols = list(rows[0].keys())
    with open(P2 / "P2_GENE_ARM_D_PANEL.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})
    d0 = [int(r["default_n_mention_v1"] or 0) for r in rows]
    d1 = [int(r["gene_arm_n_mention"]) for r in rows]
    summ = {
        "panel": "D-panel distinct claims (n=%d of 100 units); DESCRIPTIVE only, not a primary metric" % len(rows),
        "default_arm_v1_frozen": {"claims_with_any_mention": sum(1 for x in d0 if x > 0),
                                  "mean_n_mention": round(sum(d0) / len(d0), 4),
                                  "adequate": sum(1 for r in rows if r["default_availability_v1"] == "adequate")},
        "gene_arm_new": {"claims_with_any_mention": sum(1 for x in d1 if x > 0),
                         "mean_n_mention": round(sum(d1) / len(d1), 4),
                         "adequate": sum(1 for r in rows if r["gene_arm_availability"] == "adequate"),
                         "echo_query": sum(1 for r in rows if r["gene_arm_query"]),
                         "retrieval_modes": sorted({str(r["gene_arm_retrieval_mode"]) for r in rows})},
    }
    (P2 / "P2_GENE_ARM_D_PANEL_SUMMARY.json").write_text(json.dumps(summ, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(summ, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
