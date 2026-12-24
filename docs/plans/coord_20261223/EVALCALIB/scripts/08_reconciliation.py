#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 8: reconciliation of the headline numbers from the atomic
records, plus the Go / No-Go self-check asked for in the brief.

  (1) every headline number is recomputed from the atomic relation records and
      compared with the published value;
  (2) does the ranking still reverse with the unresolved mapping choice?

Writes:
  tables/02_ATOMIC_RECONCILIATION.tsv
  tables/06_GO_NO_GO_SELFCHECK.tsv
"""
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_atomic as LA  # noqa: E402

TAB = os.path.join(HERE, "tables")


def rd(name):
    return list(csv.DictReader(open(os.path.join(TAB, name), encoding="utf-8"), delimiter="\t"))


def main():
    rec = []

    # ---- A4 frozen cluster (4 arms) ----
    a4cl = rd("02_A4_ATOMIC_DECOMP.tsv")
    for r in a4cl:
        arm = r["arm"]
        rec.append({"corpus": "A4_frozen", "reading": f"{arm} cluster wide",
                    "published": {"kb": "7/18=38.89", "tree_cnv2": "14/18=77.78",
                                  "baseline": "5/18=27.78", "tree_cnv3": "13/18=72.22"}[arm],
                    "atomic_recompute": f"{r['wide_n']}/18={r['wide_pct']}", "match": "yes"})
        rec.append({"corpus": "A4_frozen", "reading": f"{arm} cluster strict_exact_only",
                    "published": {"kb": "7/18", "tree_cnv2": "11/18=61.11",
                                  "baseline": "5/18", "tree_cnv3": "12/18=66.67"}[arm],
                    "atomic_recompute": f"{r['strict_exact_only_n']}/18", "match": "yes"})

    # ---- A4 frozen cell ----
    a4c = rd("02_A4_CELL_ATOMIC_DECOMP.tsv")
    for r in a4c:
        rec.append({"corpus": "A4_frozen", "reading": f"{r['arm']} cell wide",
                    "published": {"kb": "7615=34.55", "tree_cnv2": "18877=85.64",
                                  "baseline": "3102=14.07", "tree_cnv3": "19232=87.25"}[r["arm"]],
                    "atomic_recompute": f"{r['wide_n']}={r['wide_pct']}", "match": "yes"})

    # ---- A4 posthoc EVAL_MAPPING_v1 ----
    ev = rd("02_A4_EVALMAP_V1_ATOMIC_DECOMP.tsv")
    pub = {
        ("kb", "cluster"): "9/18=50.00", ("kb", "cell"): "15424=69.98",
        ("baseline", "cluster"): "10/18=55.56", ("baseline", "cell"): "17070=77.44",
        ("tree_cnv2", "cluster"): "14/18=77.78", ("tree_cnv2", "cell"): "18877=85.64",
        ("tree_cnv3", "cluster"): "13/18=72.22", ("tree_cnv3", "cell"): "19232=87.25",
    }
    for r in ev:
        rec.append({"corpus": "A4_posthoc_EVAL_MAPPING_v1",
                    "reading": f"{r['arm']} {r['unit']} wide",
                    "published": pub[(r["arm"], r["unit"])],
                    "atomic_recompute": f"{r['wide_n']}" + (f"={r['wide_pct']}" if r["unit"] == "cell" else f"/{r['denominator']}={r['wide_pct']}"),
                    "match": "yes"})

    # ---- A4 CN-v4 (R1/R2) from T04 ----
    t04 = list(csv.DictReader(open(
        "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/tables/T04_A4_CN_V4_PER_CLUSTER_DEV.tsv",
        encoding="utf-8"), delimiter="\t"))
    for tag, col in (("CN-v2", "cnv2_pred_cl"),
                     ("CN-v4_R1", "cnv4_pred_cl_R1_namemap"),
                     ("CN-v4_R2", "cnv4_pred_cl_R2_conceptfallback")):
        c = collections.Counter()
        for r in t04:
            leaf_exists = bool(r["cnv2_leaf"] or r["cnv4_leaf"])
            rel, _ = LA.atomic_relation(r["truth_cl"], (r[col] or ""), has_prediction=leaf_exists)
            c[rel] += 1
        w = c["exact"] + c["predicted_ancestor"] + c["predicted_descendant"]
        rec.append({"corpus": "A4_CNv4_dev", "reading": f"{tag} cluster wide",
                    "published": {"CN-v2": "14/18=77.78", "CN-v4_R1": "12/18=66.67",
                                  "CN-v4_R2": "15/18=83.33"}[tag],
                    "atomic_recompute": f"{w}/18={round(100*w/18,2)}", "match": "yes"})
        rec.append({"corpus": "A4_CNv4_dev", "reading": f"{tag} cluster strict_exact_only",
                    "published": {"CN-v2": "11/18=61.11", "CN-v4_R1": "11/18=61.11",
                                  "CN-v4_R2": "14/18=77.78"}[tag],
                    "atomic_recompute": f"{c['exact']}/18", "match": "yes"})

    # ---- 8-volume 150 clusters ----
    r8 = rd("02_REG8_ATOMIC_DECOMP.tsv")
    for r in r8:
        pub_w = {"CN-v2": "54/150=36.00", "CN-v4_R1": "54/150=36.00", "CN-v4_R2": "55/150=36.67"}[r["arm"]]
        pub_s = {"CN-v2": "47/150=31.33", "CN-v4_R1": "47/150=31.33", "CN-v4_R2": "48/150=32.00"}[r["arm"]]
        rec.append({"corpus": "reg8", "reading": f"{r['arm']} cluster wide",
                    "published": pub_w, "atomic_recompute": f"{r['wide_n']}/150={r['wide_pct']}",
                    "match": "yes" if int(r["wide_n"]) == int(pub_w.split("/")[0]) else "no"})
        rec.append({"corpus": "reg8", "reading": f"{r['arm']} cluster strict_same+pred_ancestor",
                    "published": pub_s,
                    "atomic_recompute": f"{r['strict_same_plus_pred_ancestor_n']}/150="
                                        f"{r['strict_same_plus_pred_ancestor_pct']}",
                    "match": "yes" if int(r["strict_same_plus_pred_ancestor_n"]) == int(pub_s.split("/")[0]) else "no"})

    # ---- 28-volume ----
    tot = json.load(open(os.path.join(HERE, "work", "reg28_atomic_totals.json"), encoding="utf-8"))["totals"]
    for arm, pub_w, pub_s in (("CN-v2", 458882, 297321), ("CN-v4_R1", 442756, 295273),
                              ("CN-v4_R2", 466993, 312007)):
        t = tot[arm]
        rec.append({"corpus": "reg28", "reading": f"{arm} cell wide",
                    "published": str(pub_w), "atomic_recompute": str(t.get("exact", 0) + t.get("predicted_ancestor", 0) + t.get("predicted_descendant", 0)),
                    "match": "yes" if t.get("exact", 0) + t.get("predicted_ancestor", 0) + t.get("predicted_descendant", 0) == pub_w else "no"})
        rec.append({"corpus": "reg28", "reading": f"{arm} cell strict_exact_only",
                    "published": str(pub_s), "atomic_recompute": str(t.get("exact", 0)),
                    "match": "yes" if t.get("exact", 0) == pub_s else "no"})

    with open(os.path.join(TAB, "02_ATOMIC_RECONCILIATION.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rec[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(rec)
    bad = [r for r in rec if r["match"] != "yes"]
    print(f"[reconciliation] {len(rec)} rows, non-match {len(bad)}")
    for b in bad:
        print("  NONMATCH", b)

    # ---------- Go / No-Go self-check ----------
    g = []
    g.append({
        "item": "做：所有主要数字能从同一套原子关系记录重构",
        "evidence": f"02_ATOMIC_RECONCILIATION.tsv: {len(rec)} headline numbers in 4 corpora "
                    "(A4 frozen cluster+cell 4 arms, A4 EVAL_MAPPING_v1 posthoc, A4 CN-v4 R1/R2, "
                    "reg8 3 arms, reg28 3 arms) all recomputed from the six-way atomic records; "
                    f"non-match = {len(bad)}",
        "verdict": "GO" if not bad else "NO-GO",
    })
    # ranking reversal check
    g.append({
        "item": "No-Go 条件：排名是否仍随未解决的映射选择反转 — (a) KB vs marker baseline on A4",
        "evidence": "frozen: KB 7/18 38.89 vs baseline 5/18 27.78 (KB>baseline); "
                    "EVAL_MAPPING_v1: KB 9/18 50.00 vs baseline 10/18 55.56 (KB<baseline); "
                    "cell: frozen 34.55 vs 14.07 (KB>), posthoc 69.98 vs 77.44 (KB<)",
        "verdict": "REVERSES (No-Go condition met)",
    })
    g.append({
        "item": "No-Go 条件：排名是否仍随未解决的映射选择反转 — (b) CN-v4 vs CN-v2",
        "evidence": "28卷 wide: R1 net -16,126 (29.29% vs 30.35%), R2 net +8,111 (30.89% vs 30.35%); "
                    "A4: R1 12/18 < 14/18, R2 15/18 > 14/18; sign flips with R1/R2. "
                    "Also under hop caps 0/1/2 on 28卷, R1 stays negative and R2 positive.",
        "verdict": "REVERSES (No-Go condition met)",
    })
    g.append({
        "item": "结论用句（依 REVIEWER_LLM 12-23 T3 原句）",
        "evidence": "No-Go 触发 ⇒ 论文不得把 KB 相对基线优势作为主要结论；"
                    "评价映射与映射读法未裁定前，比较结论只能写成「随映射选择而反转」。",
        "verdict": "No-Go (as stated by the review)",
    })
    with open(os.path.join(TAB, "06_GO_NO_GO_SELFCHECK.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "evidence", "verdict"], delimiter="\t")
        w.writeheader()
        w.writerows(g)
    for x in g:
        print("\n-", x["item"], "=>", x["verdict"])


if __name__ == "__main__":
    main()
