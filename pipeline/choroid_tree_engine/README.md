# Reference-tree engine

One reference tree, one matrix, one answer: which leaf of the tree does this
cluster of cells belong to. This directory holds the engine, the registry of the
trees used by the choroid pipeline, and the two marker sets those trees need.

```
run_tree.py              run_tree(tree_id, matrix) -> call, vote share, result hash
tree_registry.py         registry rows + asset path resolution
TREE_REGISTRY.tsv        one row per tree: scope, species, stage, role, sizes
TREE_REGISTRY.json       per-tree precomputed-statistics descriptor + leaf names
leaf_to_cl_unified.tsv   tree leaf -> Cell Ontology id mapping (462 leaves, 30 trees)
refmarkers/
  index.json             which marker directory belongs to which tree
  ref_markers_v7/        reference_markers.h5 for RPE-v7
  m_ret_ref_markers_v1/  reference_markers.h5 for M-RET-v1
```

The two registry files and the leaf ledger are exported from the internal
registry by a build script that is not shipped here. What the export guarantees,
and what you can check against the files:

- the runtime columns (`tree_id`, `scope_key`, `species`, `stage`, `status`) are
  copied unchanged — the export fails if any of them differ;
- scoring and evidence columns are left out, since they point at internal run
  records;
- every asset path is relative, and no absolute path survives;
- the leaf ledger covers 462 leaves across 30 trees, with the note column in
  English.

## Two ways to run it

```bash
# a tree and a matrix
python run_tree.py --tree-id RPE-v7 --adata matrix.h5ad --out call.json

# or from Python
import run_tree
out = run_tree.run_tree("RPE-v7", matrix)   # matrix = path or AnnData
```

`result_hash` is a sha256 over the returned call plus the unrounded floats, so
two runs that agree bit-for-bit produce the same hash. Compare on the hash, not
on the printed values.

## What is in this directory and what is not

In: the engine, the registry, the leaf-to-ontology mapping, the marker sets for
the two trees the choroid pipeline uses (about 2 MB of text and marker tables).

Not in: the **precomputed statistics** for each tree. Those are two files of
26 MB and 33 MB, published as release assets rather than committed here, because
adding them to git history would double the repository size permanently. Put them
where `EYEKB_TREE_HOME` points:

```
$EYEKB_TREE_HOME/plans/refmap_plan_20261201/precomputed_scrna_v7.h5      (RPE-v7)
$EYEKB_TREE_HOME/plans/refmap_plan_20261201/precomp_m_ret_v1.h5          (M-RET-v1)
```

Without them the engine does not guess and does not crash — it returns
`{"status": "precomp_missing", "detail": "<the path it looked for>"}`. That is
the intended failure: it names the file you need.

Also deliberately absent: the tissue-routing layer that picks a tree from
tissue/species/stage, and the registry's scoring and evidence columns. This
pipeline calls trees by explicit `tree_id`, so it needs neither. Routing and
scoring results are reported in the project's own run records.

## Environment

| Variable | Default | Meaning |
|---|---|---|
| `EYEKB_TREE_HOME` | `/mnt/D/EyeKB` | root that relative asset paths resolve against |
| `EYEKB_TREE_PYTHON` | `$EYEKB_TREE_HOME/envs/ctm_venv/bin/python` | interpreter with `cell_type_mapper` installed |
| `EYEKB_REFMARKERS_INDEX` | `refmarkers/index.json` if present | overrides the per-tree marker directories |
| `EYEKB_TREE_REGISTRY_TSV` / `_JSON` | the two files here | alternative registry location |

An absolute path in the registry is used as given, so the same checkout runs
against an internal asset tree without editing anything.

## Pinned behaviour

| Pin | Value | Why |
|---|---|---|
| seed | `20261201` | the engine's bootstrap seed; recorded in every result |
| normalization | `raw` | matches the reference statistics |
| bootstrap iterations / factor | 100 / 0.5 | as recorded for the reference build |
| min markers / runners-up | 10 / 5 | as recorded for the reference build |
| aggregation | sort by `cell_id`, then `math.fsum` | float addition order otherwise moves the last digit |

The last row matters: the engine returns probabilities per cell, and averaging
them in the order the engine happened to return them changes the sum in the last
digit. Sorting then summing makes the aggregate independent of that order, which
is what allows two runs to produce the same hash.

## Verification

The engine in this directory was run against the two matrices used by the
choroid pipeline and compared with the recorded run:

| Tree | cells | top call | `result_hash` |
|---|---:|---|---|
| RPE-v7 | 5,231 | retinal pigment epithelial cell | `360d2151506452f7…` |
| M-RET-v1 | 5,231 | Mueller cell | `ddabf58cfc16a519…` |

Both hashes equal the values in the recorded run, and all six artifacts of the
tree step (`tree_runs.json`, both per-cluster tables, both per-cell tables, the
gene-mapping report) are byte-identical. Re-exporting the registry and the leaf
ledger from the internal copies reproduces this directory.