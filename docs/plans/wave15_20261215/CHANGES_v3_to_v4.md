# Changes v3 → v4 (Wave 2-A pre-registration)

Scope: `FREEZE-05` partially closed with executed evidence, `FREEZE-06` closed, and two apparatus defects
registered. Design, arms, matrix, acceptance rule, claim boundaries and the intervention inventory are
unchanged from v3.

## 1. `FREEZE-05` — what closed and how

| # | v3 | v4 |
|---|---|---|
| C1 | "appears satisfied by inspection; to be proven by a dry run" | **closed by two launches.** Observer run twice with a non-scoring stub gate; `arm` recorded verbatim (`R0`, `R1`), both `VALID_RUN`, zero classes. There is no arm-name validation in the apparatus to fail. |
| C2 | "the inventory verifies registered paths; the copies are new paths" | **closed, conditionally.** With a per-arm manifest whose `repository` scope is the arm's own tree: `target_side=repository`, no `NAME_SHADOWING`, `VALID_RUN`. With the parent manifest: `target_side=other`, `F04 NAME_SHADOWING`, `INVALID_RUN`. So a copied core is accepted only when the copy is itself a registered scope — the negative control shows the check is live. |
| C3 | "must be resolved explicitly, not discovered mid-batch" | **answered by dissolving the premise.** `COPY_DIFFERS_FROM_ARM_IDENTITY` is never emitted by the launch path; its subject is the gate copy under annex A, never the core. Probe: wrong gate-copy hash → row `MISMATCH`, `blocking_facts` empty. Control: wrong preregistration hash → `GOVERNING_DOC_CHANGED`. |
| C4 | "established for two sides; re-confirm for two arms" | **closed.** `classify("g153")` returns `INCOMPLETE` with `class=None` on a two-arm layout; `ARMS` is `A0/A1/A2/B`; `controller.py --arm R0` exits 2 with `invalid choice`. |
| C5 | "sealing statements reference registered object lists" | **open, not reachable.** Sealing lives inside the controller's per-run path; these arms cannot enter it. Registered, not simulated. |

The stub gate used for C1/C2 imports the arm's core and prints its path. It does not call `query_marker`,
does not read the grading inputs, and emits nothing into a formal chain. The observer wrote into a scratch
`--out` directory; `out/WAVE15C/EVENTS.jsonl` and `SEALS.jsonl` are hash-identical before and after.

## 2. `FREEZE-06` — closed

Two per-arm manifests, `FROZEN_INPUTS_WAVE2A_R0.json` (`69886fdd…`) and `_R1.json` (`e3ce054d…`), built by
closed substitution from the parent (`cb5e180b…`) which is not edited. The children are asserted to differ
in exactly `record`, `qualification_id`, `scopes`, `s1_inventory`, `wave2a`, and **not** in `name_overlap`
(derived from file names, identical in both arms). The meaning of the `repository` role for this batch —
the arm's own tree, not production — is registered explicitly rather than left to be inferred.

## 3. Two apparatus defects registered

**`APPARATUS-1` — the registered controller cannot launch these arms at all.** `--arm` is an argparse
choice over `A0/A1/A2/B` (`controller.py:846`), and the manifest path is one module-level constant
(`controller.py:38`). So the eight scoring runs are not merely unreleased: they are not launchable
through the registered apparatus. Three resolutions are listed in §14.1 and none is adopted unilaterally,
because all three change registered bytes somewhere, and editing `controller.py` in place would change a
frozen tool whose hash is in the parent manifest — exactly the move §9A forbids for obtaining a pass.

**`APPARATUS-2` — two registered facts are unreachable.** A changed gate copy (`COPY_DIFFERS_FROM_ARM_IDENTITY`,
F02) and a changed gate original (`GATE_ORIGINAL_OR_CORE_CHANGED`, the F01 trigger) are both recorded as
preflight rows and both can be raised inside `decide.py`, but neither is wired from the controller. No past
result changes: every preflight row in Wave 1.5 was `MATCH`. It is not repaired here, because repairing it
changes a frozen tool.

Note what `APPARATUS-2` does **not** license: it does not weaken any Wave 1.5 result, because those results
rested on per-cell canonical equality between arms, not on these two triggers.

## 4. Questions this version puts to adjudication

1. Is C2's condition admissible — registering each arm's tree as the `repository` scope role — or does that
   redefinition contaminate the single-factor comparison?
2. Which resolution of `APPARATUS-1` is admissible under §9A?
3. Is it acceptable to freeze with `APPARATUS-2` registered and unrepaired, given that neither fact governs
   this experiment?
4. Is `FREEZE-05 = PARTIAL` (C5 open) acceptable for freezing, or is C5 a hard precondition?

## 5. Not done

No gate launched, no score computed, no grading input read, no production file touched. The eight scoring
runs remain unreleased. `FROZEN_INPUTS.json`, `PREREG_WAVE15A_v3_13.md`, `v3.13`, the gates, the observer
and the WAVE15C artifacts are byte-unchanged.