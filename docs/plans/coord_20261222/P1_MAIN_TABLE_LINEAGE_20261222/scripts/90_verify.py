#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""90 - independent verification of the KB-M1-P1 deliverables.

Checks (all FAIL -> non-zero exit):
  V1  MAIN_RESULT_TABLE.tsv == 08_score/FIVE_CATEGORY.tsv (3 arms x 2 weights, all five counts
      + wide/strict/coverage) and each row's five counts sum to the denominator
  V2  main table anchors equal disk values (commit, core sha, prereg sha, protocol sha, source sha)
  V3  SENSITIVITY_KEPT_SEPARATE.tsv: R0 rows == FIVE_CATEGORY; R1/R2 rows internally consistent;
      R1 cluster kb = 9/18, cell kb = 15424/22042 (recomputed from truth + label map + clusters);
      R2 strict == R0 strict and R2 wide == R1 wide; baseline auxiliary rows likewise
  V4  every sha in NUMBER_TO_SOURCE.tsv matches the file on disk; every number equals the
      value read from its source field
  V5  VIS_DECLARATION bar length invariant: bar length / track == wide_pct / 100 (S6), and the
      three printed readings equal FIVE_CATEGORY wide_pct (cluster)
  V6  re-run vis_fill on lineage.png: verdict S4 PASS (F1-F6 + A1)
  V7  every node artefact in LINEAGE_NODES.tsv exists and its recorded sha equals the disk sha

Writes VERIFY_REPORT.md + verify.log; exits 0 only if every check passes.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
import sys

import pandas as pd

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222"
STYLE = "/mnt/D/EyeKB/plans/figures_20261022/style"
CORE = "/mnt/D/EyeKB/mcp_server/eyekb_core.py"
PREREG = "/mnt/D/EyeKB/plans/coord_20261221/p0_4_prereg_20261221/PREREG_EXTERNAL_A4_GSE299152_v1.0.md"
EVALP = "/mnt/D/EyeKB/plans/coord_20261221/EVAL_PROTOCOL_M1_20261221.md"

log = []


def say(ok, tag, msg):
    log.append(f"{'PASS' if ok else 'FAIL'}  {tag:<4}  {msg}")
    print(log[-1])
    return ok


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


ok_all = True

# ---------- V1 ----------
five = pd.read_csv(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"), sep="\t", dtype=str)
main = pd.read_csv(os.path.join(OUT, "MAIN_RESULT_TABLE.tsv"), sep="\t", dtype=str)
five = five[five["arm"].isin(["kb", "tree_cnv2", "baseline"])].reset_index(drop=True)
ok = len(main) == 6 and len(five) == 6
for i in range(6):
    a, b = main.iloc[i], five.iloc[i]
    for col in ("arm", "weight", "denom", "n_same_cl", "n_subsumed", "n_mismatch", "n_abstain",
                "n_unmappable", "wide_n", "wide_pct", "strict_n", "strict_pct", "coverage_pct"):
        ok = ok and str(a[col]) == str(b[col])
    ok = ok and (sum(int(a[f"n_{v}"]) for v in ("same_cl", "subsumed", "mismatch", "abstain", "unmappable")) == int(a["denom"]))
    ok = ok and int(a["wide_n"]) == int(a["n_same_cl"]) + int(a["n_subsumed"])
    ok = ok and int(a["strict_n"]) == int(a["n_same_cl"])
    ok = ok and abs(float(a["wide_pct"]) - round(100 * int(a["wide_n"]) / int(a["denom"]), 2)) < 0.011
ok_all &= say(ok, "V1", "MAIN_RESULT_TABLE.tsv == FIVE_CATEGORY (6 rows, five counts sum to denom, pct recomputed)")

# ---------- V2 ----------
git_head = open(os.path.join(RUN, "logs/GIT_HEAD.txt")).read().strip()
core_sha = sha(CORE)
prereg_sha = sha(PREREG)
evalp_sha = sha(EVALP)
five_sha = sha(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"))
ok = (main["release_commit"] == git_head).all() and (main["core_sha256"] == core_sha).all() \
    and (main["prereg_sha256"] == prereg_sha).all() and (main["eval_protocol_sha256"] == evalp_sha).all() \
    and (main["source_table_sha256"] == five_sha).all()
ok_all &= say(ok, "V2", "main-table anchors == disk (commit %s, core %s, prereg %s, protocol %s, source %s)"
              % (git_head[:8], core_sha[:8], prereg_sha[:8], evalp_sha[:8], five_sha[:8]))

# ---------- V3 ----------
sens = pd.read_csv(os.path.join(OUT, "SENSITIVITY_KEPT_SEPARATE.tsv"), sep="\t", dtype=str)
truth = pd.read_csv(os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv"), sep="\t", dtype=str)
lm = pd.read_csv(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.tsv"), sep="\t", dtype=str).fillna("")
lmap = dict(zip(lm["label"], lm["cl_id"]))
cc = pd.read_csv(os.path.join(RUN, "08_score/cell_cluster.tsv"), sep="\t", dtype=str)
pc = pd.read_csv(os.path.join(RUN, "08_score/PER_CLUSTER.tsv"), sep="\t", dtype=str).fillna("")
df = truth.merge(cc, on="cell_id", how="inner")
df["truth_cl"] = df["author_label"].map(lambda x: lmap.get(x, ""))
kept_cl = "CL:1000432"

ok = True
for arm in ("kb", "baseline"):
    base = five[five["arm"] == arm].set_index("weight")
    kept = sorted(pc.loc[pc[f"{arm}_align_status"] == "kept_separate", "cluster"].tolist(), key=int)
    for weight in ("cluster", "cell"):
        for code in ("R0", "R1", "R2"):
            r = sens[(sens["arm"] == arm) & (sens["weight"] == weight) & (sens["reading_id"] == code)]
            ok = ok and len(r) == 1
            r = r.iloc[0]
            ok = ok and sum(int(r[f"n_{v}"]) for v in ("same_cl", "subsumed", "mismatch", "abstain", "unmappable")) == int(r["denom"])
            ok = ok and int(r["wide_n"]) == int(r["n_same_cl"]) + int(r["n_subsumed"])
            ok = ok and int(r["strict_n"]) == int(r["n_same_cl"])
        r0 = sens[(sens["arm"] == arm) & (sens["weight"] == weight) & (sens["reading_id"] == "R0")].iloc[0]
        b = base.loc[weight]
        for c in ("n_same_cl", "n_subsumed", "n_mismatch", "n_abstain", "n_unmappable", "wide_pct", "strict_pct"):
            ok = ok and str(r0[c]) == str(b[c])
        r1 = sens[(sens["arm"] == arm) & (sens["weight"] == weight) & (sens["reading_id"] == "R1")].iloc[0]
        r2 = sens[(sens["arm"] == arm) & (sens["weight"] == weight) & (sens["reading_id"] == "R2")].iloc[0]
        if weight == "cluster":
            same_add = int(pc.loc[pc["cluster"].isin(kept), "truth_cl"].eq(kept_cl).sum())
            unmap_add = int(pc.loc[pc["cluster"].isin(kept), "truth_cl"].eq("").sum())
            mism_add = int(pc.loc[pc["cluster"].isin(kept), "truth_cl"].ne(kept_cl).sum()) - unmap_add
            base_strict = int(base.loc["cluster", "strict_n"])
            ok = ok and int(r1["n_same_cl"]) == base_strict + same_add
            ok = ok and int(r2["n_same_cl"]) == base_strict
            ok = ok and int(r2["n_subsumed"]) == same_add
            ok = ok and int(r1["n_mismatch"]) == int(base.loc["cluster", "n_mismatch"]) + mism_add
            ok = ok and int(r1["n_unmappable"]) == int(base.loc["cluster", "n_unmappable"]) - same_add - mism_add
            ok = ok and int(r1["n_abstain"]) == int(base.loc["cluster", "n_abstain"])
            ok = ok and int(r1["n_unmappable"]) + int(r1["n_abstain"]) == 18 - int(r1["n_same_cl"]) - int(r1["n_mismatch"])
        else:
            cells_kept = df[df["cluster"].isin(kept)]
            same_add = int(cells_kept["truth_cl"].eq(kept_cl).sum())
            unmap_add = int(cells_kept["truth_cl"].eq("").sum())
            mism_add = len(cells_kept) - same_add - unmap_add
            base_strict = int(base.loc["cell", "strict_n"])
            base_abst = int(base.loc["cell", "n_abstain"])
            ok = ok and int(r1["n_same_cl"]) == base_strict + same_add
            ok = ok and int(r2["n_same_cl"]) == base_strict
            ok = ok and int(r2["n_subsumed"]) == same_add
            ok = ok and int(r1["n_mismatch"]) == int(base.loc["cell", "n_mismatch"]) + mism_add
            ok = ok and int(r1["n_abstain"]) == base_abst - len(cells_kept)
            ok = ok and int(r1["n_unmappable"]) == int(base.loc["cell", "n_unmappable"]) + unmap_add
        ok = ok and r2["wide_n"] == r1["wide_n"] and r2["strict_pct"] == r0["strict_pct"]
ok_all &= say(ok, "V3", "SENSITIVITY: R0 == FIVE_CATEGORY; R1/R2 recomputed from truth+labelmap (kb cluster 9/18, cell 15424/22042; baseline auxiliary consistent)")
r1k = sens[(sens["arm"] == "kb") & (sens["weight"] == "cluster") & (sens["reading_id"] == "R1")].iloc[0]
r1kc = sens[(sens["arm"] == "kb") & (sens["weight"] == "cell") & (sens["reading_id"] == "R1")].iloc[0]
ok_all &= say(int(r1k["n_same_cl"]) == 9 and int(r1k["denom"]) == 18 and int(r1kc["n_same_cl"]) == 15424 and int(r1kc["denom"]) == 22042,
              "V3b", "kb R1 headline: cluster 9/18 = %s%%, cell 15424/22042 = %s%%" % (r1k["wide_pct"], r1kc["wide_pct"]))

# ---------- V4 ----------
n2s = pd.read_csv(os.path.join(OUT, "NUMBER_TO_SOURCE.tsv"), sep="\t", dtype=str)
ok = True
sha_cache = {}
val_ok = True
json_cache = {}


def jload(p):
    if p not in json_cache:
        json_cache[p] = json.load(open(p, encoding="utf-8"))
    return json_cache[p]


def recompute_value(path, field):
    base = os.path.basename(path)
    if base == "DOWNLOAD_RECORD.tsv":
        lines = [l for l in open(path, encoding="utf-8").read().splitlines() if l.strip()]
        if field.startswith("rows"):
            return len(lines) - 1
        if field.startswith("sum(bytes_actual)"):
            rows = lines[1:]
            return sum(int(l.split("\t")[5]) for l in rows)
    if base == "A4_rds_meta_cols.tsv":
        rows = [l.split("\t") for l in open(path, encoding="utf-8").read().splitlines()[1:] if l.strip()]
        if field == "rows":
            return len(rows)
        col = field.split("col=")[1].split(" ")[0]
        return int([r[1] for r in rows if r[0] == col][0])
    if base == "BUILD_SUMMARY.json":
        d = jload(path)
        if field == "n_obs_blind":
            return d["n_obs_blind"]
        if field == "n_var_blind":
            return d["n_var_blind"]
        if field == "n_truth_cells":
            return d["n_truth_cells"]
        if field.startswith("barcode_alignment.rate"):
            return round(d["barcode_alignment"]["rate"] * 100)
    if base == "MODE_GATE.json":
        d = jload(path)
        arm = field.split("[")[1].split("]")[0]
        a = [x for x in d["arms"] if x["arm"] == arm][0]
        if field.endswith(".query.C1"):
            return a["query"]["C1"]
        if field.endswith(".query.C2"):
            return a["query"]["C2"]
        if field.endswith(".ref.ribo_detection_median"):
            return a["ref"]["ribo_detection_median"]
    if base == "LABEL_MAP_A4_v1.meta.json":
        return jload(path)[field]
    if base == "N_FROZEN.json":
        return jload(path)[field]
    if base == "FIVE_CATEGORY.tsv":
        rows = [l.split("\t") for l in open(path, encoding="utf-8").read().splitlines()]
        hdr = rows[0]
        if "weight=cell" in field:
            arm = field.split("arm=")[1].split(",")[0].strip()
            r = [x for x in rows[1:] if x[0] == arm and x[1] == "cell"][0]
            return int(r[hdr.index("denom")])
        if "wide_pct" in field:
            arm = field.split("arm=")[1].split(",")[0].strip()
            r = [x for x in rows[1:] if x[0] == arm and x[1] == "cluster"][0]
            return float(r[hdr.index("wide_pct")])
    if base == "MANIFEST.sha256":
        return sum(1 for ln in open(path, encoding="utf-8") if ln.strip() and not ln.startswith("#"))
    raise KeyError((base, field))


for _, r in n2s.iterrows():
    p = r["source_file"]
    if p not in sha_cache:
        sha_cache[p] = sha(p)
    ok = ok and sha_cache[p] == r["source_sha256"]
    try:
        exp = recompute_value(p, r["source_field"])
        got = float(r["value"])
        val_ok = val_ok and abs(float(exp) - got) < 0.005
    except KeyError:
        val_ok = False
ok_all &= say(ok and val_ok, "V4", "NUMBER_TO_SOURCE.tsv: %d rows, every source sha matches disk and every value recomputes from its field" % len(n2s))

# ---------- V5 ----------
vis = json.load(open(os.path.join(OUT, "VIS_DECLARATION.json"), encoding="utf-8"))
ok = True
for mk in vis["marks"]:
    arm = mk["key"].split("__")[1]
    pct = float(five[(five["arm"] == arm) & (five["weight"] == "cluster")]["wide_pct"].iloc[0])
    x0, y0, x1 = mk["geom"]
    L = x1 - x0
    track = 17.0
    ok = ok and abs(L / track * 100.0 - pct) < 0.05
for rd in vis["printed_readings"]:
    arm = rd["key"].replace("wide_", "").replace("_cluster", "")
    pct = float(five[(five["arm"] == arm) & (five["weight"] == "cluster")]["wide_pct"].iloc[0])
    ok = ok and abs(float(rd["value"]) - pct) < 1e-6
ok_all &= say(ok, "V5", "bar length invariant (S6): bar/track == wide_pct/100 for 3 arms; printed readings == FIVE_CATEGORY")

# ---------- V6 ----------
res = subprocess.run([sys.executable, os.path.join(STYLE, "vis_fill.py"), "--panel", os.path.join(OUT, "lineage.png"),
                      "--dec", os.path.join(OUT, "VIS_DECLARATION.json")], capture_output=True, text=True)
ok = res.returncode == 0 and "S4 PASS" in res.stdout
ok_all &= say(ok, "V6", "vis_fill on lineage.png: rc=%d, S4 %s" % (res.returncode, "PASS" if ok else "FAIL"))
log.append("--- vis_fill stdout ---")
log.extend(res.stdout.strip().splitlines())
log.append("--- end vis_fill ---")

# ---------- V7 ----------
nodes = pd.read_csv(os.path.join(OUT, "LINEAGE_NODES.tsv"), sep="\t", dtype=str).fillna("")
ok = True
n_art = 0
for _, r in nodes.iterrows():
    arts = r["artifacts"].split(";")
    shas = r["artifact_sha256"].split(";")
    ok = ok and len(arts) == len(shas)
    for a, s in zip(arts, shas):
        n_art += 1
        ok = ok and os.path.exists(a) and sha(a) == s
ok_all &= say(ok, "V7", "LINEAGE_NODES.tsv: %d artifacts exist and every recorded sha == disk sha" % n_art)

# ---------- write report ----------
with open(os.path.join(OUT, "VERIFY_REPORT.md"), "w", encoding="utf-8") as fh:
    fh.write("# KB-M1-P1 verification report\n\n")
    fh.write("Verifier: `scripts/90_verify.py` (independent re-read of every source file).\n\n")
    fh.write("```\n" + "\n".join(log) + "\n```\n\n")
    fh.write("Overall: **%s**\n" % ("ALL PASS" if ok_all else "FAIL"))
with open(os.path.join(OUT, "verify.log"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(log) + "\n")

print("\nOVERALL:", "ALL PASS" if ok_all else "FAIL")
sys.exit(0 if ok_all else 1)
