# Wave 1.5-A — evaluation-harness qualification, batch 3 (`WAVE15A_R3`)

Date: 2026-12-15
Governing document: `PREREG_WAVE15A_v3_13.md`, SHA-256 `45494672…` (byte-identical; no condition edited)
Batch id: `WAVE15A_R3` — the replacement batch for qualification `WAVE15A` (§9.4)

## 1. What is established

Sixteen qualifying process runs were executed — four arms × two gates × two repetitions, separate
processes — under the frozen configuration. **All 16 are `VALID_RUN`.** Both gates reached Stage II and
were classified.

| gate | Stage I | Stage II order | batch class |
|---|---|---|---|
| GATE153 | 8/8 runs present, 0 invalid | B4 | `VALID_DIFFERENCE_OBSERVED` |
| GATE82 | 8/8 runs present, 0 invalid | B4 | `VALID_DIFFERENCE_OBSERVED` |

Nothing in this report is a proficiency claim about the repository core, and no cause is attributed to
the knowledge base (§3: core source and data vary together and no arm separates them).

## 2. Run-level result

| arm | core root | GATE153 canonical | acc | GATE82 canonical | acc |
|---|---|---|---|---|---|
| A0 | none (original in place) | `06eec2484d08…` | 142/153 = 0.928105 | `348aac30cbdf…` | 59/82 = 0.719512 |
| A1 | none (byte-identical copy) | `06eec2484d08…` | 142/153 | `348aac30cbdf…` | 59/82 |
| A2 | serving, explicit | `06eec2484d08…` | 142/153 | `348aac30cbdf…` | 59/82 |
| B | repository, explicit | `d7a129c6473e…` | **130/153 = 0.849673** | `55c6e0b4da3f…` | **47/82 = 0.573171** |

Both repetitions of every arm produced the **same canonical hash**, so B1 (`NON_REPRODUCIBLE`) does not
apply. In every run the identity multiset check (§5.4.1 I4) passed: 153/153 and 82/82 identities, no
missing item, no extra item, no repeated identity, no duplicate derived sort key.

Arms were also checked for mixed loading. Each run loaded exactly four protected modules, all on the
side its arm was pointed at, with no wrong-side observation, no name shadowing and no identity
replacement:

| arm | `eyekb_core` resolved to | other protected modules |
|---|---|---|
| A2 | `/mnt/D/EyeKB/mcp_server/eyekb_core.py` | `rewrite_cn`, `softflags`, `species_route` — all serving |
| B | `/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py` | `rewrite_cn`, `softflags`, `species_route` — all repository |

## 3. What the three comparisons say

**A0 vs A1 — copy fidelity (F06).** Identical canonical payloads on both gates. An in-place original and
a byte-identical copy in a different directory, both pointed at the serving target, produce the same
registered output. This is the claim §4.2 states A1 measures, and it holds.

**A1 vs A2 and A0 vs A2 — parameterisation semantics (F07).** Identical canonical payloads. Annex A with
`EYEKB_GATE_CORE_ROOT` set to the **serving** directory changes nothing, which is what "same target,
different way of naming it" should do. Neither difference condition is triggered.

**A2 vs B — the registered difference.** The two arms differ on **60 of 153** GATE153 rows and **52 of 82**
GATE82 rows. Within those rows:

| gate | differing field positions | fields identical |
|---|---|---|
| GATE153 | `pred` (16 rows), `ok` (12), `top3` (60) | identity, `want`, `n`, `tissue` |
| GATE82 | `pred` (16), `ok` (12), `top3` (52) | identity, `truth`, `tg`, `n`, `purity`, `tissue`, `genes` |

The scoring inputs and the truth are identical between the arms; what differs is the annotation the two
cores produce for the same genes. Batch class `VALID_DIFFERENCE_OBSERVED`.

Two things are recorded alongside, and nothing beyond them:

1. **Observed difference in object composition.** Four protected modules on each side, same four names,
   resolved on opposite sides (table in §2). The repository side has no `eyekb_tree_matrix.py` and no
   `tree_matrix_helper.py`; neither was imported by either gate in any run.
2. **Observed difference in the data the configuration names.** `markers_v4.1_clean.json` is byte-identical
   on both sides (`3047082ff6ed…`, 4,331 bytes). The other two named objects are not:

   | object | serving | repository |
   |---|---|---|
   | `kb/baselines/_tissue_class_crosswalk_v1.json` | `dc51795f24eb…`, 68,892 B | `8e0702c9888b…`, 53,984 B |
   | `kb/literature_db/EYEKB_DB_POINTER.yaml` | `d904099c5a9d…`, 22,959 B | `4efd958c7bfe…`, 8,852 B |

   Per §3 this is **not** offered as the cause of the difference. Core source and data vary together
   between the arms and no arm in this design separates them.

## 4. The repository-side scores observed here — and what they are not

**§12 forbids promoting qualification output to the formal repository-side baseline: "Qualification output
is not promoted to the formal repository-side baseline. A separate baseline run under the approved
instrument is required."** The numbers below are therefore qualification measurements. They are not the
fourth baseline, they may not be filed as one, and Wave 2 may not consume them as one.

Observed under the same 153/82 gates, same inputs, same truth, same observation conditions:

| gate | repository core (arm B) | items wrong | serving core, same conditions (arm A2) |
|---|---|---|---|
| GATE153 | **130/153 = 0.849673** | 23 | 142/153 = 0.928105 |
| GATE82 | **47/82 = 0.573171** | 35 | 59/82 = 0.719512 |

What these numbers legitimately support is narrow and is stated in full: under the registered conditions,
the gate responds to which core root it is given, and the difference is not confined to one gate. What
they do not support: that the repository core is worse for any named reason (§3), and that the formal
baseline is now known (§12).

## 5. What the gates can and cannot see (the Wave 1 worry, answered)

Wave 1 recorded a static finding: both reference gates hard-code the serving directory at import time,
so changing the repository core could leave the reference scores untouched, and 143/153 or 59/82 would
prove nothing about a repository-side migration.

**Under the registered conditions the gates do respond to the core.** Annex A alone changed nothing
(A0 ≡ A1 ≡ A2, bit-identical) and the core root changed a lot (B moved 60/153 and 52/82 rows). Both halves
of that matter: the null result for annex A is what makes the second half interpretable as the core, and
not as the act of parameterising.

This does **not** retire the Wave 1 finding. It says the gates are sensitive to the core *when the core
root is passed*; it says nothing about a configuration that changes the repository core while leaving the
hard-coded path in place — which is exactly the state the Wave 1 finding describes and which no arm of
this design creates.

## 6. Batches 1 and 2 — recorded as `INCOMPLETE`, causes identified

Neither batch is repaired, edited or partially reused. Their manifests, event logs and run directories
are preserved under `out/WAVE15A_batch1_invalid/` and `out/WAVE15A_batch2_invalid/`, each with a
`RELOCATION.json` naming the sealed SHA-256 of every moved manifest.

| batch | runs | state | cause |
|---|---|---|---|
| 1 (`WAVE15A`) | 1 executed | `INCOMPLETE` | `observer.classify()` compared the pre-run baseline against P1/P2 instead of P1↔P2, making every conforming run `F04 SAME_SIDE_SET_CHANGED`. Fixed; `CHANGES_v3_13_fact13.md` |
| 2 (`WAVE15A_R2`) | 16 executed | `INCOMPLETE` | the controller placed `--core-root` after the `--` separator, so the observer parsed no core root and its own pre-run check refused the eight A2/B runs (exit 3). The eight A0/A1 runs were valid but are not reused as repetitions (§9.4) |

Both causes are harness/controller defects. Neither involved a change of arms, frozen inputs, failure
conditions, canonicalisation or acceptance rules, which is the condition §9.4 sets for starting a
replacement batch under the same preregistration.

The second defect is worth stating plainly because of what it prevented: had the observer not refused,
the A2/B runs would have executed correctly while being recorded against the serving side, and a B run
would have been classified with `target_side = serving`. The refusal was a guard doing its job.

## 7. Errata raised by this batch

| id | item |
|---|---|
| E-RUN-1 | **The registered invocation never fixed the gate CLI flags.** §4.3 fixes `ON_P` = no `EYEKB_*` switches and §4.2 fixes the input/output arguments, but neither says whether `--twin` is passed to GATE153. This batch used the shipped no-switch form, consistent with the frozen mapping record (`twin_applied = false` in every frozen file, §5.6). Consequence: the historical artefact in §5.7 (`g153_BASE_ON_P.json`) was produced with `twin: true`, so its `correct = 139` is **not** comparable to this batch's 142 and its `pred`/`ok`/`top3` fields are not comparable either. The five rows that differ between the two are `pred`-only. The A-vs-B comparison is unaffected because all four arms share one argv. |
| E-RUN-2 | The `SAME_SIDE_SET_CHANGED` implementation defect and its fix are recorded in `CHANGES_v3_13_fact13.md`; `tools.observer` identity moved from `abe1e4d9…` to `86e59796…`. |
| E-RUN-3 | The controller's argv-ordering defect and its fix are recorded as revision `R-2026-12-15-2`; `batch_controller` identity moved from `76b560bc…` to `1ea62a16…`. |

All three are recorded rather than absorbed: the frozen text is unchanged, and each correction names
what it corrects.

## 8. Boundaries

* Evidence is void outside `ON_P` (§4.3). `OFF_P` and `OFF_A` are not representable on the repository side.
* No claim is made that the core was unmodified at runtime; §3.1's forbidden sentences apply unchanged.
* A `VALID_DIFFERENCE_OBSERVED` class says the arms differ and that every required run was valid. It does
  not say the repository core is worse *because of* the code, the data, or any single file.
* The 142/153 and 59/82 figures are this batch's measured serving-side values under the no-switch
  configuration. They are not the same measurement as the 143/153 regression baseline (which was produced
  with `--twin`) and must not be substituted for it.
* Two batches were spent finding two implementation defects in paths no test exercised. That is the
  argument for treating this batch as evidence about the registered conditions — not as evidence that the
  harness is free of further defects.

## 9. Artefacts

| artefact | location |
|---|---|
| 16 sealed manifests | `MANIFEST_WAVE15A_R3_<arm>_<gate>_r<k>.json` |
| per-run directories, raw output, canonical payload, observer records | `out/WAVE15A_R3/<run_id>/` |
| launch/exit event log (append-only, one line per event) | `out/WAVE15A_R3/EVENTS.jsonl` |
| manifest seal log | `out/WAVE15A_R3/SEALS.jsonl` |
| classification records | `out/WAVE15A_R3/CLASSIFICATION_g153.json`, `CLASSIFICATION_g82.json` |
| controller (the §5.2 duties) | `tools/controller.py`, `1ea62a16…` |
| frozen-object verification | 37/37 objects MATCH before both gate batches |