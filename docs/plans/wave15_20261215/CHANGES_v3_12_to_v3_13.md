# Change table — v3.12 → v3.13

`astra_prereg_v312_review.md` closed **C311-1** and recorded the normative design review as **complete**:
no new blocking condition, no counterexample requiring another design round. It permitted three
non-blocking textual errata at final-text preparation (E312-1, E312-2, E312-3) and noted one limitation in
the scope of the cross-reference audit's CLEAN statement (§8.1).

This version applies exactly those three errata and one correction to the audit's own coverage. It is the
**freeze-candidate text**.

**Execution state.** No gate was copied, modified or executed. No `query_marker` call, scoring operation or
qualification run was performed. Preparation-stage synthetic tests and the registered historical artefact
checks **were** performed. `FROZEN_INPUTS.json` was **not** rewritten.

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **161/161** (was 160) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| `tools/audit_crossrefs.py` | **CLEAN** — 35 section references resolve; labels now matched by a pattern that covers suffixed **and** lettered forms (`T311-01d`, `T311-SCOPE`); four property-assertion labels declared explicitly |
| registered historical artefacts, re-computed canonical SHA-256 | `f75d1851…` **MATCH**, `7f573b2b…` **MATCH**, `36981c26…` **MATCH** |
| `dist/observer/canonicalise.py` | **not modified** (git diff empty) |
| `dist/observer/decide.py` | `991e1b9a…` (was `0ee5ef4e…`) — source record only; the registered `tools.decide` entry `e0285eb0…` remains stale and is still the disclosed freeze-time reconciliation of C39-6 |

---

## E312-1 — P1's position in the lifecycle

Two sentences called P1 a *pre-call* observation point. It is not: §6.1 and §6.4.1 define P1 as the point
observed after `run_path` returns, and the three fields written before the call are the execution-file
identity record.

| where | was | is |
|---|---|---|
| header, item (d) | "P1 is a pre-call observation point" | "P1 is the observation point taken after `run_path` returns" |
| §6.1.2 Step 0, C310-1 rule | "a pre-call record or scoring output" | "a P1 observation record or raw scoring output" |

The conclusion is unchanged and rests on the same ground: P1 and P2 have different applicability rules, so
P2's handler-registration evidence cannot decide P1's requirement.

## E312-2 — the registration field that T311-01d varies

The review is right that the registered registration field is P2's, so a case described as varying "the P1
registration state" implies a registered field that does not exist.

| where | was | is |
|---|---|---|
| §9.3 registered table, T311-01d | "the P1 registration state varied over all four registered values" | "the **P2 handler-registration evidence** varied over all four registered states" |
| T311-01d assertion | P1 handler value varied over four values | P2 registration varied over four states, fact `{18}` asserted in every case; a second assertion pins the inertness of the internal `handlers["P1"]` key |

The implementation change that makes the statement exact rather than merely documented: `infer_facts` no
longer consults a registration field for P1 in **any** state. After the C310-1 guard (which withholds fact 18
only while the invocation is unverifiable after a confirmed launch), an absent P1 record is fact 18 outright.
`reg = handlers.get("P2", ...)` makes that visible at the call site instead of relying on a reader to notice
that P1's key happened to be harmless.

## E312-3 — what T311-01b licenses

"The verified invocation proves the gate ran and the point was reached" claims more than the design
supports. A verified invocation establishes that the P2 observation record was **required**; it does not
establish that the `atexit` handler actually ran or that the observation point was reached — least of all in
a state whose registration evidence says `not_registered`.

The sentence now reads: "The harness records that the handler was never registered, while the verified
invocation independently establishes that the P2 observation record was required." This is also the
strongest claim fact 19 carries in its `strongest claim allowed` column.

## Audit coverage (the review's §8.1)

v3.12's audit reported CLEAN and disclosed that its label pattern stopped at `T310`. The review accepted the
result and limited it correctly: the pattern could not match `T311` at all, and could not match a lettered
label such as `T311-SCOPE`. Two consequences were open, and both are now closed:

1. The pattern matches suffixed and lettered labels (`T311-01d`, `T311-SCOPE`). Re-running reports
   `table 62 / suite 67` and asserts that both sides agree for every case label.
2. Widening it surfaced four labels that are property assertions rather than per-run rows
   (`T38-LAYER`, `T38-VALID`, `T39-NAME`, `T310-SUBORDER`). They are now declared in an explicit list with
   the reason, instead of being invisible to the check.

The substantive point is the one the review made: a CLEAN statement is only worth the scope it declares,
and the scope was under-declared.

---

## What this version does not do

- It does not reopen C311-1, C310-1, C310-2, C39-1, C39-2, C39-5, C39-6, C38-1 or any earlier decision.
- It adds no fact, stage, observation point, detector, gate copy, gate execution, `query_marker` call,
  scoring operation or qualification run. The qualification run count remains **16**, of which **0** have
  been performed.
- It does not repair the freeze-time identity reconciliation. The final text's own SHA-256, the execution
  tool identities and the extractor evidence chain are reconciled in one act on this text, which is the
  next step and is not authorised by any review so far.