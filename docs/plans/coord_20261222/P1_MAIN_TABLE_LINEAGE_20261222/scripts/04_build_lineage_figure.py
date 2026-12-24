#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""04 - KB-M1-P1 deliverable 3: the one-page A4 data lineage figure.

Chain: A4 download files (sha) -> obs audit -> blind inputs -> domain gate ->
label map -> three arms -> score tables -> report. Every node carries the file
name and the sha256 prefix of the artifact it stands for; every printed number
is read from disk at build time and registered in NUMBER_TO_SOURCE.tsv.

Self-measured with the lab's fill gate (style/vis_fill.py, F1-F6 + A1):
the raster is written at 600 dpi so the millimetre metrics are the same ones the
gate uses. No text sits on a filled value band (bars are inside the S7 node with
the reading printed outside the bar end).

Outputs (in OUT):
  lineage.svg / lineage.png (600 dpi) / lineage.pdf
  LINEAGE_NODES.tsv        node -> artifacts -> full sha256 -> version -> readings
  NUMBER_TO_SOURCE.tsv     printed number -> source file : field -> recompute
  VIS_DECLARATION.json     mark book (bars) + text classes + word count
  FILL_GATE.log            vis_fill output for this raster
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
from matplotlib.textpath import TextPath  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402

RUN = "/mnt/D/EyeKB/plans/p0_4_external_run"
OUT = "/mnt/D/EyeKB/plans/coord_20261222/P1_MAIN_TABLE_LINEAGE_20261222"
STYLE = "/mnt/D/EyeKB/plans/figures_20261022/style"

INK = "#272727"
INK_SOFT = "#4D4D4D"
NEUTRAL_LIGHT = "#D8D8D8"
FILL_BOX = "#EDF1F5"
MAGNITUDE = "#0F4D92"
ACCENT = "#42949E"
SIGNAL = "#B64342"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rd(p):
    return open(p, encoding="utf-8").read()


import csv  # noqa: E402

# ---------------- read inputs from disk ----------------
dl = list(csv.DictReader(open(os.path.join(RUN, "01_download/DOWNLOAD_RECORD.tsv"), encoding="utf-8"), delimiter="\t"))
n_dl = len(dl)
bytes_dl = sum(int(r["bytes_actual"]) for r in dl)
gb_dl = round(bytes_dl / 1e9, 2)

meta_cols = list(csv.DictReader(open(os.path.join(RUN, "02_audit/A4_rds_meta_cols.tsv"), encoding="utf-8"), delimiter="\t"))
n_meta = len(meta_cols)
celltype_row = [r for r in meta_cols if r["col"] == "celltype"][0]
n_celltype_levels = int(celltype_row["n_unique"])
orig_row = [r for r in meta_cols if r["col"] == "orig.ident"][0]
n_donors = int(orig_row["n_unique"])

bs = json.load(open(os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json"), encoding="utf-8"))
n_obs = bs["n_obs_blind"]
n_var = bs["n_var_blind"]
n_truth = bs["n_truth_cells"]
align_rate = int(round(bs["barcode_alignment"]["rate"] * 100))
assert bs["author_label_columns_in_obs"] == 0 and bs["st5_pass"]

gate = json.load(open(os.path.join(RUN, "04_gate/MODE_GATE.json"), encoding="utf-8"))
g2 = [a for a in gate["arms"] if a["arm"] == "A4_CN-v2"][0]
g3 = [a for a in gate["arms"] if a["arm"] == "A4_CN-v3"][0]
C1 = g2["query"]["C1"]
C2 = g2["query"]["C2"]
C3 = g2["ref"]["ribo_detection_median"]
gate_state = g2["gate_state"]
alt_state = g3["gate_state"]

labmeta = json.load(open(os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json"), encoding="utf-8"))
n_labels = labmeta["labels"]
n_mapped = labmeta["mapped"]
n_unmappable = labmeta["unmappable"]

nfr = json.load(open(os.path.join(RUN, "08_score/N_FROZEN.json"), encoding="utf-8"))
N_CL = nfr["N_clusters"]

five = list(csv.DictReader(open(os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"), encoding="utf-8"), delimiter="\t"))
wide = {(r["arm"], r["weight"]): r["wide_pct"] for r in five}
N_CELL = [int(r["denom"]) for r in five if r["arm"] == "kb" and r["weight"] == "cell"][0]

manifest_entries = sum(1 for ln in open(os.path.join(RUN, "MANIFEST.sha256"), encoding="utf-8")
                       if ln.strip() and not ln.startswith("#"))

# sha of every artifact named on the canvas
P = {
    "download_record": os.path.join(RUN, "01_download/DOWNLOAD_RECORD.tsv"),
    "approval": os.path.join(RUN, "00_approval/APPROVAL_CHECK.txt"),
    "audit_d2046": os.path.join(RUN, "02_audit/A4_GSE299152_Donor2046_filtered_feature_bc_matrix.h5.h5ad.audit.tsv"),
    "audit_d2206": os.path.join(RUN, "02_audit/A4_GSE299152_Donor2206_filtered_feature_bc_matrix.h5.h5ad.audit.tsv"),
    "audit_d3748": os.path.join(RUN, "02_audit/A4_GSE299152_Donor3748_filtered_feature_bc_matrix.h5.h5ad.audit.tsv"),
    "rds_meta_cols": os.path.join(RUN, "02_audit/A4_rds_meta_cols.tsv"),
    "input_blind": os.path.join(RUN, "03_blind/A4/input_blind.h5ad"),
    "truth": os.path.join(RUN, "03_blind/A4/truth_per_cell.tsv"),
    "build_summary": os.path.join(RUN, "03_blind/A4/BUILD_SUMMARY.json"),
    "mode_gate": os.path.join(RUN, "04_gate/MODE_GATE.json"),
    "label_map": os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.tsv"),
    "label_meta": os.path.join(RUN, "08_score/LABEL_MAP_A4_v1.meta.json"),
    "n_frozen": os.path.join(RUN, "08_score/N_FROZEN.json"),
    "kb_report": os.path.join(RUN, "05_kb/A4_run1/annotation_evidence_report.json"),
    "tree_json": os.path.join(RUN, "06_tree/A4_CN-v2/tree_CN-v2.json"),
    "tree_map": os.path.join(RUN, "06_tree/A4_CN-v2/work/map.json"),
    "baseline_top1": os.path.join(RUN, "07_baseline/BASELINE_TOP1.tsv"),
    "baseline_meta": os.path.join(RUN, "07_baseline/BASELINE_META.json"),
    "five": os.path.join(RUN, "08_score/FIVE_CATEGORY.tsv"),
    "per_cluster": os.path.join(RUN, "08_score/PER_CLUSTER.tsv"),
    "table_b": os.path.join(RUN, "08_score/TABLE_B_endpoints.tsv"),
    "table_d": os.path.join(RUN, "08_score/TABLE_D_per_donor.tsv"),
    "table_e": os.path.join(RUN, "08_score/TABLE_E_binding.tsv"),
    "manifest": os.path.join(RUN, "MANIFEST.sha256"),
    "run_manifest": os.path.join(RUN, "RUN_MANIFEST.tsv"),
    "report": os.path.join(RUN, "09_report/REPORT_P0_4_A4_20261222.md"),
}
S = {k: sha(v) for k, v in P.items()}

# cross-check against the frozen RUN_MANIFEST registry where it lists the same file
rm = list(csv.DictReader(open(P["run_manifest"], encoding="utf-8"), delimiter="\t"))
rm_by_path = {r["path"]: r["sha256"] for r in rm}
for k in ("download_record", "input_blind", "truth", "mode_gate", "label_map", "n_frozen",
          "five", "per_cluster", "report", "baseline_top1", "kb_report", "tree_map"):
    assert rm_by_path[P[k]] == S[k], f"sha drift vs RUN_MANIFEST: {k}"
print("[04] 12 artifact shas cross-checked against RUN_MANIFEST.tsv: OK")

p8 = lambda k: S[k][:8]
KEEP = lambda k: S[k][:12]

# ---------------- geometry (mm) ----------------
W, H = 180.0, 61.0
M = 3.2
TOP_BAND = 3.9
ROW_GAP = 4.6
COL_GAP = 4.2
X0 = M
CW = W - 2 * M
BW = (CW - 3 * COL_GAP) / 4.0
ROWS_TOP = M + TOP_BAND
BH = (H - M - ROWS_TOP - ROW_GAP) / 2.0
col_x = [X0 + i * (BW + COL_GAP) for i in range(4)]
row_y = [ROWS_TOP, ROWS_TOP + BH + ROW_GAP]

pts_per_mm = 72.0 / 25.4

fig = plt.figure(figsize=(W / 25.4, H / 25.4), dpi=600)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)  # y increases downward, in mm
ax.axis("off")
plt.rcParams["svg.fonttype"] = "none"

TEXT_RECORDS = []   # (string, class) for the text-class declaration
MARKS = []
READINGS = []


def txt(x, y, s, size=6.0, weight="normal", color=INK, cls="label", ha="left", va="top"):
    t = ax.text(x, y, s, fontsize=size, fontweight=weight, color=color, ha=ha, va=va)
    TEXT_RECORDS.append({"string": s, "class": cls, "size_pt": size})
    TEXT_GEOM.append((x, y, s, size, weight, ha, cls))
    return t


TEXT_GEOM = []


def measure_mm(s, size, weight="normal"):
    fp = FontProperties(family="DejaVu Sans", weight=weight, size=size)
    return TextPath((0, 0), str(s), prop=fp).get_extents().width * 25.4 / 72.0


# ---------------- top band ----------------
txt(M, M + 0.4, "A4 = GSE299152 · data lineage · KB-M1-P1", size=7.6, weight="bold", cls="title")
txt(W - M, M + 1.0, "release 4c1782ee · core 21418c65 · prereg e3934d9c",
    size=6.0, color=INK_SOFT, ha="right")

# ---------------- node boxes ----------------
node_defs = [
    # (title, [body lines], file token for sha prefix line)
    ("1 · Download (A4)", [
        f"{n_dl} files · {bytes_dl/1e6:.0f} MB  (G0-1 approved)",
        "3 h5 (counts) + 1 rds (author meta)",
        "DOWNLOAD_RECORD.tsv",
        f"sha {p8('download_record')} · {n_dl} rows",
    ]),
    ("2 · obs audit OBS-1..4", [
        f"{n_meta} meta cols · celltype {n_celltype_levels} levels",
        f"{n_donors} donors · label col present",
        "A4_rds_meta_cols.tsv",
        f"sha {p8('rds_meta_cols')}",
    ]),
    ("3 · Blind inputs", [
        f"{n_obs:,} cells x {n_var:,} genes",
        f"truth {n_truth:,} · align {align_rate}%",
        f"input_blind.h5ad  sha {p8('input_blind')}",
    ]),
    ("4 · Domain gate", [
        f"A4 x CN-v2 → {gate_state}",
        f"C1 {C1} · C2 {C2} · C3 {C3}",
        f"CN-v3 → {alt_state} (diag)",
        f"MODE_GATE.json  sha {p8('mode_gate')}",
    ]),
    ("5 · Label map", [
        f"{n_labels} author labels → CL terms",
        f"{n_mapped} mapped · {n_unmappable} unmappable",
        "LABEL_MAP_A4_v1.tsv",
        f"sha {p8('label_map')} · proc {labmeta['procedure_sha256'][:8]}",
    ]),
    ("6 · Three arms", [
        "KB default · CN-v2 · marker base",
        f"N = {N_CL} clusters · {N_CELL:,} cells",
        f"N_FROZEN.json  sha {p8('n_frozen')}",
        f"kb report sha {p8('kb_report')}",
        f"tree map sha {p8('tree_map')}",
        f"baseline sha {p8('baseline_top1')}",
    ]),
    ("7 · Score tables", None),  # bars, filled below
    ("8 · Report", [
        "REPORT_P0_4_A4_20261222.md",
        f"sha {p8('report')}",
        f"MANIFEST {manifest_entries} entries",
        "five-cat · endpoints · per-donor",
    ]),
]

positions = []
for i in range(4):
    positions.append((col_x[i], row_y[0]))
for i in range(4):
    positions.append((col_x[i], row_y[1]))

for idx, ((title, lines), (bx, by)) in enumerate(zip(node_defs, positions)):
    ax.add_patch(Rectangle((bx, by), BW, BH, facecolor=FILL_BOX, edgecolor=INK_SOFT, linewidth=0.6, zorder=1))
    if lines is None:
        txt(bx + 1.7, by + 1.6, title, size=7.8, weight="bold", cls="title")
    else:
        block = 3.2 + len(lines) * 2.62
        y0 = by + max(1.6, (BH - block) / 2.0)
        txt(bx + 1.7, y0, title, size=7.8, weight="bold", cls="title")
    if lines is None:
        # S7: three bars (cluster-level wide_pct per arm), 0-100 % track
        bar_x0 = bx + 11.5
        track = 17.0
        bar_pad = 1.2
        for j, (arm, lab) in enumerate((("kb", "KB"), ("tree_cnv2", "CN-v2"), ("baseline", "base"))):
            v = float(wide[(arm, "cluster")])
            yy = by + 5.9 + j * 4.5
            txt(bx + 1.7, yy - 0.4, lab, size=6.2, color=INK, cls="label")
            ax.add_patch(Rectangle((bar_x0, yy), track, 1.5, facecolor="#FFFFFF", edgecolor=NEUTRAL_LIGHT,
                                   linewidth=0.5, zorder=2))
            L = track * v / 100.0
            ax.add_patch(Rectangle((bar_x0, yy), L, 1.5, facecolor=MAGNITUDE, edgecolor="none", zorder=3))
            MARKS.append({"id": f"wide_{arm}_bar", "kind": "bar",
                          "geom": [round(bar_x0, 2), round(yy, 2), round(bar_x0 + L, 2)],
                          "key": f"wide_pct__{arm}__cluster",
                          "note": "bar length = cluster-level wide_pct on a 0-100 track (track %.1f mm)" % track})
            txt(bar_x0 + track + 1.0, yy - 0.35, f"{v:.2f}%", size=6.0, color=INK, cls="reading")
            READINGS.append(("wide_%s_cluster" % arm, "%s cluster wide_pct" % arm, v,
                             P["five"], "FIVE_CATEGORY.tsv : arm=%s, weight=cluster, column wide_pct" % arm))
        txt(bx + 1.7, by + 18.6, f"FIVE_CATEGORY.tsv  sha {p8('five')}", size=6.0, color=INK, cls="label")
    else:
        yy = y0 + 3.2
        for ln in lines:
            txt(bx + 1.7, yy, ln, size=6.0, color=INK, cls="label")
            yy += 2.62

# ---------------- arrows ----------------
def arrow(p0, p1):
    ax.annotate("", xy=p1, xytext=p0,
                arrowprops=dict(arrowstyle="-|>,head_length=1.1,head_width=0.52", lw=0.8, color=INK,
                                shrinkA=0, shrinkB=0), zorder=4)


mid1 = row_y[0] + BH / 2.0
mid2 = row_y[1] + BH / 2.0
for i in range(3):
    arrow((col_x[i] + BW + 0.15, mid1), (col_x[i + 1] - 0.15, mid1))
    arrow((col_x[i] + BW + 0.15, mid2), (col_x[i + 1] - 0.15, mid2))

# wrap-around connector S4 (row1 col4) -> S5 (row2 col1)
x_s4 = col_x[3] + BW / 2.0
y_gap_mid = row_y[0] + BH + ROW_GAP / 2.0
x_s5 = col_x[0] + BW / 2.0
ax.plot([x_s4, x_s4], [row_y[0] + BH + 0.35, y_gap_mid], color=INK, lw=0.7, zorder=4)
ax.plot([x_s4, x_s5], [y_gap_mid, y_gap_mid], color=INK, lw=0.7, zorder=4)
arrow((x_s5, y_gap_mid), (x_s5, row_y[1] - 0.05))

# ---------------- geometry self-check (text fits its box / the canvas) ----------------
max_over = -1e9
for x, y, s, size, weight, ha, cls in TEXT_GEOM:
    w = measure_mm(s, size, weight)
    in_box = None
    for (bx, by) in positions:
        if bx <= x <= bx + BW and by <= y <= by + BH:
            in_box = (bx, by)
            break
    if in_box is not None:
        bx, by = in_box
        right = x + w if ha == "left" else x
        lim = bx + BW - 0.8
        over = right - lim
        max_over = max(max_over, over)
        assert over <= 0.05, f"text overflows box by {over:.2f} mm: {s!r}"
        assert y <= by + BH - 1.8, f"text below box bottom: {s!r} at {y:.1f} (box {by:.1f}+{BH:.1f})"
    else:
        left = x - w if ha == "right" else x
        right = x if ha == "right" else x + w
        assert left >= M - 0.05 and right <= W - M + 0.05, f"canvas overflow: {s!r} [{left:.1f},{right:.1f}]"
print("[04] text-fit self-check OK (worst in-box overflow %.2f mm)" % max_over)

# ---------------- outputs ----------------
png = os.path.join(OUT, "lineage.png")
svg = os.path.join(OUT, "lineage.svg")
pdf = os.path.join(OUT, "lineage.pdf")
fig.savefig(png, dpi=600, facecolor="white")
fig.savefig(svg, facecolor="white")
fig.savefig(pdf, facecolor="white")
plt.close(fig)

# ---------------- LINEAGE_NODES.tsv ----------------
nodes = [
    ("S1_download", 1, "A4 download files (4 files, G0-1 approved)",
     [P["download_record"], P["approval"]] + [os.path.join(RUN, "01_download/A4", r["file"]) for r in dl],
     "GSE299152 A4 3x h5 + 1x rds",
     f"n_files={n_dl}; bytes={bytes_dl}; GB={gb_dl}; per-file sha in DOWNLOAD_RECORD.tsv",
     "DOWNLOAD_RECORD.tsv (01_download)"),
    ("S2_obs_audit", 2, "obs audit OBS-1..4 (author per-cell label, donors, feature types)",
     [P["audit_d2046"], P["audit_d2206"], P["audit_d3748"], P["rds_meta_cols"]],
     "rds meta 10 cols: celltype (10 levels, per cell), orig.ident (3 donors), RNA_snn_res.1, Lectin_clusters",
     f"n_meta_cols={n_meta}; celltype_levels={n_celltype_levels}; donors={n_donors}; OBS-1..4 PASS",
     "A4_rds_meta_cols.tsv + A4_*.audit.tsv (02_audit)"),
    ("S3_blind", 3, "Blind input matrix + per-cell truth (barcode alignment 3/3 donors 100%)",
     [P["input_blind"], P["truth"], P["build_summary"]],
     "obs = sample/donor only (0 author-label columns); X = raw integer counts, Gene Expression only",
     f"n_obs={n_obs}; n_var={n_var}; n_truth={n_truth}; align_rate={align_rate}%",
     "BUILD_SUMMARY.json (03_blind/A4)"),
    ("S4_gate", 4, "Domain gate: A4 x CN-v2 COMPATIBLE (primary), A4 x CN-v3 OUT_OF_DOMAIN (diagnostic only)",
     [P["mode_gate"]],
     f"gate_script sha {g2['gate_script_sha256']}",
     f"C1={C1}; C2={C2}; C3={C3}; gate_state={gate_state}; alt_state={alt_state}",
     "MODE_GATE.json (04_gate)"),
    ("S5_label_map", 5, "Author label -> CL term map (8 mapped / 2 unmappable)",
     [P["label_map"], P["label_meta"]],
     f"resolve_label program sha {labmeta['procedure_sha256']}; OBO cl-base.obo sha {labmeta['cl_obo_sha256']}",
     f"labels={n_labels}; mapped={n_mapped}; unmappable={n_unmappable}",
     "LABEL_MAP_A4_v1.tsv + .meta.json (08_score)"),
    ("S6_arms", 6, "Three arms: KB default path / reference tree CN-v2 / fair marker baseline",
     [P["n_frozen"], P["kb_report"], P["tree_json"], P["tree_map"], P["baseline_top1"], P["baseline_meta"], P["per_cluster"]],
     "KB: run_pipeline default (zero-LLM, human/ocular_surface); tree: run_tree CN-v2; baseline: top-10 markers, 91 classes, argmax / lexicographic tie",
     f"N_clusters={N_CL}; n_cells_qc={nfr['n_cells_qc']}; cell_denom={N_CELL}",
     "N_FROZEN.json + PER_CLUSTER.tsv (08_score)"),
    ("S7_score", 7, "Score tables: five-category counts, endpoints, per-donor, paired 2x2, union upper bound",
     [P["five"], P["table_b"], P["table_d"], P["table_e"]],
     "five categories sum to N; wide = (same_cl+subsumed)/N; strict = same_cl/N (parallel only)",
     "cluster wide_pct: kb=%s; tree_cnv2=%s; baseline=%s" % (wide[("kb", "cluster")], wide[("tree_cnv2", "cluster")], wide[("baseline", "cluster")]),
     "FIVE_CATEGORY.tsv (08_score)"),
    ("S8_report", 8, "Frozen P0-4 report + run manifest",
     [P["report"], P["manifest"], P["run_manifest"]],
     "frozen reading; not edited by this card",
     f"report_sha={S['report']}; manifest_entries={manifest_entries}",
     "REPORT_P0_4_A4_20261222.md (09_report)"),
]

with open(os.path.join(OUT, "LINEAGE_NODES.tsv"), "w", encoding="utf-8") as fh:
    fh.write("node_id\torder\ttitle\tartifacts\tartifact_sha256\tversion_or_identity\tkey_readings\tsource_of_readings\n")
    for nid, order, title, arts, ver, readings, src in nodes:
        art_str = ";".join(arts)
        sha_str = ";".join(sha(a) for a in arts)
        fh.write("\t".join([nid, str(order), title, art_str, sha_str, ver, readings, src]) + "\n")

# ---------------- NUMBER_TO_SOURCE.tsv ----------------
n2s = []
n2s.append(("S1", "4 files", n_dl, P["download_record"], "rows (excluding header)", "count rows of DOWNLOAD_RECORD.tsv"))
n2s.append(("S1", "544 MB", bytes_dl, P["download_record"], "sum(bytes_actual) / 1e6", "sum the bytes_actual column in bytes"))
n2s.append(("S2", "10 cols", n_meta, P["rds_meta_cols"], "rows", "count rows of A4_rds_meta_cols.tsv"))
n2s.append(("S2", "celltype 10 levels", n_celltype_levels, P["rds_meta_cols"], "col=celltype : n_unique", "read the n_unique column for celltype"))
n2s.append(("S2", "3 donors", n_donors, P["rds_meta_cols"], "col=orig.ident : n_unique", "read the n_unique column for orig.ident"))
n2s.append(("S3", "26,628 cells", n_obs, P["build_summary"], "n_obs_blind", "json key n_obs_blind"))
n2s.append(("S3", "36,601 genes", n_var, P["build_summary"], "n_var_blind", "json key n_var_blind"))
n2s.append(("S3", "22,042 truth cells", n_truth, P["build_summary"], "n_truth_cells", "json key n_truth_cells"))
n2s.append(("S3", "align 100%", align_rate, P["build_summary"], "barcode_alignment.rate*100", "json path barcode_alignment.rate"))
n2s.append(("S4", "C1 0.924", C1, P["mode_gate"], "arms[A4_CN-v2].query.C1", "json arms[A4_CN-v2].query.C1"))
n2s.append(("S4", "C2 0.038", C2, P["mode_gate"], "arms[A4_CN-v2].query.C2", "json arms[A4_CN-v2].query.C2"))
n2s.append(("S4", "C3 0.828", C3, P["mode_gate"], "arms[A4_CN-v2].ref.ribo_detection_median", "json arms[A4_CN-v2].ref.ribo_detection_median"))
n2s.append(("S5", "10 author labels", n_labels, P["label_meta"], "labels", "json labels"))
n2s.append(("S5", "8 mapped", n_mapped, P["label_meta"], "mapped", "json mapped"))
n2s.append(("S5", "2 unmappable", n_unmappable, P["label_meta"], "unmappable", "json unmappable"))
n2s.append(("S6", "N = 18 clusters", N_CL, P["n_frozen"], "N_clusters", "json N_clusters"))
n2s.append(("S6", "22,042 labelled cells", N_CELL, P["five"], "arm=kb, weight=cell, column denom", "FIVE_CATEGORY.tsv row kb/cell denom"))
for arm, val in (("kb", wide[("kb", "cluster")]), ("tree_cnv2", wide[("tree_cnv2", "cluster")]), ("baseline", wide[("baseline", "cluster")])):
    n2s.append(("S7", "%s cluster wide_pct" % arm, val, P["five"], "arm=%s, weight=cluster, column wide_pct" % arm,
                "FIVE_CATEGORY.tsv row %s/cluster wide_pct" % arm))
n2s.append(("S8", "MANIFEST entries", manifest_entries, P["manifest"], "non-comment lines", "count non-comment lines of MANIFEST.sha256"))

with open(os.path.join(OUT, "NUMBER_TO_SOURCE.tsv"), "w", encoding="utf-8") as fh:
    fh.write("node\tprinted\tvalue\tsource_file\tsource_field\trecompute\tsource_sha256\n")
    for node, printed, val, path, field, how in n2s:
        fh.write("\t".join([node, printed, str(val), path, field, how, sha(path)]) + "\n")

# ---------------- VIS_DECLARATION.json ----------------
words = sum(1 for r in TEXT_RECORDS for w in r["string"].split() if any(c.isalpha() for c in w))
vis = {
    "panel": "lineage",
    "branch": "B3 lineage map",
    "words_budget": 60.0,
    "words": words,
    "canvas_mm": [W, H],
    "text_classes": TEXT_RECORDS,
    "marks": MARKS,
    "printed_readings": [{"key": k, "reading": t, "value": v, "source": p, "field": f} for k, t, v, p, f in READINGS],
    "rule": "lineage map: node identity strings + three value bars (cluster wide_pct on a 0-100 track); other node readings are annotations and are listed in NUMBER_TO_SOURCE.tsv",
}
json.dump(vis, open(os.path.join(OUT, "VIS_DECLARATION.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---------------- run the fill gate on the raster ----------------
log = os.path.join(OUT, "FILL_GATE.log")
with open(log, "w", encoding="utf-8") as fh:
    fh.write("# S4/S5 fill gate for the lineage diagram\n# cmd: style/vis_fill.py --panel lineage.png --dec VIS_DECLARATION.json\n\n")
res = subprocess.run([sys.executable, os.path.join(STYLE, "vis_fill.py"), "--panel", png,
                      "--dec", os.path.join(OUT, "VIS_DECLARATION.json"), "--log", log],
                     capture_output=True, text=True)
print(res.stdout)
print(res.stderr)
print("[04] vis_fill rc =", res.returncode, "| words:", words, "| marks:", len(MARKS))
json.dump({"vis_fill_rc": res.returncode, "words": words}, open(os.path.join(OUT, "FIGURE_GATE_RC.json"), "w"))
