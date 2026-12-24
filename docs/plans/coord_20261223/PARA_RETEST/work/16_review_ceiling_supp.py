#!/usr/bin/env python3
"""KB-PARA-RETEST step 16: supplementary full-text ceiling review of the remaining 45 units
(calibration + sensitivity only). Same prompts as Part 1."""
import csv
import json
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
S1 = OUT / "part1_ceiling_supp"
sys.path.insert(0, str(OUT / "work"))
import reviewlib as RL  # noqa: E402


def build_passages(passages):
    return "\n\n".join(f"{p['label']} [section: {p.get('section') or '(no section)'}]\n{p['text'].strip()}"
                       for p in passages)


def main():
    subset = list(csv.DictReader(open(S1 / "diag_subset_rest45.tsv", encoding="utf-8"), delimiter="\t"))
    cands = json.load(open(S1 / "ceiling_candidates_rest45.json"))
    tpl = open(OUT / "PROMPT_CEILING_v1.0.txt", encoding="utf-8").read()
    tpl_adj = open(OUT / "PROMPT_CEILING_ADJUDICATE_v1.0.txt", encoding="utf-8").read()
    items, structural = [], []
    for row in subset:
        a = row["anon_id"]
        c = cands[a]
        if c["n_gene_chunks"] == 0:
            structural.append({"anon_id": a, "reason": "gene_not_mentioned_in_any_chunk",
                               "n_chunks_total": c["n_chunks_total"]})
            continue
        items.append({**row, "passages": build_passages(c["passages"]), "n_passages": len(c["passages"])})
    print("reviewable", len(items), "structural", len(structural), flush=True)

    def pb_review(it):
        return (tpl.replace("{claim_text}", it["claim_text"]).replace("{cell_type}", it["cell_type"])
                .replace("{gene}", it["gene"]).replace("{tissue}", it["tissue"])
                .replace("{stage}", it["stage"]).replace("{pmid}", it["pmid"])
                .replace("{journal}", it["journal"] or "-").replace("{year}", it["year"] or "-")
                .replace("{passages}", it["passages"]))

    def pb_adj(it, a, b):
        return (tpl_adj.replace("{claim_text}", it["claim_text"]).replace("{cell_type}", it["cell_type"])
                .replace("{gene}", it["gene"]).replace("{tissue}", it["tissue"])
                .replace("{stage}", it["stage"]).replace("{pmid}", it["pmid"])
                .replace("{journal}", it["journal"] or "-").replace("{year}", it["year"] or "-")
                .replace("{passages}", it["passages"])
                .replace("{a_verdict}", a.get("verdict", "?")).replace("{a_reason}", a.get("reason", "-"))
                .replace("{a_any_direct}", str(a.get("any_direct", "?")))
                .replace("{b_verdict}", b.get("verdict", "?")).replace("{b_reason}", b.get("reason", "-"))
                .replace("{b_any_direct}", str(b.get("any_direct", "?"))))

    A, B = RL.run_review(items, S1 / "reviewer_A_ceil_supp.jsonl", S1 / "reviewer_B_ceil_supp.jsonl",
                         pb_review, workers_a=4, workers_b=4)
    AD = RL.run_adjudication(items, A, B, S1 / "adjudication_ceil_supp.jsonl", pb_adj)
    (S1 / "ceiling_structural_rest45.json").write_text(json.dumps(structural, ensure_ascii=False, indent=1) + "\n")
    print("supp ceiling done. A", len(A), "B", len(B), "AD", len(AD))


if __name__ == "__main__":
    main()
