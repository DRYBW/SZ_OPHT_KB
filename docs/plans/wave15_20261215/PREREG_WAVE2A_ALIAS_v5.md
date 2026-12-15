# Wave 2-A — pre-registration: controlled repository-side tissue-alias feature intervention (v5, DRAFT)

**Revised from v1** against `astra_wave2a_v1_review.md` A12–A16. v1 remains on disk byte-unchanged. The
revision map is §11.

**Status: draft for adjudication. Preparation executed, scoring not executed.** Both target trees are
assembled and identified (§13), the historical row sets are emitted with digests (§12), and the
observation-apparatus checks have been run (§5.1, §14). No gate has been launched, no score computed, no
grading input read, and the production repository tree is untouched and is not a run target.
**Authority:** `astra_attribution_v1_review.md` A04–A08 (scope and matrix) and `astra_wave2a_v1_review.md`
A09–A17 (pre-execution work released; **formal execution, production-tree modification and permanent
integration remain not released**).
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

The bundle is the unit of intervention (A06). It has two components. **This inventory is no longer a
draft:** it was implemented as the two registered patches and the assembled `R1` (§13), and the assembled
tree reproduces under independent `patch(1)` application. What is described here is what `R1` contains.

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
| `cornea` | **15** / 8 — 13 direct + **2 via the new alias code** | **provenance alias only** — identical to the repository's existing `ocular_surface` record plus `_alias_of`/`_alias_reason` |
| `corneo-scleral_junction` | 15 / 8 | provenance alias → `ocular_surface`, otherwise identical |
| `eye_trabecular_meshwork` | 5 / 7 | provenance alias → `trabecular_meshwork`, otherwise identical |
| `ocular_surface_region` | 6 / 5 | provenance alias → `ocular_surface`, otherwise identical |
| `corneal_endothelium` | 1 / 1 | **own content, not an alias**: 3 class entries (`corneal endothelial cell`, `Corneal Endothelium`, `Endo`) |

The `cornea` row carries **15** static dependencies, not 13: 13 rows name it directly and 2 rows
(`corneal epithelium`, `substantia propria of cornea`) reach it only through the new alias code. Reporting
the direct count alone understates the exposure of that one key by two rows.

**Representation, decided (A14 §6.2):** the four provenance aliases are admitted as **four explicit
crosswalk keys**, keeping `_alias_of` and `_alias_reason` as bytes of `R1`. Re-encoding them as an alias
table inside the data file is **not** adopted this round — it would change recursive resolution, hit order,
metadata handling and missing-key behaviour, i.e. it would be a different feature. Since `_alias_of` and
`_alias_reason` are new bytes in `R1`, they are enumerated in the intervention manifest.

**Content components of the bundle (A14 §6.3).** The intervention contains **three** kinds of content:

| component | content |
|---|---|
| alias code | nine mappings, three symbols and four call sites (§3.1) |
| alias-key data | four explicit provenance-alias keys |
| new semantic content | `corneal_endothelium`'s own record |

> The intervention contains a genuine crosswalk-content addition for `corneal_endothelium`, alongside
> alias-code and provenance-alias-key additions.

Accordingly the name "tissue-alias feature bundle" is used only together with this full definition. No
later report may describe this experiment as the effect of a pure alias-code patch.

**A dependency that must be carried in the patch (A14 §6.5).** The `optic_nerve_glia_20261202` increment
block lists, in its `added` map, the tissues that received the optic-nerve glia exclusion rows. On the
serving side that map has 16 entries and already includes all five new keys; on the repository side it has
11 and includes none of them (it does list `RPE`, upper case — see the exclusion below). Adding the five
records without extending `added` would leave the increment referencing keys whose provenance it does not
record. **The crosswalk patch therefore also extends `optic_nerve_glia_20261202.added` by exactly those
five keys.** This is registered rather than left implicit, because it is new bytes in `R1` that are not
themselves an alias record.

**"Provenance alias only" has a bounded meaning (A14 §6.2).** It states that, under the field comparison
reported, the record content matches apart from the provenance metadata. Whether the two implementations
ignore those provenance fields entirely at runtime is not established.

**Excluded from the data component:** the `RPE`→`rpe` case correction (A07, separately registrable);
**the rest of** the `optic_nerve_glia_20261202` increment breadth — the five registered keys are added to
`added` (§3.2 above, because the increment would otherwise reference keys whose provenance it does not
record), while the remaining breadth difference (16 tissues on serving against 11 on repository, of which
the five new keys account for only part) is not required by any alias target and stays out of the bundle;
every other crosswalk difference.

### 3.3 What remains byte-identical

The whole-gate truth inputs (`part_0..3.npz`), the probe cache (`as/cn/ret/tm.tsv`), `markers_v4.1_clean.json`,
the database pointer, all eleven crosswalk keys shared with the serving tree (content-identical, verified),
the gate files, `observer.py`, `canonicalise.py`, `decide.py`, and the production repository tree itself.

---

## 4. Target construction and identity

**Assembly method, decided (A14 §6.4): `patch-on-snapshot`.** Two targets are built from the same
repository source snapshot, in the same isolated preparation directory, neither of which is the production
tree:

```
repository snapshot
    ├── R0
    │   └── unmodified snapshot
    │
    └── R1
        ├── registered code patch        (§3.1)
        └── registered crosswalk patch   (§3.2)
```

Building `R1` by copying the serving tree and then deleting the parts that are not wanted is **not**
permitted: the intervention must be a patch applied to a repository snapshot, not a subtraction from a
serving tree.

Identity to be traceable for both targets (A14 §6.4): the source snapshot identity; each patch's own
identity; the identity of each patched file before and after; the assembled result for `R0` and `R1`; and
the identity of every protected object that the intervention does not touch.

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

### 5.1 Results (`FREEZE-05`, evidence in `prep_wave2a/APPARATUS_CHECKS_WAVE2A.json`)

| # | state | evidence |
|---|---|---|
| C1 | **CLOSED — PASS** | two real observer launches with a non-scoring stub gate; `arm` recorded verbatim as `R0` / `R1`, both `VALID_RUN`, no classes |
| C2 | **CLOSED — PASS, conditionally** | with a per-arm manifest whose `repository` scope is the arm's own tree: `target_side=repository`, `NAME_SHADOWING` absent, `VALID_RUN`. With the parent manifest: `target_side=other`, `F04 NAME_SHADOWING`, `INVALID_RUN` — the negative control shows the check is live, and that a copied core is accepted **only** when it is itself a registered scope |
| C3 | **ANSWERED — the premise does not hold** | `COPY_DIFFERS_FROM_ARM_IDENTITY` is not emitted anywhere in the launch path. Its subject is the gate copy under annex A, never the core; nothing in the controller turns a gate-copy hash mismatch into that fact. So the answer to "what does F02 do when the arms differ in core bytes" is: nothing, because it is never raised. Core differences are governed by S1 (F01 family) and `target_side` (F04 family). Control: a wrong registered preregistration hash does produce `GOVERNING_DOC_CHANGED`, so the probe is not vacuous |
| C4 | **CLOSED — PASS** | `classify("g153")` on a two-arm layout returns `INCOMPLETE` with `class=None`; `ARMS` is `A0/A1/A2/B`; `controller.py --arm R0` exits 2 with `invalid choice` |
| C5 | **OPEN — not reachable** | sealing happens inside the controller's per-run path, which these arms cannot enter (C4 and C2 above). Registered as open; not simulated |

Two consequences that are not checks but findings, both registered in §14:

* **`APPARATUS-1`** — the registered controller cannot launch `R0`/`R1` at all: `--arm` is an argparse
  choice over `A0/A1/A2/B`, and the manifest is read from one fixed path. The eight scoring runs are
  therefore not merely unreleased, they are **not launchable through the registered apparatus**.
* **`APPARATUS-2`** — two registered facts are unreachable from the launch path: a changed gate copy
  (`COPY_DIFFERS_FROM_ARM_IDENTITY`, F02) and a changed gate original
  (`GATE_ORIGINAL_OR_CORE_CHANGED`, the F01 trigger). Both are verified as preflight *rows* and both
  can be raised inside `decide.py`; neither is wired from the controller. No past result changes —
  every preflight row in Wave 1.5 was `MATCH` — but the triggers are documented as reachable when they
  are not.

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

| transition | meaning |
|---|---|
| `miss → hit` | new resolution coverage |
| `hit → miss` | existing resolution lost |
| `hit → hit, same record` | existing resolution preserved |
| `hit → hit, changed record` | target record substituted |
| `miss → miss` | still uncovered |

**Static mechanism prediction, registered before the run** (`DERIVED` from the intervention manifest; it
prescribes no scoring outcome):

| transition | GATE153 | GATE82 |
|---|---:|---:|
| `miss → hit` | 130 | 29 |
| `hit → miss` | 0 | 0 |
| `hit → hit, same record` | 23 | 29 |
| `hit → hit, changed record` | 0 | 0 |
| `miss → miss` | 0 | 24 |
| **Σ** | **153** | **82** |

If the actual replay disagrees with this table, the disagreement is reported and the intervention identity,
the classification and the replay implementation are re-checked. A missed mechanism prediction does not by
itself invalidate a scoring batch.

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
`G=12, L=5` must never be summarised the same way.

`P` is reported in full, and the two sets are defined separately because they answer different questions:

$$P^{\mathrm{all}}_{2A}=\{i:\operatorname{pred}_{R0,i}\neq\operatorname{pred}_{R1,i}\}$$

$$P^{\mathrm{stable\text{-}ok}}_{2A}=\{i\in P^{\mathrm{all}}_{2A}:\ \operatorname{ok}_{R0,i}=\operatorname{ok}_{R1,i}\}$$

The historical set `P_15C` is the second definition. Its frozen counts are **4 / 4** (§6.4, §12), and it is
part of the mechanism signal, not noise. Any claim that the historical *correctness-stable* prediction
changes recur must compare the second definition.

### 6.4 Frozen row sets (composite-key lists and digests frozen before the first run)

Historical sets from `WAVE15C`, frozen as composite-key lists with a fixed ordering and serialisation and
a registered digest:

| set | GATE153 | GATE82 |
|---|---:|---:|
| `D` — lookup resolution discordant between sides in Wave 1.5-C | 130 | 29 |
| `E` — Wave 1.5-C correctness-discordant rows | 12 | 12 |
| `D ∩ E` | 10 | 7 |
| `E \ D` | 2 | 5 |
| `D \ E` | 120 | 22 |
| `H00` — both sides wrong | 11 | 23 |
| `H01` — serving side only correct | 12 | 12 |
| `H10` — repository side only correct | 0 | 0 |
| `H11` — both sides correct | 130 | 47 |
| `P_15C` — `pred` changed while `ok` did not | 4 | 4 |
| `D_code_only` — resolvable by the alias code alone | 88 | 0 |
| `D_data_only` — resolvable by the crosswalk data alone | 40 | 29 |
| `D_code_and_data` — needs both | 2 | 0 |

`H10 = 0` on both gates is the one-directionality fact established in `ATTRIBUTION_NOTE_WAVE15C_v1_1.md` §4.

**Count reconciliation (A23.4).** The table above lists twelve logical sets; the emitted index holds
**thirteen** per gate, because `D \ E` is emitted as a set of its own and was missing from the twelve-row
listing. Thirteen is the correct number and no thirteenth set was invented to match a claim:
`frozen/rowsets_wave2a/` holds 13 files per gate, and `ROWSETS_WAVE2A.json` records 13 counts and 13 digests
per gate.

**Historical set versus new-batch set (A15 §7.4).** `P_15C` is a property of a past batch. Whether those
rows change again in Wave 2-A is unknown, so the new batch reports its own `P_2A` and the relation between
the two:

* all prediction-changing rows of the new batch (`P_2A`);
* `P_2A ∩ P_15C` — historical changes that recur;
* `P_15C \ P_2A` — historical changes that do not recur this round;
* `P_2A \ P_15C` — newly changing rows.

Equally, how many `D ∩ E` rows were corrected is decided from the new batch's own `R0 → R1` rows, not from
the historical sets. Even though both batches start from the same repository snapshot, the new `R0` is not
assumed to reproduce every `WAVE15C` repository-side prediction row by row; any difference between new `R0`
and the historical repository-side result is reported separately as cross-batch replication information,
while the formal comparison remains `R0 ↔ R1`.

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

## 9. Freeze blockers — `FREEZE-01` … `FREEZE-06`

Renumbered from the adjudication's `F01`–`F06` so as not to collide with the observer's own failure codes
(`F01`, `F02 COPY_DIFFERS_FROM_ARM_IDENTITY`, …).

| id | item | requirement before freezing | state |
|---|---|---|---|
| `FREEZE-01` | mechanism partition | must read `88 / 40 / 2` | **DONE** (§3.2) |
| `FREEZE-02` | final intervention identity | the code patch, the crosswalk patch and the post-patch file identities are verifiable | **DONE** (§13) |
| `FREEZE-03` | historical row sets | composite-key lists and digests | **DONE** (§12) |
| `FREEZE-04` | static mechanism prediction | complete five-transition table with historical sets distinguished | **DONE** (§6.2, §6.4) |
| `FREEZE-05` | observation-apparatus applicability | C1–C5 closed with actual evidence, not inspection | **PARTIAL** (§5.1): C1/C2/C4 closed, C3 answered with `APPARATUS-2` registered, C5 open |
| `FREEZE-06` | new batch manifest | inheritance relation to the frozen Wave 1.5 artefacts stated | **DONE** (§15) |

Two design questions previously listed as open are now resolved by adjudication: `R1` assembly is
`patch-on-snapshot` (§4), and the four provenance aliases are admitted as explicit keys (§3.2).

## 9A. What may be built before execution is released (A17)

The adjudication releases **pre-execution preparation** in an isolated directory: read-only inspection of
the observer, canonicaliser and decision procedure; drafting the new batch manifest; building the final
code and crosswalk patches; assembling `R0`/`R1` candidate snapshots; computing candidate and assembled-tree
digests; diffing the assembled result file by file; static lookup replay over existing fixed inputs;
validating the launch path with an isolated **non-scoring** test object; validating event-chain and sealing
compatibility with an independent test log; writing the C1–C5 applicability report; and submitting the
candidates to the next freezing review.

**Dry run means, and means only:** the launch and observation path is exercised without executing a
scoring gate, without producing a formal score, without forming a run record under any formal experimental
cell identity, without appending test events to a formal batch event chain, and without modifying any
existing observer or frozen artefact in order to obtain a pass. A real gate launch may not be renamed a
dry run. If the apparatus has no path that stops before actual scoring, the verifiable parts are verified
independently and the parts that cannot be closed are registered honestly.

**Still not released:** the eight scoring processes, any modification of the production repository tree,
and any permanent integration.

## 10. Not done

**v2 statement, no longer accurate in one clause:** the target trees are now assembled (§13) and the
per-arm manifests are emitted (§15). What remains
true and is re-asserted for v3: no gate launched; no score computed; no production file touched;
`FROZEN_INPUTS.json`, `PREREG_WAVE15A_v3_13.md`, `v3.13`, the gates and the WAVE15C artifacts
byte-unchanged; the production repository tree unmodified; nothing promoted or integrated. The assembled
targets live only in the isolated preparation directory, which is excluded from the repository index.
The eight scoring runs were not launched and remain outside the adjudicated release boundary; §14.1
records that they are not launchable through the registered apparatus as it stands.
---

## 11. Revision map v1 → v2 (`astra_wave2a_v1_review.md` A12–A16)

| item | requirement | how v2 implements it |
|---|---|---|
| A12 / `FREEZE-01` | the `90 / 40` partition is wrong | §3.2 gives `88 / 40 / 2`, names the two both-increment rows, and states `90` survives only as "rows whose first step is the alias table" |
| A14 §6.2 | explicit keys, not a table-internal alias map | §3.2 records the decision, the four keys, their records, and that `_alias_of`/`_alias_reason` are new registered bytes; adds the bounded meaning of "provenance alias only" |
| A14 §6.3 | declare the semantic addition | §3.2 states the three content components verbatim and forbids describing the experiment as a pure code patch |
| A14 §6.4 | `patch-on-snapshot` | §4 replaced the free-form assembly description, forbids copy-from-serving-then-subtract, and lists the five identities to be traceable |
| A14 §6.5 | clarify the increment-breadth difference | §3.2 registers that `optic_nerve_glia_20261202.added` must gain exactly the five new keys, because the increment references them and the repository-side map does not list them |
| A15 §7.2 | five transitions plus a static prediction | §6.2 gives all five transitions and the `130/29 · 0/0 · 23/29 · 0/0 · 0/24` prediction, with the rule that a missed prediction does not by itself invalidate a batch |
| A15 §7.3 | historical paired sets | §6.4 adds `H00`–`H11`, `P_15C`, `D_code_only`, `D_data_only`, `D_code_and_data` |
| A15 §7.4 | separate historical from new-batch sets | §6.4 adds `P_2A` and the three set relations, and forbids assuming `R0` reproduces `WAVE15C` row by row |
| A16 | blocker list | §9 restates all six as `FREEZE-01`–`FREEZE-06` with states |
| A17 | release boundary and dry-run definition | §9A states exactly what is released, what a dry run is, and what remains unreleased |

Unchanged from v1: research question, arms, matrix, invocation, claim boundaries, the rule that no
score-recovery target is an acceptance condition, and the exclusion of the `RPE` correction.

---

## 12. Frozen row sets — emitted (`FREEZE-03`)

`tools/alias_replay.py` reconstructs every set in §6.4 from the frozen paired `raw.json` and emits it as a
composite-key list with a registered digest. Artifacts: `frozen/rowsets_wave2a/<gate>.<set>.txt` and
`frozen/ROWSETS_WAVE2A.json`.

* Serialisation is fixed: one composite key per line, sorted ascending, LF, trailing newline.
  Composite key is `study|ct` for GATE153 and `probe|cluster` for GATE82 — the two schemas the two
  `raw.json` files actually carry. Uniqueness is asserted before any set is emitted, and the two sides
  are asserted to describe the same row set.
* The alias map is parsed out of the serving core by AST, never transcribed. The crosswalk key sets are
  read from both trees.
* Two repetitions per cell are asserted row-identical, and the reported correct counts are recomputed
  from the rows: GATE153 130/153 (repository) and 142/153 (serving); GATE82 47/82 and 59/82.
* `E` and `H01` have identical digests on both gates. This is not a coincidence to be smoothed over: it
  is the same statement as `H10 = 0`, and it is now checkable from the frozen files.
* A replay hazard found while doing this: `diff`/`patch` output is locale-dependent, and this machine
  emits localised text. The build pins `LC_ALL=C` before parsing any tool output.

**Correction carried into v3.** v2 printed `P_15C` as `5 / 29`. No computation on disk supported either
number; both are withdrawn. Under the definition in §6.4 (`pred` changed while `ok` did not) the counts
are **4 / 4**, emitted with digests above. See `CHANGES_v2_to_v3.md`.

## 13. Target identity — built, hashed, and reproduced (`FREEZE-02`)

`tools/build_wave2a_targets.py` assembles both targets `patch-on-snapshot` in `prep_wave2a/` and
registers every identity in `prep_wave2a/IDENTITIES_WAVE2A.json`.

| object | identity |
|---|---|
| source snapshot (232 files: `mcp_server/`, `kb/`, `clients/`) | `d8a2f22d…` |
| `0001-tissue-alias-code.patch` | `97816d30…`, 4 call sites rewritten |
| `0002-crosswalk-provenance-aliases.patch` | `b30f6aab…` |
| `mcp_server/eyekb_core.py` before → after | `f6e19925…` → `41f404da…` |
| `kb/baselines/_tissue_class_crosswalk_v1.json` before → after | `8e0702c9…` → `d0f2aeaf…` |
| `R0` assembled | `d8a2f22d…` — **equal to the source snapshot**, asserted |
| `R1` assembled | `195c95a3…` |

`R0` and `R1` differ in exactly two files, asserted by `diff -rq` against an expected list. The patches are
then **applied by `patch(1)` into a scratch tree** and the result is compared byte-for-byte with `R1`; the
identity of `R1` does not rest on the same string surgery that produced it.

The three snapshot roots are the three the core resolves from `EYEKB_ROOT = Path(__file__).resolve().parents[1]`:
`mcp_server/` (imports), `clients/` (`stage3_retrieve`, `eyekb_core.py:22,50-51`) and `kb/` (data). `docs/`,
`build/` and `.git/` are excluded on that argument, not for convenience. Missing `clients/` was the first
build's real defect: the assembled tree could not import its own core, which would have made a
"successful" assembly useless.

### 13.1 Behavioural check, non-scoring (`tools/verify_wave2a_targets.py`)

Each target's core is imported in its own subprocess; no gate is launched and no score is produced.

| check | GATE153 | GATE82 |
|---|---:|---:|
| rows in `D` resolved under `R0` | 0 / 130 | 0 / 29 |
| rows in `D` resolved under `R1` | 130 / 130 | 29 / 29 |
| rows still resolved with `EYEKB_TISSUE_ALIAS=0` | 40 | 29 |
| that set **equals** the frozen `D_data_only` set | yes | yes |
| any `D_code_only` row resolved with the switch off | no | (none exist) |
| any `D_code_and_data` row resolved with the switch off | no | (none exist) |

What the switch-off arm establishes, at its actual strength: with the code component disabled, exactly the
data-only rows survive, and every row that depended on the code loses resolution — 40 surviving, 90 losing
it, on GATE153; 29 and 0 on GATE82. The check therefore independently confirms the data-only subset and the
combined code-dependent subset (`88 + 2 = 90`). **It does not by itself separate the 88 code-only rows from
the 2 code-and-data rows** — both classes stop resolving when the switch is off. That separation rests on
the registered static dependency analysis in §3.2, not on this check. `E`-row scoring is untouched by all of this — nothing here scores anything.

---

---

## 14. Apparatus findings (`APPARATUS-1`, `APPARATUS-2`)

### 14.1 `APPARATUS-1` — the registered controller cannot run these arms

| fact | evidence |
|---|---|
| `--arm` is an argparse choice over `A0/A1/A2/B` | `tools/controller.py:846`; running `--arm R0` exits **2**, `invalid choice: 'R0'` |
| the manifest path is a single module-level constant | `tools/controller.py:38`, `FROZEN = PLAN/FROZEN_INPUTS.json` |
| the §9.4 classifier requires four arms | `classify()` returns `INCOMPLETE` with `class=None` on a two-arm layout |

Consequence: the eight scoring runs cannot be launched through the registered apparatus. Three candidate
resolutions, none of which this document adopts unilaterally:

1. **a new controller version**, registered as new bytes with its own hash, adding `R0`/`R1` to `ARMS`
   and taking the manifest path as an argument;
2. **a Wave 2-A-specific driver** that calls the frozen observer once per cell and performs sealing and
   event logging itself, leaving `controller.py` untouched;
3. **a narrower batch definition**: eight observer runs plus a separately registered sealing step, with
   no batch controller in the loop at all.

All three change what is registered somewhere. That is why this is an adjudication item and not a patch:
editing `controller.py` in place would change a frozen tool whose hash is recorded in the parent
manifest, which is precisely the move §9A forbids for obtaining a pass.

### 14.2 `APPARATUS-2` — two registered facts are never emitted

| registered fact | code | fires from the launch path? | probe result |
|---|---|---|---|
| `COPY_DIFFERS_FROM_ARM_IDENTITY` | F02 | **no** | wrong gate-copy hash → row `MISMATCH`, `blocking_facts` empty |
| `GATE_ORIGINAL_OR_CORE_CHANGED` | F01 | **no** | wrong gate-original hash → row `MISMATCH`, `blocking_facts` empty |
| `GOVERNING_DOC_CHANGED` (control) | F12 family | yes | wrong preregistration hash → `blocking_facts=["GOVERNING_DOC_CHANGED"]` |

The controller records both mismatches as verification rows and then does not translate them into a
blocking fact, so a batch whose gate copy or gate original changed would still be classified as valid on
this path. In Wave 1.5 this never bit, because every preflight row was `MATCH` (0 mismatches across the
38 registered objects). It is registered as a defect in the apparatus, separately from this experiment,
and it is **not** repaired here: repairing it would change `controller.py`.

**Effect on the historical batches, stated narrowly (A21.4):** no historical result is revised on the
evidence currently available. The recorded preflight inventory reported no mismatches across the 38
registered objects, and the existing per-cell canonical-equality findings stand as recorded. What the defect
does limit is the *enforcement assurance* attributable to the legacy controller: it could not have blocked a
gate-identity mismatch had one occurred.

---

## 15. Per-arm manifests and inheritance (`FREEZE-06`)

`tools/build_wave2a_manifests.py` emits `FROZEN_INPUTS_WAVE2A_R0.json` and
`FROZEN_INPUTS_WAVE2A_R1.json`, plus `FROZEN_INPUTS_WAVE2A_SUMMARY.json`.

| | R0 | R1 |
|---|---|---|
| manifest sha256 — **v4 preparation candidate, not an execution identity** | `69886fdd…` | `e3ce054d…` |
| `scopes.repository` | `prep_wave2a/R0/mcp_server` | `prep_wave2a/R1/mcp_server` |
| core sha256 in S1 | `f6e19925…` | `41f404da…` |
| crosswalk sha256 in S1 | `8e0702c9…` | `d0f2aeaf…` |
| S1 rows | 21 (10 serving + 11 arm) | 21 (10 serving + 11 arm) |

**Inheritance, stated rather than assumed.** The parent is `FROZEN_INPUTS.json` (`cb5e180b…`), and it is
**not edited**; its hash is recorded inside both children so "not edited" is checkable. The substitution
list is closed and asserted: `record`, `qualification_id`, `preregistration`, `scopes.repository`, the
`repository` rows of `s1_inventory`, and the three blocks derived from them (`s1_counts`, `s1_total`,
`name_overlap`). Everything else — gate originals, annex A, expected copy identities, expected identity
multisets, tool identities, `s3_names`, `not_covered` — is copied unchanged. The two children are
asserted to differ in exactly `record`, `qualification_id`, `scopes`, `s1_inventory`, `wave2a`;
`name_overlap` is asserted **not** to differ, because it is derived from file names, which are the same
in both arms.

**These two identities are preparation candidates, not final execution identities (A24.2).** Two changes
are certain to move them: the Wave 2-A controller does not exist yet, so the inherited tool identities do
not yet describe the apparatus that will run; and this document will itself change. The final manifests are
regenerated after both, and the v4 candidates stay on disk as candidates.

**Registration order is one-way, to avoid a circular hash dependency (A24.3).**

```
frozen objects, target trees, patches, new controller
                    ↓
        final pre-registration text
                    ↓
      the two final per-arm manifests
                    ↓
    independent freeze-acceptance record
```

This document names the manifests, their structure, their generation rule and their identity constraints; it
does not carry their final digests. The final manifests record this document's actual digest. The
independent freeze-acceptance record then registers the pre-registration digest, both manifest digests, the
controller digest, both target-tree digests, both patch digests, the historical-row-set index digest, the
apparatus-applicability report digest and the `APPARATUS-2` disposition. That keeps full traceability with
no document citing its own final bytes.

**What the `repository` role means for this batch** is registered instead of glossed: it denotes the arm's
own assembled tree, not the production repository. The production repository is still registered in the
parent manifest and is untouched; it is never a run target here.

---

## 16. Revision map v2 → v3

| item | v2 | v3 |
|---|---|---|
| `P_15C` counts (§6.4) | `5 / 29` | `4 / 4` — both v2 numbers withdrawn as unsupported by any computation on disk |
| row sets (`FREEZE-03`) | enumerated, not emitted | emitted as composite-key lists with digests (§12) |
| intervention identity (`FREEZE-02`) | described | patches built, applied by `patch(1)`, reproduced byte-exactly, hashed (§13) |
| mechanism partition | static classification | additionally separated behaviourally by the alias switch (§13.1) |
| snapshot roots | unstated | `mcp_server/`, `kb/`, `clients/` — the roots the core resolves from `EYEKB_ROOT`, with the exclusion argument stated (§13) |
| §10 "Not done" | "no target tree assembled" | corrected: targets assembled; everything that scores is still not done |

---

## 17. Revision map v3 → v4

| item | v3 | v4 |
|---|---|---|
| C1–C5 (§5) | registered, unclosed | C1/C2/C4 closed with launches and probes; C3's premise dissolved; C5 open (§5.1) |
| `FREEZE-05` | open | **PARTIAL**, with the reason for the remainder stated |
| `FREEZE-06` | open | **DONE** — two per-arm manifests, inheritance asserted (§15) |
| apparatus | presumed able to run the batch | `APPARATUS-1`: the controller cannot launch these arms at all; three resolutions listed, none adopted unilaterally (§14.1) |
| F02 | treated as governing core differences | `APPARATUS-2`: F02 is never emitted; its subject is the gate copy. Core differences are S1/F01 and target_side/F04 (§14.2) |
| pruning | — | the `R0`/`R1` snapshot trees are excluded from the repository index; patches, identities and check records are committed |

---

## 18. Revision map v4 → v5 (`astra_wave2a_v2_review.md` A18–A25)

| item | v4 | v5 |
|---|---|---|
| `C2` | closed, conditional | **C2 = CLOSED — PASS UNDER REGISTERED ARM-SCOPED ROLE** (A19), with the three conditions carried: role and physical provenance recorded side by side, arm↔manifest binding fixed, protection scope asserted symmetric |
| `C3` | answered by dissolving the premise | **C3 = CLOSED — PREMISE REJECTED** (A21.1), with `APPARATUS-2` kept as an independent defect |
| `APPARATUS-2` | registered, not repaired, argued to be irrelevant to this experiment | that argument is **withdrawn** (A21.2): gate identity is a §2 promise and a §6.1 validity condition, so the new execution path must actually block it. Legacy controller stays untouched |
| `C5` | open, not reachable | **open and a hard freeze prerequisite** (A22). Seven sub-checks (C5.1–C5.7) to be closed with a non-scoring stub and an independent test chain |
| §6.3 | still carried `5 / 29` | replaced by the two definitions `P_all` and `P_stable-ok`, with `P_15C = 4 / 4` |
| §6.4 | twelve listed sets, thirteen emitted | **count reconciled**: `D \ E` added to the table; the emitted index has thirteen per gate and says so |
| §13.1 | claimed the switch-off arm measures the 88/40/2 separation | corrected: it confirms the data-only subset and the combined code-dependent subset (`88+2=90`); separating 88 from 2 rests on the static dependency analysis |
| §14.2 | "no historical result is weakened" | narrowed to the adjudicated wording: no result revised on available evidence; what the defect limits is *enforcement assurance* |
| §15 | manifests presented as ready | marked **v4 preparation candidates**; one-way registration order adopted; final identities pending the controller |
| Status / §3 / §3.2 exclusions / §10 | still described as unassembled drafts | updated to the executed state, with the `added`-extension wording made precise |
| freeze | six blockers, two open | `FREEZE-01/02/03/04` accepted subject to the corrections above; `FREEZE-05` blocking; `FREEZE-06` final registration pending |

What remains unchanged: the research question, the two-arm matrix, the intervention content, the claim
boundaries, and the rule that no score-recovery target is an acceptance condition.
