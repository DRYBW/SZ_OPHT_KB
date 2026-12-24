#!/usr/bin/env python3
"""KB-PARA-RETEST step 06: dual blind review (A=deepseek-v4.1-flash, B=qwen3.8-flash) with frozen
PROMPT_REVIEW_v1.0.txt / PROMPT_ADJUDICATE_v1.0.txt, for D-panel (part2) and H-panel (part3).

Usage: 06_review_main.py d|h
"""
import csv
import json
import random
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
V1 = Path("/mnt/D/EyeKB/plans/coord_20261221/PARA_EVIDENCE_AUDIT_M1_20261221")
sys.path.insert(0, str(OUT / "work"))
import reviewlib as RL  # noqa: E402

SEED = 20261223


def load_d_items():
    P2 = OUT / "part2_dpanel"
    return [json.loads(l) for l in open(P2 / "review_items_d.jsonl", encoding="utf-8")]


def load_h_items():
    HP = OUT / "part3_hpanel"
    return [json.loads(l) for l in open(HP / "review_items_h.jsonl", encoding="utf-8")]


def main(which):
    tpl_review = open(V1 / "PROMPT_REVIEW_v1.0.txt", encoding="utf-8").read()
    tpl_adj = open(V1 / "PROMPT_ADJUDICATE_v1.0.txt", encoding="utf-8").read()

    def pb_review(it):
        return RL.prompt_for_item(it, tpl_review)

    def pb_adj(it, a, b):
        snip = (it.get("snippet") or "").strip() or "[NO PARAGRAPH WAS RETURNED BY THE SYSTEM FOR THIS CLAIM]"
        pmid = it.get("pmid") if snip and not snip.startswith("[NO") else "-"
        journal = it.get("journal") if pmid != "-" else "-"
        year = it.get("year") if pmid != "-" else "-"
        sec = it.get("section") if pmid != "-" else "-"
        return (tpl_adj.replace("{claim_text}", it["claim_text"])
                .replace("{cell_type}", it["cell_type"]).replace("{gene}", it["gene"])
                .replace("{tissue}", it["tissue"]).replace("{stage}", it["stage"])
                .replace("{pmid}", str(pmid)).replace("{journal}", str(journal))
                .replace("{year}", str(year)).replace("{section}", str(sec))
                .replace("{snippet}", snip)
                .replace("{a_verdict}", a.get("verdict", "?")).replace("{a_reason}", a.get("reason", "-"))
                .replace("{b_verdict}", b.get("verdict", "?")).replace("{b_reason}", b.get("reason", "-")))

    if which == "d":
        d = OUT / "part2_dpanel"
        items = load_d_items()
        A, B = RL.run_review(items, d / "reviewer_A_d.jsonl", d / "reviewer_B_d.jsonl", pb_review)
        AD = RL.run_adjudication(items, A, B, d / "adjudication_d.jsonl", pb_adj)
        print("D done. A", len(A), "B", len(B), "AD", len(AD))
    elif which == "h":
        h = OUT / "part3_hpanel"
        items = load_h_items()
        A, B = RL.run_review(items, h / "reviewer_A_h.jsonl", h / "reviewer_B_h.jsonl", pb_review)
        AD = RL.run_adjudication(items, A, B, h / "adjudication_h.jsonl", pb_adj)
        print("H done. A", len(A), "B", len(B), "AD", len(AD))
    else:
        raise SystemExit("usage: d|h")


if __name__ == "__main__":
    main(sys.argv[1])
