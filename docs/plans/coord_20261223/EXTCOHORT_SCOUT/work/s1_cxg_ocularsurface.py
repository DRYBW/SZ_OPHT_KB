#!/usr/bin/env python3
"""S1: CELLxGENE 2026-12-23 snapshot — ocular-surface (cornea/conjunctiva/limbus) datasets.

Read-only metadata. Compares snapshot to 2026-12-21 (byte-identical check) and lists
all ocular-surface datasets with donor/cell counts and collection ids.
"""
import json, os, csv, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "cxg_datasets_20261223.json")
PRIOR = "/mnt/D/EyeKB/plans/external_cohort_scout_20261221/work/cxg_datasets_20261221.json"

# ocular surface UBERON: cornea (UBERON:0000964), conjunctiva (UBERON:0001811),
# limbus (corneal limbus = UBERON:0006770 / UBERON:0007826?), ocular surface (UBERON:0010409?)
OS_UBERON = {
    "UBERON:0000964": "cornea",
    "UBERON:0001811": "conjunctiva",
    "UBERON:0006770": "corneal_limbus",
    "UBERON:0007826": "limbus",
    "UBERON:0010409": "cornea",
    "UBERON:0001801": "anterior_segment",
}
KW = ["cornea", "corneal", "conjunctiv", "limbus", "limbal", "ocular surface", "ocular_surface"]


def lab(x):
    return x.get("label") if isinstance(x, dict) else str(x)


def main():
    raw = open(SNAP, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    psha = hashlib.sha256(open(PRIOR, "rb").read()).hexdigest()
    ds = json.loads(raw)
    print(f"n_datasets={len(ds)} sha={sha}")
    print(f"vs 20261221: {'IDENTICAL' if sha == psha else 'CHANGED'}")

    rows = []
    for d in ds:
        tissues = d.get("tissue") or []
        hit = []
        for t in tissues:
            tid = (t.get("ontology_term_id") or "")
            tl = (t.get("label") or "")
            if tid in OS_UBERON or any(k in tl.lower() for k in KW):
                hit.append(f"{tl}({tid})")
        if not hit:
            continue
        rows.append({
            "dataset_id": d.get("dataset_id"),
            "collection_id": d.get("collection_id"),
            "collection_name": d.get("collection_name"),
            "title": d.get("title"),
            "n_cells": d.get("cell_count"),
            "n_donors": d.get("donor_id") and len(d.get("donor_id") or []) or 0,
            "donors": ";".join(d.get("donor_id") or []),
            "assay": ";".join(lab(a) for a in (d.get("assay") or [])),
            "tissue_hit": ";".join(hit),
            "cell_types": ";".join(lab(c) for c in (d.get("cell_type") or [])),
            "development_stage": ";".join(lab(s) for s in (d.get("development_stage") or [])),
            "disease": ";".join(lab(x) for x in (d.get("disease") or [])),
            "suspension_type": ";".join(lab(x) for x in (d.get("suspension_type") or [])),
            "citation": d.get("citation"),
            "doi": d.get("doi"),
            "modified_at": d.get("modified_at") or d.get("published_at"),
        })
    rows.sort(key=lambda r: (r["collection_id"] or "", r["dataset_id"] or ""))
    out = os.path.join(HERE, "cxg_ocularsurface_datasets_20261223.tsv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print("ocular-surface datasets:", len(rows))
    for r in rows:
        print(f"  {r['dataset_id'][:8]} coll={str(r['collection_id'])[:8]} n={r['n_cells']} donors={r['n_donors']} "
              f"| {r['title'][:70]} | {r['tissue_hit']}")
    # collections summary
    colls = {}
    for r in rows:
        colls.setdefault(r["collection_id"], []).append(r)
    print("collections:", len(colls))


if __name__ == "__main__":
    main()
