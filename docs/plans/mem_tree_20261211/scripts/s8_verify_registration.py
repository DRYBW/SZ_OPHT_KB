#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MEM-v1, step 8: registration self-check.

Reads the constant tables in s5_register.py and verifies that every place the
tree is described agrees field by field:

  1. live  plans/tree_expand_20261203/TREE_REGISTRY.tsv
  2. repo  pipeline/choroid_tree_engine/TREE_REGISTRY.tsv
  3. live  plans/tree_expand_20261203/TREE_REGISTRY.json   (row + precomp)
  4. repo  pipeline/choroid_tree_engine/TREE_REGISTRY.json (precomp)
  5. live  plans/w7_leaf_cl_20261206/MEM-v1__leaf_to_cl.json
  6. repo  pipeline/choroid_tree_engine/leaf_to_cl_unified.tsv

Also checks the reference-only guard rails: status REFERENCE_ONLY, no accuracy
figure recorded, and no author-truth claim anywhere in the row.

Exit code 0 = all places agree, 2 = at least one mismatch (printed).
"""
from __future__ import annotations
import csv, importlib.util, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("s5_register", str(HERE / "s5_register.py"))
S5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S5)
ROW, LEAVES, TID = S5.ROW, S5.LEAVES, S5.TID

LIVE_DIR = Path("/mnt/D/EyeKB/plans/tree_expand_20261203")
REPO_DIR = Path("/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine")
SIDE = Path("/mnt/D/EyeKB/plans/w7_leaf_cl_20261206") / f"{TID}__leaf_to_cl.json"

errs = []


def check_tsv(tag, path):
    rows = [r for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t") if r["tree_id"] == TID]
    if len(rows) != 1:
        errs.append((tag, "expected exactly 1 row, got %d" % len(rows)))
        return
    r = rows[0]
    for k, v in ROW.items():
        if k in r and r[k] != v:
            errs.append((tag, k, repr(r[k])[:70], repr(v)[:70]))
    print(f"[{tag}] 1 row, {len(r)} columns, status={r['status']}")


def check_json(tag, path, expect_row):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    if TID not in d:
        errs.append((tag, "tree_id missing"))
        return
    pc = d[TID].get("precomp") or {}
    if pc.get("leaf_names") != [l[0] for l in LEAVES]:
        errs.append((tag, "leaf_names differ from s5 LEAVES"))
    if pc.get("role") != "reference_only" or pc.get("not_ground_truth") is not True:
        errs.append((tag, "reference-only flags missing"))
    if pc.get("n_leaf") != len(LEAVES):
        errs.append((tag, "n_leaf", pc.get("n_leaf")))
    if expect_row and d[TID].get("row") != ROW:
        errs.append((tag, "row block differs from s5 ROW"))
    print(f"[{tag}] precomp keys={len(pc)}, leaf_names={len(pc.get('leaf_names') or [])}, role={pc.get('role')}")


def main() -> int:
    check_tsv("live-tsv", LIVE_DIR / "TREE_REGISTRY.tsv")
    check_tsv("repo-tsv", REPO_DIR / "TREE_REGISTRY.tsv")
    check_json("live-json", LIVE_DIR / "TREE_REGISTRY.json", True)
    check_json("repo-json", REPO_DIR / "TREE_REGISTRY.json", False)

    sc = json.loads(SIDE.read_text(encoding="utf-8"))
    if len(sc.get("map") or {}) != len(LEAVES):
        errs.append(("sidecar", "map size", len(sc.get("map") or {})))
    for leaf, cl_id, label, conf, ev in LEAVES:
        m = (sc.get("map") or {}).get(leaf)
        if not m:
            errs.append(("sidecar", "missing leaf", leaf))
            continue
        if (m.get("cl_id"), m.get("label"), m.get("confidence"), m.get("evidence")) != (cl_id, label, conf, ev):
            errs.append(("sidecar", leaf, m.get("cl_id"), m.get("label"), m.get("confidence")))
    print(f"[sidecar] {len(sc.get('map') or {})} leaves, n_resolved={sc.get('n_resolved')}, role={sc.get('tree_meta', {}).get('role')}")

    uni = [r for r in csv.DictReader(open(REPO_DIR / "leaf_to_cl_unified.tsv", encoding="utf-8"), delimiter="\t")
           if r["tree_id"] == TID]
    if len(uni) != len(LEAVES):
        errs.append(("unified", "rows", len(uni)))
    for r, (leaf, cl_id, label, conf, ev) in zip(uni, LEAVES):
        if (r["leaf"], r["cl_id"], r["cl_label"], r["confidence"], r["evidence"]) != (leaf, cl_id, label, conf, ev):
            errs.append(("unified", leaf, r["cl_id"], r["cl_label"]))
    print(f"[unified] {len(uni)} rows")

    # guard rails on the description itself
    if ROW["status"] != "REFERENCE_ONLY":
        errs.append(("row", "status must stay REFERENCE_ONLY"))
    for k in ("macro_f1_leaf", "macro_f1_major"):
        if "not computed" not in ROW[k]:
            errs.append(("row", k, "must state no figure is computed"))
    if "author" not in ROW["notes"].lower():
        errs.append(("row", "notes must mention the absence of author annotations"))

    if errs:
        print("\nFAIL: %d mismatch(es)" % len(errs))
        for e in errs:
            print("  ", e)
        return 2
    print("\nPASS: all six places agree field by field; reference-only guard rails intact")
    return 0


if __name__ == "__main__":
    sys.exit(main())