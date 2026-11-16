# Template v1 — validation record (2026-11-16)

## Render

```bash
cd /mnt/data/ZJY/Project/EyeKb/reports/aizex_redesign_20261116/template_v1
PY=/mnt/data/ZJY/Project/OPHT_KB/SZ_OPHT_KB/.venv/bin/python
$PY render_eyekb_report.py \
  --result-dir /mnt/data/ZJY/Project/EyeKb/results/CX04_cowan_fovea \
  --out examples/CX04_fovea_annotation_report_template.html \
  --dataset-id CX04_cowan_fovea --region Fovea --strict
```

Observed:

```
renderer      : v1.0.0
clusters      : 25  cells: 19,753
figures       : 3 embedded  svg: 31
cjk/fullwidth : 0 (visible text) / 0 (whole document)
disallowed    : 0 (visible text) / 0 (whole document)
EXIT=0
```

## Tests

```bash
$PY tests/test_render.py -v
```

Observed: `Ran 27 tests ... OK` (exit 0).

## Output checks

| Check | Result |
|---|---|
| `class="cluster-panel"` | 25 |
| Total cells | 19,753 |
| Named candidates | 20 / 25 |
| Cell-weighted concordance | 13,387 / 19,753 = 67.8% |
| Rule-based QC grades | 4 / 16 / 5 |
| Base64 images | 3 |
| Inline SVG | 31 |
| CJK / full-width characters | 0 (whole document) |
| Disallowed vocabulary | 0 (whole document; `JCI Insight` allowed) |
| PMIDs | 30 unique, all present in `annotation_evidence_report.json` |
| A4 PDF | 24 pages, no blank page, no horizontal overflow |

## Read-only guarantee

The renderer opens the result directory read-only. A `find results/CX04_cowan_fovea -newermt ...`
check after rendering returned 0 changed files.

## Platform note

The English report design came from the Aizex GPT-6/极高 rounds. The template/code round was
implemented locally and validated here because the Aizex thread returned empty messages/network
errors on the two template attempts; this file records the actual local verification, not a claim
about the platform run.

## Known limits

- `comparison_table.csv` has one reference label per cluster (within-cluster mode), not per-cell labels.
- Literature snippets are reproduced, not re-verified against full text.
- Figures are embedded as PNG; CX04 output is ~1.0 MB.
- The report orders manual review (N × U); it does not replace `decisions_template.csv`.