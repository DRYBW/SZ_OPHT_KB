#!/usr/bin/env python3
"""p1_chunk_verbatim.py — P-1 acceptance: every backfilled `chunk` is the corpus' own text.

For each citation that carries a locator, look up the chunk (paper_id, chunk_type, ordinal) in the
build corpus and compare the stored `chunk` with the corpus text, whitespace-normalised and cut to
200 characters. Reports exact matches / mismatches per corpus (build corpus v2.4.2 and the live
default v3.1).
"""
import json
import re
import sys
from pathlib import Path

REG = Path("/home/ubuntu/EYEKB_REPO/kb/link_registry/LINK_REGISTRY_v2.jsonl")
OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX")
CORPORA = {
    "v2.4.2_build": "/mnt/D/OcularKB/ocularkb/rag/literature_db/v2.4.2_2026-09",
    "v3.1_live_default": "/mnt/D/OcularKB/ocularkb/rag/literature_db/v3.1_2026-12",
}


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def chunk_index(pmids, corpus):
    import pyarrow.parquet as pq
    out = {}
    ordn = {}
    for batch in pq.ParquetFile(Path(corpus) / "chunks.parquet").iter_batches(
            batch_size=8000, columns=["paper_id", "chunk_type", "text"]):
        pids = batch.column("paper_id").to_pylist()
        cts = batch.column("chunk_type").to_pylist()
        txts = batch.column("text").to_pylist()
        for pid, ct, txt in zip(pids, cts, txts):
            k = ordn.get(pid, 0) + 1
            ordn[pid] = k
            if pid in pmids:
                out.setdefault(pid, {})[k] = (ct, txt or "")
    return out


def main():
    rows = [json.loads(l) for l in REG.read_text(encoding="utf-8").splitlines() if l.strip()]
    cites = [(r.get("entry_id"), c) for r in rows for c in (r.get("citations") or [])
             if c.get("evidence_locator")]
    # the backfilled ones are the gene-index route (evidence_source starts with "gene index");
    # the corpus-search route keeps the retrieval hit's own snippet, whose locator comes from the
    # gene index at a different chunk (pre-existing shape, unchanged by this card)
    n_gene_index = sum(1 for _e, c in cites if str(c.get("evidence_source", "")).startswith("gene index"))
    n_corpus_search = len(cites) - n_gene_index
    pmids = {str(c.get("pmid")) for _e, c in cites}
    rep = {"citations_with_locator": len(cites), "gene_index_route": n_gene_index,
           "corpus_search_route": n_corpus_search}
    for tag, corpus in CORPORA.items():
        idx = chunk_index(pmids, corpus)
        exact = mismatch = missing = 0
        samples = []
        gi_exact = gi_mis = 0
        for eid, c in cites:
            gi = str(c.get("evidence_source", "")).startswith("gene index")
            ct = c.get("evidence_chunk_type")
            k = c.get("evidence_chunk_ordinal")
            got = (idx.get(str(c.get("pmid"))) or {}).get(k)
            if not got or got[0] != ct:
                missing += 1
                continue
            want = norm(got[1])[:200]
            if (c.get("chunk") or "") == want:
                exact += 1
                gi_exact += int(gi)
            else:
                mismatch += 1
                gi_mis += int(gi)
                if len(samples) < 5 and not gi:
                    samples.append({"entry": eid, "pmid": c.get("pmid"),
                                    "stored_head": (c.get("chunk") or "")[:60],
                                    "corpus_head": want[:60]})
        rep[tag] = {"exact": exact, "mismatch": mismatch, "missing": missing,
                    "gene_index_exact": gi_exact, "gene_index_mismatch": gi_mis,
                    "corpus_search_exact": exact - gi_exact,
                    "corpus_search_mismatch": mismatch - gi_mis, "samples": samples}
        print(tag, "total", exact, mismatch, missing, "| gene_index", gi_exact, gi_mis,
              "| corpus_search", exact - gi_exact, mismatch - gi_mis)
    (OUT / "post/P1_CHUNK_VERBATIM.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
