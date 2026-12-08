#!/usr/bin/env python3
"""Run every registered tree once and report whether it runs.

This is a feasibility check, not an accuracy check: each tree is handed the
first N cells of a query matrix for its species, and the only question is
whether the engine loads that tree's precomputed statistics and marker set and
returns a call. What the call says about those cells is not interpreted.

Usage
  python verify_all_trees.py --matrix-human human.h5ad --matrix-mouse mouse.h5ad \
      --out verify.tsv [--n-cells 240] [--only TREE_ID ...]

Exit status is 0 only if every tree returned status "ok".
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
import traceback

W = os.path.dirname(os.path.abspath(__file__))
if W not in sys.path:
    sys.path.insert(0, W)

import run_tree as R          # noqa: E402
import tree_registry as TQ    # noqa: E402

COLUMNS = ["tree_id", "species", "matrix_source", "status", "n_cells", "top1",
           "p_top1", "result_hash", "seconds", "detail"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix-human", required=True)
    ap.add_argument("--matrix-mouse", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-cells", type=int, default=240,
                    help="cells taken from the front of the query matrix")
    ap.add_argument("--only", nargs="*", default=None, help="restrict to these tree_ids")
    ap.add_argument("--matrix-map", default=None,
                    help="JSON file mapping tree_id -> query matrix, for trees whose "
                         "gene space differs from the species default (e.g. Ensembl ids)")
    ap.add_argument("--workdir", default=None)
    a = ap.parse_args()

    matrices = {"human": a.matrix_human, "mouse": a.matrix_mouse}
    for sp, path in matrices.items():
        if not os.path.exists(path):
            raise SystemExit(f"missing {sp} query matrix: {path}")

    overrides = {}
    if a.matrix_map:
        import json
        with open(a.matrix_map) as fh:
            rel = json.load(fh)
        base = os.path.dirname(os.path.abspath(a.matrix_map))
        for tid, path in rel.items():
            overrides[tid] = path if os.path.isabs(path) else os.path.join(base, path)
            if not os.path.exists(overrides[tid]):
                raise SystemExit(f"matrix-map: missing file for {tid}: {overrides[tid]}")

    rows = TQ.load_registry()
    if a.only:
        wanted = set(a.only)
        rows = [r for r in rows if r["tree_id"] in wanted]
        missing = wanted - {r["tree_id"] for r in rows}
        if missing:
            raise SystemExit(f"unknown tree_id(s): {sorted(missing)}")

    print(f"registry: {len(rows)} trees | TREE_HOME={TQ.TREE_HOME}")
    print(f"engine interpreter: {R.PY} (exists={os.path.exists(R.PY)})")

    results = []
    for i, row in enumerate(rows, 1):
        tid = row["tree_id"]
        sp = (row.get("species") or "human").strip().lower()
        matrix = overrides.get(tid) or matrices.get(sp) or a.matrix_human
        source = "override" if tid in overrides else f"{sp} default"
        t0 = time.perf_counter()
        try:
            workdir = os.path.join(a.workdir, tid) if a.workdir else None
            out = R.run_tree(tid, matrix, n_cells=a.n_cells, workdir=workdir,
                             n_processors=8, tag="verify")
            status = out.get("status")
            detail = out.get("detail") or out.get("hint") or out.get("step") or ""
            rec = {"tree_id": tid, "species": sp, "matrix_source": source,
                   "status": status,
                   "n_cells": out.get("n_cells", ""), "top1": out.get("top1", ""),
                   "p_top1": out.get("p_top1", ""),
                   "result_hash": out.get("result_hash", ""), "detail": detail}
        except Exception:
            status = "exception"
            rec = {"tree_id": tid, "species": sp, "matrix_source": source,
                   "status": status, "n_cells": "",
                   "top1": "", "p_top1": "", "result_hash": "",
                   "detail": traceback.format_exc().strip().splitlines()[-1][:200]}
        rec["seconds"] = round(time.perf_counter() - t0, 1)
        results.append(rec)
        flag = "ok " if status == "ok" else "FAIL"
        print(f"[{i:2d}/{len(rows)}] {flag} {tid:22s} {rec['seconds']:6.1f}s "
              f"{str(rec['top1'])[:34]:34s} {str(rec['detail'])[:60]}", flush=True)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        for rec in results:
            w.writerow({k: rec.get(k, "") for k in COLUMNS})

    failed = [r for r in results if r["status"] != "ok"]
    print(f"\n{len(results) - len(failed)}/{len(results)} ok")
    if failed:
        for r in failed:
            print(f"  FAILED {r['tree_id']}: {r['status']} {r['detail']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())