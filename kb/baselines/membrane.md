# Human PDR fibrovascular membrane composition reference (single cohort)

Source GSE165784 · 6 libraries · 10,067 cells · 16 clusters

> Status: **single_cohort_reference**. The cohort is also the object under assessment, so it is circular;
> not a population prior and not truth.

| identity | cells | clusters | verdict | donors detected | donor median % | IQR | range |
|---|---|---|---|---|---|---|---|
| APC_MHCII_high | 2,703 | C03,C07,C08 | M | 6/6 donors | 28.22 | 21.19–31.77 | 17.11–45.29 |
| macrophage | 2,154 | C05,C09 | C | 6/6 donors | 22.31 | 20.74–29.93 | 5.53–37.36 |
| Microglia | 1,803 | C00 | C | 6/6 donors | 1.26 | 0.52–6.0 | 0.16–57.13 |
| Mono_Classical | 856 | C01,C02 | C/R | 6/6 donors | 8.17 | 5.8–10.32 | 4.09–14.0 |
| Mac_Tissue | 728 | C10 | C | 6/6 donors | 9.32 | 5.64–9.77 | 0.92–12.9 |
| Myofibroblast | 560 | C06 | N | 6/6 donors | 5.0 | 3.35–7.91 | 2.36–15.74 |
| T | 342 | C04 | C | 6/6 donors | 4.51 | 2.15–6.06 | 0.68–6.92 |
| unresolved | 315 | C11 | M | 6/6 donors | 1.71 | 0.99–3.55 | 0.53–6.35 |
| Endo | 268 | C13 | C | 5/6 donors; absent in at least one donor | 2.24 | 0.77–3.76 | 0.0–11.58 |
| Pericyte | 217 | C14 | R | 5/6 donors; absent in at least one donor | 1.98 | 1.03–3.37 | 0.0–7.91 |
| Plasma | 70 | C12 | N | 6/6 donors | 0.73 | 0.31–1.04 | 0.14–1.55 |
| pDC | 51 | C15 | N | 4/6 donors; absent in at least one donor | 0.59 | 0.12–0.88 | 0.0–1.11 |

## Known-absent classes

- **Hyalocyte** (CL:0000142): vitreous-resident; reported to transdifferentiate into myofibroblasts in PDR membranes (PMID 34795670). No markers registered in the KB yet and none detected as a separate cluster here, which does not prove absence.
- **lens epithelial cell** (CL:0002224): only relevant when lens capsule is included in the specimen; not expected here.

## Layer hooks

- `marker_panel`: kb/markers/markers_membrane_v1.json (23 classes)
- `state_layer`: kb/markers/markers_states_v2.9_disease.json -> DR_PDR x9 + ERM x2 entries scoped to fibrovascular membrane
- `reference_tree`: NONE — RPE-v7 has 18 leaves with no membrane leaf; myofibroblast/hyalocyte absent
- `eval_set`: NONE — no membrane volume with author-level truth

## Contested identities

| class | dispute | consequence |
|---|---|---|
| Microglia | GSE245561 (PMID 37917183) directly challenges the microglia-dominant reading of GSE165784 (PMID 35061025), reporting that most of those cells are macrophages and that canonical microglia markers TMEM119/P2RY12 are near-absent. | This cohort's myeloid clusters are held as macrophage-lineage by default on this line. A Microglia label here is a KB-vs-tree agreement, not independent evidence. |
| Microglia (marker gate) | In GSE294329 (PVR epiretinal membrane, 5 surgical specimens, 24,816 cells) SALL1 is 61.0% in the cone cluster C11 and 3.5% in the microglia-like cluster C3, so a gate requiring SALL1 rejects true microglia in membrane tissue. MYL9 is 77.0% in Muller glia against a 0.32% erythroid ambient floor (240x), so it cannot serve as a contractile marker here either. | Marker gate for membrane tissue = P2RY12 + TMEM119 + P2RY13. SALL1 and MYL9 are excluded. Positive control: GSE294329 C3 (TMEM119 40.2 / P2RY12 20.2 / P2RY13 49.4). Negative controls: GSE294329 C4 (8.3 / 5.2 / 6.8) and GSE165784 C00 (1.2 / 0.9). Source: plans/membrane_pvr_20261211/REPORT_GSE294329_ADDENDUM_v1.md |
| Activated fibroblast vs myofibroblast | PVR membrane C9 (GSE294329) carries DCN 21.0 / PDGFRA 15.3 / POSTN 17.3 / CTHRC1 25.7 / FAP 24.8 but ACTA2 only 3.4% and TAGLN 8.9%; PDR fibrovascular membrane C9 (GSE245561) hits 10/12 panel genes including ACTA2. Independent alphaSMA immunohistochemistry on 42 membranes (PMID 40594286) reports myofibroblast density 303.43 +/- 57.21 per mm2 in fibrovascular membrane versus 9.22 +/- 12.08 per mm2 in ERM of PDR (33x, P<0.001). | Do not average the two specimen types under one label. PVR epiretinal membrane = activated fibroblast; PDR fibrovascular membrane = myofibroblast. |

## Microglia gate notes

- **rule**: P2RY12 + TMEM119 + P2RY13 carry the positive side; SALL1 and MYL9 are excluded for membrane tissue.
- **evidence**: plans/membrane_pvr_20261211/REPORT_GSE294329_ADDENDUM_v1.md (raw-count detections, 37,460 symbols, 5 specimens)
- **open**: Hyalocyte (CL:0000142) is a CSF1R-dependent resident macrophage of the vitreous (PMID 38961498) and cannot be excluded for C3 on current markers; C3 is therefore reported as microglia-like, not confirmed microglia.
