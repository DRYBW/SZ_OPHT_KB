# Wave 1.5-C — formal repository-side reference baseline: delta registration v1.1

Status: **frozen candidate, nothing executed.** Reviewed as `BASELINE_DELTA_v1.md`; this version applies
the adjudicated revisions D01–D12.
Governing document for the measurement: `PREREG_WAVE15A_v3_13.md`, SHA-256 `45494672…` (byte-unchanged).
Adjudication: `astra_baseline_v1_review.md` (approve delta form, 8 runs, `--twin` omitted, dated claims).

## 0. Why this document exists

§12: *"Qualification output is not promoted to the formal repository-side baseline. A separate baseline
run under the approved instrument is required."*

Wave 1.5-A is executed (batch `WAVE15A_R3`) and classified `VALID_DIFFERENCE_OBSERVED` on both gates. Its
output cannot be filed as the baseline, so the repository-side reference number that Wave 2 needs does not
exist yet. This delta registers the run that may produce it, and nothing else.

## 1. What is inherited, and where the inherited decision procedure stops (D01)

The qualification verdict of `WAVE15A_R3` remains the governing evidence of instrument qualification.

The formal baseline batch inherits the registered measurement instrument, run-level validity conditions,
observation points, identity requirements, canonicalisation, equality definitions, integrity checks and
sealing obligations without modification.

The baseline matrix is defined in §2 of this document.

Qualification-only arm comparisons are not reasserted as observations of the baseline batch. No missing
qualification arm is inferred, substituted or populated with prior output.

**Applicability of the registered decision procedure — resolved at the level it exists on.**

The inherited machinery has two layers, and they do not have the same scope:

| layer | where it lives | scope | applies to the baseline matrix? |
|---|---|---|---|
| per-run verdict: evidence state → atomic facts → failure set / verdict / reason codes (§6.1.2) | `dist/observer/decide.py`, `991e1b9a4a70…` | one run. It takes a registered evidence state; it has no run count, no arm list and no matrix in it | **yes, unchanged.** Every baseline run is adjudicated by exactly this procedure, in exactly this code, with no parameter changed |
| batch class: Stage I integrity then Stage II B1–B4 (§9.4) | the batch runner (`tools/controller.py::classify`), not `decide.py` | a four-arm matrix: `§9.4 Stage I I1` requires **all 8 required runs** of A0/A1/A2/B for one gate, and B2 tests the arm pairs `A0↔A1`, `A1↔A2`, `A0↔A2` | **no.** A two-side matrix produces no A0/A1 runs, so this rule cannot be satisfied and must not be reported as satisfied |

Consequences, registered here rather than left to the report:

* The baseline publishes **no** §9.4 class. It is not a B3, not a B4, and not a "qualified" batch. Saying
  otherwise would be packaging a two-arm batch as a qualification outcome.
* Per-run validity, canonicalisation, equality and sealing apply unchanged, and each baseline run carries
  its own per-run verdict from `decide.py`.
* Batch-level acceptance for this document is §6 below, which is weaker in scope than §9.4 and says so: it
  tests presence, run-level validity and per-cell repeatability. It does not test any arm comparison.
* No qualification arm is filled in, inferred, substituted, or marked passing. A0/A1's two questions were
  answered in 1.5-A; they are not re-asked here and their absence is not a defect of this batch.

## 2. Run matrix, and the identity of each side (D02, D03)

| target side | core root | GATE153 | GATE82 | runs |
|---|---|---|---|---|
| repository | `/home/ubuntu/EYEKB_REPO/mcp_server` | 2 | 2 | 4 |
| serving | `/mnt/D/EyeKB/mcp_server` | 2 | 2 | 4 |

**8 fresh processes**, two independent repetitions per (side, gate). Gate file for both sides: the annex A
copy `dist/gates/<gate>.a2.py`. Arms A0 and A1 are not part of a baseline.

> The repository-side runs establish the formal reference baseline. The serving-side runs establish a
> contemporaneous, same-condition comparator for this baseline batch. They do not replace any historical
> serving-side regression baseline.

Three distinct objects, with no automatic substitution between them:

| object | identity |
|---|---|
| this batch's repository-side measurement | the formal repository-side reference baseline |
| this batch's serving-side measurement | contemporaneous comparator for this batch only |
| historical serving-side regression baselines (§5.7 artefact; the separately cited regression baseline) | independent historical objects, untouched |

**The invocation chain, written out as the three separate things it is** (v1 wrote these as one sentence,
which conflated them):

1. the observer's `--core-root` **option**, passed **before** the `--` separator, which is what tells the
   observer which side the run is expected to load (and would refuse the run if it were missing);
2. `EYEKB_GATE_CORE_ROOT` in the child environment, which is what annex A inside the gate reads;
3. the gate's own CLI arguments, passed after `--` — `GATE153.py <parts> --json <out>` and
   `GATE82.py --json <out>` — which contain **no** `--twin`.

All three are recorded per run by the batch runner and the observer.

## 3. Invocation — prospective resolution of E-RUN-1 (D04, D05, D06)

The governing text fixes ON_P and the registered input/output arguments. It does not uniquely determine
whether GATE153 is invoked with `--twin`.

For this baseline batch, GATE153 shall be invoked without `--twin`, on both target sides and in both
repetitions. The effective gate branch is `twin: false`.

This choice preserves the invocation branch exercised by the successful `WAVE15A_R3` qualification batch,
uses the shipped no-switch invocation, and is consistent with the frozen mapping records in §5.6
(`twin_applied = false`).

The choice is made prospectively for the baseline batch. It does not retroactively amend the qualification
preregistration or determine the interpretation of historical scores.

The gate scoring arguments shall be identical across target sides and repetitions, apart from the
registered target selection and run-specific input/output bookkeeping.

Although `twin` and `topn` are excluded as fields from the canonical payload, invocation choices may affect
the computed fields included in that payload.

All baseline measurements and comparisons are therefore conditional on the registered invocation. No
invariance across twin branches is claimed.

No qualification score or historical score is an expected value or acceptance condition for this batch.

**Withdrawn from v1, both over-strong:** that excluding `twin`/`topn` from the payload means the choice
cannot affect any comparison (a configuration can reach the compared fields through the computation), and
that a shared argv removes any residual doubt about side-versus-side differences (it removes a
configuration asymmetry, not an interaction between the branch and the core root).

## 4. Non-reuse, stated explicitly

* No run of `WAVE15A_R3`, `WAVE15A_R2` or `WAVE15A` is a baseline run, a repetition, or this batch's
  comparator.
* The qualification's own results are cited as prior evidence, never as baseline values and never as an
  expected value. If the baseline reproduces them, that is a result, not a check.
* Every baseline run gets its own run id, its own launch/exit events and its own sealed manifest.

## 5. What the output may be used to say (D07, D08)

**The registered allowed sentence**, and the only absolute-score sentence this batch licenses:

> Under the registered Wave 1.5-C conditions, during the recorded execution interval, using interpreter
> `<identity>`, gate `<identity>`, core root `<path>`, scoring inputs `<identities>` and invocation
> `<registered invocation>`, the repository-side target produced `<n correct>/<total>` on `<gate>`. Both
> valid repetitions produced canonical payload SHA-256 `<hash>`.

The serving side may use the same sentence, labelled as this batch's comparator.

| proposition | permitted |
|---|---|
| the repository side produced X/Y under the registered conditions | yes |
| the serving side produced U/V under the same conditions, in this batch | yes |
| both valid repetitions of a cell produced the same canonical payload | yes |
| the two sides' canonical outputs differ, or are identical, in this batch | yes, per evidence |
| the correct counts of the two sides differ by N in this batch | yes, per evidence |
| the repository side has X/Y accuracy in general, outside the registered conditions | **no** |
| the difference is caused by the knowledge base | **no** |
| the difference is caused by one Python file | **no** |
| the two sides are functionally equivalent | **no** |
| a historical serving-side regression baseline has been replaced | **no** |
| Wave 2 is thereby released | **no** |

**Date and identity.** The date is the actual execution interval taken from the launch/exit event records,
with time zone, and it is the only date this batch may cite — not the registration date, not the
qualification date, not the report date. `core root` is a location identifier: the result is traceable to
the measured object identity through that run's manifest and its protected-object records, and that
traceability is not extended into a proof of identity for the whole repository.

**Three different serving-side numbers exist and are not one object:**

| value | source |
|---|---|
| 139/153 | the §5.7 historical artefact, `twin: true` |
| 143/153 | the separately cited historical regression baseline |
| 142/153 | the `WAVE15A_R3` qualification batch, `twin: false` |

> No claim is made that the serving-side comparator reproduces or supersedes either the historical §5.7
> artefact or the separately cited historical regression baseline.

## 6. Validity and reproducibility (D09, D10, D11)

All eight registered process runs must be present and satisfy the inherited run-level validity and
integrity requirements.

Only valid runs are eligible for repetition comparison.

For every (side, gate) cell, the two repetitions must produce identical canonical payloads under the
inherited equality rule.

If required runs are missing or invalid, the applicable inherited failure and recovery provisions govern.
No formal baseline is published from that batch.

If the valid repetitions of any cell disagree, the batch is recorded as `NON_REPRODUCIBLE` and no formal
baseline number is published. §10 applies as applicable.

The scores and canonical payloads observed in qualification are not acceptance targets.

Equality or inequality between the repository-side and serving-side outputs is not, by itself, an
acceptance condition for the formal baseline.

**Withdrawn from v1:** that a single run cannot distinguish the core from the machine. Two independent
process executions on one machine cannot separate a machine effect from a core effect either. What two
repetitions support is observed repeatability under the registered execution conditions — two independent
process executions per (side, gate) cell.

## 7. Questions put to adjudication, and the rulings

| # | question | ruling |
|---|---|---|
| Q1 | 8 runs, or repository-only with an outside comparator? | 8 runs approved. A pairing of new repository runs with old qualification runs would mix two batches' evidence and could not support "in this batch each side produced its own output" |
| Q2 | may the `--twin` branch be fixed here? | approved prospectively, `twin: false`; the omission limits how wide a condition set existing absolute scores may be attributed to, but does not invalidate their recorded invocation |
| Q3 | is a delta enough, or is a full re-registration required? | delta approved; no full re-registration, no qualification re-opening |
| Q4 | is the dated, condition-bound claim boundary right? | approved, date retained; three serving-side numbers kept as three objects |

## 8. Freeze discipline (D12)

The approved version of this file is hashed with SHA-256 and that digest is written into
`BASELINE_MANIFEST_WAVE15C.json` before the first launch, alongside the digest of `FROZEN_INPUTS.json` and
the three tool identities. The run matrix, the invocation and the claim boundary above then bind exactly as
v3.13's text does. Changing any of them after the first run is a new document and a new batch.

## 9. What this document does not establish

* The formal repository-side baseline is **not** established by this document. It is established only by
  the eight runs completing under §6, and until then it stays empty.
* Nothing here re-opens, re-interprets or amends `WAVE15A_R3`'s verdict.
* Nothing here releases Wave 2.