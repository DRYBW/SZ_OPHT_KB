# Choroid reference run

A self-contained, re-runnable pipeline that goes from raw CellBender objects to a finished
annotation-evidence report, with two independent channels (a marker-panel knowledge base and
two reference trees) and a byte-level reproducibility check.

This directory holds the **procedure**. It does not hold data, ontology dumps, or the
reference trees themselves — see *What is not in this repository* below.

## Why the wrapper exists

The first pass over this dataset (2026-12-08) was driven by hand, one script at a time, from
an interactive shell. That is not a pipeline: the interpreter was whatever `python` resolved
to, the thread environment was whatever the shell carried, and nothing recorded output
hashes. `run_all.py` fixes all three and adds a comparison mode.

## Eight steps

| # | Step | Script | Output |
|---|---|---|---|
| 1 | merge | `m1_merge.py` | `merged_counts.h5ad` — one object, all libraries |
| 2 | process | `$REPO/pipeline/run_pipeline.py` | `run1/` — QC, normalisation, Harmony, Leiden, per-cluster evidence |
| 3 | trees | `m2_tree_arms.py` | `trees/` — both reference trees on this run's clusters |
| 4 | assemble | `m4_assemble.py` | `comparison_table.csv`, `kb_calls.csv`, `tree_arms.json` |
| 5 | figures | `m5_figures.py` | `report_case/figures/` |
| 6 | evidence | `m3_build_report.py` | `report_case/annotation_evidence_report.json` |
| 7 | render html | `$REPO/reports/template_v1/render_eyekb_report.py` | `report_case/report.html` |
| 8 | render pdf | headless Chromium | `report_case/REPORT_*.pdf` |

```bash
# full chain into a fresh directory
python run_all.py --out /path/to/run

# resume, or run a subset
python run_all.py --out /path/to/run --from 3
python run_all.py --out /path/to/run --only 4,5,6

# compare a run against the manifest of another run
python run_all.py --verify /path/to/reference/manifest.json --out /path/to/run
```

`--verify` prints PASS/FAIL per artifact and per reading and exits non-zero on any mismatch.

## Reproducibility pins

These are set by the wrapper, not inherited from the caller:

| Pin | Value | Why |
|---|---|---|
| interpreter | `$EYEKB_PYTHON` (default: the `pipeline_env` conda env) | a different environment changes Leiden cluster counts at identical seed |
| `PYTHONHASHSEED` | `0` | string hashing is randomised per process by default, and marker-set iteration order decides tie-breaks |
| thread variables | stripped (`OMP`, `OPENBLAS`, `MKL`, `NUMEXPR`, `VECLIB`, `NUMBA`) | the pipeline sets its own defaults; a stray `OMP_NUM_THREADS` in the calling shell silently overrides them |
| pipeline seed | `20260929` | Leiden / Harmony |
| tree seed, cap | `20261201`, 240 nuclei per cluster | subsample determinism |
| tree vote floor | `0.50` | below it the leaf is treated as absent and the tree abstains |

## Path overrides

Every path resolves through `_paths.py`, each overridable by environment variable. Defaults
are the paths the published run used and serve as documentation of its provenance.

| Variable | What it points at |
|---|---|
| `EYEKB_PYTHON` | interpreter |
| `EYEKB_REPO` | this repository (for `pipeline/run_pipeline.py`) |
| `CHOROID_RAW` | glob of raw `*.h5ad` CellBender objects |
| `CHOROID_ORTHO` | mouse→human ortholog table |
| `EYEKB_KB_DIR` | knowledge-base tree (markers, ontology, plans) |
| `CHOROID_LEAF_LEDGER` | leaf → Cell Ontology ledger shared by all registered trees |
| `CHOROID_KB_NAME_MAP` | display-name → Cell Ontology mapping |
| `CHOROID_MARKER_ALIGNMENT` | unified marker alignment consumed by step 4 |
| `CHOROID_S0_COMMON_DIR` | directory holding `s0_common.py` (ontology + relation helper) |
| `CHOROID_TREE_DIR`, `CHOROID_PRECOMP_V7` | reference-tree engine and its precomputed human object |
| `CHOROID_SEED`, `CHOROID_TREE_SEED`, `CHOROID_TREE_CAP`, `CHOROID_TREE_MIN_VOTE`, `CHOROID_KB_MIN_MARGIN` | the pins in the table above |

## Result-directory contract

A run directory carries:

| File | Written by | Content |
|---|---|---|
| `manifest.json` | `run_all.py` | per-step command, wall time, return code; SHA-256 of every artifact; the readings a human would quote |
| `run1/annotation_evidence_report.json` | step 2 | per-cluster evidence from the pipeline |
| `run1/stage_a/cluster_markers.csv` | step 2 | top markers per cluster |
| `trees/tree_runs.json` | step 3 | `result_hash` per tree |
| `trees/tree_clusters_<tree>.tsv` | step 3 | per-cluster leaf and vote share, per tree |
| `comparison_table.csv` | step 4 | one row per cluster; the only writer of this file |
| `kb_calls.csv` | step 4 | the knowledge-base channel's call per cluster, with its margin |
| `tree_arms.json` | step 4 | which trees exist, their scope/size/hash, and which cluster was read from which tree |
| `report_case/…` | steps 5–8 | figures, evidence JSON, HTML, PDF |

Two rules hold the file set together:

1. **One writer per artifact.** `m4_assemble.py` owns `comparison_table.csv`;
   `m3_build_report.py` renders and does not re-serialise it. Before this rule existed the
   two scripts computed the knowledge-base channel with different rules and each overwrote
   the other's table, so the report and its shipped CSV could describe two different callers.
2. **Row indices are positions in the post-QC object.** The tree subsample index comes from
   `run1/stage_a/processed.h5ad`; `m2_tree_arms.py` refuses to run if the counts object has a
   different number of rows, because the indices would still be in range while pointing at
   the wrong cells.

## What is verified

Two full chains from the raw objects, in separate directories:

```
8/8 artifacts byte-identical
8/8 readings identical
```

Artifacts compared: `merged_counts.h5ad`, `processed.h5ad`, `cluster_markers.csv`,
`cluster_sizes.csv`, both `tree_clusters_*.tsv`, `tree_runs.json`, `comparison_table.csv`.
The PDF is excluded from the byte-exact set on purpose: Chromium embeds a creation timestamp,
so the file changes by a few hundred bytes between prints while the rendered content is the
same.

## What is not in this repository

- the dataset (project data, never published as source)
- the ontology dump (`cl-base.obo`) — stays at `$EYEKB_KB_DIR`
- the **precomputed statistics** for each reference tree (1.1 GB across 30 trees) —
  published as a release asset, not committed. Point `EYEKB_TREE_HOME` at them.
  The engine, the tree registry, the marker sets and a per-tree feasibility check
  live in `pipeline/choroid_tree_engine/`
- `s0_common.py` — an ontology/relation helper shared with other lines, kept where it lives;
  point `CHOROID_S0_COMMON_DIR` at it

A checkout therefore re-runs the **procedure** but needs those inputs supplied to produce
numbers. That is intentional: the code is the part that should be reviewable and portable.

## Reading the output

The comparison letters describe the relation between two channels, not correctness:

| Letter | Meaning |
|---|---|
| C | both channels give the same Cell Ontology term |
| R | same lineage, one side coarser |
| D | different ontology branches — **not adjudicated**, listed for review |
| M | one channel returned no candidate |

There is no accuracy figure in this pipeline. It is used on datasets that have no
author-level annotation, so there is no truth to score against.