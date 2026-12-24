#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 4b: composition of the wide-loss cells (what moved where).

For CN-v2 -> CN-v4 (R2 and R1): among cells that were wide-correct under CN-v2
and became wide-wrong under the CN-v4 reading, group by
(CN-v2 leaf -> CN-v4 leaf, truth cell type).
Writes:
  tables/04_REG28_WIDE_LOSS_COMPOSITION.tsv       (R2)
  tables/04_REG28_WIDE_LOSS_COMPOSITION_R1.tsv    (R1)
  tables/04_REG28_WIDE_LOSS_COMPOSITION_TOTALS.tsv
"""
import collections
import csv
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
WD = "/mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir"
TAB = os.path.join(HERE, "tables")
WIDE = {"exact", "predicted_ancestor", "predicted_descendant"}


def read_cells(tree, vol):
    p = f"{DEV}/07_reg28/cells/{tree}__{vol}.tsv.gz"
    out = []
    with gzip.open(p, "rt", encoding="utf-8") as f:
        rd = csv.DictReader(f, delimiter="\t")
        for r in rd:
            out.append((r["cell_id"], r["leaf"]))
    return out


def main():
    import numpy as np
    import anndata as ad

    cl_by_name = LA.cl_name_index()
    r1, r2 = LA.load_leaf_maps()
    recs = [json.loads(l) for l in open(f"{DEV}/07_reg28/run_record.jsonl", encoding="utf-8")]
    vols = sorted({r["vol"] for r in recs if r["status"] == "ok"})
    cache = {}

    def rel(tcl, pcl):
        k = (tcl, pcl)
        v = cache.get(k)
        if v is None:
            v = LA.atomic_relation(tcl, pcl, True)
            cache[k] = v
        return v[0]

    for tag, map4 in (("R2", r2), ("R1", r1)):
        rows = []
        tot = collections.Counter()
        for vol in vols:
            a = ad.read_h5ad(f"{WD}/{vol}/input.h5ad", backed="r")
            obs = a.obs.copy()
            a.file.close()
            ct = obs["cell_type"].astype(str).values
            tcl = np.array([cl_by_name.get(str(x).strip().lower(), "") for x in ct])
            d2 = read_cells("CN-v2", vol)
            d4 = read_cells("CN-v4", vol)
            cc = collections.Counter()
            for i in range(len(d2)):
                t = tcl[i]
                s2 = rel(t, r1.get(d2[i][1]))
                s4 = rel(t, map4.get(d4[i][1]))
                if s2 in WIDE and s4 not in WIDE:
                    cc[(d2[i][1], d4[i][1], ct[i], s2, s4)] += 1
            for (l2, l4, truth, s2, s4), n in cc.most_common():
                rows.append({"vol": vol, "cnv2_leaf": l2, "cnv4_leaf": l4, "truth_ct": truth,
                             "v2_relation": s2, "v4_relation": s4, "n_cells": n})
                tot[(l2, l4, s2, s4)] += n
            print(f"[{tag}]", vol, "loss groups", len(cc), flush=True)
        fn = ("04_REG28_WIDE_LOSS_COMPOSITION.tsv" if tag == "R2"
              else "04_REG28_WIDE_LOSS_COMPOSITION_R1.tsv")
        with open(os.path.join(TAB, fn), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["vol", "cnv2_leaf", "cnv4_leaf", "truth_ct",
                                              "v2_relation", "v4_relation", "n_cells"], delimiter="\t")
            w.writeheader()
            w.writerows(rows)
        if tag == "R2":
            trows = [{"cnv2_leaf": k[0], "cnv4_leaf": k[1], "v2_relation": k[2], "v4_relation": k[3],
                      "n_cells": n} for k, n in tot.most_common()]
            with open(os.path.join(TAB, "04_REG28_WIDE_LOSS_COMPOSITION_TOTALS.tsv"),
                      "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(trows[0].keys()), delimiter="\t")
                w.writeheader()
                w.writerows(trows)
            print("\n=== top leaf-level wide-loss transitions R2 ===")
            for r in trows[:15]:
                print(r)


if __name__ == "__main__":
    main()
