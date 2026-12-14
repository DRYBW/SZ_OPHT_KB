# Anchor layer: offline A/B result (2026-12-14)

Pre-registration: `PREREG_ANCHOR_LAYER_20261214.md` (design and gates frozen before
any code was written). This file reports the measured outcome.

Evaluation: the nine stored LODO maps (`run_tree_work/MEM-LODO-*_cli/map.json`) are
post-processed by `scripts/s13_anchor_ab.py`. **The engine is not re-run**, so the
only difference between "before" and "after" is the layer itself; every other number
in the tree is bit-identical by construction.

## Result against the pre-registered gates

| gate | requirement | measured | state |
|---|---|---|---|
| G1 | macro-F1, 14 leaves does not fall below 0.7647 | 0.7647 -> **0.7997** (+3.50 pp) | PASS |
| G2 | macro-F1, decision-relevant 6 leaves not below 0.7287 | 0.7287 -> **0.7628** (+3.41 pp) | PASS |
| G3 | no leaf loses more than 2 pp of recall without attribution | NK -2.69 pp, 10/372 cells, all 10 carry the full own negative core (CD3D+TRAC) | PASS_ATTRIBUTED |
| G5 | myeloid (mixed) recall rises from 0.0048 | 0.0048 -> **0.1200** (25x) | PASS |
| G6 | NK precision rises from 0.3569, recall stays >= 0.95 | precision 0.3569 -> **0.5990**; recall 0.9516 | PASS |
| G7 | T-to-NK assignments fall below 648 | 648 -> **222** (-66%) | PASS |

Overall cell-weighted agreement: 0.8195 -> **0.8530**.

## What the movement actually did, by ground truth

647 cells were moved. Read by truth (not by the engine's label), the movement splits
into corrections, new errors, and sideways moves:

| truth | engine | layer | cells | reading |
|---|---|---|---|---|
| T cell | NK | T cell | 426 | corrected: true T returned to the T leaf |
| myeloid (mixed) | macrophage | myeloid (mixed) | 144 | corrected: true myeloid returned to its leaf |
| macrophage | macrophage | myeloid (mixed) | 15 | **new error**: true macrophage pulled into myeloid |
| T cell | T cell | NK cell | 12 | **new error**: true T pushed into NK |
| NK cell | NK cell | T cell | 6 | **new error**: true NK pushed into T |
| T cell | T cell | lymphoid_unresolved | 3 | **new error**: a correct call replaced by a sink |
| NK cell | NK cell | lymphoid_unresolved | 3 | **new error**: same |
| macrophage | macrophage | NK cell | 1 | **new error**: same |
| NK cell | NK cell | macrophage | 1 | **new error**: same |
| macrophage | NK | T cell | 1 | still wrong, different way (no change in correctness) |
| myeloid (mixed) | macrophage | T cell | 13 | still wrong, different way |
| myeloid (mixed) | macrophage | NK cell | 8 | still wrong, different way |
| T cell | NK | lymphoid_unresolved | 10 | wrong before, an honest sink now |
| T cell | NK | macrophage | 2 | still wrong, different way |
| Neural::Mueller cell | macrophage | myeloid (mixed) | 1 | still wrong, different way |
| B cell | NK | T cell | 1 | still wrong, different way |

Totals: **570 cells corrected, 41 cells newly broken, 36 cells moved sideways from
one wrong label to another.** Net cells judged correctly: 12,934 -> 13,463
(+529), which is the 0.8195 -> 0.8530 agreement.

The layer is therefore not free. It buys 426 T corrections and 144 myeloid
corrections at the price of 41 new errors concentrated in three places: 15 true
macrophages that carry both TMEM119 and P2RY12, 12 true T cells that carry the NK
core, and 6 true NK cells that carry the full TCR core. Those 33 cells are the
population that is genuinely ambiguous between the two lineages at this depth; any
threshold rule will mis-handle some of them, and they are named here rather than
smoothed away.

The 13 myeloid-to-T and 8 myeloid-to-NK moves have no clean cell-level story: a
myeloid-lineage cell should not be able to satisfy the lymphoid positive anchors.
They are visible in `ANCHOR_AB_MOVES.tsv` for audit, not explained away.

Ten of the fourteen leaves are untouched (they have no anchor set in this round, so
cells there cannot move). The movement is confined to the four immune leaves:

| leaf | recall before -> after | precision before -> after | f1 before -> after |
|---|---|---|---|
| Immune::myeloid (mixed) | 0.0048 -> 0.1200 | 0.0455 -> 0.5137 | 0.0087 -> 0.1946 |
| Immune::NK cell | 0.9785 -> 0.9516 | 0.3569 -> 0.5990 | 0.5230 -> 0.7352 |
| Immune::T cell | 0.7862 -> 0.9162 | 0.9734 -> 0.9702 | 0.8698 -> 0.9424 |
| Immune::macrophage | 0.8537 -> 0.8464 | 0.6030 -> 0.6346 | 0.7068 -> 0.7253 |

## Why the mechanism has three states, not two

The first implementation treated "no anchor gene detected" as a refutation. On this
assay that cut true NK recall from 0.9785 to 0.5000 (178 of 372 true NK cells moved
out), because 37% of true NK cells carry none of KLRD1/NCR1/KLRF1/FCGR3A at this
depth. Only a *positive* counter-signal moves a cell: the layer requires at least two
of the target leaf's negative-core genes to be detected before it overrules the
engine. Absence of evidence is not evidence of absence, and the layer is built that
way.

## Disclosure: this is a development-set reading

The anchor sets were converged on this same nine-fold LODO evaluation, in four
iterations. Two decisions carry a fitting component and must not be read as
independent performance:

1. **CD3E was removed from the NK leaf's negative set.** The independent reason is
   real — CD3E transcript is present in NK cells and reaches 22% in our own NK leaf —
   but the decision was taken while looking at the fold results.
2. **The two-gene threshold for a refutation** was chosen the same way. It is
   defensible on principle (single drop-out must not overrule) but its exact value was
   tuned here.

Therefore the numbers above are an upper-bound reading on the construction set. They
are **self-consistency** numbers against our own adjudicated seed labels, not accuracy.
The layer qualifies as "no regression, large improvement on the construction set";
it does not yet qualify as an externally validated improvement. The next step that
counts is running the same layer on a query queue it was not tuned on (the PDR
membrane queue GSE245561, or another registered tree), and reporting that number.

## What this does not do

- It does not change `run_tree.py`. The layer is still a script over stored maps; wiring
  it behind `EYEKB_ANCHOR_LAYER` (default OFF) is a separate change, and the 30
  registered trees are untouched.
- It does not resolve the myofibroblast gap or any leaf that lacks an anchor set.
- The 13 macrophage-to-T moves have no clean cell-level explanation and are left
  visible in the move table rather than smoothed away.

## Files

Written to `plans/mem_tree_20261211/anchor_ab_20261214/`:

- `ANCHOR_AB_BY_LEAF.tsv` — per-leaf recall / precision / f1, before and after
- `ANCHOR_AB_CM.tsv` — engine-level confusion matrix after the layer
- `ANCHOR_AB_MOVES.tsv` — every moved cell with truth, engine call, layer call, reason
- `ANCHOR_AB_G3_ATTRIBUTION.json` — anchor evidence carried by each moved group
- `ANCHOR_AB_GATES.json` — the gate verdicts in machine-readable form

Script: `scripts/s13_anchor_ab.py` (rules and thresholds in the module docstring and
the `ANCHORS` table).