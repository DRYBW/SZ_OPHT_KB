# Pre-registration: per-leaf anchor layer and unresolved sinks (2026-12-14)

Status: **not implemented**. This file fixes the design and the acceptance gates
before any code is written, so that the change can be judged against a rule and not
against its own result.

Scope: the reference tree engine (`pipeline/choroid_tree_engine/run_tree.py`) and the
MEM-v1 tree first; other trees only after MEM-v1 passes.

## Problem this fixes

The engine assigns every query cell to the nearest leaf centre of mass. Nothing
forbids a cell from landing in a leaf whose defining lineage markers it does not
carry. Two measured consequences, both from
`CM_ENGINE_14x14_LODO.tsv` and `LODO_PR_BY_LEAF_ENGINE.tsv`:

- the myeloid (mixed) leaf receives 4 of its 1,250 cells (recall 0.0048) and 1,201
  of them go to the macrophage leaf;
- the NK leaf receives 648 of 2,486 true T cells (NK precision 0.3569).

Both are silent sinks: the cell is labelled with a name the evidence does not
support, and nothing reports that the decision was forced.

## Design

A post-processing layer over the existing per-leaf scores. The engine is not
modified; the layer reads the cluster x leaf score table that `run_tree` already
produces and re-decides each cluster under anchor evidence.

For every leaf, an anchor set with three parts:

1. **required positive** — at least one of the listed genes must be detected in the
   cluster at or above the population's own background rate;
2. **graded negative** — the listed genes must be absent or below a low bar; graded
   rather than boolean, because activated states down-regulate canonical markers
   (activated microglia lose TMEM119/P2RY12) and a boolean would push true cells
   into the sink;
3. **shared-programme discount** — genes that mark the function rather than the
   lineage (the cytotoxic programme NKG7/GNLY/PRF1, the contractile programme
   ACTA2/TAGLN/MYH9) carry **no** weight in the lineage decision, only in the
   display panel.

Anchor table for the first three leaves that need it:

| leaf | required positive | graded negative | shared-programme (ignored for lineage) |
|---|---|---|---|
| Immune::myeloid (mixed) | TMEM119, P2RY12, GPR34, SALL1 | CD68-family alone is not enough: require absence of PTPRC-high/CD3 | none |
| Immune::macrophage | CD68, MSR1, C1QA | TMEM119, P2RY12 (graded) | — |
| Immune::T cell | CD3D, CD3E, TRAC | KLRD1, NCR1, KLRF1 | NKG7, GNLY, PRF1 |
| Immune::NK cell | KLRD1, NCR1, KLRF1, FCGR3A | CD3D, CD3E, TRAC (graded) | NKG7, GNLY, PRF1 |

If no leaf's anchor test passes, the cluster goes to a sink rather than to the
top-scoring leaf:

- `myeloid_unresolved` — myeloid lineage confirmed, leaf not resolvable;
- `lymphoid_unresolved` — lymphoid lineage confirmed, leaf not resolvable.

A sink label is a legitimate output. It is never silently resolved to a sibling leaf.

## Acceptance gates

Evaluated on the same hold-out protocol as today's LODO run, so the numbers are
comparable to `LODO_SUMMARY.json`.

**Must hold (any failure blocks the change):**

- G1 macro-F1 over the 14 leaves does not fall below the current 0.7647;
- G2 the decision-relevant 6-leaf figure does not fall below the current 0.7287;
- G3 no leaf loses more than 2 percentage points of recall without the loss being
  attributed to a named cluster with a named anchor gene;
- G4 the per-cluster regression gate over the 30 registered trees reports no
  un-attributed change (same rule as the standing "no leaf may decline" gate).

**Must improve (otherwise the change is not worth its risk):**

- G5 myeloid (mixed) leaf recall rises from 0.0048;
- G6 NK leaf precision rises from 0.3569 with recall not falling below 0.95;
- G7 the T-to-NK assignment count falls below 648.

**Guard rails:**

- the anchor layer is behind a switch, default OFF, so a tree can be produced with
  and without it for comparison;
- every sink cell carries the anchor evidence that sent it there, in the per-cell
  provenance table;
- revert if any gate fails; the pre-change artefacts are kept.

## What is explicitly out of scope

- Re-tuning the engine's internal distance metric or the seed clusters.
- Any change to the 30 registered trees before MEM-v1 passes all gates.
- Adding leaves. The open gap list (myofibroblast not present in the 31 reference
  trees) stays a gap until the anchor layer is in and measured.

## Current numbers this will be judged against

| quantity | value | source |
|---|---|---|
| macro-F1, 14 leaves | 0.7647 | `LODO_PR_BY_LEAF_ENGINE.tsv`, f1 column recomputed: 10.7059 / 14 |
| macro-F1, decision-relevant 6 leaves | 0.7287 | same file, f1 column: 4.3721 / 6 |
| myeloid (mixed) recall / precision / f1 | 0.0048 / 0.0455 / 0.0087 | `LODO_PR_BY_LEAF_ENGINE.tsv` |
| NK recall / precision / f1 | 0.9785 / 0.3569 / 0.5230 | `LODO_PR_BY_LEAF_ENGINE.tsv` |
| T-to-NK assignments | 648 | `CM_ENGINE_14x14_LODO.tsv` |
| overall cell-weighted agreement | 0.8195 | `LODO_SUMMARY.json` -> `micro_cell_weighted` |
| fold-then-leaf macro | 0.8018 | `LODO_SUMMARY.json` -> `macro_fold_then_leaf` |
| decision-relevant agreement | 4792/6585 = 0.7277 | `DECLARATION_MEM-v1_reference_only.md` §10.1 (recomputed from the per-leaf recalls) |

---

## Addendum 2026-12-14: implementation deviation and its correction

This design says the layer "re-decides each cluster". The first implementation
re-decided each **cell** only. On the construction set the two are indistinguishable,
because the weak cluster there had cells that could be individually refuted; on the
independent cohort GSE165784 the difference is 22 cells versus 479.

Corrected by adding `demote_weak_clusters` to `anchor_layer.py`. The cluster rule is
frozen here, after the deviation was found:

* a cluster must hold at least 20 cells;
* one leaf call must dominate it (>= 50% of its cells);
* the mean detection of that leaf's positive anchors inside the cluster must fall
  below half of the mean measured on the leaf's own reference cells.

Result and its threshold margin: `VERIFY_GSE165784_20261214.md` and
`ANCHOR_AB_RESULT_20261214.md`. The construction-set numbers in this file were
recomputed after the refactor and are unchanged (n_moved 647, macro-F1 0.7997 /
0.7628, all gates pass), so the layer's table and the production module cannot
drift apart.