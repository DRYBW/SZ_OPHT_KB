#!/usr/bin/env python3
"""KB-PARA-RETEST step 03 (Part 1 prep): pre-select the ceiling-diagnosis subset (n=25) from the 70
v1.0 units that returned paragraph text, stratified by tissue (1 per non-empty cell + remainder by
largest-remainder proportional, seed 20261223), and assemble the full-text candidate passages
(every chunk of the same PMID in v3.1_2026-12 whose text mentions the claim gene on a word
boundary). The currently returned paragraph is NOT used for selection or shown to the reviewer.

Writes:
  part1_ceiling/diag_subset_25.tsv      (reviewer-visible fields: anon_id, claim, params, pmid/journal/year)
  part1_ceiling/diag_subset_admin.tsv   (admin: unit_id, weight, v1.0 final verdict, returned snippet)
  part1_ceiling/ceiling_candidates.json (per-anon_id: n_chunks_total, n_gene_chunks, passages[])
"""
import collections
import csv
import json
import random
import re
from pathlib import Path

import pyarrow.dataset as ds

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P1 = OUT / "part1_ceiling"
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
DB = "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12/chunks.parquet"
SEED = 20261223
N = 25


def main():
    units = list(csv.DictReader(open(V1 / "sample_100_units.tsv", encoding="utf-8"), delimiter="\t"))
    scored = {r["unit_id"]: r for r in csv.DictReader(open(V1 / "scored_100.tsv", encoding="utf-8"),
                                                      delimiter="\t")}
    R = [u for u in units if (u["snippet"] or "").strip()]
    assert len(R) == 70, len(R)

    cells = collections.defaultdict(list)
    for u in R:
        cells[u["tissue"]].append(u)
    N_h = {k: len(v) for k, v in cells.items()}
    alloc = {k: 1 for k in cells}
    remaining = N - len(cells)
    tot = sum(N_h.values())
    raw = {k: remaining * N_h[k] / tot for k in cells}
    base = {k: int(raw[k]) for k in cells}
    for k in cells:
        alloc[k] += base[k]
    left = N - sum(alloc.values())
    if left > 0:
        for k in sorted(cells, key=lambda k: (-(raw[k] - base[k]), k))[:left]:
            alloc[k] += 1
    assert sum(alloc.values()) == N
    rng = random.Random(SEED)
    picked = []
    for k in sorted(cells):
        pl = sorted(cells[k], key=lambda u: u["unit_id"])
        picked += rng.sample(pl, alloc[k])
    picked.sort(key=lambda u: u["unit_id"])

    # candidates from the corpus
    pmids = sorted({u["pmid"] for u in picked})
    dataset = ds.dataset(DB, format="parquet")
    tbl = dataset.to_table(columns=["paper_id", "section", "text", "chunk_type", "row_idx"],
                           filter=ds.field("paper_id").isin(pmids))
    by_paper = collections.defaultdict(list)
    for pid, sec, txt, ctype, ridx in zip(tbl["paper_id"].to_pylist(), tbl["section"].to_pylist(),
                                          tbl["text"].to_pylist(), tbl["chunk_type"].to_pylist(),
                                          tbl["row_idx"].to_pylist()):
        by_paper[str(pid)].append({"section": sec or "", "text": txt or "", "chunk_type": ctype or "",
                                   "row_idx": ridx})

    vis_rows, admin_rows, cands = [], [], {}
    for i, u in enumerate(picked, 1):
        anon = f"C-{i:02d}"
        vis_rows.append({"anon_id": anon, "claim_text": u["claim_text"], "cell_type": u["cell_type"],
                         "gene": u["gene"], "tissue": u["tissue"], "stage": u["stage"],
                         "pmid": u["pmid"], "journal": u["journal"], "year": u["year"]})
        admin_rows.append({"anon_id": anon, "unit_id": u["unit_id"], "claim_id": u["claim_id"],
                           "tissue": u["tissue"], "gene": u["gene"], "cell_type": u["cell_type"],
                           "stage": u["stage"], "pmid": u["pmid"],
                           "weight_v1": u["weight"], "stratum_v1": u["stratum"],
                           "v1_final_verdict": scored[u["unit_id"]]["final_verdict"],
                           "v1_final_scope": scored[u["unit_id"]]["final_scope"],
                           "v1_locator": u["evidence_locator"], "v1_snippet": u["snippet"]})
        chunks = by_paper.get(str(u["pmid"]), [])
        pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(u["gene"]) + r"(?![A-Za-z0-9])", flags=re.I)
        hit = [c for c in chunks if pat.search(c["text"])]
        # deterministic order: paragraph chunks first (in row order), then table/abstract rows
        order = {"paragraph": 0, "abstract": 1, "table_row": 2}
        hit.sort(key=lambda c: (order.get(c["chunk_type"], 9), c["row_idx"] if c["row_idx"] is not None else 0))
        passages = [{"label": f"C{j+1}", "section": c["section"], "chunk_type": c["chunk_type"],
                     "text": c["text"].strip()} for j, c in enumerate(hit)]
        cands[anon] = {"unit_id": u["unit_id"], "pmid": u["pmid"], "gene": u["gene"],
                       "n_chunks_total": len(chunks), "n_gene_chunks": len(hit),
                       "passages": passages}

    def write_tsv(path, rows):
        cols = list(rows[0].keys())
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                               lineterminator="\n")
            w.writeheader()
            for r in rows:
                w.writerow({k: str(r.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    write_tsv(P1 / "diag_subset_25.tsv", vis_rows)
    write_tsv(P1 / "diag_subset_admin.tsv", admin_rows)
    (P1 / "ceiling_candidates.json").write_text(json.dumps(cands, ensure_ascii=False, indent=1) + "\n")
    print("subset", len(picked), "tissues", dict(collections.Counter(u["tissue"] for u in picked)))
    print("alloc", {k: alloc[k] for k in sorted(cells)})
    print("gene-chunk counts:", collections.Counter(min(v["n_gene_chunks"], 10) for v in cands.values()))
    print("zero gene chunks:", sum(1 for v in cands.values() if v["n_gene_chunks"] == 0))
    print("max chunks/paper:", max(v["n_chunks_total"] for v in cands.values()))


if __name__ == "__main__":
    main()
