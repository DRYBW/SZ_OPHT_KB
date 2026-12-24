#!/usr/bin/env python3
"""KB-PARA-RETEST step 05 (Part 3 prep): build the paired pre/post units for the H-panel sample.

For each of the 100 sampled units (claim x NEW rank r):
  NEW arm = the unit's own citation (NEW explain_annotation, rank r)
  OLD arm = frozen_old tree explain_annotation, same call args, citation at the same rank r
            (if the old returned list has < r citations -> no paragraph, structural)
Also builds the anonymised blinded review manifest (200 items = 100 units x 2 arms, shuffled once
with seed 20261223, anonymous ids H-0001..H-0200) and the private id map.

Writes part3_hpanel/: old_arm_citations.json, paired_units.tsv, review_items_h.jsonl, id_map_h.json
"""
import collections
import csv
import json
import random
import subprocess
import sys
from pathlib import Path

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/PARA_RETEST")
HP = OUT / "part3_hpanel"
WORK = OUT / "work"
SEED = 20261223


def main():
    sample = list(csv.DictReader(open(HP / "sample_100_units_h.tsv", encoding="utf-8"), delimiter="\t"))
    keys = sorted({(u["library"], u["cell_type"], u["tissue"], u["stage"]) for u in sample})
    kpath = HP / "old_arm_keys.json"
    kpath.write_text(json.dumps([{"library": a, "cell_type": b, "tissue": c, "stage": d}
                                 for a, b, c, d in keys], ensure_ascii=False))
    opath = HP / "old_arm_citations.json"
    r = subprocess.run(["/home/ubuntu/training-venv/bin/python", str(WORK / "old_core_dump.py"),
                        str(kpath), str(opath)], capture_output=True, text=True)
    print(r.stdout.strip()[-500:], r.stderr[-500:] if r.returncode else "")
    old = json.load(open(opath))

    rows = []
    for u in sample:
        lib, ct, T, S = u["library"], u["cell_type"], u["tissue"], u["stage"]
        k = f"{lib}|{ct}|{T}|{S}"
        o = old[k]
        r_i = int(u["rank"])
        oc = o["citations"][r_i - 1] if r_i <= o["n_citations"] else None
        o_snip = ((oc or {}).get("snippet") or "").strip()
        n_snip = (u["snippet"] or "").strip()
        rows.append({
            "unit_id": u["unit_id"], "claim_id": u["claim_id"], "rank": r_i,
            "gene": u["gene"], "cell_type": ct, "tissue": T, "stage": S, "library": lib,
            "rarity": u["rarity"], "availability": u["availability"],
            "stratum": u["stratum"], "N_h_pool": u["N_h_pool"], "n_h": u["n_h"], "weight": u["weight"],
            "claim_text": u["claim_text"],
            # NEW arm
            "new_found": 1, "new_n_citations": u["n_citations_entry"],
            "new_has_citation": 1, "new_has_paragraph": int(bool(n_snip)),
            "new_pmid": u["pmid"], "new_journal": u["journal"], "new_year": u["year"],
            "new_section": u["evidence_locator"], "new_snippet": (u["snippet"] or "").replace("\n", " "),
            # OLD arm
            "old_found": int(bool(o["found"])), "old_n_citations": o["n_citations"],
            "old_has_citation": int(oc is not None), "old_has_paragraph": int(bool(o_snip)),
            "old_pmid": (oc or {}).get("pmid", "") or "",
            "old_journal": (oc or {}).get("journal", "") or "", "old_year": (oc or {}).get("year", "") or "",
            "old_section": (oc or {}).get("section", "") or "",
            "old_snippet": (oc or {}).get("snippet", ""),
            "same_pmid": int(bool(oc) and str((oc or {}).get("pmid", "")) == str(u["pmid"])),
            "same_snippet": int(bool(oc) and ((oc or {}).get("snippet") or "").strip() == n_snip),
        })

    cols = list(rows[0].keys())
    with open(HP / "paired_units.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", quoting=csv.QUOTE_MINIMAL,
                           lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow({k: str(row.get(k, "")).replace("\t", " ").replace("\n", " ") for k in cols})

    # blinded review manifest
    items = []
    for row in rows:
        for arm in ("new", "old"):
            snip = (row[f"{arm}_snippet"] or "").strip()
            if snip:
                items.append({"arm": arm, "unit_id": row["unit_id"], "claim_text": row["claim_text"],
                              "cell_type": row["cell_type"], "gene": row["gene"],
                              "tissue": row["tissue"], "stage": row["stage"],
                              "pmid": row[f"{arm}_pmid"] or "-", "journal": row[f"{arm}_journal"] or "-",
                              "year": row[f"{arm}_year"] or "-", "section": row[f"{arm}_section"] or "-",
                              "snippet": snip, "has_paragraph": 1})
            else:
                items.append({"arm": arm, "unit_id": row["unit_id"], "claim_text": row["claim_text"],
                              "cell_type": row["cell_type"], "gene": row["gene"],
                              "tissue": row["tissue"], "stage": row["stage"], "pmid": "-",
                              "journal": "-", "year": "-", "section": "-", "snippet": "",
                              "has_paragraph": 0})
    assert len(items) == 200
    rng = random.Random(SEED)
    rng.shuffle(items)
    idmap, outitems = {}, []
    for i, it in enumerate(items, 1):
        anon = f"H-{i:04d}"
        idmap[anon] = {"unit_id": it["unit_id"], "arm": it["arm"]}
        o = {"anon_id": anon, **{k: v for k, v in it.items() if k not in ("arm", "unit_id")}}
        outitems.append(o)
    (HP / "id_map_h.json").write_text(json.dumps(idmap, ensure_ascii=False, indent=0) + "\n")
    with open(HP / "review_items_h.jsonl", "w", encoding="utf-8") as f:
        for o in outitems:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")

    mech = {
        "n_units": len(rows), "n_review_items": len(outitems),
        "old_found": sum(r["old_found"] for r in rows),
        "old_has_paragraph": sum(r["old_has_paragraph"] for r in rows),
        "old_has_citation": sum(r["old_has_citation"] for r in rows),
        "new_has_paragraph": sum(r["new_has_paragraph"] for r in rows),
        "same_pmid_units": sum(r["same_pmid"] for r in rows),
        "same_snippet_units": sum(r["same_snippet"] for r in rows),
        "old_rank_ge1_missing": sum(1 for r in rows if int(r["rank"]) >= 1 and not r["old_has_citation"]),
    }
    (HP / "H_PRE_MECH.json").write_text(json.dumps(mech, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(mech, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
