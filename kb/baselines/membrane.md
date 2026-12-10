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
