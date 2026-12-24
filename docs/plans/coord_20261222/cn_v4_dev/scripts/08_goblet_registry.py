#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 8: goblet registry row (NO leaf built) + donor-overlap evidence,
read from today's frozen audit tables (cn_ref_audit/, read-only)."""
import csv
import json

AUD = "/mnt/D/EyeKB/plans/coord_20261222/cn_ref_audit"
DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"

gd = list(csv.DictReader(open(f"{AUD}/SOURCE_GOBLET_DONORS.tsv", encoding="utf-8"), delimiter="\t"))
n_cells = sum(int(r["n_cells"]) for r in gd)
donors = sorted({r["donor"] for r in gd})
assert n_cells == 312 and len(donors) == 3, (n_cells, donors)

# donor overlap with cn_ref_v2 (read-only)
import anndata as ad  # noqa: E402
a = ad.read_h5ad("/mnt/D/EyeKB/plans/refmap_plan_20261201/cn_ref_v2.h5ad", backed="r")
v2_donors = set(a.obs["donor_id"].astype(str).unique())
a.file.close()
overlap = donors if set(donors) <= v2_donors else sorted(set(donors) & v2_donors)
assert set(donors) <= v2_donors

rows = [
    {"item": "goblet cell leaf in CN-v4", "value": "NOT BUILT"},
    {"item": "source", "value": "0f7d022a_ocularsurface / sanes_csw_GSE199013 only"},
    {"item": "n_cells", "value": str(n_cells)},
    {"item": "n_donors", "value": str(len(donors))},
    {"item": "donors", "value": ";".join(f"{r['donor']}:{r['n_cells']}" for r in gd)},
    {"item": "donor_overlap_with_cn_ref_v2", "value": f"{len(overlap)}/{len(donors)} all present in cn_ref_v2 45-donor set ({';'.join(overlap)})"},
    {"item": "reason", "value": "312 cells / 3 donors, single study & single platform, all 3 donors already in the reference -> donor-confounded; plan amendment §1 forbids building this leaf"},
]
with open(f"{DEV}/tables/T03_GOBLET_REGISTRY.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["item", "value"], delimiter="\t")
    w.writeheader()
    w.writerows(rows)
print(open(f"{DEV}/tables/T03_GOBLET_REGISTRY.tsv", encoding="utf-8").read())
