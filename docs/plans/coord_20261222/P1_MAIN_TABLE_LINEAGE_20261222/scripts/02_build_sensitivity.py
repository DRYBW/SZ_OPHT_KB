#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""02 - KB-M1-P1 deliverable 2: the parallel sensitivity reading for the frozen
`kept_separate` alignment decision (NON-preregistered, single column, does not
change the main verdict).

Fact: the KB top candidate of clusters 4 and 9 is `conjunctival epithelial cell`
(= CL:1000432, the same CL term as the author label `Conj. ep.`), but the frozen
alignment artifact marks that name `kept_separate` (cl_id = None, because it is
the parent of three production layer descriptors) -> scored `unmappable`.

Two readings, each computed at cluster level and cell level:
  R1_PARENT_IDENTITY_AS_SAME_CL          treat the parent term as same_cl
  R2_SUBSUMED_WE_COARSER_SINGLE_COLUMN   same items in one separate `subsumed`
                                         column (wide counts them, strict does not)

The main track R0 (frozen) is repeated as a reference row in the same file.

Arms: kb = the requested sensitivity arm.
      baseline = AUXILIARY (the same kept_separate artifact also hits 5 baseline
                 clusters: 4,6,7,8,9) - reported for completeness, clearly marked.

All numbers are recomputed from disk:
  03_blind/A4/truth_per_cell.tsv, 08_score/cell_cluster.tsv,
  08_score/PER_CLUSTER.tsv, 08_score/FIVE_CATEGORY.tsv, 08_score/LABEL_MAP_A4_v1.tsv,
  /home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json
The frozen ontology ruler is the same used by the score run (s0_common.relate, cl-base.obo).

Output: SENSITIVITY_KEPT_SEPARATE.tsv
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import sys

import pandas as pd

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222"
ALIGN = "/home/ubuntu/EYEKB_REPO/kb/markers/markers_cl_alignment_v2_unified.json"
sys.path.insert(0, "/mnt/D/EyeKB/plans/eye_merge_20261207/s0_baseline/scripts")
import s0_common as SC  # noqa: E402

terms = SC.load_cl(SC.OBO_BASE)
memo = {}
VERDICTS = ["same_cl", "subsumed", "mismatch", "abstain", "unmappable"]


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pct(a, b):
    return round(100.0 * a / b, 2) if b else float("nan")


align = json.load(open(ALIGN, encoding="utf-8"))["labels"]

truth = pd.read_csv(os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv"), sep="\t", dtype=str)
lm = pd.read_csv(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.tsv"), sep="\t", dtype=str).fillna("")
lmap = dict(zip(lm["label"], lm["cl_id"]))
cc = pd.read_csv(os.path.join(RUN, "08_score/cell_cluster.tsv"), sep="\t", dtype=str)
pc = pd.read_csv(os.path.join(RUN, "08_score/PER_CLUSTER.tsv"), sep="\t", dtype=str).fillna("")
five = pd.read_csv(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"), sep="\t", dtype=str)

df = truth.merge(cc, on="cell_id", how="inner")
assert len(df) == len(truth) == 22042, f"join lost cells: {len(df)}"
df["truth_cl"] = df["author_label"].map(lambda x: lmap.get(x, ""))

# the kept_separate label and its observed CL term (from the frozen alignment artifact)
KEPT = {name: rec for name, rec in align.items()
        if isinstance(rec, dict) and rec.get("status") == "kept_separate"}
assert list(KEPT) == ["conjunctival epithelial cell"], KEPT.keys()
kept_name, kept_rec = next(iter(KEPT.items()))
kept_cl = kept_rec["cl_id_observed"]
assert kept_cl == "CL:1000432"


def arm_tables(arm):
    """Return (cluster-level base verdict dict, per-cluster pred dict, kept cluster set, kept-cluster truth)."""
    pred_col = f"{arm}_pred_cl"
    st_col = f"{arm}_align_status"
    v_col = f"{arm}_verdict"
    base_v = dict(zip(pc["cluster"], pc[v_col]))
    pred = dict(zip(pc["cluster"], pc[pred_col]))
    kept = set(pc.loc[pc[st_col] == "kept_separate", "cluster"])
    return base_v, pred, kept


def cluster_verdicts(arm, reading):
    base_v, pred, kept = arm_tables(arm)
    out = {}
    for _, r in pc.iterrows():
        cl = r["cluster"]
        if cl in kept and reading != "R0":
            tcl = r["truth_cl"]
            if not tcl:
                v = "unmappable"
            else:
                v = SC.relate(tcl, kept_cl, terms, memo)
            if reading == "R2" and v == "same_cl":
                v = "subsumed"
            out[cl] = v
        else:
            out[cl] = base_v[cl]
    return out


def cell_verdicts(arm, reading):
    base_v, pred, kept = arm_tables(arm)
    out = []
    for cl, tcl in zip(df["cluster"], df["truth_cl"]):
        if cl in kept:
            if not tcl:
                v = "unmappable"
            else:
                v = SC.relate(tcl, kept_cl, terms, memo)
            if reading == "R2" and v == "same_cl":
                v = "subsumed"
            out.append(v)
        else:
            p = pred.get(cl, "")
            if not p:
                out.append("abstain")
            elif not tcl:
                out.append("unmappable")
            else:
                out.append(SC.relate(tcl, p, terms, memo))
    return out


def base_cell_verdicts(arm):
    _, pred, _ = arm_tables(arm)
    out = []
    for cl, tcl in zip(df["cluster"], df["truth_cl"]):
        p = pred.get(cl, "")
        if not p:
            out.append("abstain")
        elif not tcl:
            out.append("unmappable")
        else:
            out.append(SC.relate(tcl, p, terms, memo))
    return out


# ---- verify the recompute reproduces FIVE_CATEGORY for kb and baseline (both weights) ----
for arm in ("kb", "baseline"):
    for weight, verdicts, denom in (
        ("cluster", list(dict(cluster_verdicts(arm, "R0")).values()), len(pc)),
        ("cell", base_cell_verdicts(arm), len(df)),
    ):
        c = collections.Counter(verdicts)
        ref = five[(five["arm"] == arm) & (five["weight"] == weight)].iloc[0]
        for v in VERDICTS:
            assert c.get(v, 0) == int(ref[f"n_{v}"]), (
                f"recompute mismatch {arm}/{weight}/{v}: {c.get(v, 0)} vs {ref[f'n_{v}']}")
print("[02] base recompute matches FIVE_CATEGORY for kb and baseline (cluster + cell)")

rows = []
for arm, role in (("kb", "primary_sensitivity_arm"), ("baseline", "auxiliary_same_artifact")):
    base_v = arm_tables(arm)[0]
    _, _, kept = arm_tables(arm)
    kept_sorted = sorted(kept, key=int)
    for code, label, reading in (
        ("R0", "main_frozen_track (as scored, for reference)", "R0"),
        ("R1", "parent identity treated as same_cl", "R1"),
        ("R2", "single column: subsumed=we_coarser (strict unchanged)", "R2"),
    ):
        for weight in ("cluster", "cell"):
            if reading == "R0":
                if weight == "cluster":
                    verdicts = [base_v[cl] for cl in pc["cluster"]]
                    denom = len(pc)
                else:
                    verdicts = base_cell_verdicts(arm)
                    denom = len(df)
            else:
                if weight == "cluster":
                    verdicts = [cluster_verdicts(arm, reading)[cl] for cl in pc["cluster"]]
                    denom = len(pc)
                else:
                    verdicts = cell_verdicts(arm, reading)
                    denom = len(df)
            c = collections.Counter(verdicts)
            n = {v: int(c.get(v, 0)) for v in VERDICTS}
            assert sum(n.values()) == denom
            wide_n = n["same_cl"] + n["subsumed"]
            strict_n = n["same_cl"]
            # delta vs main track (same arm, same weight)
            if reading == "R0":
                delta_same = delta_wide = 0
                changed = ""
                main_flag = "YES"
                note = ("main track (preregistered; not changed by this file)"
                        if arm == "kb" else "main track of the auxiliary arm")
            else:
                base_cnt = collections.Counter(
                    [base_v[cl] for cl in pc["cluster"]] if weight == "cluster" else base_cell_verdicts(arm))
                delta_same = n["same_cl"] - int(base_cnt.get("same_cl", 0))
                delta_wide = wide_n - (int(base_cnt.get("same_cl", 0)) + int(base_cnt.get("subsumed", 0)))
                changed = ",".join(kept_sorted)
                main_flag = "NO"
                note = ("non-preregistered parallel reading; main track unchanged"
                        if arm == "kb" else
                        "non-preregistered parallel reading, auxiliary arm; main track unchanged")
            rows.append(dict(
                arm=arm, arm_role=role, reading_id=code, reading_label=label, weight=weight,
                denom=denom, n_same_cl=n["same_cl"], n_subsumed=n["subsumed"], n_mismatch=n["mismatch"],
                n_abstain=n["abstain"], n_unmappable=n["unmappable"],
                wide_n=wide_n, wide_pct=pct(wide_n, denom), strict_n=strict_n, strict_pct=pct(strict_n, denom),
                coverage_pct=pct(denom - n["abstain"] - n["unmappable"], denom),
                changed_clusters=changed, delta_same_cl=delta_same, delta_wide_n=delta_wide,
                subsumed_direction=("we_coarser" if code == "R2" else ""),
                is_main_track=main_flag, note=note))

tab = pd.DataFrame(rows)
tab.to_csv(os.path.join(OUT, "SENSITIVITY_KEPT_SEPARATE.tsv"), sep="\t", index=False)
print(tab[tab["arm"] == "kb"][["reading_id", "weight", "n_same_cl", "n_subsumed", "n_mismatch", "n_abstain",
                               "n_unmappable", "wide_pct", "strict_pct", "coverage_pct"]].to_string(index=False))
print("kept_separate label:", kept_name, "-> cl_id_observed", kept_cl,
      "| kb kept clusters:", sorted(arm_tables('kb')[2], key=int),
      "| baseline kept clusters:", sorted(arm_tables('baseline')[2], key=int))
print("[02] wrote SENSITIVITY_KEPT_SEPARATE.tsv")
