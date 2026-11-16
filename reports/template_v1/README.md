# EyeKB annotation evidence report template (v1)

One renderer and one Jinja template that turn an EyeKB result directory into a single
self-contained English HTML report: no network access, no writes into the result directory, no
invented values. The layout, CSS tokens and information hierarchy are derived from the reviewed
`CX04_fovea_annotation_report_v3_en.html` design (A4, two-column evidence panels, four-colour
comparison vocabulary).

```
template_v1/
  render_eyekb_report.py                      renderer (CLI)
  templates/report.html.j2                    document structure
  templates/report.css                        v3 stylesheet + template additions
  schema.json                                 input contract, token map, scan patterns
  tests/test_render.py                        27 assertions (unittest)
  examples/CX04_fovea_annotation_report_template.html
  README.md
```

Interpreter used for development and verification:

```
/mnt/data/ZJY/Project/OPHT_KB/SZ_OPHT_KB/.venv/bin/python   # Jinja2 3.1.6, Pillow 12.x
```

## Quick start

```bash
cd /mnt/data/ZJY/Project/EyeKb/reports/aizex_redesign_20261116/template_v1

/mnt/data/ZJY/Project/OPHT_KB/SZ_OPHT_KB/.venv/bin/python render_eyekb_report.py \
  --result-dir /mnt/data/ZJY/Project/EyeKb/results/CX04_cowan_fovea \
  --out examples/CX04_fovea_annotation_report_template.html \
  --dataset-id CX04_cowan_fovea --region Fovea --strict
```

Expected console summary (CX04):

```
clusters      : 25  cells: 19,753
figures       : 3 embedded  svg: 31
cjk/fullwidth : 0 (visible text) / 0 (whole document)
disallowed    : 0 (visible text) / 0 (whole document)
```

## CLI

| Flag | Required | Meaning |
| --- | --- | --- |
| `--result-dir` | yes | directory holding the evidence JSON, comparison CSV and `figures/`; opened read-only |
| `--out` | yes | output HTML file (parent directories are created) |
| `--mode` | no | `auto` (default: evaluation when `comparison_table.csv` is present, otherwise evidence), `evidence` (no reference annotation; no agreement statistic exists), `evaluation` (the reference table is required) |
| `--strict` | no | fail with exit code 3 when a required field is missing, or when CJK / full-width characters or disallowed vocabulary appear in the rendered document |
| `--dataset-id` | no | display name on the cover and in the sources section (default: directory name) |
| `--region` | no | optional region label, e.g. `Fovea`; it only affects display, never a number |
| `--quiet` | no | suppress the warning list (counts and exit code are unchanged) |

Exit codes:

| Code | Meaning |
| --- | --- |
| 0 | report written; no blocking problem |
| 2 | required input structure missing (no result directory, no evidence JSON, no clusters) |
| 3 | `--strict` only: required field or asset missing, or the language/vocabulary scan found hits |

The report file is always written before the exit code is decided, so a failing strict run still
leaves the document on disk for inspection.

## Report modes

One renderer, two legal outputs. The difference is whether a reference annotation was supplied, and
it is never inferred from a filename or a previous run.

| Mode | When | Reference comparison | Agreement statistic |
| --- | --- | --- | --- |
| `evidence` | no `comparison_table.csv` | not applicable; no cluster is placed in a comparison category | none — it does not exist, and it is not defaulted to `M` |
| `evaluation` | `comparison_table.csv` present | four-level comparison against the supplied reference | cell-count-weighted cluster-level concordance with the modal reference annotation |

`--mode auto` (the default) picks `evaluation` when the table is present and `evidence` otherwise.
`--mode evaluation` without the table is a required-input error (exit 3 under `--strict`), so a
report cannot silently downgrade from an evaluation to an evidence report.

Both modes report the same cluster evidence, the same rule-based QC grade and the same review
flags. The grade is computed without any reference and is identical in the two modes.

## Input contract

The contract lives in `schema.json` and is enforced by the renderer.

| File | Required | Used for |
| --- | --- | --- |
| `annotation_evidence_report.json` | yes | cluster evidence: cell counts, candidates, `n_shared`, shared genes, composition flags, literature, QC rules |
| `comparison_table.csv` | evaluation mode only | reference annotation, four-level comparison, annotation-family mapping, tissue-scope fields. Absent means the run is an **evidence report**, not an evaluation report |
| `figures/umap_compare.png\|jpg` | yes (asset) | the two stacked UMAP panels |
| `figures/cluster_composition.png\|jpg` | yes (asset) | the supplied per-cluster composition figure |
| `run_summary.json` | no | run duration, grade distribution, decision-file status |

Per-cluster JSON fields: required `cluster`, `n_cells`, `confidence`; optional `fraction_pct`,
`top_genes`, `kb_marker.celltype_ranking`, `tissue_composition`, `disease_prior`, `literature`,
`confidence_rules_fired`.

CSV columns: required `cluster`, `n_cells`, `verdict`, `ref_cell_type`; optional
`ref_cell_type_top3`, `ref_author`, `pred_top1`, `pred_n_shared`, `pred_top3`, `grade`,
`ref_family`, `pred_family`, `tissue_scope_status`, `tissue_scope_mode`, `antseg_guard_status`,
`antseg_demoted`, `antseg_demoted_n`.

### Comparison tokens

`comparison_table.csv` may carry non-English verdict tokens. They are mapped to the four English
categories through `schema.json → verdict_tokens`; the raw token is never printed.

| Token in CSV | Code | English label |
| --- | --- | --- |
| `✅一致` | C | Concordance |
| `🔄相关` | R | Related annotation |
| `❌不一致` | D | Discordance |
| `❓混合/低信息` | M | Mixed or insufficient evidence |
| `concordant` / `related` / `discordant` / `mixed_or_insufficient` / `C` / `R` / `D` / `M` | as named | as named |

An unmapped token prints a warning and is treated as **M**; it is never guessed into C.

## Field mapping

| Report element | Source |
| --- | --- |
| Cover eyebrow, footer | `inputs.species`, `inputs.tissue`, `--region` |
| `25` clusters | number of records in `clusters[]` |
| `19,753` cells | sum of `clusters[].n_cells` |
| `20 / 25` named candidates | count of clusters whose CSV `pred_top1` is non-empty |
| `67.8%` concordance | sum of CSV `n_cells` where verdict maps to C / total cells |
| Figure 1 grade bar | `clusters[].confidence` counts |
| Figure 1 coverage dots | one dot per cluster, filled when CSV `pred_top1` is non-empty |
| Figure 2 bars | CSV `n_cells` per cluster, colour = mapped `verdict` |
| Facts beside Figure 2 | CSV `n_cells` summed per mapped verdict |
| Figure 3 ranking | `n_cells × U` (see below); colour = mapped `verdict` |
| Figure 4 index | cluster id, CSV `pred_top1`, mapped `verdict` |
| Figure 5 | `figures/cluster_composition.*` embedded verbatim |
| Figure 6 share check | `tissue_composition.observed_vs_baseline` (`observed_pct`, `donor_iqr_pct`, `donor_median_pct`, `donor_range_pct`) |
| Figures 7 and 8 | `figures/umap_compare.*` split into upper and lower half |
| Panel header | `cluster`, `n_cells`, `fraction_pct`, `confidence` |
| Panel candidate | CSV `pred_top1`, `pred_n_shared`; genes from `kb_marker.celltype_ranking[].shared_genes` |
| Panel reference line | CSV `ref_cell_type` |
| Panel share block | `tissue_composition.observed_vs_baseline` + flag |
| Panel review paragraph | assembled from CSV verdict, `confidence_rules_fired`, composition flag and candidate list |
| Panel literature | `literature.per_celltype[<label>].results[0]` (PMID, journal, year, snippet) |
| Panel details | `confidence_rules_fired`, full `celltype_ranking`, `top_genes`, composition record, CSV `ref_cell_type_top3`, `ref_family`/`pred_family`, remaining snippets, `literature.gene_query`, `disease_prior`, CSV tissue-scope fields |
| Panel footer | rank and `N × U` |
| Section 09 hashes | SHA-256 of every input file that was read |

### Derived measures

| Measure | Formula |
| --- | --- |
| Candidate coverage | clusters with non-empty `pred_top1` / all clusters; cells: their `n_cells` / total |
| Cell-count-weighted cluster-level concordance with the modal reference annotation | `n_cells` of verdict C / total `n_cells`, one decimal; evaluation mode only. Because the reference label is the within-cluster mode, this is not a per-cell accuracy |
| Review-trigger count U | one point each for `no_named_marker_candidates`, `no_literature_results`, `weak_marker_match`, `candidate_tie`, one composition flag among `within_range_outside_iqr` / `outside_range` / `no_baseline_row`, one comparison flag among R / D |
| Curation priority | `n_cells × U`; ties by descending `n_cells`, then ascending cluster id |

With the CX04 inputs this reproduces the reference ranking exactly (C16 11,691; C07 4,160;
C12 3,844; ... C13 52) and the reference concordance (13,387 / 19,753 = 67.8%).

## Missing-data policy

| Situation | Behaviour |
| --- | --- |
| Required top-level key, required cluster field, required CSV column, required asset | error recorded; `--strict` exits 3; a non-strict run still renders and prints the gap as `Not available` |
| `comparison_table.csv` absent in `evidence` mode | not an error: one warning, no comparison vocabulary in the document, agreement statistic reported as `Not applicable` |
| `comparison_table.csv` absent in `evaluation` mode | error recorded; `--strict` exits 3 |
| Optional field absent (`literature`, `tissue_composition`, `fraction_pct`, `run_summary.json`, ...) | `Not available` in the document + one warning line; exit code stays 0 |
| Empty CSV `pred_top1` | treated as "no named candidate", which is a legal value, not a missing field |
| Cluster present in JSON but absent from the CSV | reference comparison block prints `Not available`, verdict M, warning |
| CSV row without a JSON record | warning, row not rendered (a panel needs an evidence record) |
| `fraction_pct` absent | derived from `n_cells` / total and labelled `(derived)` |
| Figure file absent | dashed placeholder "Figure not available", zero base64 images for it, warning, strict error |

Nothing is filled from context, previous runs, filenames or the reference report.

## Figures

* `umap_compare` is split at the blank row band nearest the vertical centre (scanned between 30%
  and 70% of the height, minimum 4 blank rows); both halves are trimmed of white margins.
  No coordinate, label or count is recalculated.
* `cluster_composition` is embedded unchanged (white margins trimmed only).
* All three are written as PNG data URIs inside the HTML; the document declares
  `Content-Security-Policy: default-src 'none'; img-src data:` and contains no external reference.
* Pillow is required for figure handling. Without it the report still renders, with placeholders
  and a warning.

## Language and vocabulary gate

Applied to the rendered output, twice: once on the visible text and once on the whole document with
base64 payloads removed.

* **CJK / full-width ranges:** U+2E80-2EFF, U+3000-303F, U+3040-30FF, U+3400-4DBF, U+4E00-9FFF,
  U+F900-FAFF, U+FE30-FE4F, U+FF00-FFEF, U+20000-2FFFF.
* **Disallowed vocabulary** (case-insensitive, from `schema.json → disallowed_patterns`): `card`,
  `cards`, `queue`, `queues`, `first-screen`, `first screen`, `semantic color/colour`, `traceability`,
  `workflow(s)`, `pipeline(s)`, `handoff(s)`, `actionable`, `deep dive`.
* **Exception:** `JCI Insight` (`schema.json → allowed_phrases`) is removed before matching so a
  journal name can never trip the gate.
* `--strict` exits 3 on any hit; a non-strict run prints the counts and the first hits with context.

The template body is written in plain ASCII. Typographic characters that arrive inside supplied
snippets (for example an en dash in a literature excerpt) are reproduced unchanged; they are not
CJK and do not fail the gate.

## How EyeKB exports the inputs

The result directory is produced by the annotation run; the renderer only consumes it.

```bash
KB=/mnt/data/ZJY/Project/OPHT_KB/SZ_OPHT_KB
cd /mnt/data/ZJY/Project/EyeKb

# 1. counts input for one dataset
$KB/.venv/bin/python scripts/prep_input.py --id CX04_cowan_fovea --cap 100000

# 2. annotation evidence + run summary (run from the KB root)
cd $KB
$KB/.venv/bin/python pipeline/run_pipeline.py \
  --input /mnt/data/ZJY/Project/EyeKb/workdir/CX04_cowan_fovea/input.h5ad \
  --species human --tissue retina --sample-col sample \
  --out /mnt/data/ZJY/Project/EyeKb/results/CX04_cowan_fovea

# 3. comparison table and both source figures
cd /mnt/data/ZJY/Project/EyeKb
$KB/.venv/bin/python scripts/compare_and_plot.py CX04_cowan_fovea
```

Step 2 writes `annotation_evidence_report.json` and `run_summary.json`; step 3 writes
`comparison_table.csv`, `figures/umap_compare.png|pdf` and `figures/cluster_composition.png|pdf`.
`scripts/run_all.py` performs steps 1-2 for every registered dataset. The batch driver skips a
dataset once `annotation_evidence_report.json` exists, so re-running it does not overwrite evidence.

## Verification

```bash
cd /mnt/data/ZJY/Project/EyeKb/reports/aizex_redesign_20261116/template_v1
PY=/mnt/data/ZJY/Project/OPHT_KB/SZ_OPHT_KB/.venv/bin/python

# mode and contract suite (self-contained, no CX04 inputs needed): 9 tests
$PY tests/test_modes.py

# full CX04 suite: 27 tests (panels, cell total, concordance, images, SVG, scans, CLI, read-only)
#   needs the CX04 result directory; set EYEKB_CX04_DIR to point at it
$PY tests/test_render.py -v

# strict render of the committed example
$PY render_eyekb_report.py \
  --result-dir /mnt/data/ZJY/Project/EyeKb/results/CX04_cowan_fovea \
  --out examples/CX04_fovea_annotation_report_template.html \
  --dataset-id CX04_cowan_fovea --region Fovea --strict

# independent counts, without the renderer
$PY - <<'PY'
import re
h = open('examples/CX04_fovea_annotation_report_template.html', encoding='utf-8').read()
print('panels', h.count('class="cluster-panel"'))
print('images', h.count('src="data:image/'))
print('svg', h.count('<svg'))
print('cjk', len(re.findall(r'[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]', h)))
PY
```

Expected: `panels 25`, `images 3`, `svg 31`, `cjk 0`.

A4 check: open the file in a browser and print to PDF at A4 with 12/13 mm margins. The print
stylesheet hides the toolbar, switches the panel grid to a single column with two panels per page,
and keeps `break-inside: avoid` on every panel and table row.

## Customizing

* **Colours and type scale:** `:root` tokens at the top of `templates/report.css`
  (`--ink`, `--blue`, `--warm`, `--C/--R/--D/--M`). The template additions are appended at the end
  of the file and only take effect on paper or on new classes.
* **Vocabulary and scan ranges:** `schema.json` (`disallowed_patterns`, `allowed_phrases`,
  `cjk_policy`). The renderer reads the file at start-up, so no code change is needed.
* **Required vs optional fields:** `schema.json` (`json_required`, `cluster_required`,
  `csv_required_columns`). Anything not listed there is optional and degrades to `Not available`.
* **New sections:** add them to `templates/report.html.j2` and, if they need data, extend
  `build_model()`; keep numbers derived from the model rather than hard-coded in the template.

## Known limits

* The comparison table carries one reference label per cluster (the within-cluster mode) and a top-3
  list; it is not a per-cell reference annotation.
* Literature snippets are reproduced from the evidence file and are not re-verified against full
  text, so a snippet can be weakly related to the cluster it is printed under; the panel says so.
* Figures are embedded as PNG; the file grows with image area (~1.0 MB for CX04 with 25 clusters).
* The report orders manual review (N × U); it does not score annotation quality and does not replace
  `decisions_template.csv`.