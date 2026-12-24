#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CN-v4 (KB-CN-v4-DEV) step 5: run CN-v2 (replay) and CN-v4 trees on the 28-volume corpus
(28 `input.h5ad`, 1.49M cells) and store COMPACT per-cell leaf calls.

Why: the card asks for a 28-volume / 721-cluster paired regression. The frozen 28-volume
corpus carries NO cell->cluster table (oss_check_20261019/build_ledger.py §2: "无簇归属表"),
so a tree arm cannot be aggregated back to the 721 clusters without re-running stage_a
clustering.  We therefore store per-cell leaf calls for both arms; the scoring step pairs
them per cell and per (volume x author label) stratum.

Read-only w.r.t. all frozen artefacts.  Each volume's work directory (incl. the 0.5-2 GB
query.h5ad) is deleted after the compact per-cell table is written.
"""
import gzip
import json
import os
import shutil
import sys
import time

TREE_ENGINE = "/home/ubuntu/EYEKB_REPO/pipeline/choroid_tree_engine"
DEV = "/mnt/D/EyeKB/plans/coord_20261222/cn_v4_dev"
WD = "/mnt/D/EyeKB/plans/oss_check_20261019/dl/workdir"
OUT = f"{DEV}/07_reg28"

os.environ.setdefault("EYEKB_TREE_REGISTRY_TSV", f"{DEV}/registry/TREE_REGISTRY_DEVCNV4.tsv")
os.environ.setdefault("EYEKB_TREE_REGISTRY_JSON", f"{DEV}/registry/TREE_REGISTRY_DEVCNV4.json")
os.environ.setdefault("EYEKB_REFMARKERS_INDEX", f"{DEV}/registry/refmarkers_index_DEVCNV4.json")

sys.path.insert(0, TREE_ENGINE)
import run_tree as R  # noqa: E402

TREES = ("CN-v2", "CN-v4")
NPROC = 8


def cells_path(tree, vol):
    return f"{OUT}/cells/{tree}__{vol}.tsv.gz"


def dump_cells(map_json, outp):
    """per-cell (cell_id, leaf, p) from the extended result json."""
    res = json.load(open(map_json))
    tt = res["taxonomy_tree"]
    hlev = list(tt.get("hierarchy") or [k for k, v in tt.items()
                                       if isinstance(v, dict) and k != "metadata"])
    leaf_lv = hlev[-1]
    with gzip.open(outp, "wt", encoding="utf-8") as f:
        f.write("cell_id\tleaf\tp\n")
        for r in res["results"]:
            d = r[leaf_lv]
            f.write(f"{r.get('cell_id')}\t{d['assignment']}\t{d['bootstrapping_probability']}\n")


def main():
    os.makedirs(f"{OUT}/cells", exist_ok=True)
    os.makedirs(f"{OUT}/work", exist_ok=True)
    vols = sorted(d for d in os.listdir(WD) if os.path.exists(f"{WD}/{d}/input.h5ad"))
    rec_path = f"{OUT}/run_record.jsonl"
    done = set()
    if os.path.exists(rec_path):
        for ln in open(rec_path, encoding="utf-8"):
            r = json.loads(ln)
            if r.get("status") == "ok":
                done.add((r["tree"], r["vol"]))
    print(f"[start] volumes={len(vols)} already_done={len(done)}", flush=True)
    with open(rec_path, "a", encoding="utf-8") as rec:
        for vol in vols:
            for tree in TREES:
                if (tree, vol) in done and os.path.exists(cells_path(tree, vol)):
                    print(f"[skip] {tree} {vol}", flush=True)
                    continue
                wd = f"{OUT}/work/{tree}__{vol}"
                t0 = time.time()
                try:
                    out = R.run_tree(tree, f"{WD}/{vol}/input.h5ad", workdir=wd,
                                     n_processors=NPROC, tag=f"{tree}_{vol}")
                except Exception as e:  # noqa: BLE001
                    out = {"status": f"exception:{type(e).__name__}", "detail": str(e)[:500]}
                secs = round(time.time() - t0, 1)
                st = out.get("status")
                if st == "ok":
                    dump_cells(out["map_json"], cells_path(tree, vol))
                rec.write(json.dumps({"tree": tree, "vol": vol, "status": st, "seconds": secs,
                                      "n_cells": out.get("n_cells"),
                                      "result_hash": out.get("result_hash"),
                                      "input_digest": (out.get("input") or {}).get("input_digest"),
                                      "timings": out.get("timings"),
                                      "detail": str(out.get("detail") or out.get("step") or "")[:300]},
                                     ensure_ascii=False) + "\n")
                rec.flush()
                print(f"[{time.strftime('%H:%M:%S')}] {tree:6s} {vol:28s} {st} {secs}s "
                      f"n={out.get('n_cells')} hash={str(out.get('result_hash'))[:10]}", flush=True)
                if os.path.isdir(wd):
                    shutil.rmtree(wd, ignore_errors=True)
    print("[done]", flush=True)


if __name__ == "__main__":
    main()
