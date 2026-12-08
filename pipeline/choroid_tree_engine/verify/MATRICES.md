# Query matrices behind VERIFY_ALL_TREES.tsv

The rows of `VERIFY_ALL_TREES.tsv` are feasibility checks: each registered tree is
handed the first 240 cells of a query matrix for its species, and the only question
is whether the engine loads that tree's precomputed statistics and marker set and
returns a call. The call itself is not interpreted as accuracy.

Earlier versions of this table did not record which matrices were used, so the
numbers could not be re-derived from the repository alone. The paths below are the
ones used from 2026-12-08 onward. Rows recorded before that date are marked
`human default` / `mouse default` in the `matrix_source` column and are only known
to have used some human / mouse matrix; treat them as unreproducible provenance
and re-run with the commands below if byte-level comparison matters.

```
--matrix-human /mnt/D/EyeKB/plans/tree_wire_d0_20261204/out/CX13_central_cornea/subsample_counts.h5ad
--matrix-mouse /mnt/D/EyeKB/plans/tree_wire_d0_20261204/out/CX17_mouse_retina_all/subsample_counts.h5ad
```

Re-run one tree and compare its `result_hash` against the table:

```bash
export EYEKB_TREE_HOME=/mnt/D/EyeKB
export EYEKB_TREE_PYTHON=/mnt/D/EyeKB/envs/ctm_venv/bin/python
export PYTHONHASHSEED=0
python verify_all_trees.py \
  --matrix-human /mnt/D/EyeKB/plans/tree_wire_d0_20261204/out/CX13_central_cornea/subsample_counts.h5ad \
  --matrix-mouse /mnt/D/EyeKB/plans/tree_wire_d0_20261204/out/CX17_mouse_retina_all/subsample_counts.h5ad \
  --out /tmp/verify_one.tsv --only <TREE_ID>
```

`PYTHONHASHSEED=0` is required; without it the tie-breaking order inside the engine
changes and `result_hash` will not match.