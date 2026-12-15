# Wave 1.5-C — post-hoc attribution note (v1)

**Status:** post-hoc hypothesis-generating analysis. Nothing was executed to produce it. No gate was
launched, no score computed, no sealed artifact edited.
**Supersedes:** `ATTRIBUTION_NOTE_WAVE15C_v0.md` (retained on disk unchanged).
**Governing adjudication:** `astra_attribution_v1_review.md` — accepted subject to R01–R08; this version
implements them one by one (§8 maps each revision to its implementation).
**Revised as:** `v1.1`, applying N01–N04 of `astra_wave2a_v1_review.md` (§10 maps each).

---

## 0. Evidence classes

| tag | meaning |
|---|---|
| `HASH` | two files compared by SHA-256 |
| `LINE` | read off a numbered line of a named file |
| `DERIVED` | produced by replaying the registered lookup logic over on-disk artifacts, read-only, no score |
| `NOT CHECKED` | explicitly out of scope |

Everything about resolution status below is `DERIVED` and describes **static lookup resolution**, which
is not the same object as runtime tissue filtering. Where the source fixes a control-flow fact, it is
tagged `LINE` separately.

---

## 1. The two trees differ in code, in data, and in root selection

### 1.1 Code

`LINE` — content comparison of `mcp_server/*.py`:

| file | status |
|---|---|
| `eyekb_core.py` | differs (928 changed line-pairs by `diff`) |
| `eyekb_states.py` | differs (170) |
| `server.py` | differs (1044) |
| `__init__.py`, `__main__.py`, `corpus_stats.py`, `ontology_layer.py` | repository only |
| `eyekb_tree_matrix.py`, `tree_matrix_helper.py`, `verify_db_path_guard.py` | serving only |

### 1.2 Data

`HASH` — `kb/baselines/_tissue_class_crosswalk_v1.json`: repository `8e0702c9…` (53,984 B), serving
`dc51795f…` (68,892 B).
`HASH` — `kb/literature_db/EYEKB_DB_POINTER.yaml`: repository `4efd958c…`, serving `d904099c…`.

`DERIVED` — tissue-key census of the crosswalk:

| | repository | serving |
|---|---|---|
| keys | `RPE` (uppercase), `retina`, `ciliary_body`, `trabecular_meshwork`, `ocular_surface`, `optic_nerve`, `sclera`, `choroid`, `conjunctiva`, `iris`, `lacrimal_gland`, `lens` | `rpe` (lowercase), all of the above except `RPE`, plus `cornea`, `corneal_endothelium`, `corneo-scleral_junction`, `eye_trabecular_meshwork`, `ocular_surface_region` |
| shared keys whose stored content differs | **none** — all 11 shared keys are identical in content |
| `optic_nerve_glia_20261202` increment breadth | 11 tissues | 16 tissues |

Shared-key identity matters for what follows: where both trees have a key, they have the *same* record.

### 1.3 The tissue-alias layer exists on one side only

`LINE` — the serving core defines `_TISSUE_ALIAS` (nine raw-name → canonical-name entries),
`_tissue_alias_enabled()` (env `EYEKB_TISSUE_ALIAS`, default on) and `_tissue_key()` at
`/mnt/D/EyeKB/mcp_server/eyekb_core.py:792–807`, and routes **five** call sites through `_tissue_key()`
(`:533`, `:838`, `:860`, `:1333`, `:1689`). The repository core contains **no** symbol of those names; it
performs the mechanical normalisation inline at four sites (`:592`, `:860`, `:882`, `:1801`).

`LINE` — both sides define `_tissue_scope_enabled()` with identical default-on semantics (repository
`:799–811`, serving `:815–828`), so the switch default is not a difference.

`LINE` — the serving-side comment at `:793` states the motive: *"本机已标注数据用的组织名与 crosswalk 键
不统一 → 组织闸一直 fail-open"*.

**Statement this analysis supports.** Under the statically replayed lookup paths, the repository resolves
fewer baseline tissue rows than the serving tree. For rows whose repository tissue key does not resolve,
the source indicates a potential fail-open path. Runtime traversal and downstream candidate filtering were
not independently observed by this analysis. The repository lookup mechanism is demonstrably functional on
some tissues (23/153 and 29/82 resolve), so no claim is made that resolution fails universally.

---

## 2. Tissue census — the complete per-gate picture

`DERIVED`, from each run's own `raw.json` `tissue` column. `repo`/`serv` = whether the mechanical key, and
on the serving side the alias mapping, reaches a crosswalk record.

### GATE153 (153 rows; repository resolves 23, serving 153 — 130 discordant)

| raw tissue | rows | repo key | repo resolves | serv key | serv resolves |
|---|---|---|---|---|---|
| macula lutea | 26 | `macula_lutea` | no | `retina` | yes |
| optic disc | 23 | `optic_disc` | no | `optic_nerve` | yes |
| peripheral region of retina | 16 | `peripheral_region_of_retina` | no | `retina` | yes |
| corneo-scleral junction | 15 | `corneo-scleral_junction` | no | `corneo-scleral_junction` | yes (key exists on serving only) |
| ciliary body | 13 | `ciliary_body` | **yes** | `ciliary_body` | yes |
| cornea | 13 | `cornea` | no | `cornea` | yes (serving only) |
| cranial nerve II | 11 | `cranial_nerve_ii` | no | `optic_nerve` | yes |
| sclera | 10 | `sclera` | **yes** | `sclera` | yes |
| fovea centralis | 9 | `fovea_centralis` | no | `retina` | yes |
| ocular surface region | 6 | `ocular_surface_region` | no | `ocular_surface_region` | yes (serving only) |
| eye trabecular meshwork | 5 | `eye_trabecular_meshwork` | no | `eye_trabecular_meshwork` | yes (serving only) |
| tunica fibrosa of eyeball | 2 | `tunica_fibrosa_of_eyeball` | no | `sclera` | yes |
| macula lutea proper | 1 | `macula_lutea_proper` | no | `retina` | yes |
| corneal endothelium | 1 | `corneal_endothelium` | no | `corneal_endothelium` | yes (serving only) |
| corneal epithelium | 1 | `corneal_epithelium` | no | `cornea` | yes (via alias to a serving-only key) |
| substantia propria of cornea | 1 | `substantia_propria_of_cornea` | no | `cornea` | yes (via alias to a serving-only key) |

### GATE82 (82 rows; repository resolves 29, serving 58 — 29 discordant)

| raw tissue | rows | repo resolves | serv resolves |
|---|---|---|---|
| ciliary_body | 15 | yes | yes |
| ciliary body | 10 | yes | yes |
| trabecular_meshwork | 3 | yes | yes |
| sclera | 1 | yes | yes |
| cornea | 8 | no | yes (serving-only key) |
| corneo-scleral junction | 8 | no | yes (serving-only key) |
| eye trabecular meshwork | 7 | no | yes (serving-only key) |
| ocular surface region | 5 | no | yes (serving-only key) |
| corneal endothelium | 1 | no | yes (serving-only key) |
| periphery | 9 | no | **no** |
| macular | 9 | no | **no** |
| fovea | 6 | no | **no** |

`DERIVED` — the 24 GATE82 rows on `periphery`, `macular`, `fovea` resolve on **neither**
side, including under the serving alias table. They are not part of the discordance and are not explained
by anything in this note.

---

## 3. The discordance decomposes into two mechanisms, not one

`DERIVED` — partitioning the discordant rows by *which* mechanism would have to change to resolve them:

| mechanism | what would resolve it | GATE153 rows | GATE82 rows |
|---|---|---|---|
| alias code alone — alias target key already exists on the repository side and its content is identical | code increment only | **88** (macula lutea 26 + optic disc 23 + peripheral region of retina 16 + cranial nerve II 11 + fovea centralis 9 + tunica fibrosa of eyeball 2 + macula lutea proper 1) | **0** |
| crosswalk data alone | data increment (a key that does not exist) | **40** (corneo-scleral junction 15 + cornea 13 + ocular surface region 6 + eye trabecular meshwork 5 + corneal endothelium 1) | **29** |
| **both** — the alias target is itself a key absent from the repository side | code **and** data | **2** (corneal epithelium 1 + substantia propria of cornea 1, both aliasing to `cornea`) | **0** |
| neither — unresolved on both sides | nothing in this analysis | 0 | 24 |
| **Σ discordant** | | **130** | **29** |

`88 + 40 + 2 = 130`.

The `cornea` key deserves its own accounting, because it is the only target of both a direct and an
alias-mediated dependency: **13** rows hit it directly, **2** reach it only through the new alias code, so
**15** rows carry a static resolution dependency on that one new key.

**Correction recorded.** An earlier draft of the partition (`v0`, and `v1` as first submitted) reported
`90` code-only and folded the two alias-to-`cornea` rows into it. That was wrong: those two rows need the
`cornea` key, which the repository does not have. The `90` figure survives only as "rows whose *first*
resolution step is the alias table" — it may not be used to say "90 rows are fixed by changing code only".

This partition is the reason the intervention is registered as a **feature bundle** rather than a code
patch: on GATE153 the bundle is mostly code, on GATE82 it is entirely data, and no arm of the baseline
separates the two.

---

## 4. What the discordance overlaps, and what that overlap does not mean

`DERIVED`, paired row-by-row on `raw.json`, keyed by `study|ct|want` (GATE153) and `probe|cluster|tg`
(GATE82). Integrity of the pairing:

| check | GATE153 | GATE82 |
|---|---|---|
| keys unique within each side | yes | yes |
| key sets identical across sides | yes | yes |
| truth/label agreement on paired rows | 153/153 | 82/82 |
| raw `tissue` value agreement on paired rows | 153/153 | 82/82 |
| `raw.json` identity (repo / serv) | `7b808a4d9118…` / `4fd7ee392aa1…` | `177982afc731…` / `42eae6e2de12…` |
| repetition used, and cross-repetition status | `r1`; `r1≡r2` canonical per cell | `r1`; `r1≡r2` canonical per cell |

Paired correctness contingency (rows: repository `ok`; columns: serving `ok`):

| gate | n00 (both wrong) | n01 (serving only correct) | n10 (repository only correct) | n11 (both correct) |
|---|---|---|---|---|
| GATE153 | 11 | **12** | **0** | 130 |
| GATE82 | 23 | **12** | **0** | 47 |

`n10 = 0` on both gates. This is what licenses reading the stored net differences (142−130 = 12,
59−47 = 12) as *one-directional* counts: on these two inputs, no row that the repository side gets right
is lost by the serving side. `DERIVED`; it holds for these fixed inputs and is not a general property.

Overlap with the discordant set `D`:

| quantity | GATE153 | GATE82 |
|---|---|---|
| discordant rows `D` (coverage of all rows) | 130/153 = **84.97 %** | 29/82 = **35.37 %** |
| `E ∩ D` (of the 12 correctness-discordant rows) | 10/12 = **83.33 %** | 7/12 = **58.33 %** |
| discordant rows that are correctness-discordant (`E ∩ D` / `D`) | 10/130 = **7.69 %** | 7/29 = **24.14 %** |
| non-discordant rows that are correctness-discordant (`E \ D` / `¬D`) | 2/23 = **8.70 %** | 5/53 = **9.43 %** |

**What this establishes.** The tissue-key resolution asymmetry is a concrete, testable feature-level
hypothesis. It overlaps 10 of the 12 correctness-discordant rows on GATE153 and 7 of 12 on GATE82. The
overlap is descriptive. It does not establish causal attribution, enrichment across both gates, or the
number of recoverable items.

**Recorded plainly:** on GATE153 the discordant set already covers ~85 % of all scored rows while
containing ~83 % of the discordant-correctness rows, so these descriptive proportions show **no
enrichment** there — a mechanism that is present on most rows will necessarily "overlap" most outcomes. On
GATE82 the inside rate is ~2.6× the outside rate, but tissue and source co-vary and are not separated.
The two gates therefore carry different evidential weight, and the weaker one is the larger gate.

---

## 5. The rows the discordance does not cover

Seven correctness-discordant rows sit on tissues that resolve on **both** sides. They are listed in full so
they cannot be dropped:

| gate | key | tissue | repo pred | serv pred | truth |
|---|---|---|---|---|---|
| GATE153 | `chen_tm_cb / Fibroblast / Fibroblasts` | ciliary body | `trabecular meshwork cell` | `Fibroblast` | Fibroblasts |
| GATE153 | `chen_sclera / Schwann Cells / Schwann Cells` | sclera | `BC` | `Schwann` | Schwann Cells |
| GATE82 | `tm / 13 / Immune Cells` | ciliary body | `lens epithelial cell` | `T` | lymphocyte |
| GATE82 | `tm / 16 / Schwann Cells` | ciliary body | `lens epithelial cell` | `Schwann` | myelinating Schwann cell |
| GATE82 | `tm / 17 / Immune Cells` | ciliary body | `lens epithelial cell` | `B` | B cell |
| GATE82 | `as / 6 / Pericytes` | ciliary_body | `trabecular meshwork cell` | `Pericyte` | pericyte |
| GATE82 | `as / 7 / Immune Cells` | ciliary_body | `trabecular meshwork cell` | `T` | lymphocyte |

**Six of the seven** share a signature: the repository winner is an anterior-segment class
(`lens epithelial cell` ×3, `trabecular meshwork cell` ×3). **One row is separate** — `chen_sclera`,
repository `BC` against truth `Schwann Cells`, which fits no pattern here. Recorded as six-plus-one, not
seven.

Cause of all seven: `NOT CHECKED`. A different top-1 can arise from candidate inventory, candidate
filtering, scoring, ordering or tie-breaks; top-1 alone cannot single out the candidate list. The relevant
shared crosswalk records are content-identical under the comparison reported in §1.2; whether the two
implementations apply those records identically at runtime was not observed.

---

## 6. Data root selection — what the source does and does not show

`LINE` — `eyekb_core.py:21–23`:

```python
EYEKB_ROOT = Path(__file__).resolve().parents[1]
KB = EYEKB_ROOT / "kb"
```

This shows that, in the initialisation path inspected, the data root is derived by default from the
location of the core file.

It does **not** show that no invocation can separate data from code, and it does not show that a mixed
tree would require editing core source. Assembling a directory tree at a different relative layout can
leave core file bytes untouched while changing which data content sits at the derived location; whether
that construction is compatible with the current observer and the registered conditions is a separate
question that was not checked.

**Statement this analysis supports.** Under the registered invocation and the inspected root-selection
path, no independent data-root selector has been established. Mixed code/data configurations would require
a separately specified target construction and a new experimental registration. Consistent with this, no
arm of the baseline separates code from data.

---

## 7. The `RPE` key is a latent lookup defect

`LINE` — both sides normalise the lookup key with `.strip().casefold().replace(" ", "_")` (repository
`:860`, `:882`; serving `:809`). `DERIVED` — replaying that path against the repository crosswalk returns
no record for `RPE` and none for `rpe`, because the stored key is the literal `RPE` and the normalised key
is `rpe`; against the serving crosswalk both forms return the record.

**Are the two records the same record?** They have no literal key name in common, so the shared-key
comparison in §1.2 does not answer this — it is checked here directly, field by field (`DERIVED`):

| field | repository `tissues["RPE"]` vs serving `tissues["rpe"]` |
|---|---|
| `baseline_entry`, `classes`, `excluded_classes`, `excluded_classes_provenance`, `excluded_reason`, `inventory_status`, `unmapped_rows` | **identical** in all seven |
| fields present on one side only | serving only: `_key_normalized_from` = `"RPE"` |

So the serving tree renamed the key to `rpe` **and** recorded the original spelling in
`_key_normalized_from` — the provenance of exactly the normalisation the repository never applied. Content
is the same; the defect is the key name alone, and the serving tree documents the fix that is missing.

**Current scoring exposure:** no baseline scoring row was identified whose normalised tissue key directly
targets the affected `rpe` lookup. No direct scoring exposure through this lookup was found in the
inspected rows. The repository census in §2 contains no row whose raw tissue normalises to `rpe`.

**Disposition:** registered as a latent defect; excluded from the Wave 2-A intervention; to be corrected
under its own registration with its own targeted regression check. Absence of score change in the two
gates would not validate the correction, because these gates carry no input that exercises it.

---

## 8. Revision map (R01–R08)

| id | revision required | how v1 implements it |
|---|---|---|
| R01 | reduce "guard status" to lookup resolution | §0 defines `DERIVED` as static lookup resolution; terminology is *lookup-resolution-discordant* throughout; §1.3 states runtime traversal and candidate filtering were not observed |
| R02 | withdraw "repository tissue names never resolve" | §1.3 states resolution is demonstrably functional on some tissues (23/153, 29/82) and uses the adjudicated wording; §2 shows exactly which rows resolve |
| R03 | withdraw "dominated by a single feature asymmetry" | §4 replaces it with a testable hypothesis plus the enrichment table, states no enrichment on GATE153, and records the two gates carry different weight |
| R04 | prove the relation between net −12 and per-row 12 | §4 gives both contingency tables with `n10 = 0`, plus key-uniqueness, truth and tissue agreement, raw identities, repetition and `r1≡r2` status |
| R05 | seven rows → six plus one; residual cause `NOT CHECKED` | §5 states six-of-seven with the signature, separates `chen_sclera`, and registers `NOT CHECKED` for all seven |
| R06 | narrow the data-root coupling claim | §6 keeps the `LINE` fact, withdraws "no invocation can separate them", and states the assembled-tree possibility |
| R07 | `RPE` as latent defect, narrowed exposure | §7 registers the defect, states no scoring row targets the affected lookup, excludes it from Wave 2-A |
| R08 | delete "guard off" phrasing | no phrase naming the repository state as "guard off" appears in v1; §1.3 and §2 speak only of resolution, and §4 of measured correctness counts |

---

## 9. Not checked

`NOT CHECKED`: write paths, network, concurrency, cache state, runtime dynamic imports; whether the alias
layer changes any ranking beyond the recorded top-1; the 5 GATE153 and 29 GATE82 rows whose `pred` changes
without changing `ok` (these are preserved for Wave 2-A reporting, §6.4 of the adjudication, and are not
analysed here); whether resolution differences alone produce filtering differences at runtime; the cause of
the seven rows in §5; beyond the static resolution status of the 24 GATE82 rows that resolve on neither side (which is `DERIVED`, §2), their cause and any runtime effect.

No file was modified to produce this note. `FROZEN_INPUTS.json`, `PREREG_WAVE15A_v3_13.md` (`45494672…`),
`v3.13`, the baseline artifacts and `BASELINE_ACCEPTANCE.json` (`9199fd0d…`) are byte-unchanged.
---

## 10. Revision map v1 → v1.1 (N01–N04 of `astra_wave2a_v1_review.md`)

| id | revision required | how v1.1 implements it |
|---|---|---|
| N01 | the `90 / 40` partition is wrong — two rows need both increments | §3 now reads `88 / 40 / 2`, names the two rows (`corneal epithelium`, `substantia propria of cornea`, both aliasing to the absent `cornea` key), states `88+40+2=130`, and records plainly that `90` survives only as "rows whose first resolution step is the alias table" and may not be quoted as "90 rows fixed by code alone". The `cornea` key is additionally accounted as 13 direct + 2 alias-mediated = 15 dependent rows |
| N02 | §5 conflicts with §1.2 — the shared records were already shown content-identical | §5 now states that the relevant shared records are content-identical under §1.2's comparison, and narrows the reservation to whether the two implementations apply them identically **at runtime**, which was not observed. Cause of the seven rows remains `NOT CHECKED` |
| N03 | `RPE` content identity was not established by the shared-key comparison | §7 now checks the two records directly, field by field: all seven substantive fields identical; the only one-sided field is serving's `_key_normalized_from` = `"RPE"`. Recorded as `DERIVED`, not inherited from §1.2 |
| N04 | cross-reference and evidence-tag fixes | header now says §8, with an explicit `v1.1` line; §2's 24 rows are tagged `DERIVED` for their resolution status; §9 narrows what remains `NOT CHECKED` for those rows to their cause and runtime effect |

**Unchanged by v1.1:** every number in §4 (contingency tables, `n10 = 0`, enrichment ratios), the
`DERIVED`-only status of all resolution statements, the claim boundary, and the exclusion of `RPE` from the
Wave 2-A intervention. v1 remains on disk byte-unchanged.
