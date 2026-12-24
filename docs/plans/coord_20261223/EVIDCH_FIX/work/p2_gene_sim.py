#!/usr/bin/env python3
"""p2_gene_sim.py — exercise the landed `gene` parameter over the 406 frozen R4 claims (card
t_05e9bfb0, P-2) and compare it against the offline simulation (GAP2_QUERY_SIM.tsv arm B1).

What is being checked:
  * the query the service builds when `gene` is given equals the simulated B1 template;
  * the response echoes `query` (containing the gene) and `gene`, and retrieval_mode stays dense_bge;
  * the 406-claim table (mentions-gene 13 -> 69; top-1 kept 396/406; 5-all-lost 0) is reproduced by
    the SHIPPED code path, not by a hand-written query string.

Writes post/P2_GENE_SIM.tsv + post/P2_GENE_SUMMARY.json.
"""
import csv
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX")
R4 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
SIM = Path("/mnt/D/EyeKB/plans/coord_20261221/evidence_channel_gap_20261221/GAP2_QUERY_SIM.tsv")
LIVE_DB = "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12"

sys.path.insert(0, str(REPO / "mcp_server"))
import eyekb_core as core   # noqa: E402

RX = {}


def gre(g):
    r = RX.get(g)
    if r is None:
        r = re.compile(r"(?<![A-Za-z0-9])" + re.escape(g) + r"(?![A-Za-z0-9])", flags=re.I)
        RX[g] = r
    return r


def mention_count(snips, g):
    return sum(1 for s in snips if gre(g).search(s or ""))


def main():
    claims = list(csv.DictReader((R4 / "frame_claims.tsv").open(encoding="utf-8"), delimiter="\t"))
    sim = {}
    with SIM.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            sim[r["claim_id"]] = r
    rows = []
    t0 = time.time()
    for i, c in enumerate(claims, 1):
        cid, lib, ct, T, S, g = (c["claim_id"], c["library"], c["cell_type"],
                                 c["tissue"], c["stage"], c["gene"])
        resp = core.search_literature(ct, tissue=T, top_k=5, gene=g, db=LIVE_DB,
                                      dev_stage=(None if S == "adult" else S))
        res = resp.get("results") or []
        pm = [str(h.get("pmid")) for h in res]
        sn = [h.get("snippet") or "" for h in res]
        s = sim.get(cid, {})
        b1_pm = [x for x in (s.get("b1_pmids") or "").split(";") if x]
        a_pm = [x for x in (s.get("a_pmids") or "").split(";") if x]
        rows.append({
            "claim_id": cid, "library": lib, "cell_type": ct, "tissue": T, "stage": S, "gene": g,
            "query_echo": resp.get("query"), "gene_echo": resp.get("gene"),
            "query_equals_sim_b1": int(resp.get("query") == s.get("query_b1")),
            "retrieval_mode": resp.get("retrieval_mode"),
            "n_returned": len(res), "n_mention": mention_count(sn, g),
            "a_mention": int((s.get("a_n_mention") or "0").isdigit() and int(s["a_n_mention"]) > 0),
            "a_n_mention": s.get("a_n_mention"),
            "pmids": ";".join(pm),
            "pmids_equal_sim_b1": int(pm == b1_pm),
            "top1_retained": int(bool(a_pm) and a_pm[0] in set(pm)),
            "any_retained": int(any(p in set(pm) for p in a_pm)),
            "n_overlap": sum(1 for p in a_pm if p in set(pm)),
            "overlap_frac": round(sum(1 for p in a_pm if p in set(pm)) / len(a_pm), 3) if a_pm else "",
        })
        if i % 40 == 0 or i == len(claims):
            print(f"[{i}/{len(claims)}] {time.time()-t0:.0f}s", flush=True)

    cols = list(rows[0])
    with (OUT / "post/P2_GENE_SIM.tsv").open("w", encoding="utf-8") as fh:
        fh.write("\t".join(cols) + "\n")
        for r in rows:
            fh.write("\t".join(str(r[k]) for k in cols) + "\n")

    n = len(rows)
    summary = {
        "n_claims": n,
        "mentions_gene_default_A": sum(1 for r in rows if r["a_mention"]),
        "mentions_gene_gene_param": sum(1 for r in rows if r["n_mention"] >= 1),
        "adequate_ge2": sum(1 for r in rows if r["n_mention"] >= 2),
        "mean_returned": round(sum(r["n_returned"] for r in rows) / n, 3),
        "top1_retained": sum(r["top1_retained"] for r in rows),
        "any_retained": sum(r["any_retained"] for r in rows),
        "zero_overlap": sum(1 for r in rows if r["n_overlap"] == 0),
        "mean_overlap_frac": round(sum(float(r["overlap_frac"] or 0) for r in rows) / n, 3),
        "retrieval_mode": dict(Counter(r["retrieval_mode"] for r in rows)),
        "query_equals_sim_b1": sum(r["query_equals_sim_b1"] for r in rows),
        "pmids_equal_sim_b1": sum(r["pmids_equal_sim_b1"] for r in rows),
        "gene_echo_present": sum(1 for r in rows if r["gene_echo"]),
        "by_library": {},
    }
    for lib in sorted({r["library"] for r in rows}):
        sub = [r for r in rows if r["library"] == lib]
        summary["by_library"][lib] = {
            "n": len(sub),
            "a_mentions": sum(1 for r in sub if r["a_mention"]),
            "b_mentions": sum(1 for r in sub if r["n_mention"] >= 1),
            "top1_retained": sum(r["top1_retained"] for r in sub),
            "zero_overlap": sum(1 for r in sub if r["n_overlap"] == 0),
        }
    (OUT / "post/P2_GENE_SUMMARY.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "by_library"}, ensure_ascii=False))
    print(json.dumps(summary["by_library"], ensure_ascii=False))


if __name__ == "__main__":
    main()
