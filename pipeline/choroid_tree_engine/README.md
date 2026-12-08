# Reference-tree engine

One reference tree, one matrix, one answer: which leaf of the tree does this
cluster of cells belong to. This directory holds the engine, the registry of
every tree, and the leaf-to-ontology mapping.

```
run_tree.py              run_tree(tree_id, matrix) -> call, vote share, result hash
tree_registry.py         registry rows + asset path resolution
verify_all_trees.py      run every tree once and report which ones run
package_assets.py        assemble the release staging tree from the asset tree
split_assets.py          split the staging tree into one archive per tree
TREE_REGISTRY.tsv        one row per tree: scope, species, stage, role, sizes
TREE_REGISTRY.json       per-tree precomputed-statistics descriptor + leaf names
leaf_to_cl_unified.tsv   tree leaf -> Cell Ontology id mapping (476 leaves, 31 trees)
refmarkers/
  index.json             marker directories shipped here rather than in the archive
  ref_markers_v7/        reference_markers.h5 for RPE-v7
  m_ret_ref_markers_v1/  reference_markers.h5 for M-RET-v1
```

Thirty-one trees are registered. All thirty-one were run end to end before this was
published; see *Verification* below.

## Install

Two things have to be supplied from outside the repository: the tree assets, and
an interpreter with `cell_type_mapper` installed.

The assets ship as **one archive per tree** on the release page, so you can fetch
only the trees you use and a failed transfer costs one tree rather than the set.

```bash
export EYEKB_TREE_HOME=/path/where/you/keep/tree/assets
export EYEKB_TREE_PYTHON=/path/to/conda/envs/your_env/bin/python

gh release download tree-assets-v2 --pattern 'tree-*.zip' --dir /tmp/tree-assets
for z in /tmp/tree-assets/tree-*.zip; do unzip -o "$z" -d "$EYEKB_TREE_HOME"; done
```

Each archive carries its files at the paths the registry expects
(`plans/...`) plus a `MANIFEST.tsv` for that tree alone, so they can be unpacked
in any order and checked individually:

```bash
cd "$EYEKB_TREE_HOME" && sha256sum -c <(awk -F'\t' 'NR>1{print $5"  "$3}' MANIFEST.tsv)
```

## Run

```bash
# one tree, one matrix
python run_tree.py --tree-id RPE-v7 --adata matrix.h5ad --out call.json

# every tree, feasibility check
python verify_all_trees.py --matrix-human human.h5ad --matrix-mouse mouse.h5ad \
    --out verify.tsv
```

`result_hash` is a sha256 over the call plus the unrounded floats, so two runs
that agree bit-for-bit produce the same hash. Compare on the hash, not on the
printed values.

## Assets: what ships where

| | Size | Where |
|---|---:|---|
| engine, registry, leaf ledger, 2 marker sets | 1.9 MB | this directory, in git |
| precomputed statistics + marker sets, 31 trees | 1,129 MB | release `tree-assets-v2`, one archive per tree |

The precomputed statistics are the engine's reference distributions. They are
published as a release asset rather than committed because adding 1.1 GB to git
history is permanent and cannot be undone later.

Without them the engine does not guess and does not crash — it returns
`{"status": "precomp_missing", "detail": "<the path it looked for>"}`, or
`engine_python_missing` naming the interpreter it expected. Both name what is
missing.

## Gene spaces

Four trees keep their reference in Ensembl gene ids (`ENSG…`) while a typical
expression matrix uses symbols (`GAPDH`). Those trees need a query matrix in
their own id space; handed a symbol matrix they fail at the marker step with
`No gene overlap between reference and query set`. That is a property of the
input, not of the tree. `verify_all_trees.py --matrix-map` takes a JSON file
mapping `tree_id` to a matrix for such cases.

## Environment

| Variable | Default | Meaning |
|---|---|---|
| `EYEKB_TREE_HOME` | `/mnt/D/EyeKB` | root that relative asset paths resolve against |
| `EYEKB_TREE_PYTHON` | `$EYEKB_TREE_HOME/envs/ctm_venv/bin/python` | interpreter with `cell_type_mapper` |
| `EYEKB_REFMARKERS_INDEX` | `refmarkers/index.json` if present | overrides per-tree marker directories |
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

A reference-marker file also names the statistics file it was derived from, and
cell_type_mapper resolves that name against the working directory. Marker sets
built on another machine therefore fail lookup even when the statistics are
present. `run_tree.py` writes a copy of the marker file into the work directory
with that one field pointed at the resolved statistics file; the marker pairs
themselves are untouched, and the original value is reported back as
`engine.markers_declared_stats`.

## Verification

Every tree was run on 240 cells and asked only whether it returns a call —
a feasibility check, not an accuracy check. The calls those slices produced say
nothing about how good a tree is.

| | Result |
|---|---|
| trees run | 31 / 31 returned a call |
| per-tree record | `verify/VERIFY_ALL_TREES.tsv` (query matrices in `verify/MATRICES.md`) |
| archive integrity | 62 / 62 files match `MANIFEST.tsv` sha256 |
| asset count | 31 archives, 1,129 MB total |

The choroid pipeline's two trees were checked harder, against the recorded run
of the pipeline:

| Tree | cells | top call | `result_hash` |
|---|---:|---|---|
| RPE-v7 | 5,231 | retinal pigment epithelial cell | `360d2151506452f7…` |
| M-RET-v1 | 5,231 | Mueller cell | `ddabf58cfc16a519…` |

Both hashes equal the recorded values, and all six artifacts of the tree step
are byte-identical.

## Not in this repository

- the tissue-routing layer that picks a tree from tissue/species/stage; this
  pipeline names trees explicitly, so it does not need one
- the registry's scoring and evidence columns — they point at internal run
  records. The runtime columns (`tree_id`, `scope_key`, `species`, `stage`,
  `status`) are copied unchanged, and the export fails if any of them differ.
- any query dataset