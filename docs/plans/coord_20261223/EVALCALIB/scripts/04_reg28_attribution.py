#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 4: 28-volume per-volume per-direction paired attribution.

Five named classes requested by the review, applied at the atomic-relation level,
plus the residual classes the data actually shows (named explicitly, not hidden):

  requested five
    exact_to_subsumed              exact -> predicted_ancestor|predicted_descendant
    subsumed_to_incompatible_branch (review's "ancestor-compatible -> off-branch")
                                   predicted_ancestor|predicted_descendant -> incompatible_branch
    correct_to_unmappable          any wide-correct -> unmappable
    error_to_different_error       wide-wrong -> wide-wrong with a different predicted CL
    error_to_correct               wide-wrong -> wide-correct
  residual (found in data, must be named to keep the partition exhaustive)
    exact_to_incompatible_branch   exact -> incompatible_branch (a wide loss the 5-class list omits)
    subsumed_to_exact              predicted_ancestor|predicted_descendant -> exact
    error_unchanged                wide-wrong -> wide-wrong, same predicted CL
    unchanged_correct              wide-correct -> wide-correct (same relation)
    unchanged_unmappable           unmappable -> unmappable
    other                          any remaining pair (e.g. ancestor<->descendant flip)

Reads only the 28-volume per-cell leaf files + h5ad obs (backed) + leaf map.
Writes:
  tables/04_REG28_ATTR_PER_VOL.tsv
  tables/04_REG28_ATTR_TOTALS.tsv
  work/reg28_attr_summary.json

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
TAB = os.path.join(HERE, "tables")
WORK = os.path.join(HERE, "work")
WIDE = {"exact", "predicted_ancestor", "predicted_descendant"}
STRICT = {"exact"}


def read_cells(tree, vol):
    p = f"{DEV}/07_reg28/cells/{tree}__{vol}.tsv.gz"
    out = []
    with gzip.open(p, "rt", encoding="utf-8") as f:
        rd = csv.DictReader(f, delimiter="\t")
        for r in rd:
            out.append((r["cell_id"], r["leaf"]))
    return out


def classify(v2, v4, p2, p4):
    """Return the attribution class for one cell."""
    if v2 in WIDE and v4 in WIDE:
        if v2 == v4:
            return "unchanged_correct"
        if v4 == "exact":
            return "subsumed_to_exact"
        if v2 == "exact":
            return "exact_to_subsumed"
        return "other"
    if v2 == "unmappable" and v4 == "unmappable":
        return "unchanged_unmappable"
    if v2 in WIDE and v4 not in WIDE:
        if v4 == "unmappable":
            return "correct_to_unmappable"
        if v4 == "incompatible_branch":
            if v2 == "exact":
                return "exact_to_incompatible_branch"
            return "subsumed_to_incompatible_branch"
        return "other"
    if v2 not in WIDE and v4 in WIDE:
        return "error_to_correct"
    # both wide-wrong
    if p2 != p4:
        return "error_to_different_error"
    return "error_unchanged"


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

    per_vol_rows = []
    tot = collections.defaultdict(collections.Counter)

    for vol in vols:
        a = ad.read_h5ad(f"{WD}/{vol}/input.h5ad", backed="r")
        obs = a.obs.copy()
        a.file.close()
        ct = obs["cell_type"].astype(str).values
        tcl = np.array([cl_by_name.get(str(x).strip().lower(), "") for x in ct])
        d2 = read_cells("CN-v2", vol)
        d4 = read_cells("CN-v4", vol)
        assert len(d2) == len(d4) == len(tcl)
        assert [x[0] for x in d2] == [x[0] for x in d4] == obs.index.astype(str).tolist()

        for cmp_name, map4 in (("CN-v2->CN-v4_R2", r2), ("CN-v2->CN-v4_R1", r1)):
            c = collections.Counter()
            for i in range(len(d2)):
                t = tcl[i]
                p2 = r1.get(d2[i][1])
                p4 = map4.get(d4[i][1])
                s2, _ = rel(t, p2)
                s4, _ = rel(t, p4)
                c[classify(s2, s4, p2, p4)] += 1
            n = len(d2)
            # derived direction totals
            wide_loss = sum(v for k, v in c.items() if k in (
                "exact_to_incompatible_branch", "subsumed_to_incompatible_branch", "correct_to_unmappable"))
            wide_gain = c["error_to_correct"]
            strict_loss = 0
            # strict-loss = v2 exact -> v4 not exact
            c2 = collections.Counter()
            for i in range(len(d2)):
                s2 = rel(tcl[i], r1.get(d2[i][1]))[0]
                s4 = rel(tcl[i], map4.get(d4[i][1]))[0]
                if s2 == "exact" and s4 != "exact":
                    if s4 in ("predicted_ancestor", "predicted_descendant"):
                        c2["exact_to_subsumed"] += 1
                    elif s4 == "incompatible_branch":
                        c2["exact_to_incompatible_branch_strict"] += 1
                    elif s4 == "unmappable":
                        c2["correct_to_unmappable_strict"] += 1
                    else:
                        c2["other_strict"] += 1
            strict_loss = sum(c2.values())
            row = {"vol": vol, "tissue": tissue.get(vol, ""), "compare": cmp_name, "n_cells": n}
            for k in ("exact_to_subsumed", "subsumed_to_incompatible_branch",
                      "exact_to_incompatible_branch", "correct_to_unmappable",
                      "error_to_different_error", "error_to_correct",
                      "subsumed_to_exact", "error_unchanged", "unchanged_correct",
                      "unchanged_unmappable", "other"):
                row[k] = c.get(k, 0)
            row["wide_loss_total"] = wide_loss
            row["wide_gain_total"] = wide_gain
            row["net_wide"] = wide_gain - wide_loss
            row["strict_loss_total"] = strict_loss
            row["strict_loss_exact_to_subsumed"] = c2.get("exact_to_subsumed", 0)
            row["strict_loss_exact_to_incompatible_branch"] = c2.get("exact_to_incompatible_branch_strict", 0)
            row["strict_loss_correct_to_unmappable"] = c2.get("correct_to_unmappable_strict", 0)
            per_vol_rows.append(row)
            tot[cmp_name].update(c)
            tot[cmp_name]["n_cells"] += n
        print(f"[ok] {vol}", flush=True)

    keys = list(per_vol_rows[0].keys())
    with open(os.path.join(TAB, "04_REG28_ATTR_PER_VOL.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, delimiter="\t")
        w.writeheader()
        w.writerows(per_vol_rows)

    # totals
    trows = []
    for cmp_name, c in tot.items():
        n = c["n_cells"]
        row = {"compare": cmp_name, "n_cells": n}
        for k in ("exact_to_subsumed", "subsumed_to_incompatible_branch",
                  "exact_to_incompatible_branch", "correct_to_unmappable",
                  "error_to_different_error", "error_to_correct",
                  "subsumed_to_exact", "error_unchanged", "unchanged_correct",
                  "unchanged_unmappable", "other"):
            row[k] = c.get(k, 0)
        for k in ("wide_loss_total", "wide_gain_total", "net_wide", "strict_loss_total",
                  "strict_loss_exact_to_subsumed", "strict_loss_exact_to_incompatible_branch",
                  "strict_loss_correct_to_unmappable"):
            row[k] = sum(r[k] for r in per_vol_rows if r["compare"] == cmp_name)
        trows.append(row)
    with open(os.path.join(TAB, "04_REG28_ATTR_TOTALS.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(trows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(trows)
    for t in trows:
        print(json.dumps(t, ensure_ascii=False))

    json.dump({"totals": {k: dict(v) for k, v in tot.items()}},
              open(os.path.join(WORK, "reg28_attr_summary.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
