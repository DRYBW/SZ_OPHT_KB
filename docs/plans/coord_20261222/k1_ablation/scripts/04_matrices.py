#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KB-K1-ABLATION / step 4: compact cross-tab matrices (A4 cluster x variant; changed 28vol rows)."""
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util as _ilu  # noqa: E402

sp = _ilu.spec_from_file_location("k1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                            "00_common.py"))
K1 = _ilu.module_from_spec(sp)
sp.loader.exec_module(K1)
T, W = K1.ROOT + "/tables", K1.ROOT + "/work"

rows = K1.read_tsv(T + "/T01_A4_LEDGER_K1_2X2.tsv")
by = {}
for r in rows:
    by.setdefault(r["cluster"], {})[r["variant"]] = r
out = []
for cid in sorted(by, key=int):
    d = by[cid]
    row = {"cluster": cid, "n_cells": d["K0"]["n_cells"],
           "reference_truth": d["K0"]["reference_truth"], "truth_cl": d["K0"]["truth_cl"]}
    for v in ("K0", "K1a", "K1b", "K1ab"):
        row["pred_" + v] = d[v]["new_prediction"]
        row["verdict_" + v] = d[v]["new_scoring_status"]
        row["incumbent_n_shared_" + v] = d[v]["best_incumbent_n_shared_this_variant"]
    row["changed"] = "yes" if any(d[v]["new_prediction"] != d["K0"]["new_prediction"]
                                  or d[v]["new_scoring_status"] != d["K0"]["new_scoring_status"]
                                  for v in ("K1a", "K1b", "K1ab")) else "no"
    out.append(row)
K1.write_tsv(T + "/T15_A4_CLUSTER_X_VARIANT_MATRIX.tsv", out)
print("T15 rows", len(out))

# 28-vol: clusters where ANY variant moved the top-1 or the verdict
r28 = K1.read_tsv(T + "/T07_CORPUS28_LEDGER_K1_2X2.tsv")
by28 = {}
for r in r28:
    by28.setdefault((r["dataset"], r["cluster"]), {})[r["variant"]] = r
out2 = []
for (vol, cid), d in by28.items():
    if not any(d[v]["top1_changed"] == "yes" or d[v]["scoring_changed"] == "yes"
               for v in ("K1a", "K1b", "K1ab")):
        continue
    row = {"vol": vol, "tissue": d["K0"]["tissue"], "cluster": cid,
           "n_cells": d["K0"]["n_cells"], "reference_truth": d["K0"]["reference_truth"],
           "truth_cl": d["K0"]["truth_cl"], "K0_prediction": d["K0"]["new_prediction"],
           "K0_status": d["K0"]["new_scoring_status"],
           "best_incumbent_n_shared": d["K0"]["best_incumbent_n_shared_K0"],
           "baseline_guard_incumbent": d["K0"]["baseline_guard_incumbent"]}
    for v in ("K1a", "K1b", "K1ab"):
        row["pred_" + v] = d[v]["new_prediction"]
        row["verdict_" + v] = d[v]["new_scoring_status"]
    out2.append(row)
K1.write_tsv(T + "/T16_CORPUS28_CHANGED_CLUSTERS_MATRIX.tsv", out2)
print("T16 rows", len(out2))
