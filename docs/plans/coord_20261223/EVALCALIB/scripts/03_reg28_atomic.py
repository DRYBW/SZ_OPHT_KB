#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 3: 28-volume per-cell atomic relations + transitions.

Reads only:
  /mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/07_reg28/cells/{CN-v2,CN-v4}__<vol>.tsv.gz
  /mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir/<vol>/input.h5ad   (obs only, backed)
  CN-v2 leaf_to_cl map + CL OBO

Writes (new analysis files only):
  tables/03_REG28_ATOMIC_PER_VOL.tsv        (per vol x arm: atomic six-way + hops)
  tables/03_REG28_TRANSITION_PER_VOL.tsv    (per vol x arm-pair: v2 relation -> v4 relation)
  work/reg28_atomic_totals.json

口径：与同类/已发表文章相同的统一标准（生信通用），不设更严门槛；
严格档只作并列，不得用于承重或判阴性。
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
OUT = os.path.join(HERE, "tables")
WORK = os.path.join(HERE, "work")
ARMS = ("CN-v2", "CN-v4_R1", "CN-v4_R2")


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
    tissue = {}
    for v in vols:
        try:
            tissue[v] = json.load(open(f"{WD}/{v}/prep_record.json", encoding="utf-8")).get("tissue", "")
        except Exception:
            tissue[v] = ""

    cache = {}

    def rel(tcl, pcl):
        k = (tcl, pcl)
        v = cache.get(k)
        if v is None:
            v = LA.atomic_relation(tcl, pcl, has_prediction=True)
            cache[k] = v
        return v

    atom_rows = []
    trans_rows = []
    tot = collections.defaultdict(collections.Counter)
    hop_hists = collections.defaultdict(collections.Counter)
    side_hists = collections.defaultdict(collections.Counter)

    for vol in vols:
        a = ad.read_h5ad(f"{WD}/{vol}/input.h5ad", backed="r")
        obs = a.obs.copy()
        a.file.close()
        ct = obs["cell_type"].astype(str).values
        tcl = np.array([cl_by_name.get(str(x).strip().lower(), "") for x in ct])
        d2 = read_cells("CN-v2", vol)
        d4 = read_cells("CN-v4", vol)
        assert len(d2) == len(d4) == len(tcl), (vol, len(d2), len(d4), len(tcl))
        assert [x[0] for x in d2] == [x[0] for x in d4] == obs.index.astype(str).tolist(), vol

        st = {k: [] for k in ARMS}
        sd = {k: collections.Counter() for k in ARMS}
        hp = {k: collections.Counter() for k in ARMS}
        for i in range(len(d2)):
            t = tcl[i]
            s2 = rel(t, r1.get(d2[i][1]))
            s4r1 = rel(t, r1.get(d4[i][1]))
            s4r2 = rel(t, r2.get(d4[i][1]))
            st["CN-v2"].append(s2[0])
            st["CN-v4_R1"].append(s4r1[0])
            st["CN-v4_R2"].append(s4r2[0])
            for tag, s in (("CN-v2", s2), ("CN-v4_R1", s4r1), ("CN-v4_R2", s4r2)):
                hp[tag][s[1] if s[1] is not None else -1] += 1
            for tag, s, pcl in (("CN-v2", s2, r1.get(d2[i][1])),
                                ("CN-v4_R1", s4r1, r1.get(d4[i][1])),
                                ("CN-v4_R2", s4r2, r2.get(d4[i][1]))):
                hop_hists[tag][s[1] if s[1] is not None else -1] += 1
                if s[0] == "unmappable":
                    sd[tag][LA.unmappable_side(t, pcl, True)] += 1

        for tag in ARMS:
            c = collections.Counter(st[tag])
            n = len(st[tag])
            row = {"vol": vol, "tissue": tissue.get(vol, ""), "arm": tag, "n_cells": n}
            for k in LA.ATOMIC6:
                row[k] = c.get(k, 0)
            row["unmappable_pred"] = sd[tag].get("pred", 0)
            row["unmappable_truth"] = sd[tag].get("truth", 0)
            row["unmappable_both"] = sd[tag].get("both", 0)
            for h in (1, 2, 3, 4):
                row[f"hops_{h}"] = hp[tag].get(h, 0)
            row["hops_ge5"] = sum(v for k, v in hp[tag].items() if k >= 5)
            row["wide_n"] = c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"]
            row["strict_exact_only_n"] = c["exact"]
            row["strict_same_plus_pred_ancestor_n"] = c["exact"] + c["predicted_ancestor"]
            atom_rows.append(row)
            tot[tag].update(c)
            tot[tag]["n_cells"] += n
            for k, v in (("unmappable_pred", row["unmappable_pred"]),
                         ("unmappable_truth", row["unmappable_truth"]),
                         ("unmappable_both", row["unmappable_both"])):
                tot[tag][k] += v
            side_hists[tag].update(sd[tag])

        for cmp_name, key in (("CN-v2->CN-v4_R2", "CN-v4_R2"), ("CN-v2->CN-v4_R1", "CN-v4_R1")):
            c = collections.Counter(zip(st["CN-v2"], st[key]))
            for (a1, a2), n in c.items():
                trans_rows.append({"vol": vol, "compare": cmp_name, "v2_relation": a1,
                                   "v4_relation": a2, "n_cells": n})
        print(f"[ok] {vol:28s} n={len(d2):7d} wide v2={sum(1 for x in st['CN-v2'] if x in ('exact','predicted_ancestor','predicted_descendant'))}"
              f" R2={sum(1 for x in st['CN-v4_R2'] if x in ('exact','predicted_ancestor','predicted_descendant'))}"
              f" R1={sum(1 for x in st['CN-v4_R1'] if x in ('exact','predicted_ancestor','predicted_descendant'))}",
              flush=True)

    with open(os.path.join(OUT, "03_REG28_ATOMIC_PER_VOL.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(atom_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(atom_rows)

    keys = ["vol", "compare", "v2_relation", "v4_relation", "n_cells"]
    with open(os.path.join(OUT, "03_REG28_TRANSITION_PER_VOL.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, delimiter="\t")
        w.writeheader()
        for r in trans_rows:
            w.writerow(r)

    out = {
        "totals": {k: dict(v) for k, v in tot.items()},
        "hop_hist": {k: {str(h): n for h, n in v.items()} for k, v in hop_hists.items()},
        "unmappable_side": {k: dict(v) for k, v in side_hists.items()},
        "n_unique_pairs": len(cache),
    }
    json.dump(out, open(os.path.join(WORK, "reg28_atomic_totals.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(out["totals"], ensure_ascii=False, indent=1))
    print("hop hist:", json.dumps(out["hop_hist"], ensure_ascii=False))
    print("unmappable side:", json.dumps(out["unmappable_side"], ensure_ascii=False))


if __name__ == "__main__":
    main()
