# Marker panel change, 2026-12-11: MYL9 and TPM2 moved out of the myofibroblast score

Caliber: the same standard as comparable published work (general bioinformatics practice); no stricter
threshold is introduced, and the strict variant is reported alongside rather than used to drive a
negative call.

## What changed

`kb/markers/markers_membrane_v1.json` gains a `scoring_exclude` block:

    "scoring_exclude": {"Myofibroblast": ["MYL9", "TPM2"]}

The `markers` lists are unchanged, so both genes remain visible as part of the display set. Consumers that
score a cluster must subtract `scoring_exclude` from the panel; consumers that display markers keep using
`markers` as before. `scripts/baselines/annotate_gse245561.py` does both, and writes the excluded genes that
a winning class actually matched into an `excluded_genes_hit` column so the decision stays auditable.

## Why these two genes

Measured in GSE165784 on raw counts, cluster means in UMI per cell, myofibroblast cluster (C06) against the
pericyte control cluster (C14): MYL9 19.08 vs 12.59, TPM2 14.91 vs 8.48. Neither separates a myofibroblast
from a pericyte, and MYL9 is expressed in 77% of Müller cells in the same dataset. A gene that is high in
two of the classes it is supposed to separate cannot contribute to a positive call. The discriminating
evidence for C06 does not involve either gene: POSTN 32.76 vs 3.24, CTHRC1 5.90 vs 0.18, COL1A1 67.65 vs
18.33, with MYH11 at 0.79 UMI and RGS5 at 1.90 against 38.95 in the pericyte control.

## The tie problem this exposed

Demoting the two genes was not a cosmetic edit. On the first run with the shortened panel, cluster 17 of
GSE245561 flipped from Myofibroblast to Fibroblast. The flip was not driven by evidence: neither excluded
gene appears in that cluster's top markers, and its hit count was 5 before and after. It flipped because the
ranking rule breaks ties by panel length, largest first, so shrinking the myofibroblast panel from 12 genes
to 10 handed a 5-versus-5 tie to the 11-gene fibroblast panel. Preferring the larger panel on a tie
systematically prefers the less specific class.

The same rule is why cluster 7, 92 cells whose top markers are HBA1, HBB, HBA2, ALAS2, AHSP and CA1, was
labelled `Mac_DAM_LAM`. It has zero hits in every panel; the tie was 0 versus 0 and the tie-break picked a
macrophage class. A pure erythroid cluster was silently reported as macrophages.

The script now emits a separate `kb_call` field: the class name when the hit count is unique, `TIE:<classes>`
when the top hit count is shared, and `UNDECIDED:no_panel_hit` when nothing matched. `kb_top1` is retained as
the mechanical ranking and must not be quoted on its own. This is a disclosure change, not a threshold
change: no new cut-off is introduced, and the two affected clusters are now reported as undecidable rather
than decided by a tie-break.

## Delta on the delivered cohort table

Twenty clusters, three affected, all others byte-identical:

| cluster | cells | delivered | MYL9/TPM2 removed only | removed plus tie disclosure |
|---|---|---|---|---|
| C9 | 576 | Myofibroblast 10/12 | Myofibroblast 8/10 | Myofibroblast 8/10 |
| C17 | 163 | Myofibroblast 5/12 | Fibroblast 5/11 (silent flip) | TIE:Fibroblast\|Myofibroblast 5/11 |
| C7 | 92 | Mac_DAM_LAM 0/17 (silent error) | Mac_DAM_LAM 0/17 | UNDECIDED:no_panel_hit |

`cluster_markers.tsv` is byte-identical across all three runs, so the clustering is deterministic and every
difference above comes from the scoring rule alone. Against the only available truth anchor, the paper's
four coarse classes, all three states agree: C9 and C17 are stromal in every version, and C7 is outside the
anchor's vocabulary in every version. What changes is that a wrong call becomes an explicit non-call.

## Effect on the MEM-v1 reference tree

C17 supplies 163 of the myofibroblast leaf's 1,008 cells, 16.2%. Its own panel call is now a tie, so the
question was whether the leaf must be rebuilt without it. Cosine between the leaf centroid with and without
C17 is 0.998372, the top-50 gene lists overlap 49 of 50, the discriminating genes move by 11-14%, and C17's
own centroid sits at cosine 0.9647 to the rest of the leaf. The leaf is not heterogeneous because of this
cluster, so no rebuild is triggered; the seed cluster's tie is recorded here and in the tree's declaration
rather than smoothed over.

## Repository note

The working tree carried `APOD` in the `Fibroblast` panel together with a provenance entry describing the
STEP-B restoration after the 2026-12-02 pruning, while the repository copy never had it and no commit ever
touched that gene. The delivered cohort table was produced from the working tree, so the repository copy was
brought to the working-tree state in the same commit. The two copies of the panel file are now byte-identical
(`a5ec3b324820ecc582a8cbbbf819db5b33b89db02bcaf512cdcc6f54aeab5045`).