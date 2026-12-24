# Annotation Evidence Report (EyeKB pipeline Stage B output)

- Generated at: 2026-12-22 14:17:20
- Input: `/mnt/D/EyeKB/plans/p0_4_external_run/05_kb/A4_run2/stage_a/processed.h5ad` (species human, tissue ocular_surface, disease prior not enabled (no grouping))
- MCP calls: 47 total, 0 errors
- **How to read**: this report presents evidence and mechanical QC flags only, with no annotation conclusions; the final naming of each cluster is filled in by the researcher in decisions_template.csv as accept / modify / abstain. Abstention is a legal output.

- Redline: zero LLM on the default path; this file is produced by local five-tool mechanical retrieval
- Redline: the confidence grade is a pre-registered mechanical QC flag (rule triggers individually auditable), not an annotation conclusion
- Redline: abstention (needs_review) / review (mixed_or_insufficient) are legal outputs; never treat a QC flag as a definite label
- Redline: all evidence (marker hits / baseline intervals / disease-prior mentions / literature snippets) carries provenance for human adjudication

## This-slot attention list (known-issues shadow: log flags only, do not alter readings; no free text in this segment)

- Judgment coordinates: species=`human`, tissue=`ocular_surface`(Source `manual`, override audit trail: s0_overridden_by_user）
- Applicable claims: 43 entries (blind-evaluation safe 43 / open after reading 0).This segment contains only structured flags (6.1sol conservative default: no free-text known-issues before blind review);Short rules and sources see `shadow_attention.json` (human-facing after reading),Automatic naming/downgrade change always = 0.

| claim_id | risk | source_type | blind_safe | re-review requirement |
|---|---|---|---|---|
| `KC-B1-003` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-004` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-007` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-009` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-010` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-015` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-016` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-020` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-022` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-023` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-024` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-028` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-041` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B1-049` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-001` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-002` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-003` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-004` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-005` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-006` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-007` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-008` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-009` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-010` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-011` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-012` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-013` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-014` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-015` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-016` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-017` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-018` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-019` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-020` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-021` | high | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-022` | medium | internal_observation | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-023` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-024` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-025` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-026` | low | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-027` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-028` | low | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |
| `KC-B2-029` | medium | peer_reviewed_literature | true | Optional re-review (general methodological short rules in machine-readable file) |

## Cluster 0 (2369 cells, 8.998%)
- Confidence grade (mechanical QC flag): **mixed_or_insufficient**
  - Rules fired: weak_marker_match: top1 shared-gene count <=1
- top genes: KRT12, MGARP, NQO1, ADIRF, UPK1B, C12orf75, CTSV, TGFBI, CRTAC1, MAL2
- query_marker candidates: Granulocyte (n_shared=1, TGFBI)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Granulocyte] PMID 37443842 (Cells 2023): Single-cell RNA sequencing is a powerful tool to identify genes that drive cell identity at a single-cell resolution. Using this technology,…
  - [Granulocyte] PMID 42256007 (Ophthalmology science 2026): We queried the Broad Institute Single Cell Portal, 54  a resource of high-throughput single-cell and single-nucleus RNA sequencing data exam…

## Cluster 1 (757 cells, 2.875%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: KRT24, LGALS3, SCEL, MAL, MAL2, UPK1B, HOPX, PLAAT2, LYPD2, ASPG
- query_marker candidates: corneal epithelial cell (n_shared=3, KRT24,LGALS3,MAL2)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [corneal epithelial cell] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [corneal epithelial cell] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…

## Cluster 2 (139 cells, 0.528%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: VIM, PMEL, MITF, MLANA, APOE, DCT, TYRP1, QPCT, PLEKHA5, FMN1
- query_marker candidates: Melanocyte (n_shared=4, PMEL,MLANA,DCT,TYRP1)
- Composition check (baseline row baseline_human_ocular_surface): flag=within_iqr; observed 0.528% vs donor median 0.29% (IQR [0.0, 2.45], range [0.0, 48.63])
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Melanocyte] PMID 37443842 (Cells 2023): Single-cell RNA sequencing is a powerful tool to identify genes that drive cell identity at a single-cell resolution. Using this technology,…
  - [Melanocyte] PMID 41309590 (Nature communications 2025): Mouse iris has been characterized, having generally identified subtypes of both iris stroma and iris sphincter muscle cells 25 . To date, hu…

## Cluster 3 (1198 cells, 4.55%)
- Confidence grade (mechanical QC flag): **mixed_or_insufficient**
  - Rules fired: weak_marker_match: top1 shared-gene count <=1, candidate_tie: top1/top2 tied on shared-gene count
- top genes: ALDH3A1, CXCL14, TGFBI, IGFBP6, GJB6, IGFBP7, TKT, NQO1, IGFBP2, CTSV
- query_marker candidates: Pericyte (n_shared=1, IGFBP7); Granulocyte (n_shared=1, TGFBI); Keratocytes (n_shared=1, ALDH3A1)
- Composition check (baseline row baseline_human_ocular_surface): flag=within_range_outside_iqr; observed 4.55% vs donor median 2.03% (IQR [0.0, 4.27], range [0.0, 41.31])
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Pericyte] PMID 41230906 (Investigative ophthalmology & visual science 2025): scRNA-seq datasets from  GSE150703 28  and  GSE165784 34  were processed using Seurat (v5.1.0). 35   GSE150703  included two normoxia (NOR) …
  - [Pericyte] PMID 38195602 (Nature communications 2024): The IOP genes driving the enrichment signal in pericytes (Fig. 7c, d ) were largely distinct from those enriched in vascular and fibroblast …
  - [Granulocyte] PMID 37443842 (Cells 2023): Single-cell RNA sequencing is a powerful tool to identify genes that drive cell identity at a single-cell resolution. Using this technology,…
  - [Granulocyte] PMID 42256007 (Ophthalmology science 2026): We queried the Broad Institute Single Cell Portal, 54  a resource of high-throughput single-cell and single-nucleus RNA sequencing data exam…
  - [Keratocytes] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Keratocytes] PMID 37443842 (Cells 2023): Abstract The structure and major cell types of the multi-layer human cornea have been extensively studied. However, various cell states in s…

## Cluster 4 (3600 cells, 13.673%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: RARRES1, WFDC2, PIGR, LCN2, CXCL17, KRT7, AQP5, SLPI, B2M, SLC6A14
- query_marker candidates: conjunctival epithelial cell (n_shared=5, WFDC2,LCN2,CXCL17,KRT7); Conj_epithelium_basal (n_shared=3, LCN2,CXCL17,AQP5)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [conjunctival epithelial cell] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…
  - [conjunctival epithelial cell] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_basal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…
  - [Conj_epithelium_basal] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…

## Cluster 5 (914 cells, 3.471%)
- Confidence grade (mechanical QC flag): **needs_review**
  - Rules fired: no_named_marker_candidates, no_literature_results
- top genes: MYO5B, AKAP13, IKZF2, PDLIM5, B4GALT5, LMO7, PTPN13, ITGB8, DENND1B, JMJD1C
- query_marker candidates: no named candidates
- Composition check (baseline row baseline_human_ocular_surface): flag=no_candidate
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [gene_query] PMID 35997788 (Human molecular genetics 2023): Leah A Owen, Department of Ophthalmology and Visual Sciences, University of Utah, Salt Lake City, UT 84132, USA. Jan M Vetter, Department of…
  - [gene_query] PMID 41225555 (Journal of translational medicine 2025): The knockout consistently reproduced the protective effects of DDO-2728, demonstrating that ALKBH5 knockout confers a robust protective phen…

## Cluster 6 (1247 cells, 4.736%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: HOPX, PSCA, LYPD2, AQP5, PLAAT4, LCN2, CEACAM7, LGALS3, UPK3BL1, CEACAM5
- query_marker candidates: Conj_epithelium_basal (n_shared=2, AQP5,LCN2)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Conj_epithelium_basal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…
  - [Conj_epithelium_basal] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…

## Cluster 7 (3385 cells, 12.857%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: KRT13, S100A11, KRT19, AQP3, AQP5, CD9, PERP, UPK3BL1, FABP5, HOPX
- query_marker candidates: Conj_epithelium_basal (n_shared=3, KRT13,KRT19,AQP5); Conj_epithelium_suprabasal (n_shared=2, KRT19,PERP)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Conj_epithelium_basal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…
  - [Conj_epithelium_basal] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…
  - [Conj_epithelium_suprabasal] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_suprabasal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…

## Cluster 8 (2453 cells, 9.317%)
- Confidence grade (mechanical QC flag): **mixed_or_insufficient**
  - Rules fired: weak_marker_match: top1 shared-gene count <=1
- top genes: HES1, EFNA1, AQP5, BAG1, JUN, GADD45B, TXNIP, WFDC2, GDF15, PSCA
- query_marker candidates: Conj_epithelium_basal (n_shared=1, AQP5)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Conj_epithelium_basal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…
  - [Conj_epithelium_basal] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…

## Cluster 9 (4826 cells, 18.33%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: PLAT, AQP3, FABP5, KRT13, PLAU, TGM1, F3, DSG3, IGFBP3, SFN
- query_marker candidates: conjunctival epithelial cell (n_shared=3, KRT13,IGFBP3,SFN); Conj_epithelium_basal (n_shared=1, KRT13); Conj_epithelium_suprabasal (n_shared=1, SFN)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [conjunctival epithelial cell] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…
  - [conjunctival epithelial cell] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_basal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…
  - [Conj_epithelium_basal] PMID 37443842 (Cells 2023): Six out of the eight studies identified conjunctival cells ( Table 2 ). Similar to the central epithelium, a number of well-characterized me…
  - [Conj_epithelium_suprabasal] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_suprabasal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…

## Cluster 10 (1587 cells, 6.028%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: S100A2, KRT15, RPL5, KRT14, EEF1A1, DST, SNHG29, RPS8, RPS3, RACK1
- query_marker candidates: Conj_epithelium_suprabasal (n_shared=2, KRT15,KRT14)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Conj_epithelium_suprabasal] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_suprabasal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…

## Cluster 11 (1007 cells, 3.825%)
- Confidence grade (mechanical QC flag): **mixed_or_insufficient**
  - Rules fired: weak_marker_match: top1 shared-gene count <=1
- top genes: KRT12, NQO1, C12orf75, MGARP, TGFBI, CXCL14, CTSV, CRTAC1, UPK1B, LGALSL
- query_marker candidates: Granulocyte (n_shared=1, TGFBI)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Granulocyte] PMID 37443842 (Cells 2023): Single-cell RNA sequencing is a powerful tool to identify genes that drive cell identity at a single-cell resolution. Using this technology,…
  - [Granulocyte] PMID 42256007 (Ophthalmology science 2026): We queried the Broad Institute Single Cell Portal, 54  a resource of high-throughput single-cell and single-nucleus RNA sequencing data exam…

## Cluster 12 (815 cells, 3.095%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: KRT15, KRT5, CLU, DSG1, ENO1, CXCL14, IGFBP2, CRTAC1, PSAT1, ERICH5
- query_marker candidates: progenitor cell (n_shared=4, KRT15,KRT5,CLU,CXCL14); Conj_epithelium_suprabasal (n_shared=2, KRT15,KRT5)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [progenitor cell] PMID 33865984 (The ocular surface 2021): Purpose Single cell (sc) analyses of key embryonic, fetal and adult stages were performed to generate a comprehensive single cell atlas of a…
  - [progenitor cell] PMID 37443842 (Cells 2023): Keywords:  RNA sequencing, single-cell, cornea, limbal stem cells…
  - [Conj_epithelium_suprabasal] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_suprabasal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…

## Cluster 13 (387 cells, 1.47%)
- Confidence grade (mechanical QC flag): **evidence_consistent**
  - Rules fired: marker_candidate+within_baseline+literature_present
- top genes: KRT6A, S100A11, AQP3, LY6D, S100A14, S100A8, S100A6, GSTP1, TPI1, SFN
- query_marker candidates: Mono_Classical (n_shared=1, S100A8); Conj_epithelium_suprabasal (n_shared=2, S100A8,SFN)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Mono_Classical] PMID 37443842 (Cells 2023): Single-cell RNA sequencing is a powerful tool to identify genes that drive cell identity at a single-cell resolution. Using this technology,…
  - [Mono_Classical] PMID 42256007 (Ophthalmology science 2026): We queried the Broad Institute Single Cell Portal, 54  a resource of high-throughput single-cell and single-nucleus RNA sequencing data exam…
  - [Conj_epithelium_suprabasal] PMID 34381080 (Scientific reports 2021): Bulk RNA sequencing of a tissue captures the gene expression profile from all cell types combined. Single-cell RNA sequencing identifies dis…
  - [Conj_epithelium_suprabasal] PMID 38177186 (Nature communications 2024): Although many single-cell transcriptomic datasets of human ocular surface tissues have been generated in previous studies 16 – 18 , a compre…

## Cluster 14 (1220 cells, 4.634%)
- Confidence grade (mechanical QC flag): **needs_review**
  - Rules fired: no_named_marker_candidates, no_literature_results
- top genes: MT-CO1, MT-CO2, MT-CO3, MT-ATP6, MT-CYB, MT-ND4, MALAT1, MT-ND2, MTRNR2L12, MT-ND1
- query_marker candidates: no named candidates
- Composition check (baseline row baseline_human_ocular_surface): flag=no_candidate
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [gene_query] PMID 36899356 (Particle and fibre toxicology 2023): This study is the first to have investigated the corneal toxicity of different types of Mt in vitro and in vivo and its underlying mechanism…
  - [gene_query] PMID 42021335 (Journal of translational medicine 2026): The 5-HT pathway also appears to be involved. A key clinical study found that the aqueous humor of POAG patients had a distinct metabolic pr…

## Cluster 15 (200 cells, 0.76%)
- Confidence grade (mechanical QC flag): **mixed_or_insufficient**
  - Rules fired: weak_marker_match: top1 shared-gene count <=1, candidate_tie: top1/top2 tied on shared-gene count
- top genes: VIM, IFITM3, TIMP3, HSPA1A, JUN, CEBPD, TCF4, IGFBP7, HSPA8, HSP90AB1
- query_marker candidates: Pericyte (n_shared=1, IGFBP7); pDC (n_shared=1, TCF4)
- Composition check (baseline row baseline_human_ocular_surface): flag=within_iqr; observed 0.76% vs donor median 2.03% (IQR [0.0, 4.27], range [0.0, 41.31])
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [Pericyte] PMID 41230906 (Investigative ophthalmology & visual science 2025): scRNA-seq datasets from  GSE150703 28  and  GSE165784 34  were processed using Seurat (v5.1.0). 35   GSE150703  included two normoxia (NOR) …
  - [Pericyte] PMID 38195602 (Nature communications 2024): The IOP genes driving the enrichment signal in pericytes (Fig. 7c, d ) were largely distinct from those enriched in vascular and fibroblast …
  - [pDC] PMID 42601615 (Journal of translational medicine 2026): We performed single-cell RNA sequencing on retinal tissues from two PDR organ donors with four retinas and three non-diabetic controls with …
  - [pDC] PMID 37443842 (Cells 2023): Single-cell RNA sequencing is a powerful tool to identify genes that drive cell identity at a single-cell resolution. Using this technology,…

## Cluster 16 (125 cells, 0.475%)
- Confidence grade (mechanical QC flag): **needs_review**
  - Rules fired: no_named_marker_candidates, no_literature_results
- top genes: VIM, SRGN, FTL, HSPA1A, HSP90AA1, HSPH1, HSPD1, LAPTM5, CD83, LCP1
- query_marker candidates: no named candidates
- Composition check (baseline row baseline_human_ocular_surface): flag=no_candidate
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [gene_query] PMID 35997788 (Human molecular genetics 2023): Kerstin Nagel-Wolfrum, Institute of Molecular Physiology, Johannes Gutenberg University Mainz, 55128 Mainz, Germany; Institute of Developmen…
  - [gene_query] PMID 41162371 (Nature communications 2025): We first examined the changes in heat shock factor and HSP gene expressions in response to heating in the 5 mm laser-treated spots of the RP…

## Cluster 17 (100 cells, 0.38%)
- Confidence grade (mechanical QC flag): **mixed_or_insufficient**
  - Rules fired: candidate_tie: top1/top2 tied on shared-gene count
- top genes: MUC5AC, TFF1, TFF3, ALCAM, NEAT1, S100P, FNDC3B, PTPRN2, GOLM1, PLA2G2A
- query_marker candidates: goblet cell (n_shared=2, MUC5AC,TFF1); trabecular meshwork cell (n_shared=2, NEAT1,FNDC3B)
- Composition check (baseline row baseline_human_ocular_surface): flag=no_baseline_row
- Disease prior: no grouping column provided or only one group (--group-col); disease-prior comparison not enabled
- Literature snippets (top3, each with a PMID):
  - [goblet cell] PMID 35858321 (Proceedings of the National Academy of Sciences of the United States of America 2022): A distinct cluster corresponding to the specialized, mucin-producing goblet cells of the ocular surface was identified based on enrichment o…
  - [goblet cell] PMID 30673862 (Pharmaceutical research 2019): Goblet Cells | SS | Secrete mucins onto the ocular surface | ( 126 , 132 )…
  - [trabecular meshwork cell] PMID 32439707 (Proceedings of the National Academy of Sciences of the United States of America 2020): Significance Ocular hypertension is the primary and only modifiable risk factor for glaucoma, the leading cause of irreversible blindness. I…
  - [trabecular meshwork cell] PMID 38272457 (Human molecular genetics 2024): Abstract Introduction Primary open angle glaucoma (POAG) is a leading cause of blindness globally. Characterized by progressive retinal gang…

---
*This report was generated by the in-repo `pipeline/` of EyeKB; service redline: evidence feeds human review and QC flags only — never wire it into any scoring/weighting/ranking.*