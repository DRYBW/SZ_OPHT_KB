#!/usr/bin/env python3
"""Independent run · step 4 — figures straight from this run's own coordinates."""
import collections
import json
import os

import anndata as ad
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RUN = os.environ.get("CHOROID_RUN", "/mnt/D/CHOROID_CB_20261103/out/indep_20261208/run1")
OUT = os.environ.get("CHOROID_FIGS", "/mnt/D/CHOROID_CB_20261103/out/indep_20261208/report_case/figures")
os.makedirs(OUT, exist_ok=True)

a = ad.read_h5ad(os.path.join(RUN, "stage_a", "processed.h5ad"), backed="r")
U = np.asarray(a.obsm["X_umap_harmony"])
cl = a.obs["leiden"].astype(str).values
age = a.obs["age_month"].astype(str).values
tab = pd.read_csv(os.path.join(os.path.dirname(OUT), "comparison_table.csv"),
                  dtype={"cluster": str}).set_index("cluster")

clusters = sorted(set(cl), key=int)
cmap = plt.get_cmap("tab20")
colors = {c: cmap(i % 20) for i, c in enumerate(clusters)}

# ---- UMAP: two stacked panels (the report prints the upper and lower halves as
# Figure 7 and Figure 8, so each half must stand on its own)
def draw(ax, lab_map, order, title, legend_title, colors_):
    for k in order:
        m = lab_map == k
        if not m.any():
            continue
        ax.scatter(U[m, 0], U[m, 1], s=0.7, c=[colors_[k]], linewidths=0, rasterized=True)
    for c in clusters:
        m = cl == c
        if m.sum() > 50:
            ax.text(U[m, 0].mean(), U[m, 1].mean(), c, fontsize=6.5, ha="center", va="center",
                    color="black", weight="bold",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.7))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel("UMAP-1", fontsize=8); ax.set_ylabel("UMAP-2", fontsize=8)
    ax.set_title(title, fontsize=8.5)
    for s in ax.spines.values():
        s.set_linewidth(0.4)
    handles = [plt.Line2D([], [], marker="o", ls="", markersize=4, color=colors_[k],
                          label=f"{k} ({int((lab_map == k).sum()):,})") for k in order]
    ax.legend(handles=handles, fontsize=5.6, frameon=False, title=legend_title,
              title_fontsize=6, loc="center left", bbox_to_anchor=(1.005, 0.5),
              handletextpad=0.2, labelspacing=0.25)

kb_lab = np.array([tab.loc[c, "pred_top1"] if str(tab.loc[c, "pred_top1"]) not in ("nan", "") else "no call"
                   for c in cl])
tree_lab = np.array([tab.loc[c, "ref_cell_type"] for c in cl])
kb_order = [x for x in pd.unique(tab["pred_top1"].replace("", "no call").reindex(clusters).tolist())]
tree_order = [x for x in pd.unique(tab["ref_cell_type"].reindex(clusters).tolist())]
kb_cols = {k: plt.get_cmap("tab20")(i % 20) for i, k in enumerate(kb_order)}
tr_cols = {k: plt.get_cmap("tab20b")(i % 20) for i, k in enumerate(tree_order)}

fig, axes = plt.subplots(2, 1, figsize=(7.4, 11.6), dpi=200)
draw(axes[0], kb_lab, kb_order,
     f"Upper: {len(clusters)} clusters / {len(cl):,} nuclei, coloured by knowledge-base top-1 candidate",
     "top-1 candidate (nuclei)", kb_cols)
draw(axes[1], tree_lab, tree_order,
     "Lower: the same embedding, coloured by the reference tree's leaf assignment",
     "tree leaf (nuclei)", tr_cols)
fig.subplots_adjust(left=0.08, right=0.72, top=0.96, bottom=0.05, hspace=0.16)
fig.savefig(os.path.join(OUT, "umap_compare.png"), dpi=200)
plt.close(fig)

# ---- composition: cells per cluster, coloured by the arbitration outcome
fig, ax = plt.subplots(figsize=(7.2, 2.6), dpi=200)
vcol = {"C": "#2f7d4f", "R": "#3b6ea5", "D": "#b03a2e", "M": "#8c8c8c"}
n = [int((cl == c).sum()) for c in clusters]
bars = ax.bar(range(len(clusters)), n, color=[vcol.get(tab.loc[c, "verdict"], "#999999") for c in clusters],
              width=0.72, linewidth=0)
for i, v in enumerate(n):
    ax.text(i, v + max(n) * 0.01, f"{v/1000:.1f}k" if v >= 1000 else str(v),
            ha="center", va="bottom", fontsize=5.2)
ax.set_xticks(range(len(clusters)))
ax.set_xticklabels(clusters, fontsize=6)
ax.set_ylabel("nuclei", fontsize=7)
ax.tick_params(axis="y", labelsize=6)
ax.set_title("Cluster sizes, coloured by two-channel outcome  (green agree / blue related / red conflict / grey single-channel)",
             fontsize=7.2)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "cluster_composition.png"), dpi=200)

# ---- age split per cluster (this dataset is an ageing series: 3 / 6 / 21 months)
fig, ax = plt.subplots(figsize=(7.2, 2.6), dpi=200)
ages = ["3", "6", "21"]
acols = {"3": "#c9d6df", "6": "#7fa8c9", "21": "#2f5d8a"}
bottom = np.zeros(len(clusters))
for ag in ages:
    vals = np.array([int(((cl == c) & (age == ag)).sum()) / max(1, (cl == c).sum()) * 100 for c in clusters])
    ax.bar(range(len(clusters)), vals, bottom=bottom, color=acols[ag], label=f"{ag} mo",
           width=0.72, linewidth=0)
    bottom += vals
ax.set_xticks(range(len(clusters)))
ax.set_xticklabels(clusters, fontsize=6)
ax.set_ylabel("% of cluster", fontsize=7)
ax.set_ylim(0, 100)
ax.tick_params(axis="y", labelsize=6)
ax.legend(fontsize=6, frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.18))
ax.set_title("Age composition of each cluster", fontsize=7.2)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "age_composition.png"), dpi=200)

# ---- numbers for the markdown summary
rows = []
for c in clusters:
    m = cl == c
    rows.append({"cluster": c, "n": int(m.sum()),
                 "pct": round(m.mean() * 100, 2),
                 "age3": round(float((age[m] == "3").mean()) * 100, 1),
                 "age6": round(float((age[m] == "6").mean()) * 100, 1),
                 "age21": round(float((age[m] == "21").mean()) * 100, 1)})
pd.DataFrame(rows).to_csv(os.path.join(OUT, "cluster_age_table.tsv"), sep="\t", index=False)
print("figures written to", OUT)
print(pd.DataFrame(rows).to_string(index=False))
a.file.close()