# NK leaf identity check (2026-12-14)

Closes item 4 of `REVIEW_TRIAGE_qwen4max_20261211.md` ("NK seed cluster marker
detection rates") and decides the branch that the T3 ruling left open
("do not merge T/NK; first check whether the NK leaf is misnamed").

## Why this was open

The engine-level leave-one-donor-out confusion matrix
(`CM_ENGINE_14x14_LODO.tsv`) shows 648 of 2,486 true T cells being assigned to the
NK leaf, and the NK leaf's own recall is 0.9785 while its precision is 0.3569
(`LODO_PR_BY_LEAF_ENGINE.tsv`). Two explanations were on the table:

1. the NK seed cluster is in fact a T cell population and the leaf is misnamed;
2. the leaf is a genuine NK population and the engine lacks the negative anchor
   that would keep CD3-positive T cells out.

## Method

`scripts/s12_nk_identity_check.py` reads the reference tree counts
(`ref_MEM-v1_counts.h5ad`, 15,783 cells) and reports per-leaf and per-donor
detection rates for the T-receptor-complex markers (CD3D, CD3E, TRAC), the NK
markers (KLRD1, KLRF1, NCR1, FCGR3A, NCAM1), the shared cytotoxic programme
(GNLY, NKG7, PRF1) and, as supporting columns only, CD2 and CD8A.

CD2 and CD8A were moved out of the primary T set before the verdict was read:
both are expressed by NK cells, so an any-marker rule built on them reports
contamination that is not there. The flag is recorded in the script.

## Numbers

Cell-level partition of the 372 NK-leaf cells:

| class | cells | share |
|---|---|---|
| NK markers only | 148 | 39.78% |
| both NK and T-receptor markers | 87 | 23.39% |
| T-receptor markers only | 20 | 5.38% |
| neither | 117 | 31.45% |

Specificity against the T leaf, same cells, same pipeline:

| marker | NK leaf | T leaf | ratio |
|---|---|---|---|
| KLRF1 | 32.8% | 1.1% | 30x |
| NCR1 | 22.6% | 0.6% | 38x |
| CD3D | 6.5% | 57.0% | 1/9 |
| CD3E | 21.5% | 85.3% | 1/4 |
| TRAC | 13.7% | 81.4% | 1/6 |

Per-donor rates are in `NK_IDENTITY_BY_DONOR.tsv`; all four donors (FAW-1, FAW-2,
TED-2, TTF-1) show the same pattern, so the partition is not one donor's artefact.

## Verdict

**The NK leaf is not a misnamed T cell population.** Only 5.38% of its cells are
T-only, and the NK-restricted markers are 30-38 times more frequent inside it than
inside the T leaf. Reporting it as `T cell` would be wrong.

**It is an NK leaf carrying T contamination**: 28.77% of its cells carry at least
one T-receptor-complex transcript, of which 23.39% are double-positive. The T3
ruling's fallback applies — keep the two leaves as shadows and report the immune
lymphoid granularity as `lymphocyte (T/NK)` wherever a single label is required.

The 648 T-to-NK assignments are therefore an engine failure, not a naming failure:
the centre of mass of the NK leaf is correct, but nothing in the engine forbids a
CD3-positive cell from landing there. This is the same missing negative anchor that
the review named for the myeloid leaf (A3).

## What this does not settle

- The 31.45% double-negative cells cannot be classified by markers alone at this
  depth; they are a Depth limit, not evidence of a third population.
- Fixing the engine (per-leaf positive + graded negative anchors, `myeloid_unresolved`
  and `lymphoid_unresolved` sinks) is a change to `run_tree.py`, which today has no
  anchor mechanism at all. It must be pre-registered and run through the
  per-cluster regression gate before it can touch the 30 registered trees; it is
  not done in this round.

## Response to the review's alternative naming

The review offered a second reading of the same 372 cells: if CD3D/TRAC were high,
rename the leaf `Immune::cytotoxic lymphocyte` rather than merging it. Measured:
CD3D 6.5% and TRAC 13.7% inside the NK leaf against 57.0% and 81.4% inside the T
leaf, with KLRF1 and NCR1 30x and 38x the other way. The premise of that reading
does not hold, so the rename is **not** adopted. The leaf keeps `Immune::NK cell`
and the lymphoid granularity is reported as `lymphocyte (T/NK)`.

CD3E alone (21.5%) is the one number that could be read as support for the
cytotoxic-T reading; it is not, because CD3E transcript is detectable in NK cells
and the double-positive share (23.39%) has to be read together with the 31.45%
double-negative cells, i.e. the ambiguity is a depth limit at this assay, not a
lineage signal.

## Files

- `scripts/s12_nk_identity_check.py` — the check, pre-registered rules in the docstring
- `NK_IDENTITY_BY_LEAF.tsv`, `NK_IDENTITY_BY_DONOR.tsv`, `NK_IDENTITY_SUMMARY.json`
  (written to `plans/mem_tree_20261211/` on the working disk)