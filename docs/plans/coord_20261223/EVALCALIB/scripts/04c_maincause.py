#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 4c: per-volume main-cause tables (R2 and R1).

For every volume with a NET decline:
  - R2: 11 volumes with net wide decline, 3 volumes with net strict decline
  - R1: 15 volumes with net wide decline
Reports the loss-class breakdown (from 04_REG28_ATTR_PER_VOL.tsv), the share of
losses that originate in the reorganised `epithelial cell` leaf, the share that
land in the three new corneal leaves, the top leaf transition (from
04_REG28_WIDE_LOSS_COMPOSITION.tsv) and a mechanically derived cause label.

Writes:
  tables/04_REG28_MAINCAUSE_R2_WIDE11.tsv
  tables/04_REG28_MAINCAUSE_R2_STRICT3.tsv
  tables/04_REG28_MAINCAUSE_R1_WIDE15.tsv
"""
import collections
import csv
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(HERE, "tables")
T06 = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/tables/T06_REG28_PER_VOLUME_PAIRED.tsv"
NEW = {"Corneal_superficial_TDC", "Corneal_suprabasal_PMC", "Corneal_basal_lTAC"}


def main():
    t06 = list(csv.DictReader(open(T06, encoding="utf-8"), delimiter="\t"))
    attr = list(csv.DictReader(open(os.path.join(TAB, "04_REG28_ATTR_PER_VOL.tsv"),
                                    encoding="utf-8"), delimiter="\t"))
    comp = list(csv.DictReader(open(os.path.join(TAB, "04_REG28_WIDE_LOSS_COMPOSITION.tsv"),
                                    encoding="utf-8"), delimiter="\t"))
    comp_r1 = list(csv.DictReader(open(os.path.join(TAB, "04_REG28_WIDE_LOSS_COMPOSITION_R1.tsv"),
                                       encoding="utf-8"), delimiter="\t"))

    def build(cmp_name, direction):
        rows = []
        for r in attr:
            if r["compare"] != cmp_name:
                continue
            vol = r["vol"]
            t = next(x for x in t06 if x["vol"] == vol)
            comp_use = comp_r1 if cmp_name.endswith("R1") else comp
            if direction == "wide":
                net = int(t["cnv4_wide_R2" if cmp_name.endswith("R2") else "cnv4_wide_R1"]) - int(t["cnv2_wide"])
                loss = int(r["wide_loss_total"])
                gain = int(r["wide_gain_total"])
                c_ls = int(r["subsumed_to_incompatible_branch"])
                c_le = int(r["exact_to_incompatible_branch"])
                c_lu = int(r["correct_to_unmappable"])
                cls_key = "loss_subsumed_to_incompatible_branch"
            else:
                net = int(t["cnv4_strict_R2"]) - int(t["cnv2_strict"])
                loss = int(r["strict_loss_total"])
                gain = int(t["w2c_strict_R2"])
                c_ls = int(r["strict_loss_exact_to_subsumed"])
                c_le = int(r["strict_loss_exact_to_incompatible_branch"])
                c_lu = int(r["strict_loss_correct_to_unmappable"])
                cls_key = "loss_exact_to_subsumed"
            if net >= 0:
                continue
            comps = [c for c in comp_use if c["vol"] == vol]
            if direction == "wide":
                from_epi = sum(int(c["n_cells"]) for c in comps if c["cnv2_leaf"] == "epithelial cell")
                into_new = sum(int(c["n_cells"]) for c in comps if c["cnv4_leaf"] in NEW)
                other = sum(int(c["n_cells"]) for c in comps
                            if c["cnv2_leaf"] != "epithelial cell" and c["cnv4_leaf"] not in NEW)
                top = sorted(comps, key=lambda c: -int(c["n_cells"]))[0] if comps else None
                top_txt = (f"{top['cnv2_leaf']}->{top['cnv4_leaf']} ({top['n_cells']}; truth={top['truth_ct']})"
                           if top else "")
                if loss and into_new / loss >= 0.30:
                    cause = "epithelial_leaf_reorg_into_new_corneal_leaves"
                elif loss and from_epi / loss >= 0.60:
                    cause = "epithelial_leaf_reorg_other_targets"
                elif loss and other / loss >= 0.60:
                    cause = "other_leaf_boundary_shift_not_new_corneal"
                else:
                    cause = "mixed_or_negligible"
            else:
                from_epi = into_new = other = ""
                top_txt = ""
                if loss and c_ls / loss >= 0.60:
                    cause = "exact_to_subsumed_semantic_move"
                elif loss and c_le / loss >= 0.60:
                    cause = "exact_to_incompatible_branch"
                elif loss and c_lu / loss >= 0.60:
                    cause = "correct_to_unmappable"
                else:
                    cause = "mixed_or_negligible"
            row = {
                "vol": vol, "compare": cmp_name, "direction": direction,
                "net_decline": net, "loss_total": loss, "gain_total": gain,
                "loss_subsumed_to_incompatible_branch": "",
                "loss_exact_to_subsumed": "",
                "loss_exact_to_incompatible_branch": c_le,
                "loss_correct_to_unmappable": c_lu,
                "loss_from_epithelial_leaf": from_epi,
                "loss_into_new_corneal_leaves": into_new,
                "loss_other_leaf_boundary": other,
                "top_leaf_transition": top_txt,
                "main_cause_label": cause,
            }
            row[cls_key] = c_ls
            rows.append(row)
        rows.sort(key=lambda x: x["net_decline"])
        return rows

    out = {}
    for cmp_name, direction, fname in (
        ("CN-v2->CN-v4_R2", "wide", "04_REG28_MAINCAUSE_R2_WIDE11.tsv"),
        ("CN-v2->CN-v4_R2", "strict", "04_REG28_MAINCAUSE_R2_STRICT3.tsv"),
        ("CN-v2->CN-v4_R1", "wide", "04_REG28_MAINCAUSE_R1_WIDE15.tsv"),
    ):
        rows = build(cmp_name, direction)
        out[fname] = len(rows)
        with open(os.path.join(TAB, fname), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t")
            w.writeheader()
            w.writerows(rows)
        print("\n==", fname, len(rows), "volumes ==")
        for r in rows:
            print(f"{r['vol']:28s} net {r['net_decline']:6d} loss {r['loss_total']:5d} | "
                  f"epi {r['loss_from_epithelial_leaf']} new {r['loss_into_new_corneal_leaves']} other {r['loss_other_leaf_boundary']} | "
                  f"{r['main_cause_label']} | {r['top_leaf_transition'][:80]}")


if __name__ == "__main__":
    main()
