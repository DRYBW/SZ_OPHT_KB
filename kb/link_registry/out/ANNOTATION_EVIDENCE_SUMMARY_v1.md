# Annotation evidence coverage

How much of this project's annotation carries a source a reader can follow. One row per cluster; a
cluster the system abstained on carries no label, so it carries no citation.

- clusters: **721** over **1,495,330 cells**
- answered (a label was emitted): **541** clusters / **1,147,640** cells
- answered **and** backed by at least one paper: **541** clusters (100.0% of answered) / **1,147,640** cells (100.0% of answered cells)
- answered with a textbook page anchor as well: **368**
- abstained (no label, no citation - by design): **180** clusters

| library the supporting entry comes from | clusters |
|---|---|
| retina | 305 |
| membrane | 180 |
| k9_ocs | 53 |
| face_v6 | 3 |

Rows flagged `config_dependent` change verdict when a knowledge-base switch is flipped; their label in this table is the one the panel recorded, not necessarily the shipped default.

## How checkable is a citation (knowledge-entry level)

A citation counts as checkable when the cited paper's own full text states at least one of the marker genes of the entry. Same rule applied before and after the full-text index is wired in.

| library | entries | citation rows | rows whose paper states a marker gene | of those, found by the index rather than the label search | entries with at least one checkable citation |
|---|---|---|---|---|---|
| membrane | 23 | 814 | 488 (60%) | 377 | 23/23 |
| antseg_v10 | 16 | 861 | 757 (88%) | 585 | 16/16 |
| retina_dev | 14 | 501 | 329 (66%) | 238 | 11/14 |
| retina | 10 | 616 | 525 (85%) | 427 | 10/10 |
| retina_interneuron | 10 | 551 | 454 (82%) | 361 | 10/10 |
| retina_v6 | 10 | 464 | 369 (80%) | 276 | 10/10 |
| choroid_v16 | 7 | 208 | 100 (48%) | 78 | 7/7 |
| face_v6 | 7 | 172 | 63 (37%) | 38 | 5/7 |
| k9_ocs | 4 | 164 | 122 (74%) | 91 | 4/4 |
| cl56_v15 | 3 | 181 | 160 (88%) | 126 | 3/3 |
| optic_nerve_v12 | 3 | 81 | 56 (69%) | 34 | 3/3 |
| onfibro_v13 | 1 | 77 | 67 (87%) | 57 | 1/1 |
| **total** | **108** | **4690** | **3490 (74%)** | **2688** | **103/108** |

Table re-taken 2026-12-23 against `LINK_REGISTRY_v2.jsonl` (card t_05e9bfb0): the registry now covers the whole scope (`all` ∪ `retina_dev`, 108 marker entries), every citation carries its chunk text, and the rows carry the corpus they were built against. The earlier columns (80 entries / 3,993 rows) belonged to registry v1 and were left on disk untouched. The version of this table that preceded the 2026-10-25 re-take read 2,106 citation rows / 1,241 checkable; those row counts were already stale when written. Two libraries entered after that reading (`onfibro_v13`, `cl56_v15`) and three more with registry v2 (`choroid_v16`, `optic_nerve_v12`, `retina_dev`).

Before the index (read at the 2026-10-21 full-text-index wave): 1,489 rows, 624 checkable (41.9%), 361 distinct papers, 75/80 entries.
After (same wave): 2,106 rows, 1,241 checkable (58.9%), 497 distinct papers, 78/80 entries.
The paper-level detail, with the chunk and section where each marker was found, is in `ANNOTATION_EVIDENCE_APPENDIX_v1.md` (machine-readable twin: the `.tsv`).

## Registered gaps

- Five entries record **no panel at all** in their source library (`face_v6::Fibroblast`, `face_v6::Myofibroblast`, `retina_dev::BC_precursor`, `retina_dev::glia_precursor`, `retina_dev::RPE_fetal`), so nothing about them can be checked against a paper's text; their citations stay at the label level.
- Marker genes that occur nowhere in the corpus are listed in the gene index provenance (`out/GENE_PAPER_INDEX_v1.json`, `genes_without_hits`).
- Re-taken 2026-12-23, same change as the table above: the current reading of `scripts/audit_link_circularity.py LINK_REGISTRY_v2.jsonl` is: 108 marker entries, 108/108 reachable at all, 108/108 reachable excluding this registry's own rendered appendix, 0 relying on that appendix alone.

These are disclosure readings. Nothing here feeds a score, a weighting or a ranking.
