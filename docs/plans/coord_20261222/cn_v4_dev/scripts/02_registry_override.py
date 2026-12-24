#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 2: build a DEV-LOCAL tree-registry override (repo untouched).

The shipped repo registry (pipeline/choroid_tree_engine/TREE_REGISTRY.{tsv,json}) is NOT edited.
Instead we write a copy + one appended CN-v4 row into cn_v4_dev/registry/ and point the engine
at it with the documented env overrides:
    EYEKB_TREE_REGISTRY_TSV / EYEKB_TREE_REGISTRY_JSON / EYEKB_REFMARKERS_INDEX
(tree_registry.py reads these env vars; nothing in the repo changes.)
"""
import json
import os
import shutil

DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
ENG = "/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine"
TSV_SRC, JSON_SRC = f"{ENG}/TREE_REGISTRY.tsv", f"{ENG}/TREE_REGISTRY.json"
TSV_DST, JSON_DST = f"{DEV}/registry/TREE_REGISTRY_DEVCNV4.tsv", f"{DEV}/registry/TREE_REGISTRY_DEVCNV4.json"
IDX = f"{DEV}/registry/refmarkers_index_DEVCNV4.json"

os.makedirs(f"{DEV}/registry", exist_ok=True)

rows = open(TSV_SRC, encoding="utf-8").read().rstrip("\n").split("\n")
header = rows[0].split("\t")
assert all(r.split("\t")[0] != "CN-v4" for r in rows[1:]), "CN-v4 already registered"
new_row = {
    "tree_id": "CN-v4", "tissue": "cornea+ocular_surface+sclera", "species": "human",
    "stage": "adult", "scope_key": "cornea_ocularsurface", "status": "DEV",
    "n_ref_cells": "27040", "n_leaf": "22", "n_major": "9", "counting_mode": "log2CPM",
    "split_type": "independent", "ref_source": "cn_ref_v4.h5ad (CN-v2 + corneal epithelial sub-leaves from author_cell_type)",
    "hierarchy_depth": "2",
}
assert set(new_row) == set(header), (set(new_row) ^ set(header))
open(TSV_DST, "w", encoding="utf-8").write("\n".join(rows + ["\t".join(new_row[h] for h in header)]) + "\n")

det = json.load(open(JSON_SRC, encoding="utf-8"))
pt = json.load(open(f"{DEV}/work/build_cn_v4_meta.json", encoding="utf-8"))
leaves = sorted(__import__("pandas").read_csv(f"{DEV}/tables/T01_CN_V4_PER_LEAF.tsv", sep="\t")["leaf"].astype(str))
det["CN-v4"] = {"precomp": {
    "built_at": "2026-12-22-17-42-17", "engine_version": "1.7.5",
    "file": f"{DEV}/precomp_cn_v4.h5",
    "hierarchy": ["majorclass", "cell_type"], "layer": "X",
    "leaf_names": leaves, "levels": ["majorclass", "cell_type"],
    "n_leaf": len(leaves), "n_major": 9, "normalization": "log2CPM",
    "single_level": False, "size": os.path.getsize(f"{DEV}/precomp_cn_v4.h5"),
}}
json.dump(det, open(JSON_DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"CN-v4": f"{DEV}/cn_ref_markers_v4"}, open(IDX, "w", encoding="utf-8"), indent=1)
print("wrote", TSV_DST, JSON_DST, IDX)
print("n_leaf", len(leaves))
