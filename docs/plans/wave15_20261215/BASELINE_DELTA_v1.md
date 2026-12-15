# Wave 1.5-C — formal repository-side reference baseline: proposed delta registration v1

Status: **proposal, nothing executed.** Written for adjudication before any run.
Governing document for the measurement: `PREREG_WAVE15A_v3_13.md`, SHA-256 `45494672…` (unchanged).
This document is short on purpose: it registers only what §12 requires and nothing else.

## 0. Why this exists

§12: *"Qualification output is not promoted to the formal repository-side baseline. A separate baseline
run under the approved instrument is required."*

Wave 1.5-A is now executed (batch `WAVE15A_R3`, report `WAVE15A_R3_REPORT.md`) and classified
`VALID_DIFFERENCE_OBSERVED` on both gates. Its output therefore **cannot** be filed as the baseline, and
the repository-side reference number that Wave 2 needs still does not exist. This delta registers the run
that may produce it.

## 1. What is inherited unchanged

Nothing in the measurement, and nothing in the adjudication, is re-registered here.

| inherited | identity |
|---|---|
| observation points, identity sets, facts, failure codes, canonicalisation, comparison and acceptance rules | `PREREG_WAVE15A_v3_13.md` §4–§9, unchanged |
| observer | `dist/observer/observer.py`, `86e59796d1ce…` |
| canonicaliser | `dist/observer/canonicalise.py`, `55e08bfc2a2c…` |
| decision procedure | `dist/observer/decide.py`, `991e1b9a4a70…` |
| gate originals | serving pair `387c1e04…` / `70b33125…`; archived generator pair identical |
| arm copies A1/A2 | `387c1e04…` / `70b33125…` (A1), `3916d8ba…` / `8d103ce3…` (A2) |
| S1/S2/S3 protection, pre/post input integrity, launch/exit/sealing duties | §4.3, §5.2, §6, unchanged; the controller now performs them (`tools/controller.py`, `1ea62a16…`) |

No new fact, no new failure code, no new observation point, no new stage, no new column, no change to the
decision procedure, and no change to any acceptance rule is proposed.

## 2. Run matrix

| | GATE153 | GATE82 |
|---|---|---|
| repository core (`/home/ubuntu/EYEKB_REPO/mcp_server`) | 2 runs | 2 runs |
| serving core (`/mnt/D/EyeKB/mcp_server`) | 2 runs | 2 runs |

**8 runs, one process each**, two repetitions per (side, gate). Gate file for both sides: the annex A copy
`dist/gates/<gate>.a2.py`, with `EYEKB_GATE_CORE_ROOT` passed as an option. Arms A0 and A1 are **not** part
of a baseline: they exist to test copy fidelity and parameterisation semantics, and both questions are
answered.

## 3. Invocation — the question E-RUN-1 leaves open

§4.3 fixes `ON_P` = no `EYEKB_*` switch. §4.2 fixes the input and output arguments. **Neither states
whether `--twin` is passed to `GATE153`**, and the two branches produce different scores: the historical
artefact in §5.7 was produced with `twin: true` (`correct = 139`), while this batch ran with
`twin: false` (`correct = 142`).

**Proposal: register `--twin` NOT passed** — the shipped no-switch form — on the ground that §5.6 records
`twin_applied = false` in every frozen mapping file, i.e. the frozen preparation already committed to that
branch, and a baseline must agree with the mapping its own extractor records. `topn` and `twin` are
excluded from the canonical payload (§5.3), so this choice affects no comparison this document makes; it
affects only the absolute number, which is exactly why it has to be registered rather than chosen.

The serving-side runs use the same argv, so any residual doubt about the branch cannot produce a
side-versus-side difference.

## 4. Non-reuse, stated explicitly

* No run of `WAVE15A_R3`, `WAVE15A_R2` or `WAVE15A` is a baseline run, a repetition, or a comparator.
* The qualification's own results are cited in the covering note as **prior evidence**, never as baseline
  values, and never as an expected value for these runs. If the baseline reproduces them, that is a
  result, not a check.
* Every baseline run gets its own run id, its own launch/exit events and its own sealed manifest.

## 5. What the output may and may not be used to say

**May:** "under the registered conditions, on this date, with this interpreter, this gate file, this core
root and this scoring input, the repository core produced <n correct> / <total>, canonical payload
<sha256>"; and the same sentence for the serving core.

**May not:** that the two cores are equivalent; that they differ because of the knowledge base, of any
single file, or of any single module (§3); that the result holds outside `ON_P`; that the serving number
reproduces 143/153 (§5.7's artefact used a different branch — see §3 here); or that Wave 2 is thereby
released, which is astra's decision and not this document's.

## 6. Reproducibility requirement

The two repetitions of (side, gate) must produce identical canonical payloads. If they do not, the
baseline is recorded as `NON_REPRODUCIBLE`, no baseline number is published, and §10 of v3.13 applies
unchanged. A baseline with one repetition is not proposed, because a single run cannot distinguish the
core from the machine.

## 7. Questions put to adjudication

| # | question |
|---|---|
| Q1 | Is 8 runs (2 sides × 2 gates × 2 repetitions) the right matrix, or is a repository-only matrix with the serving comparator taken from elsewhere sufficient? If the latter, §12's non-promotion rule has to be reconciled with it explicitly, because the only serving-side runs that exist are qualification output. |
| Q2 | Is the `--twin` branch (§3) a registration decision that may be fixed here, or does the omission in §4.2/§4.3 make every score under the current text unattributable — in which case the baseline waits for a corrected governing document? |
| Q3 | Does anything in this delta cross the "no change of qualification conditions" line, i.e. does a formal baseline require a new full preregistration rather than a delta? |
| Q4 | Is the claim boundary in §5 the right one, or does it grant a sentence it should not (in particular the "under the registered conditions, on this date" framing, which is what makes the number usable at all)? |

## 8. Freeze discipline for this document

Once approved, this file is hashed and stored in the baseline manifest before the first run; the run
matrix, the invocation and the claim boundary above then bind exactly as v3.13's text does. A change to any
of them after the first run is a new document and a new batch.