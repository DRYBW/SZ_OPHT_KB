#!/usr/bin/env python3
"""KB-PARA-RETEST step 04b: build the anonymised D-panel review manifest (100 items, shuffled once
with seed 20261223, anonymous ids D-0001..D-0100) + private id map (pre-review freeze)."""
import csv
import json
import random
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
P2 = OUT / "part2_dpanel"
SEED = 20261223


def main():
    rows = list(csv.DictReader(open(P2 / "dpanel_units_new.tsv", encoding="utf-8"), delimiter="\t"))
    items = []
    for r in rows:
        items.append({"unit_id": r["unit_id"], "claim_text": r["claim_text"], "cell_type": r["cell_type"],
                      "gene": r["gene"], "tissue": r["tissue"], "stage": r["stage"],
                      "pmid": r["pmid_new"] or "-", "journal": r["journal_new"] or "-",
                      "year": r["year_new"] or "-", "section": r["section_new"] or "-",
                      "snippet": r["snippet_new"] if r["has_paragraph_new"] == "1" else "",
                      "has_paragraph": int(r["has_paragraph_new"])})
    assert len(items) == 100
    rng = random.Random(SEED)
    rng.shuffle(items)
    idmap, out = {}, []
    for i, it in enumerate(items, 1):
        anon = f"D-{i:04d}"
        idmap[anon] = {"unit_id": it["unit_id"]}
        out.append({"anon_id": anon, **{k: v for k, v in it.items() if k != "unit_id"}})
    (P2 / "id_map_d.json").write_text(json.dumps(idmap, ensure_ascii=False, indent=0) + "\n")
    with open(P2 / "review_items_d.jsonl", "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print("wrote", len(out), "D items")


if __name__ == "__main__":
    main()
