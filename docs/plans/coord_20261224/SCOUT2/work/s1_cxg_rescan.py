#!/usr/bin/env python3
"""S1 (round 2): CXG 2026-12-24 snapshot — ocular-surface (P1) + other adult eye tissues (P2) datasets.

Snapshot byte-identical check vs 2026-12-23 / 2026-12-21. Lists P1+P2 datasets with counts.
"""
import csv, hashlib, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "cxg_datasets_20261224.json")
R1 = "/mnt/D/EyeKB/plans/coord_20261223/EXTCOHORT_SCOUT/work/cxg_datasets_20261223.json"
R0 = "/mnt/D/EyeKB/plans/external_cohort_scout_20261221/work/cxg_datasets_20261221.json"

P1_KW = ["cornea", "corneal", "conjunctiv", "limbus", "limbal", "ocular surface", "ocular_surface"]
P2_KW = ["sclera", "lacrimal", "eyelid", "iris", "ciliary body", "trabecular meshwork",
         "choroid", "lens", "vitreous", "uvea", "anterior segment", "eye"]
P2_EXCL = ["retina"]  # retina is a separate production line; still listed with flag if present


def lab(x):
    return x.get("label") if isinstance(x, dict) else str(x)


def main():
    raw = open(SNAP, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    psha = hashlib.sha256(open(R1, "rb").read()).hexdigest()
    p0 = hashlib.sha256(open(R0, "rb").read()).hexdigest()
    ds = json.loads(raw)
    print(f"n_datasets={len(ds)} sha={sha}")
    print(f"vs 20261223: {'IDENTICAL' if sha == psha else 'CHANGED'}; vs 20261221: {'IDENTICAL' if sha == p0 else 'CHANGED'}")

    rows = []
    for d in ds:
        tissues = d.get("tissue") or []
        tlabels = [lab(t) for t in tissues]
        blob = " ".join(tlabels).lower()
        p1 = [t for t in tlabels if any(k in t.lower() for k in P1_KW)]
        p2 = [t for t in tlabels if any(k in t.lower() for k in P2_KW) or any(k in t.lower() for k in P2_EXCL)]
        if not p1 and not p2:
            continue
        rows.append({
            "dataset_id": d.get("dataset_id"),
            "collection_id": d.get("collection_id"),
            "collection_name": d.get("collection_name"),
            "title": d.get("title"),
            "n_cells": d.get("cell_count"),
            "n_donors": len(d.get("donor_id") or []),
            "donors": ";".join(d.get("donor_id") or []),
            "assay": ";".join(lab(a) for a in (d.get("assay") or [])),
            "suspension_type": ";".join(lab(x) for x in (d.get("suspension_type") or [])),
            "tissue_all": ";".join(tlabels),
            "p1_hit": ";".join(p1),
            "p2_hit": ";".join(p2),
            "cell_types": ";".join(lab(c) for c in (d.get("cell_type") or [])),
            "development_stage": ";".join(lab(s) for s in (d.get("development_stage") or [])),
            "disease": ";".join(lab(x) for x in (d.get("disease") or [])),
            "organism": ";".join(lab(o) for o in (d.get("organism") or [])),
            "citation": d.get("citation"),
            "doi": d.get("doi"),
            "published_at": d.get("published_at"),
            "revised_at": d.get("revised_at"),
        })
    rows.sort(key=lambda r: (r["p1_hit"] == "", r["p2_hit"] == "", r["collection_id"] or "", r["dataset_id"] or ""))
    out = os.path.join(HERE, "cxg_eye_datasets_20261224.tsv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print("eye-related datasets:", len(rows))
    for r in rows:
        print(f"  {str(r['dataset_id'])[:8]} coll {str(r['collection_id'])[:8]} n={r['n_cells']} donors={r['n_donors']} "
              f"| P1={r['p1_hit']} | P2={r['p2_hit']} | {r['assay'][:40]} | {str(r['title'])[:70]}")


if __name__ == "__main__":
    main()
