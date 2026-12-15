# Change table — v3.10 → v3.11

Organised by the two closing conditions of `astra_prereg_v310_review.md` §11 (C310-1, C310-2), followed
by the non-blocking textual synchronisations listed in §10 of that review.

**Execution state.** No gate was copied, modified or executed. No `query_marker` call, scoring operation or
qualification run was performed. Preparation-stage synthetic tests and the registered historical artefact
checks **were** performed, and are reported below. `FROZEN_INPUTS.json` was not rewritten.

Verification state at the time of writing:

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **150/150** (was 135) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| `tools/audit_crossrefs.py` | **CLEAN** — 34 section references resolve, every cited fact id is registered, every case label (T36–T39 **and T310**) is on both sides or on the documented exception list |
| registered historical artefacts, re-computed canonical SHA-256 | `f75d1851…` **MATCH**, `7f573b2b…` **MATCH**, `36981c26…` **MATCH** |
| `dist/observer/canonicalise.py` | **not modified** (git diff empty) |

---

## C310-1 — a confirmed launch whose invocation cannot be established

Step 0's four stage rows cannot express `launch_confirmed ∧ gate_invocation = unverifiable`: the
`OBSERVER_PRE_GATE` row requires that the call has not yet occurred and the `GATE_INVOCATION` row requires
that it has. Folding the state into the pre-gate row asserts, as an internal fact of the implementation,
that the call did not happen — the statement §6.4.1 forbids for exactly this state.

The rule is now registered in §6.1.2 Step 0, in the reviewer's terms: invalid under **fact 33b naming
`GATE_INVOCATION_VERIFICATION`**; the record may assert neither that the invocation occurred nor that it
did not; **absence of P1 or of raw scoring output does not independently establish facts 18 or 25a**;
independently verified evidence and independently established failures remain assessable; the exit record
remains required; P2 applicability follows its own registered prerequisites.

| case | state | facts | failure set | primary fact | reason |
|---|---|---|---|---|---|
| T310-01 | invocation unverifiable, P1 absent, P2 registered and complete, raw absent | `{33b}` | `{F11}` | 33b | `F11` |
| T310-01b | as above, P2 registered and its record absent | `{19, 33b}` | `{F11}` | 19 | `OBSERVATION_MISSING` |

Both cases forbid `GATE_INVOCATION` as the reported name: the finding is that verification is missing, not
that the call is missing. No fifth stage, observation point, run or fact number was added.

## C310-2 — P2 registration evidence that is itself unverifiable

Making P2 applicability a function of the handler-registration state makes that state an evidenced claim.
The registered states are now three plus one absence, and they do not collapse:

| recorded registration state | meaning | fact |
|---|---|---|
| `registered` | recorded and verified | an absent record is fact 19 |
| `not_registered` | recorded and verified as not having happened | `NOT_APPLICABLE`, no fact |
| `unverifiable` | required to be recorded, present, unverifiable | **33a**, naming the field; no 19 |
| absent / never recorded | as `unverifiable` | **33a**; no 19 |

Registered as a rule: a prescribed registration order does not by itself establish that registration
completed in an individual run; where the registration evidence is required and is unavailable or
unverifiable, and no more specific fact covers that defect, fact **33a** applies; the record may infer
neither registration nor non-registration from P2's absence. Silence is read fail-closed.

| case | state | facts | primary fact | reason |
|---|---|---|---|---|
| T310-02 | invocation established not invoked, registration present but unverifiable, P2 record absent | `{33a, 33b}` | 33a | `F11` |
| T310-02b | as above, registration required but absent | `{33a, 33b}` | 33a | `F11` |

The two evidence qualities share fact 33a and are kept apart in the report (`uncovered_fields`,
`{P2_HANDLER_REGISTRATION: absent | unverifiable}`), because a field that was required and never written is
a different operational defect from a field that was written and cannot be verified. Both cases run
through the convenience wrapper, so the distinction cannot be flattened at the entry point as it was for
C39-3.

## Two defects in the decision procedure found while closing the above

**The 33a/33b tie was not deterministic.** §6.1.2 registers the sub-order `33a < 33b`, but the code
compared only the fact number, which both facts share. The reported primary fact therefore depended on the
order the caller supplied facts in; T310-02 would have passed or failed by luck. The sub-order is now
implemented as a registered tie-break and a case asserts it from both input orders
(`T310-SUBORDER`). Same failure mode as C39-3: the rule existed in the text and was not carried to the code
path that consumes it.

**Applicability was consulted for records that were present.** The first implementation of C310-2 raised
fact 33a whenever a point's registration state was unrecorded — including runs whose record was present and
complete, where the point evidently existed and no applicability question arises. Seven previously closed
evidence states changed verdict under it. Applicability is now consulted only to interpret an **absent**
record. This is recorded because that first version would have passed a suite that only looked at the new
cases, while silently regressing eight closed rows.

## §10 non-blocking synchronisations

| location | was | now |
|---|---|---|
| change table, C39-2 | five-state table located at "§5.4" | §6.1.2 Step 1, boundary 3 — the place the normative table actually is |
| §6.1.2 boundary 3 | "the third and fourth rows differ from the first two" | "the first three rows leave no reliably parsed object available to I4; in the last two, parsing succeeded" — the grouping the rows actually have |
| §6.4.1 | "the four steps above all produce their evidence before the call" | the first three produce pre-call evidence; **the fourth step is the call** |
| §6.4.2 | "Three consequences are registered" | four — the C39-3 naming requirement is the fourth |
| §6.1.2 executable coverage | "any of these seven" | **eight**, with **T39-05** named explicitly as a freeze-consistency exception rather than a per-run state |
| change table head/tail | "Nothing was executed" | scoped to the gate, `query_marker`, scoring and qualification runs, and stating that preparation-stage synthetic tests and registered historical artefact checks were performed |

## Not changed

No arm, run, observation point, column, detector, fact number or scoring rule was added or altered. The
registered design (four arms, annex A, `ON_P`, 16 runs) is untouched. `FROZEN_INPUTS.json`, the gate
originals and both cores are byte-identical to v3.10. The `tools.decide` identity moves again because the
tool changed; per §7 of the v3.10 review that is recorded as provenance and is not a re-opening of C39-6.