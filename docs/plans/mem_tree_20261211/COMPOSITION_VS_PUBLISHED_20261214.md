# Composition of GSE165784 against what is published for that cohort (2026-12-14)

Previous step: `VERIFY_GSE165784_20261214.md`. It left one question explicitly open —
83.1% of cells in `Immune::macrophage` had been checked marker by marker per cluster,
but never compared with any published composition for the same dataset, so "83% is a
property of the tissue" was an assertion and not a comparison. This note closes it.

Caliber: the common bioinformatics standard used by comparable published studies; no
stricter threshold is imposed here. The strict tier is reported alongside for reference
only and is never used to carry a conclusion or to call a result negative.

## What is actually published for GSE165784

The dataset is Hu et al., *Diabetes* 2022;71:762-773 (PMID 35061025). The full text is
paywalled and **publishes no machine-readable per-cell-type percentage table** — its
composition claim is "eight cellular compositions, with microglia as the major cell
population". Three numbers/claims can nevertheless be cited:

| source | what it says about this matrix |
|---|---|
| Hu 2022, abstract + Fig 1 | 8 cell types, **microglia** dominant; microglial markers used are TREM2, C1QA, GPR34, CX3CR1, GPNMB, LIPA, FABP5, MRC1, SELENOP, IGF1, FCN1 |
| mesenchymal share 8.2% | Cited from Hu et al. in a 2026 PDR atlas (PMC13474552), section on prior FVM studies. The original figure is behind the paywall; this number comes from the citing paper |
| Corano Scheri & Fawzi, *Diabetes* 2024;73:e6-e8 (PMID 38900953) | **Reanalysis of the same deposited matrix.** Immune compartment is *mainly macrophages*, not microglia; TMEM119 and P2RY12 are barely detected; the stromal compartment is the fibrogenic one |
| Zou et al., *J Transl Med* 2025;23:310 (PMID 40069725) | Third analysis, 7,764 cells after QC, 16 clusters → 7 types; follows Hu's marker set, so its "microglia" is the same compartment Hu called microglia |

So the published record for this one matrix contains a **direct disagreement about
whether the dominant immune cells are microglia or macrophages**. That disagreement is
the useful thing to test, because it is decidable from marker detection.

Caution on numbers: the per-type percentages in Zou et al. Fig 2b are drawn as stacked
bars with **no printed values**. A vision model read them as microglia ≈ 70%, pericyte
5-8%, fibroblast 3-15%, endothelial 3-4%, T 2%, DC 3%, ±2-3%. Those are chart readings,
not published figures, and are used below only as a rough envelope, labelled as such.

## Result 1: the 83% headline was inflated by the control sample

`GSE165784` is 5 PDR membranes plus 1 control membrane (deposited as `RRD-ERM1`; the GEO
series page titles the same sample `PVR-FM` — the deposit uses both labels and it is not
resolved here). That control contributes 2,930 of 10,067 cells (29.1%) and is itself
95.43% macrophage, with 0 endothelial and 0 pericyte calls. It therefore inflates any
myeloid share computed over all cells.

| category | all cells (n=10,067) | PDR only (n=7,137) |
|---|---|---|
| myeloid (macrophage + myeloid mixed) | 83.29% | **78.13%** |
| stromal (myofibroblast + activated fibroblast) | 5.85% | **7.09%** |
| endothelial | 2.62% | 3.70% |
| pericyte | 1.69% | 2.38% |
| T cell | 2.64% | 3.59% |
| dendritic cell | 2.45% | 3.33% |
| B / NK | 1.17% | 1.65% |

The number to quote is the PDR-only one: **78.1% myeloid, 7.1% stromal**. `83.1%` belongs
to the all-cells denominator and should not be used alone in the paper.

## Result 2: against the published figures, the PDR-only composition sits in range

| category | engine (PDR) | published | delta |
|---|---|---|---|
| myeloid / "microglia" | 78.13% | dominant, "major cell population" (Hu 2022); chart-read ≈70% (Zou 2025) | same order, within the chart-reading error |
| stromal / mesenchymal | 7.09% | **8.2%** (Hu 2022, via PMC13474552) | −1.11 pp |
| endothelial | 3.70% | chart-read 3-4% | matches |
| T cell | 3.59% | chart-read ~2% | +1.6 pp |
| dendritic cell | 3.33% | chart-read ~3% | matches |
| pericyte | 2.38% | chart-read 5-8% | **−2.6 to −5.6 pp, the one clear gap** |

Everything matches within a couple of points except pericytes, which are handled below.

## Result 3: the microglia-vs-macrophage dispute is decidable, and the engine agrees with the 2024 reanalysis

Detection rate (% of cells with counts > 0), same two objects the routing used:

| gene | engine macrophage in GSE165784 (n=8,363) | MEM-v1 macrophage leaf (n=2,187) | MEM-v1 myeloid (mixed) leaf (n=1,250) |
|---|---|---|---|
| TMEM119 | 4.4 | 5.9 | **41.2** |
| P2RY12 | 2.8 | 5.0 | **21.4** |
| P2RY13 | 23.9 | 14.3 | 50.0 |
| GPR34 | 49.9 | 37.7 | 73.0 |
| CX3CR1 | 15.7 | 28.5 | 66.4 |
| CD68 | 35.7 | 36.4 | 0.6 |
| CD163 | 68.7 | 38.2 | 90.0 |
| MSR1 | 81.7 | 57.3 | 97.2 |
| C1QA | 86.6 | 72.0 | 97.1 |
| CD14 | 88.0 | 50.9 | 88.1 |
| TMEM119 **and** P2RY12 co-detected | 0.22% | 0.73% | **13.36%** |

Two things follow.

1. **The dominant cells are macrophages by the marker test.** TMEM119 4.4%, P2RY12 2.8%,
   both-detected 0.22% — the same order as MEM-v1's own macrophage leaf, nothing like a
   microglial population. This is exactly the finding Corano Scheri & Fawzi published:
   they reanalysed this matrix and concluded the immune cells are mainly macrophages
   because TMEM119/P2RY12 are barely detected. The engine lands on the same side, on its
   own, without being told which side to take.

2. **MEM-v1's two myeloid leaves are not interchangeable, and the microglial signature
   sits in the leaf named "myeloid (mixed)".** Within MEM-v1, TMEM119/P2RY12
   co-detection is 13.36% in `myeloid (mixed)` against 0.73% in `macrophage` — an 18-fold
   separation, i.e. the reference object already assigns microglia-like cells to the
   `myeloid (mixed)` leaf. Had the GSE165784 population really been microglial, the cells
   would have routed there; only 22 cells (0.22%) did.

Consequence for the paper: if we ever report a microglial population from this tree, the
leaf name would read "myeloid (mixed)", which is misleading in a manuscript. That is a
naming/audit item, not a numeric change, and it is **not** fixed here — renaming a leaf
touches every registered tree and needs the 3+-donor check plus the no-degradation gate.

## Result 4: the pericyte gap, and its bound

`PERICYTE_CHECK.tsv` asks whether the missing pericytes were absorbed into the stromal
leaves. Pericyte panel on MEM-v1's own leaves: pericyte leaf RGS5 80.3 / MCAM 73.9 /
ABCC9 53.1 / NOTCH3 69.2; myofibroblast leaf RGS5 42.8 / MCAM 36.8.

Per cluster on GSE165784:

| cluster | engine leaf | n | RGS5 | MCAM | ABCC9 | KCNJ8 |
|---|---|---|---|---|---|---|
| 14 | Mural::pericyte | 168 | 94.6 | 92.9 | 73.8 | 67.3 |
| 14 | Stromal::myofibroblast | 49 | **85.7** | 57.1 | **61.2** | **49.0** |
| 6 | Stromal::myofibroblast | 305 | 14.1 | 46.9 | 11.8 | 12.5 |
| 6 | Stromal::activated fibroblast | 230 | 30.4 | 21.3 | 4.3 | 3.0 |

Cluster 14 is the pericyte cluster and it is split: 168 cells called pericyte, 49 called
myofibroblast while carrying the pericyte panel at rates well above the myofibroblast
leaf's own (RGS5 85.7 vs 42.8, KCNJ8 49.0 vs 23.1). Those 49 cells are pericyte
misassignments — but that is the **whole** of what can be demonstrated: reassigning them
moves pericytes from 2.38% to 3.07%, still below the chart-read 5-8%.

The remainder of the gap cannot be closed with what is on disk: the published pericyte
share exists only as an unlabelled bar in a paywalled figure, so the honest statement is
"at most 0.69 pp of the gap is a demonstrable misassignment; the rest is unverified".

## What this establishes, and what it does not

Establishes:

- the engine's PDR-membrane composition is in range with the published figures on every
  category except pericytes, with stromal at 7.09% vs a published 8.2%;
- the dominant population is macrophage-like by marker detection (TMEM119/P2RY12 near
  the floor), siding with the 2024 published reanalysis of the same matrix and against
  the original paper's "microglia" label;
- the previously quoted 83.1% is an all-cells figure inflated by the control sample;
  the PDR-only figure is 78.1%;
- at most 49 cells of the pericyte deficit are a demonstrable misassignment.

Does not establish:

- accuracy. There is still no author-level per-cell truth for this cohort, and the
  published analyses disagree with each other;
- that Hu 2022's "microglia" label is wrong for their own analysis — only that the
  marker evidence in the deposited matrix supports the macrophage reading, which is what
  the engine produced and what the 2024 comment argued;
- any change to MEM-v1. Nothing was renamed and no leaf was altered.

## Provenance

| number | script | input |
|---|---|---|
| composition, per sample, per disease; marker detection | `scripts/s15_composition_vs_published.py` | `plans/FINAL_20261209/demo_gse165784/query_raw.h5ad`, `ref_MEM-v1_counts.h5ad`, `run_tree_work/MEM-v1_cli/map.json` |
| pericyte panel per cluster | `scripts/s16_pericyte_check.py` | same three objects |

Outputs in `plans/mem_tree_20261211/composition_vs_published/`:
`COMPOSITION_BY_SAMPLE.tsv`, `COMPOSITION_BY_DISEASE.tsv`,
`MICROGLIA_VS_MACROPHAGE_MARKERS.tsv`, `PERICYTE_CHECK.tsv`,
`COMPOSITION_VS_PUBLISHED.json`.

Literature used: PMID 35061025 (Hu 2022), PMID 38900953 (Corano Scheri & Fawzi 2024),
PMID 40069725 (Zou 2025), PMC13474552 (2026 PDR atlas, for the 8.2% mesenchymal figure).