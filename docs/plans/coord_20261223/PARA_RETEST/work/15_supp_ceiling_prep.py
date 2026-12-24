#!/usr/bin/env python3
"""KB-PARA-RETEST supplementary (calibration + sensitivity only, NOT the pre-registered primary):
extend the Part-1 full-text ceiling scan to the remaining 45 of the 70 v1.0 returned-paragraph units.

Purpose: (a) more positive Direct calibration samples for the PI pack (REVIEWER_LLM §4.3 third point),
(b) sensitivity of the ceiling estimate to subset size. The pre-registered Part 1 estimate remains
the n=25 stratified subset; this supplementary scan is labelled as such everywhere.
Writes part1_ceiling_supp/ (subset, candidates, structural list).
"""
import collections
import csv
import json
import re
from pathlib import Path

import pyarrow.dataset as ds

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
S1 = OUT / "part1_ceiling_supp"
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
DB = "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/chunks.parquet"


def main():
    S1.mkdir(exist_ok=True)
    units = list(csv.DictReader(open(V1 / "sample_100_units.tsv", encoding="utf-8"), delimiter="\t"))
    scored = {r["unit_id"]: r for r in csv.DictReader(open(V1 / "scored_100.tsv", encoding="utf-8"),
                                                      delimiter="\t")}
    R = [u for u in units if (u["snippet"] or "").strip()]
    picked = [r["anon_id"] for r in csv.DictReader(open(OUT / "part1_ceiling/diag_subset_25.tsv",
                                                        encoding="utf-8"), delimiter="\t")]
    admin = {r["anon_id"]: r["unit_id"] for r in csv.DictReader(
        open(OUT / "part1_ceiling/diag_subset_admin.tsv", encoding="utf-8"), delimiter="\t")}
    used = {admin[a] for a in picked}
    rest = sorted([u for u in R if u["unit_id"] not in used], key=lambda x: x["unit_id"])
    print("remaining", len(rest), flush=True)

    pmids = sorted({u["pmid"] for u in rest})
    dataset = ds.dataset(DB, format="parquet")
    tbl = dataset.to_table(columns=["paper_id", "section", "text", "chunk_type", "row_idx"],
                           filter=ds.field("paper_id").isin(pmids))
    by_paper = collections.defaultdict(list)
    for pid, sec, txt, ctype, ridx in zip(tbl["paper_id"].to_pylist(), tbl["section"].to_pylist(),
                                          tbl["text"].to_pylist(), tbl["chunk_type"].to_pylist(),
                                          tbl["row_idx"].to_pylist()):
        by_paper[str(pid)].append({"section": sec or "", "text": txt or "", "chunk_type": ctype or "",
                                   "row_idx": ridx})

    vis, adm, cands = [], [], {}
    for i, u in enumerate(rest, 1):
        anon = f"CS-{i:02d}"
        vis.append({"anon_id": anon, "claim_text": u["claim_text"], "cell_type": u["cell_type"],
                    "gene": u["gene"], "tissue": u["tissue"], "stage": u["stage"], "pmid": u["pmid"],
                    "journal": u["journal"], "year": u["year"]})
        adm.append({"anon_id": anon, "unit_id": u["unit_id"], "claim_id": u["claim_id"],
                    "tissue": u["tissue"], "gene": u["gene"], "cell_type": u["cell_type"],
                    "stage": u["stage"], "pmid": u["pmid"], "weight_v1": u["weight"],
                    "stratum_v1": u["stratum"], "v1_final_verdict": scored[u["unit_id"]]["final_verdict"],
                    "v1_final_scope": scored[u["unit_id"]]["final_scope"]})
        chunks = by_paper.get(str(u["pmid"]), [])
        pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(u["gene"]) + r"(?![A-Za-z0-9])", flags=re.I)
        hit = [c for c in chunks if pat.search(c["text"])]
        order = {"paragraph": 0, "abstract": 1, "table_row": 2}
        hit.sort(key=lambda c: (order.get(c["chunk_type"], 9), c["row_idx"] if c["row_idx"] is not None else 0))
        cands[anon] = {"unit_id": u["unit_id"], "pmid": u["pmid"], "gene": u["gene"],
                       "n_chunks_total": len(chunks), "n_gene_chunks": len(hit),
                       "passages": [{"label": f"C{j+1}", "section": c["section"],
                                     "chunk_type": c["chunk_type"], "text": c["text"].strip()}
                                    for j, c in enumerate(hit)]}

    def write_tsv(path, rows):
        cols = list(rows[0].keys())
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                               lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    write_tsv(S1 / "diag_subset_rest45.tsv", vis)
    write_tsv(S1 / "diag_subset_rest45_admin.tsv", adm)
    (S1 / "ceiling_candidates_rest45.json").write_text(json.dumps(cands, ensure_ascii=False, indent=1) + "\n")
    with open(S1 / "diag_subset_rest45.jsonl", "w", encoding="utf-8") as f:
        for r in vis:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("gene chunks:", collections.Counter(min(v["n_gene_chunks"], 10) for v in cands.values()))
    print("reviewable:", sum(1 for v in cands.values() if v["n_gene_chunks"] > 0))


if __name__ == "__main__":
    main()
