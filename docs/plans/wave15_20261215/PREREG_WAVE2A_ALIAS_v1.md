# Wave 2-A — pre-registration: controlled repository-side tissue-alias feature intervention (v1, DRAFT)

**Status: draft for adjudication. Nothing executed.** No target tree has been assembled, no gate launched,
no score computed.
**Authority:** `astra_attribution_v1_review.md` A04–A08 — scope and matrix are determined there; execution,
production-tree modification and permanent integration are **not** released.
**Inherits:** `PREREG_WAVE15A_v3_13.md` (`45494672…`, byte-unchanged) for the measurement discipline it
establishes; this document is a delta, in the same form as `BASELINE_DELTA_v1_1.md`.

---

## 1. Research question (adjudicated wording, verbatim)

> Under the registered measurement conditions, what changes in tissue-key resolution, per-row predictions
> and per-row correctness are observed when a precisely enumerated tissue-alias feature bundle is
> introduced into an otherwise unchanged repository-side target?

中文口径：在登记的测量条件下，向仓侧被测目标引入内容逐项冻结的组织别名特性包后，组织键解析、逐行预测及逐行正确性发生哪些变化？

Three admissible sub-questions: (a) does the bundle remove the pre-registered lookup-resolution
discordance; (b) which predictions change and whether they concentrate in the pre-registered row sets;
(c) which errors are corrected and which previously-correct items regress.

---

## 2. Arms and matrix

| arm | measured object | GATE153 | GATE82 | processes |
|---|---|---|---:|---:|
| `R0` | repository-side target, original feature state | 2 | 2 | 4 |
| `R1` | same source snapshot + the frozen alias feature bundle | 2 | 2 | 4 |
| **total** | | 4 | 4 | **8** |

Formal comparison: `R0 ↔ R1`. Gate file for both arms: the annex A copy already registered
(`GATE153.a2.py` `3916d8ba…`, `GATE82.a2.py` `8d103ce3…`) — unchanged, identical in both arms, so the gate
is not a variable.

Invocation inherits `ON_P`: no `--twin`, no `--tisnorm`, no `EYEKB_*` feature switch set, all other
`EYEKB_*` cleared, `PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`.

**Not in this matrix, by construction:** the serving side (S0/S1), and any code×data 2×2. Adding either is
a new registration. `WAVE15C`'s repository-side output may **not** fill an `R0` cell; it may be cited only
as a prior batch with explicit batch identity.

---

## 3. Intervention inventory — what `R1` actually contains

The bundle is the unit of intervention (A06). It has two components. **This inventory is the draft that
determines what `R1` is; per A04 it is to be finalised against item-by-item diff before freezing.**

### 3.1 Code component

**Added symbols** (all three are absent from the repository core; `LINE`-verified by grep):

| symbol | role |
|---|---|
| `_TISSUE_ALIAS` | nine raw-name → canonical-name entries: `macula_lutea`, `fovea_centralis`, `peripheral_region_of_retina`, `macula_lutea_proper` → `retina`; `cranial_nerve_ii`, `optic_disc` → `optic_nerve`; `corneal_epithelium`, `substantia_propria_of_cornea` → `cornea`; `tunica_fibrosa_of_eyeball` → `sclera` |
| `_tissue_alias_enabled()` | env `EYEKB_TISSUE_ALIAS`, default on; `{0,false,off,no}` (casefolded) disables. Default semantics frozen for the experiment |
| `_tissue_key()` | single normalisation entry point: `strip().casefold().replace(" ","_")` then the alias lookup |

**Changed call sites** — four, each replacing an inline normalisation with `_tissue_key()`:

| repository site | function | serving counterpart |
|---|---|---|
| `eyekb_core.py:592` | `_antseg_guard_split` | `:533` |
| `eyekb_core.py:860` | `_tissue_inventory` | `:838` |
| `eyekb_core.py:882` | `_tissue_scope_split` | `:860` |
| `eyekb_core.py:1801` | evidence/summary path | `:1689` |

**Explicitly excluded from the bundle:** the serving-side site at `:1333` (`_gene_evidence_scope_enabled`,
a different feature absent from the repository core); every other difference in `server.py`,
`eyekb_states.py`, `eyekb_core.py` (928 / 170 / 1044 changed line-pairs); the four repository-only modules
and the three serving-only modules; `_tissue_scope_enabled()` (semantics already identical); markers;
database pointer; candidate inventory; ordering rules; the gates, observer, canonicaliser and decision
procedure.

### 3.2 Data component

Five crosswalk tissue keys absent from the repository side. Semantic-level diff (A04 requires this, and it
shows the increment is far smaller than the file-size gap suggests):

| key | rows it resolves (GATE153 / GATE82) | content |
|---|---|---|
| `cornea` | 13 / 8 | **provenance alias only** — identical to the repository's existing `ocular_surface` record plus `_alias_of`/`_alias_reason` |
| `corneo-scleral_junction` | 15 / 8 | provenance alias → `ocular_surface`, otherwise identical |
| `eye_trabecular_meshwork` | 5 / 7 | provenance alias → `trabecular_meshwork`, otherwise identical |
| `ocular_surface_region` | 6 / 5 | provenance alias → `ocular_surface`, otherwise identical |
| `corneal_endothelium` | 1 / 1 | **own content, not an alias**: 3 class entries (`corneal endothelial cell`, `Corneal Endothelium`, `Endo`) |

Four of the five carry no new semantics — they are key aliases of records the repository already has. One
(`corneal_endothelium`, 1 row on each gate) introduces content not derivable from the repository.

**Excluded from the data component:** the `RPE`→`rpe` case correction (A07, separately registrable); the
wider `optic_nerve_glia_20261202` increment breadth (16 tissues on serving vs 11 on repository — not
required by any alias target, so out of the bundle); every other crosswalk difference.

### 3.3 What remains byte-identical

The whole-gate truth inputs (`part_0..3.npz`), the probe cache (`as/cn/ret/tm.tsv`), `markers_v4.1_clean.json`,
the database pointer, all eleven crosswalk keys shared with the serving tree (content-identical, verified),
the gate files, `observer.py`, `canonicalise.py`, `decide.py`, and the production repository tree itself.

---

## 4. Target construction and identity

Two assembled targets from one repository snapshot, neither of which is the production tree:

```
<batch>/R0/mcp_server        (repository core, unmodified bytes)   + <batch>/R0/kb  (repository data, unmodified bytes)
<batch>/R1/mcp_server        (repository core + §3.1)              + <batch>/R1/kb  (repository data + §3.2)
```

Because `EYEKB_ROOT = Path(__file__).resolve().parents[1]` (`LINE`, `eyekb_core.py:21–23`), the data a
target reads is determined by where its core sits. Assembling both targets at the same relative layout, in
the same parent, differing only in the frozen bundle, is what makes the comparison single-factor at the
**bundle** level. The production repository tree is not used as a run target and is not modified.

Each target's identity is registered as: core file hashes, data file hashes, the bundle manifest hash, and
the assembled-tree manifest.

---

## 5. Pre-execution applicability checks (must close before the first run)

A04 requires the observation apparatus to accept the two new target identities. These are registered as
checks, not assumptions:

| # | check | why it can fail |
|---|---|---|
| C1 | `observer.py` accepts arm names `R0`/`R1` (`--arm` is a free string; only used for `run_id`) | appears satisfied by inspection; to be proven by a dry run of the launch path, not by reading |
| C2 | protected-inventory check still passes when the run targets a **copy** of the core rather than the registered production core | the inventory verifies registered paths; the copies are new paths |
| C3 | `F02 COPY_DIFFERS_FROM_ARM_IDENTITY` behaviour when the two arms deliberately differ in their **core** bytes | in Wave 1 the gate copy was the discriminated object; here the core is. Must be resolved explicitly, not discovered mid-batch |
| C4 | no §9.4 class is emitted for a two-arm matrix | established in Wave 1.5-C for two *sides*; re-confirm for two *arms* |
| C5 | per-run append-only event log and seals accept two new target identities | sealing statements reference registered object lists |

**A new frozen-inputs manifest for this batch is required** (`FROZEN_INPUTS_WAVE2A.json`), listing the two
targets, the bundle manifest, and every object expected to remain unchanged — with an explicit statement of
its relation to `FROZEN_INPUTS.json` (`9199fd0d…` is the acceptance file; the manifest itself is
`cb5e180b…`). The old manifest is **not** edited to make the new experiment pass.

---

## 6. Measured quantities

### 6.1 Layer 1 — batch validity

Inherited run-level validity; 8 processes present; two repetitions per cell with identical canonical
payloads; both arms' identities match the new manifest; protected and non-intervened objects intact;
existing event chain and sealing obligations preserved; **no §9.4 class issued**.

### 6.2 Layer 2 — mechanism (lookup resolution)

Static replay only, `DERIVED`, per gate and per arm:

| transition | measured |
|---|---|
| miss → hit | coverage recovered |
| hit → miss | resolution lost |
| hit → hit with a different target record | semantic substitution |
| miss → miss | still uncovered, listed |

Resolution status is **not** upgraded to observed runtime filtering without runtime evidence.

### 6.3 Layer 3 — per-row scoring, per gate separately

| symbol | meaning |
|---|---|
| `G` | `R0` wrong → `R1` correct |
| `L` | `R0` correct → `R1` wrong |
| `U` | both correct |
| `W` | both wrong |
| `P` | all rows whose `pred` changes, whether or not `ok` changes |

`Δcorrect = G − L`, with `G` and `L` **both** reported. A net +7 from `G=7, L=0` and a net +7 from
`G=12, L=5` must never be summarised the same way. `P` is reported in full: the 5 GATE153 and 29 GATE82
`pred`-changing-but-not-correctness-changing rows carried over from Wave 1.5-C are part of the mechanism
signal, not noise.

### 6.4 Frozen row sets (composite-key lists and digests frozen before the first run)

| set | GATE153 | GATE82 |
|---|---:|---:|
| `D` — lookup resolution discordant between sides in Wave 1.5-C | 130 | 29 |
| `E` — Wave 1.5-C correctness-discordant rows | 12 | 12 |
| `D ∩ E` | 10 | 7 |
| `E \ D` | 2 | 5 |

These counts are `DERIVED` from paired `raw.json` with `n10 = 0` verified on both gates
(`ATTRIBUTION_NOTE_WAVE15C_v1.md` §4). The frozen artifacts are the composite-key lists themselves, not
these counts. Reporting must state, per gate: how many `D ∩ E` rows were corrected, how many `E \ D` rows
changed, whether any previously-both-correct row regressed, whether any previously-both-wrong row improved,
and the complete `pred`-change list.

---

## 7. Acceptance: validity and effect are registered separately

**Validity** is §6.1 and nothing else.

**No score-recovery target is an acceptance condition.** The following may not be used to judge the batch:
`142/153`, `59/82`, `+10`, `+7`, `+12`. Zero improvement, negative improvement, or a result opposite to the
hypothesis all remain valid experimental results, provided §6.1 holds. No business threshold for merging is
invented here.

---

## 8. Claim boundaries

Licensed by this matrix:

> In a fixed repository-side context, introducing this feature bundle produces the measured changes.

Not licensed:

* that the change comes entirely from the alias code;
* that it comes entirely from the crosswalk data;
* that there is no code–data interaction;
* that the same change would produce the same effect on another tree;
* that all Wave 1.5-C side differences are caused by this bundle;
* that any recovered item generalises beyond these fixed inputs. The hypothesis was generated from the same
  scoring data; fresh processes over the same inputs do not make them an independent validation set.

---

## 9. Open items to close before freezing

1. C1–C5 (§5) resolved with evidence, not inspection alone; the new manifest drafted.
2. Bundle inventory finalised against item-by-item diff, with each change justified as necessary for the
   feature and each exclusion stated.
3. Whether `R1`'s core copy is assembled by patch-on-snapshot or by copy-then-edit is registered, and the
   resulting bytes hashed either way.
4. Whether the four provenance-alias keys are admitted as-is or re-expressed as an alias table inside the
   data file — a design choice that changes what "data increment" means and must be decided before freezing.

---

## 10. Not done

No target tree assembled; no gate launched; no score computed; no production file touched; `FROZEN_INPUTS.json`,
`PREREG_WAVE15A_v3_13.md`, `v3.13`, the gates and the WAVE15C artifacts byte-unchanged. Wave 2-A execution
and any integration remain outside the release boundary of the adjudication this document answers to.