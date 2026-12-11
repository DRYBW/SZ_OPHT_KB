# MEM-v1 — a reference tree for fibrovascular and epiretinal membranes

Date: 2026-12-11
Tree id: `MEM-v1`
Asset root: `/mnt/D/EyeKB/plans/mem_tree_20261211/` (assets are not committed; scripts and this note are)
Registry status: `REFERENCE_ONLY` — runnable only by explicit `tree_id=MEM-v1`; never selected by tissue routing.

## 1. Why it exists

None of the 31 registered trees can express `myofibroblast`. `RPE-v7` has `fibroblast`;
`ON-v3` has `Fibroblast::fibroblast`; `RET-HRCA-800pc-v1` has no stromal leaf at all. The
consequence is not a wrong call — missing-leaf handling reports `tree_not_covered` — but the
cluster is left with a single channel of evidence (the marker panel) and no independent second
channel to cross-check it.

## 2. What it is built from

Two sets of surgically obtained membranes, re-annotated in-house:

| Source | Tissue | Cells | Donors |
|---|---|---|---|
| GSE245561 | PDR fibrovascular membrane | 8,960 | 4 |
| GSE294329 | PVR epiretinal membrane | 24,816 | 5 |

Reference matrix `ref_MEM-v1_counts.h5ad`: **15,783 cells / 14 leaves / 23,373 genes**. The gene
space is the intersection of the two annotations; GSE245561 carries an older release
(`AARS`), GSE294329 a newer one (`AARS1`), so about 13k renamed/novel identifiers drop out. All
80 diagnostic markers used here are present.

Two construction rules, fixed before any result was inspected:

* **Per-gene adjudication.** Leaf identity is decided from single-gene detection rates, never from
  panel-group averages — genes such as `MYL9`, `TPM2` and `VCAN` are broadly expressed and inflate
  group means.
* **Donor coverage at leaf level.** Every leaf must contain cells from at least two donors, and each
  donor contributes at most 250 cells per leaf, so that a large single-donor cluster cannot define a
  leaf's mean profile.

Rejected clusters, with reasons, are recorded in `rejected_clusters.tsv`. Notably GSE245561 `c8`
(91% one donor, `MYH11` 57.2 together with `RGS5` 96.7 — contractile and pericyte programs both on)
and `c13`/`c14` (doublets: `PECAM1` 99.6 with `ACTA2` 91.5).

## 3. Leaves

| Leaf | Cells | Donors | Seed clusters | Key detection rates (%) |
|---|---|---|---|---|
| Stromal::myofibroblast | 1008 | 4 | 245561 c9/c10/c17 | ACTA2 69.3–98.8, POSTN 55.2–100, CTHRC1 34.7–95.7, FAP 20.3–93.2, MYH11 4.0–17.2 |
| Stromal::activated fibroblast | 723 | 5 | 294329 c9 | ACTA2 3.4, DCN 21.0, PDGFRA 15.3, LOX 59.7 |
| Mural::pericyte | 552 | 4 | 245561 c3 | RGS5 80.2, NOTCH3 69.2, PDGFRB 72.5, MYH11 15.0 |
| Vascular::endothelial cell | 865 | 4 | 245561 c5/c6 | PECAM1 86.8–89.1, VWF 91.6–93.5, CLDN5 78.4–91.8 |
| Immune::microglial cell | 1250 | 5 | 294329 c3 | P2RY12 20.2, TMEM119 40.2, P2RY13 49.4 (activated, CD163 88.9) |
| Immune::macrophage | 2187 | 9 | 245561 c0/c19/c1 + 294329 c4 | CD68 96.2–97.3, MSR1 98.0–98.8, C1QA 97.3–99.5 |
| Immune::T cell | 3162 | 9 | 245561 c4 + 294329 c0/c2 | CD3E 78.7–89.5, CD2 74.7–90.8, TRAC 77.8–87.3 |
| Immune::NK cell | 372 | 4 | 245561 c16 | NKG7 50.8, GNLY 56.1, KLRD1 51.9 |
| Immune::B cell | 79 | 4 | 245561 c18 | CD79A 68.4, MS4A1 48.1 |
| Immune::dendritic cell | 125 | 5 | 294329 c13 | FCER1A 80.0, CD1C 34.4 |
| Neural::retinal rod cell | 2464 | 5 | 294329 c1/c5 | RP1 81.9–97.4, PDE6A 83.8–92.5 |
| Neural::retinal cone cell | 418 | 5 | 294329 c11 | PDE6H 97.4, GUCA1B 97.4, ARR3 85.9 |
| Neural::Mueller cell | 1449 | 5 | 294329 c8/c10 | SLC1A3 66.7–97.4, SOX9 94.4–97.8 |
| Pigmented::retinal pigment epithelial cell | 1129 | 5 | 294329 c6 | RPE65 62.4, BEST1 73.2, TYRP1 89.1 |

Leaf-to-CL mapping is resolved verbatim against `cl-base.obo` (2026-06-08);
`myofibroblast cell` is `CL:0000186`, an existing term, not an invented name.

## 4. What it is not

1. **Not ground truth.** Leaf labels are our own cluster adjudication. No author supplies per-cell
   annotation for either dataset. A number obtained with MEM-v1 may be reported as agreement or
   disagreement with our reading — **never as an accuracy**.
2. **Not usable to score our own annotation.** Doing so is circular.
3. **Not in production routing.** The registered tissue string contains no token that the router
   canonicalises, so tissue-based queries cannot reach it; `tree_id=MEM-v1` must be passed explicitly.
4. **Pathological tissue only.** There is no normal membrane to serve as a control.
5. **Donor-bounded.** The leaf profiles are a summary of 9 donors. Cross-donor transfer is measured by
   leave-one-donor-out only (below); nothing beyond these donors is supported.
6. **Two fibroblast leaves are never averaged.** PDR myofibroblast and PVR activated fibroblast stay
   separate; the published IHC density difference between them is about 33-fold (303.4 vs 9.2 per mm²).

## 5. Verification actually run

* **Cluster reproduction.** The GSE245561 annotation was re-run from raw matrices with the original
  fixed parameters; all 20 clusters reproduce cell-for-cell (`S1_REPRO_CHECK.json`,
  `per_cluster_equal: true`).
* **In-sample calls.** 20 GSE245561 clusters and 14 GSE294329 clusters annotated with the final tree:
  13 of 16 seeded leaves agree with their seed labels; two do not (below), and both are attributed.
* **Leave-one-donor-out (agreement, not accuracy).** Cell-weighted 0.8195, fold-macro 0.8018, all nine
  folds ≥ 0.7495. The leaf this tree was built to add — `Stromal::myofibroblast` — holds at **0.9147**
  (worst fold 0.8696). Details in `LODO_REPORT.md`.
* **Leaf separability (diagnostic on the reference itself).** Overall nearest-centroid self-rate 0.9230.
  `myofibroblast | pericyte` centroid correlation is high (r = 0.9422) yet the two leaves still recover
  each other's cells at 0.9147 / 0.9692 with only 33 / 11 cross-assignments — correlation alone is not
  a separability criterion.

## 6. Two weak channels, stated plainly

**Microglia.** Under the house-standard marker engine the leaf recovers 0.48% of its own cells in LODO,
while the same cells are 98.16% nearest-to-own-centroid. The failure is in marker selection, not in the
data: raising `n_valid` from 30 to 100 leaves `n_pairs` at 91 with no marker change. These PVR
"microglia" (P2RY12 20.2, TMEM119 40.2, P2RY13 49.4) co-express CD163 88.9, MSR1 97.1 and C1QA 97.3,
so their cluster-level differential genes read as macrophage. **Consequence: MEM-v1 must not be used
as microglia evidence in membrane tissue**; the P2RY12/TMEM119/P2RY13 panel remains the only route.

**T versus NK.** PVR donors' T cells recover at 0.972–0.998; PDR donors' at 0.008–0.116, all
mis-assigned to NK. GSE245561 `c4` is genuinely T (CD3D 75.9, CD3E 78.7, TRAC 77.8) but also carries
NKG7 47.6, GNLY 18.4 and KLRD1 17.9, so the query-side marker profile lands on NK. The PVR cohort has
clean CD8 (CD8A 82.2) and CD4 (IL7R 83.9) anchors, which is why it does not collapse.
**Consequence: the T/NK boundary does not transfer between these cohorts; a T cell in a PDR membrane
query may be reported as NK, and this must be disclosed alongside the call.**

## 7. Reproduction

The scripts below are shipped in this repository under `docs/plans/mem_tree_20261211/scripts/`
(English). The working copies next to the data assets are the same logic in the working language;
only comments and message strings differ. Every numeric argument and every seed is identical.

```
scripts/s1_repro_gse245561.py   re-run the original annotation, assert per-cluster cell counts equal
scripts/s1b_pvr_counts.py       rebuild exact counts for GSE294329 (its processed object kept none)
scripts/s2_adjudicate.py        per-cluster, per-gene evidence table
scripts/s3_build_ref.py         assemble the reference (donor cap + leaf donor-coverage gate)
scripts/s4_precompute.py        precompute + reference_markers at the house-standard parameters
scripts/s5_register.py          register in both registries, write the leaf-to-CL sidecar
scripts/s6_lodo.py              leave-one-donor-out
scripts/s7_separability.py      nearest-centroid separability on the reference
scripts/s8_verify_registration.py  read-back check: six registration surfaces must agree field by field
```

`s8_verify_registration.py` exits 0 only when the live TSV, the repo TSV, both registry JSONs, the
leaf-to-CL sidecar, and the unified CL table all carry the same 14 leaves, the same evidence strings,
the same CL ids and the same `REFERENCE_ONLY` status. It also asserts that the record states no
accuracy figure and mentions the absence of author annotations.

Three hard gates: cluster counts must reproduce exactly, every leaf must hold ≥2 donors, and the
precompute configuration must read back as declared. Details in `DECLARATION_MEM-v1_reference_only.md`
(Chinese, on disk with the assets).

### Disclosure path in the service

`annotate_matrix` labels a `REFERENCE_ONLY` tree with its own `limits` text instead of the generic
"agreement with author annotation" wording, because a reference tree has no author truth to agree
with. Calling it without an explicit `tree_id` never selects `MEM-v1`: tissue routing does not know
this tree, and the response says the tree channel did not take part rather than guessing.

## 8. Known gaps

0. **Withdrawn leaf (2026-12-11).** The `Immune::microglial cell` leaf's seed cells are 1,250/1,250 drawn
   from a single cluster (PVR cluster 3) that turns out to be a mixed myeloid population: TMEM119+/CD163+
   co-expression is only 36.92%, 52.0% of its cells are TMEM119-negative/CD163-positive, and only 3.3%
   show a clean microglial profile. The "activated microglia" reading of that cluster is withdrawn, so the
   leaf is out of reference use until it is either dropped or relabelled `Immune::myeloid (mixed)`. Its
   LODO recall of 0.0048 is therefore not evidence of an engine defect: the engine's macrophage call agrees
   with the majority composition. Per-cell provenance for every reference row is in
   `plans/mem_tree_20261211/C3_AUDIT/SEED_PROVENANCE.tsv`; the audit is `scripts/s9_c3_audit.py`.
   LODO self-consistency must be reported as 0.8195 cell-weighted, 0.7647 macro-F1 over 14 leaves, and
   0.7277 over the decision-relevant subset - never 0.8195 alone. The other 13 leaves are unaffected;
   the myofibroblast leaf stands on its own (recall 0.9147, precision 0.9604, F1 0.9370).

1. No author per-cell truth; the tree carries no accuracy figure.
2. No normal membrane control.
3. No hyalocyte leaf — the cluster that was the candidate (C3) is now resolved as mixed myeloid with no
   positive hyalocyte evidence, so the gap is a negative finding rather than an open question.
4. No reactive Müller leaf (the candidate cluster lacked identity evidence).
5. Lymphoid leaves rest on 4 donors and 79–372 cells; their centroids are less stable than the large leaves.
## 13. Follow-up audits of 2026-12-11 (appended, earlier sections unchanged)

This section records three measurements the external review asked for, plus one thing the tree's own
author withdrew. Nothing in sections 1-12 is edited; where an earlier sentence is now superseded it is
said so here and only here.

**13.1 C06 / the founding case, measured per gene.** The review asked what the "five myofibroblast genes"
in C06 actually were, because if they included MYL9 or TPM2 the founding case would not hold. Measured on
raw counts from `GSE165784/query_raw.h5ad`, 560 cells: 11 of the 12 panel genes reach a mean of 2 UMI or
more, so the "five" figure was wrong and is withdrawn. The review's suspicion about two specific genes is
correct: MYL9 (19.08 UMI in C06 vs 12.59 in the pericyte cluster) and TPM2 (14.91 vs 8.48) do not
discriminate. The case does not rest on them. It rests on the discriminating genes (POSTN 32.76 vs 3.24,
CTHRC1 5.90 vs 0.18, COL1A1 67.65 vs 18.33) and on two exclusions that hold at the level of single-gene
magnitude: MYH11 0.79 UMI (1-UMI noise, so not smooth muscle; DES 0.04, MYOCD 0.27) and RGS5 1.90 vs
38.95 with KCNJ8/ABCC9 0.12/0.10 vs 1.96/1.96 (so not pericyte). The causal chain therefore stands but is
restated: the panel's discriminating genes and the smooth-muscle exclusion both point at myofibroblast,
none of the 31 registered trees can express that leaf, and the nearest available leaf collapses to
`blood vessel smooth muscle cell` at 45.7% share, which the engine reports as out of domain. That is what
a missing leaf does here: it does not stay silent, it offers the wrong nearest neighbour and flags it.

**13.2 PVR cluster 4, withdrawn from per-gene use.** C4 was called "pure macrophage". It has a median of
837 UMI against 13,422 for C3, and every one of its five donors contributes C4 cells at 0.18-0.22x the
depth of that donor's other cells, with a median mitochondrial fraction of 1.27%, so this is low
complexity rather than a library accident or dying cells. Rarefying deep PDR macrophage seeds down to 837
UMI gives a macrophage-program median of 5.0 UMI; C4 sits at 13.0, above that reference, and its top
expressed genes are CD74, SPP1, HLA-DRA, FTL and HLA-DPA1. Both pre-registered criteria therefore pass and
the cells stay in the leaf, but with a restriction: this half of the leaf (1,250 of 2,187 cells) supports
no per-gene detection statistic, only magnitude-level statements. The label is now
`SPP1+ macrophage (low complexity)`, not "pure macrophage". A negative result from this cluster carries no
weight: rarefying C3 to the same depth erases its microglial program entirely, so absence at 837 UMI is
uninformative.

**13.3 The two stromal leaves are separated by biology, not only by cohort.** The leaves are collinear with
cohort by construction (myofibroblast seeds come only from the PDR cohort, activated fibroblast only from
the PVR cohort), so the separation was pre-registered as needing a same-phenotype cross-cohort control.
Contractile index: myofibroblast leaf 8.03, activated fibroblast leaf 1.84, PVR query cluster 1.81,
pericyte leaf 5.65. The two PDR-side myofibroblast groups - the leaf and the GSE165784 C06 query cluster -
differ by 2.95x from each other, which is the cohort effect; the leaf-to-leaf ACTA2 difference is 163x
(9.77 vs 0.06 CPM, detection 80.3% vs 4.3%). Cohort noise is about 3x against a 163x separation, so these
are two different states and may be reported separately. The restriction that must appear in every caption
is that magnitudes are not portable across cohorts: ACTA2 in PDR myofibroblast reads 9.77 in one cohort and
40.17 in another. The activated fibroblast leaf is better described than its old name suggests - collagen
high (COL1A1 86.96 CPM), ACTA2-negative (4.3%), MYH11-negative (1.1%), RGS5-negative (0.1%) - i.e. a
collagen-producing, non-contractile fibroblast.

**13.4 Why the myeloid leaf is unreachable, and why it will not be repaired.** The leaf relabelled in
section 12 is never emitted by the engine: 1,201 of its 1,250 cells are assigned to macrophage. The
hypothesis that the reference marker index is dominated by housekeeping, mitochondrial or ribosomal genes
was tested and refuted: those classes carry 0.2-0.5% of the pair load, and the index is 99% ordinary genes.
The real reasons are that pair scoring has a resolution limit between two similar myeloid leaves, and that
the composition audit already found 52.0% of this cluster to be CD163-positive, TMEM119-negative, i.e.
mostly macrophages. The engine's answer agrees with the cells. For that reason the plan to install graded
anchors in order to make this leaf emit is withdrawn: it would manufacture an engine-reachable label with no
biological counterpart and would obscure the majority composition. The leaf is registered as
engine-unreachable with a bookkeeping-only purpose: it keeps the PDR/PVR provenance of those cells visible
inside the reference object. This also satisfies the conditional in gap 0 of section 8: the leaf was
relabelled rather than dropped, and section 12 records the rebuild.
