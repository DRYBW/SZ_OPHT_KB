#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-EVALCALIB step 5: 8-volume replay audit + the 8th volume provenance.

Reads only:
  /mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/06_reg8/runs_cnv2_replay/*.tsv
  /mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/runs_all/CN-v2__*.tsv
  /mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/TREE_MATRIX_STATUS.tsv
  /mnt/D/EyeKB/plans/tree_wire_decide_20261206/w7_before_after/W7_BEFORE_AFTER_PER_CLUSTER.tsv

Writes:
  tables/05_REG8_REPLAY_AUDIT.tsv
  tables/05_REG8_SURFACE_8VOL.tsv
"""
import collections
import csv
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(HERE, "tables")
REPLAY = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev/06_reg8/runs_cnv2_replay"
FROZEN = "/mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/runs_all"
MAT = "/mnt/D/EyeKB/plans/all_trees_all_volumes_20261208/TREE_MATRIX_STATUS.tsv"
W7 = "/mnt/D/EyeKB/plans/tree_wire_decide_20261206/w7_before_after/W7_BEFORE_AFTER_PER_CLUSTER.tsv"

VOL_META = {
    "CX01_retina_snRNA": ("retina", "human"),
    "CX08_RPE_choroid_scRNA": ("RPE/choroid", "human"),
    "CX09_voigt_RPE_choroid": ("RPE/choroid", "human"),
    "CX13_central_cornea": ("cornea", "human"),
    "CX13_ciliary_body": ("ciliary body", "human"),
    "CX13_iris": ("iris", "human"),
    "CX15_optic_nerve_all": ("optic nerve", "human"),
    "CX17_mouse_retina_all": ("retina", "mouse"),
}


def read_tsv(p):
    with open(p, encoding="utf-8", newline="") as f:
        txt = f.read()
    lines = txt.replace("\r\n", "\n").rstrip("\n").split("\n")
    hdr = lines[0].split("\t")
    rows = [l.split("\t") for l in lines[1:]]
    return hdr, rows


def main():
    out = []
    vols = sorted(f.replace("CN-v2__", "").replace(".tsv", "")
                  for f in os.listdir(FROZEN) if f.startswith("CN-v2__"))
    print("[frozen CN-v2 volumes]", len(vols), vols)
    for vol in vols:
        h1, r1 = read_tsv(os.path.join(REPLAY, f"CN-v2__{vol}.tsv"))
        h2, r2 = read_tsv(os.path.join(FROZEN, f"CN-v2__{vol}.tsv"))
        header_same = h1 == h2
        n1, n2 = len(r1), len(r2)
        # compare row-wise on all columns except `seconds`
        diff_cols = collections.Counter()
        n_diff_rows = 0
        if header_same and n1 == n2:
            for a, b in zip(r1, r2):
                if a != b:
                    n_diff_rows += 1
                    for i, (x, y) in enumerate(zip(a, b)):
                        if x != y:
                            diff_cols[h1[i]] += 1
        else:
            diff_cols["__shape__"] = abs(n1 - n2) + 1
        # result hash equality
        if header_same and "result_hash" in h1:
            ih = h1.index("result_hash")
            hashes1 = {r[ih] for r in r1}
            hashes2 = {r[ih] for r in r2}
        else:
            hashes1 = hashes2 = set()
        ih = h1.index("result_hash") if "result_hash" in h1 else None
        isec = h1.index("seconds") if "seconds" in h1 else None
        out.append({
            "vol": vol, "n_rows": n1, "n_rows_frozen": n2,
            "header_same": int(header_same),
            "n_diff_rows": n_diff_rows,
            "differing_cols": ";".join(f"{k}:{v}" for k, v in sorted(diff_cols.items())),
            "score_payload_identical": int(n_diff_rows == 0 or set(diff_cols) <= {"seconds"}),
            "result_hash_identical": int(hashes1 == hashes2 and len(hashes1) == 1),
            "result_hash": ";".join(sorted(hashes1)),
            "seconds_replay": r1[0][isec] if isec is not None and r1 else "",
            "seconds_frozen": r2[0][isec] if isec is not None and r2 else "",
        })
        print(f"[replay] {vol:28s} rows {n1}/{n2} diff_rows={n_diff_rows} cols={dict(diff_cols)} hash_same={hashes1==hashes2}")

    with open(os.path.join(TAB, "05_REG8_REPLAY_AUDIT.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(out)

    # 8-volume surface census from the frozen 8-volume truth file
    tr = list(csv.DictReader(open(W7, encoding="utf-8"), delimiter="\t"))
    cnt = collections.Counter(r["vol"] for r in tr)
    mat = list(csv.DictReader(open(MAT, encoding="utf-8"), delimiter="\t"))
    cnv2_scored = {r["vol"] for r in mat if r["tree"] == "CN-v2" and r["status"] == "ok"}
    alltrees_scored = collections.defaultdict(set)
    for r in mat:
        alltrees_scored[r["vol"]].add(r["tree"])
    surf = []
    for vol, n in cnt.items():
        tissue, species = VOL_META.get(vol, ("", ""))
        surf.append({
            "vol": vol, "tissue": tissue, "species": species, "n_clusters": n,
            "cnv2_scored_ok": int(vol in cnv2_scored),
            "trees_scored_on_this_vol": ";".join(sorted(alltrees_scored.get(vol, set()))),
            "in_reg28_corpus": int(os.path.exists(
                f"/mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir/{vol}/input.h5ad")),
        })
    surf.sort(key=lambda x: (-x["n_clusters"], x["vol"]))
    with open(os.path.join(TAB, "05_REG8_SURFACE_8VOL.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(surf[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(surf)
    print("\n[8-vol surface]")
    for s in surf:
        print(s)
    print("total clusters:", sum(cnt.values()), "| cnv2 scored:", sum(s["cnv2_scored_ok"] for s in surf))


if __name__ == "__main__":
    main()
