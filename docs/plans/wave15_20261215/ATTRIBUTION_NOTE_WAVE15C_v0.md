# Wave 1.5-C — post-hoc attribution note: why the two sides differ (DRAFT, nothing executed)

Status: **analysis note, prepared before any new run.** This note adds no arm, no run, no score. It
re-reads artifacts that already exist on disk and re-executes the registered lookup path statically.

Purpose: the formal baseline report (`BASELINE_REPORT_WAVE15C.md`) records that the two sides differ by
12 items on each gate and explicitly refuses to interpret it, because *"the core source and the data named
by the configuration vary together between the sides and no arm of this batch separates them."* That
refusal is correct and stands. This note answers a narrower question: **how much of the 12 is located,
and by what.**

---

## 0. Evidence classes used here

Following the classification the adjudicator required in Wave 1: every statement below is tagged.

| tag | meaning |
|---|---|
| `HASH` | two files compared by SHA-256 |
| `LINE` | read off a numbered line of a named file |
| `DERIVED` | produced by re-running the registered lookup logic over on-disk artifacts, in a read-only probe that produces no score |
| `NOT CHECKED` | explicitly out of scope for this note |

Nothing in this note is `OBSERVED`-from-a-run except where it quotes the existing baseline artifacts.

---

## 1. The two trees differ in three separate ways, and they are coupled

### 1.1 Code

`LINE` — content comparison of `mcp_server/*.py`, repository (`/home/ubuntu/EYEKB_REPO`) vs serving
(`/mnt/D/EyeKB`):

| file | status |
|---|---|
| `eyekb_core.py` | differs (928 changed lines by `diff`) |
| `eyekb_states.py` | differs (170) |
| `server.py` | differs (1044) |
| `__init__.py`, `__main__.py`, `corpus_stats.py`, `ontology_layer.py` | **repository only** |
| `eyekb_tree_matrix.py`, `tree_matrix_helper.py`, `verify_db_path_guard.py` | **serving only** |

### 1.2 Data

`HASH` — `kb/baselines/_tissue_class_crosswalk_v1.json`: repository `8e0702c9…` (53,984 B),
serving `dc51795f…` (68,892 B).
`HASH` — `kb/literature_db/EYEKB_DB_POINTER.yaml`: repository `4efd958c…`, serving `d904099c…`.

`DERIVED` — tissue-key census:

| | repository crosswalk | serving crosswalk |
|---|---|---|
| tissue keys | `RPE` (uppercase), `retina`, `ciliary_body`, `trabecular_meshwork`, `ocular_surface`, `optic_nerve`, … | `rpe` (lowercase), `retina`, plus `cornea`, `corneal_endothelium`, `corneo-scleral_junction`, `eye_trabecular_meshwork`, `ocular_surface_region` carrying `_alias_of` |
| `optic_nerve_glia_20261202` increment covers | 11 tissues | 16 tissues |

**The repository's `RPE` key is unreachable.** `LINE` — both sides normalise the lookup key with
`.strip().casefold().replace(" ", "_")` (repository `eyekb_core.py:860`, `:877`; serving `eyekb_core.py:809`),
so a lookup for `RPE` becomes `rpe` and cannot match a literal `RPE` key. `DERIVED` — replaying the lookup
on the repository crosswalk returns `None` for `RPE` and for `rpe`; on the serving crosswalk both return the
record. This is a latent defect and is **inert for these two gates**: no scoring row carries tissue `RPE`
(see §2 tissue census). It is recorded here, not scored against anyone.

### 1.3 The asymmetry that actually matters: the tissue-alias layer exists on one side only

`LINE` — the serving core defines `_TISSUE_ALIAS`, `_tissue_alias_enabled()` (env `EYEKB_TISSUE_ALIAS`,
default on) and `_tissue_key()` at `/mnt/D/EyeKB/mcp_server/eyekb_core.py:792–807`. The repository core
has **no such names** (grep for `_TISSUE_ALIAS`, `_tissue_alias_enabled`, `EYEKB_TISSUE_ALIAS` in
`/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py` returns nothing).

The serving-side comment states why it was added: *"本机已标注数据用的组织名与 crosswalk 键不统一 →
组织闸一直 fail-open"* (`LINE`, serving `:793`).

Both sides do define `_tissue_scope_enabled()` with **identical** default-on semantics (`LINE`, repository
`:799–811`, serving `:815–828`), so the switch is not the difference. The difference is that on the
repository side the guard is switched on but **the tissue name never resolves**, so `_tissue_scope_split`
fails open and narrows nothing.

---

## 2. How much of the score gap sits inside that asymmetry — `DERIVED`

Method: take each baseline run's own `raw.json` rows (`tissue`, `truth`, `pred`, `ok`, keyed by
`study|ct|want` for GATE153 and `probe|cluster|tg` for GATE82 — both key sets verified identical between
the two sides), and for each row re-execute only the registered key-normalisation step of each side:
repository = `casefold + " "→"_"`; serving = the same, then `_TISSUE_ALIAS`. A row is *guard-differing* when
exactly one side resolves its tissue to a crosswalk record.

| gate | rows | rows where the two sides' guard status differs | score-differing rows (12) that sit inside that set | not explained by this |
|---|---|---|---|---|
| GATE153 | 153 | **130** (repository resolves 23, serving 153) | **10 / 12** | 2 |
| GATE82 | 82 | **29** (repository resolves 29, serving 58) | **7 / 12** | 5 |

Seven rows are not explained by this asymmetry, listed so they cannot be quietly dropped:

| gate | key | tissue | both sides resolve? | repository pred | serving pred | truth |
|---|---|---|---|---|---|---|
| GATE153 | `chen_tm_cb / Fibroblast / Fibroblasts` | ciliary body | yes | `trabecular meshwork cell` | `Fibroblast` | Fibroblasts |
| GATE153 | `chen_sclera / Schwann Cells / Schwann Cells` | sclera | yes | `BC` | `Schwann` | Schwann Cells |
| GATE82 | `tm / 13 / Immune Cells` | ciliary body | yes | `lens epithelial cell` | `T` | lymphocyte |
| GATE82 | `tm / 16 / Schwann Cells` | ciliary body | yes | `lens epithelial cell` | `Schwann` | myelinating Schwann cell |
| GATE82 | `tm / 17 / Immune Cells` | ciliary body | yes | `lens epithelial cell` | `B` | B cell |
| GATE82 | `as / 6 / Pericytes` | ciliary_body | yes | `trabecular meshwork cell` | `Pericyte` | pericyte |
| GATE82 | `as / 7 / Immune Cells` | ciliary_body | yes | `trabecular meshwork cell` | `T` | lymphocyte |

These seven share a signature that is **not** the tissue guard: on the repository side the winning
candidate is an anterior-segment class (`lens epithelial cell` ×3, `trabecular meshwork cell` ×3), i.e. the
repository side's candidate set contains classes the serving side does not rank first. This points at a
candidate-inventory difference rather than a tissue-name difference, and is left as a lead for a separate
check — not asserted here.

**What this establishes:** the pair-level gap is dominated by one identifiable, single-feature asymmetry,
not by an unbounded "the cores differ". **What it does not establish:** that the alias layer *causes* the
10 and 7 — that needs a run, and a run is a new scoring experiment. This note localises; it does not
adjudicate causality.

---

## 3. Why a mixed-tree arm does not settle it either

`LINE` — `eyekb_core.py:21–23`:

```
EYEKB_ROOT = Path(__file__).resolve().parents[1]          # /mnt/D/EyeKB
KB = EYEKB_ROOT / "kb"
```

The data root is a function of the core file's own location. Data cannot be aimed independently of code
by any invocation, so a 2×2 "repository core × serving data" arm is not reachable without editing the core
— and editing the core is the object under measurement. Any decomposition therefore has to be built from
assembled trees, which is a new registered experiment, not a parameter of this one.

---

## 4. What this note does not touch

`NOT CHECKED`: write paths, network, concurrency, cache state, runtime dynamic imports; whether the
alias layer changes any candidate ranking beyond the top-1 recorded here; the 5 rows of GATE153 and the
29 rows of GATE82 that differ in `pred` but not in `ok`; whether the repository side's fail-open is
desirable or harmful (both gates score **lower** with the guard off — 130 vs 142, 47 vs 59 — which is a
measurement, not a verdict, and this note does not claim the guard is what makes the serving side score
higher).

No file was modified to produce this note. No gate was launched. No score was computed. `FROZEN_INPUTS.json`,
the frozen preregistration (`45494672…`), `v3.13` and the baseline artifacts are byte-unchanged.