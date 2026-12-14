# Anchor layer wired into `run_tree.py`, default off (2026-12-14)

Caliber: the common bioinformatics standard used by comparable published studies; no
stricter threshold is imposed here. The strict tier is reported alongside for reference
only and is never used to carry a conclusion or to call a result negative.

## What changed

`pipeline/choroid_tree_engine/run_tree.py` gained:

- `EYEKB_ANCHOR_LAYER` (default `0`). On-values: `1`, `true`, `yes`, case/space
  insensitive. Anything else, including unset, means off.
- `EYEKB_ANCHOR_CLUSTER_KEY` (default `leiden`) — the obs column used by the
  cluster-level guard; if the column is absent the guard is skipped and the reason is
  recorded.
- `apply_anchor_layer(tree_id, adata, map_json_path, out_dir)` — pure post-process over
  the engine result, importing `anchor_layer` lazily so the off path has no new
  dependency.
- CLI flag `--anchor-layer` (equivalent to setting the variable for one run).

Deliberate constraints:

- **only `MEM-v1` is registered** (`ANCHOR_LAYER_TREES`). Any other tree is passed
  through untouched with `reason: tree_not_registered_for_layer`; the layer never guesses
  anchors for a tree they were not curated for.
- the engine's own keys are **not** rewritten. The layer adds `anchor_layer`,
  `cell_top1_counts_layered`, `top1_layered`, and leaves `result_hash` as the identity of
  the unlayered engine result.
- the layer never raises into the caller: a failure is recorded as
  `anchor_layer.reason = layer_error:<type>:<msg>` and the engine result is returned
  intact.
- a move table (`anchor_layer_moves.tsv`) is written into the run workdir whenever
  anything changed.

## Checks actually run

| check | what it proves | result |
|---|---|---|
| `pipeline/checks/test_anchor_layer_wiring.py` | switch semantics, all non-applied branches, cell-level move, silent cells unmoved, cluster guard on/off, no new keys when off | **17 passed** |
| `pytest pipeline/checks/` | the new tests do not disturb the existing QC suite | **62 passed** (45 pre-existing + 17 new) |
| 400-cell smoke, switch off | real engine path, first 400 cells | `status: ok`, `top1 Immune::macrophage`, no `anchor_layer` key in the output |
| 400-cell smoke, switch on | same input, layer active | `result_hash` **identical** to the off run (`65b5fd8e…`), layer applied, 0 moves on that slice |
| full 10,067-cell run, switch on | the layer fires end to end | 479 cells changed = 22 cell-level + 457 cluster-level, 1 demotion, wall clock 17.3 s |

Equivalence with the offline prototype, on the same 10,067 cells:

| quantity | offline script `s14_anchor_verify_gse165784.py` | integrated `run_tree` with the switch on |
|---|---|---|
| engine `cell_top1_counts` | — | **identical to the pre-layer probe** (`call.json`) |
| `input_digest` | — | identical to the probe |
| cells changed | 479 | **479** |
| cell-level moves | 22 (`macrophage→myeloid` 17, `NK→T` 3, `T→NK` 1, `macrophage→NK` 1) | **identical, same four directions and counts** |
| cluster demotions | 1 cluster, 457 cells | **1 cluster, 457 cells** |
| layered leaf distribution | `layer_leaf_distribution` in `VERIFY_GSE165784.json` | **identical, element by element** |

So the wiring reproduces the measured behaviour exactly, and turning the switch off
returns the engine output that existed before this commit.

## How to use it

```bash
# off (default) — nothing in this file runs
python run_tree.py --tree-id MEM-v1 --adata q.h5ad

# on for one run
python run_tree.py --tree-id MEM-v1 --adata q.h5ad --anchor-layer
# or: EYEKB_ANCHOR_LAYER=1 python run_tree.py ...
```

Read `anchor_layer.applied` before reading any layered number. If it is false, the reason
field says why, and `cell_top1_counts` remains the engine's own answer.

## Boundaries, stated plainly

- **nothing in production uses this yet.** The routing layer, the MCP server and the 30
  registered trees are unchanged; the switch is off everywhere.
- the anchor sets and the reference detection rates are the ones measured on MEM-v1
  earlier today. They are curated for the four immune leaves only; every other leaf is
  passed through.
- the 0.006 margin on the one cluster demotion (observed 0.269 vs bar 0.275) is unchanged
  and still an edge decision, as recorded in `VERIFY_GSE165784_20261214.md`.
- enabling the switch for a tree other than MEM-v1 does nothing until someone curates
  anchors for it and measures the reference rates — that measurement is the gate, and it
  is not automated.

## Files

- code: `pipeline/choroid_tree_engine/run_tree.py` (switch + `apply_anchor_layer`),
  `pipeline/choroid_tree_engine/anchor_layer.py` (unchanged by this step),
  `pipeline/checks/test_anchor_layer_wiring.py`
- run outputs for the smoke tests live in `/tmp/anchor_smoke/` and are not repository
  artefacts; every number above is reproducible with the commands in "How to use it".