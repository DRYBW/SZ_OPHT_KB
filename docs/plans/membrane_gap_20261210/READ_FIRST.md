# Fibrovascular-membrane run: a wrong gap diagnosis, its real cause, and the reference-tree coverage audit

Date: 2026-12-10. Dataset: GSE165784 (human fibrovascular membrane, 10,067 cells, 16 clusters, 6 samples).
Scope: this note records one corrected diagnosis and one new audit. It does not re-open any released
report; the released report is append-only and carries the same correction at its end.

## 1. The diagnosis that was wrong

A gap note written earlier the same day attributed two unnamed clusters (C05, 873 cells; C09, 1,281 cells)
to a missing marker block: "the membrane library has no lysosomal / lipid-associated macrophage genes".

That is false, and it was checked against the library file before anyone acted on it.
`kb/markers/markers_membrane_v1.json` entry `Mac_DAM_LAM` contains
GPNMB, LIPA, CTSD, LGMN, PLD3, ASAH1, FTL, FTH1, TREM2, SPP1, CD9, APOE, OLR1, MMP9, CCL3, CCL4, HMOX1.
Overlap with the clusters' own top markers: 7 genes for C05, 6 genes for C09.

## 2. The real cause: the comparison read one of the knowledge base's two axes

`query_marker` in genes mode returns two surfaces:

- `celltype_ranking` — identity candidates;
- `state_annotations` — entries the concept-kind sidecar marks `state_program`.

`kb/markers/_concept_kind_sidecar_v1.json` marks three membrane entries as `state_program`:
`Mac_DAM_LAM`, `Proliferating`, `Endo_Patho`. The base deliberately keeps a state from competing as a
cell type, so those entries never appear in the identity ranking. The comparison script read only
`celltype_ranking`, so the two clusters looked like "no candidate at all", and the report described them
as a one-gene low-support candidate (the retina library's `MG`, one shared gene `GLUL`) instead of as a
six-to-seven-gene state hit that the base had deliberately held out of the identity axis.

Both channels had, in fact, named the same lineage: the reference tree put 96% and 79% of these cells in
its `macrophage` leaf, and the alignment table maps `Mac_DAM_LAM` to CL:0000235 macrophage.

## 3. The fix

The state entry still cannot be a cell type. Identity is taken from its row in the alignment table — that
row states which cell type the state occurs in — and the state name is kept as a qualifier:
`macrophage (Mac_DAM_LAM state)`. Every row records `identity_source`, so a composed identity is never
counted as a plain one.

| metric | before | after |
|---|---|---|
| concordant (C) | 5 clusters / 3,747 cells (37.2%) | 7 clusters / 5,901 cells (58.6%) |
| abstained, no identity (M-a) | 3 clusters / 2,469 cells | 1 cluster / 315 cells |
| C05 / C09 | no candidate / MG on 1 gene | macrophage (Mac_DAM_LAM state), C |
| D / N / R | 0 / 3 clusters 681 / 2 clusters 467 | unchanged |

Disclosure carried in the report and in `DERIVATION.tsv`: 2,154 of the concordant cells (21.4% of the
dataset) take their identity from a state program's alignment row.

`Proliferating` has no CL term in the alignment table (`status: no_match`, reason "cell-cycle state, not
a CL cell type"), so C11 (315 cells, MKI67/TOP2A/STMN1) keeps no identity and stays an abstention.
Re-querying with the cycling genes stripped leaves only histone/HMGB genes and still yields no identity
candidate; the gap is a missing "cycling myeloid" entry, not a reading error.

Alignment table change: `markers_cl_alignment_v2_unified.json` v1.2 → v1.3, `Mac_DAM_LAM` gains the
qualifier "lipid-associated (DAM/LAM) state of macrophage" so that the state nature is readable from the
authority table itself and not only from the concept-kind sidecar. No id, label or library membership
changed; the repo copy and the MCP mirror are byte-identical.

## 4. Reference-tree coverage audit (new)

`tree_coverage.py` maps each membrane class onto the registered RPE-v7 tree by Cell Ontology `is_a`
closure — never by string similarity — into four states: `exact`, `finer` (leaf is a descendant),
`coarser` (leaf is an ancestor, so the tree cannot separate siblings), `none`.

Result over the 23 membrane classes, against 18 mapped leaves:

- exact 8
- finer 7
- coarser 3 — Endo, Endo_Patho, SMC: the tree can only say "endothelial cell of ..." / "blood vessel
  smooth muscle cell", which is why pericyte and myofibroblast clusters land there;
- none 3 — Myofibroblast, Granulocyte, Corneal Endothelium have no leaf at all;
- no CL term 2 — APC_MHCII_high (marker-defined phenotype) and Proliferating (cell-cycle state).

This is the machine-checkable reason the run produced three N verdicts (reference out of domain). It is
not three independent surprises; it follows from the tree's leaf inventory. Filling it requires a
reference set that actually carries myofibroblast / hyalocyte / granulocyte labels. The reference sets on
this machine (RPE-v7; HRCA 23,363 cells / 31 classes; the HRA006282 subset / 21 labels) contain no
myofibroblast label, so this cannot be built from what is here without inventing labels.

## 5. Reproduce

```
$PY tree_coverage.py            # writes TREE_COVERAGE.tsv, prints the input file sha256 values
```

Inputs and their sha256 are printed by the script; `TREE_COVERAGE.tsv` is the audit itself.
The comparison and figure scripts that produced the numbers above live with the run at
`/mnt/D/EyeKB/plans/FINAL_20261209/demo_gse165784/` (`build_comparison.py`, `x1_extract.py`,
`x2_figures.py`, `x4_figqa.py`, `x5_figure_set.py`); the released report is in the same directory.