# Change table — v3.9 → v3.10

Organised by the six closing conditions of `astra_prereg_v39_review.md` §10 (C39-1 … C39-6).
No gate was copied, modified or executed. No `query_marker` call, scoring operation or qualification run was performed. Preparation-stage synthetic tests and the registered historical artefact checks were performed. No formal artefact was modified. `FROZEN_INPUTS.json` was **not** rewritten.

Verification state at the time of writing:

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **135/135** (was 111) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| `tools/audit_crossrefs.py` | **CLEAN** — 34 section references resolve, every cited fact id is registered, every case label is on both sides or on the documented exception list |
| registered historical artefacts, re-computed canonical SHA-256 | `f75d1851…` **MATCH**, `7f573b2b…` **MATCH**, `36981c26…` **MATCH** |
| `dist/observer/canonicalise.py` | **not modified** (git diff empty) |

The three MATCH lines are re-computed after the decision procedure changed, not copied from the text.
The canonical construction was not touched, so the payloads are byte-identical — which is the claim,
not an assumption.

---

## C39-1 — the two path-evidence defects are different facts

Three states were being conflated into two. The four-state table now registered is:

| execution-path evidence | fact |
|---|---|
| absent | **20** (`GATE_PATH_PASSED_MISSING`) |
| present but not verifiable | **33a** (`REQUIRED_FIELD_MISSING_UNCOVERED`) |
| present and verifiable, the conformance comparison not executed | **33b** (`CHECK_NOT_COMPLETED`) |
| comparison executed and disagreeing | **2b** → **F08** |

They are mutually exclusive. The self-contradictory phrase `completed comparison that was never
performed`, which v3.9 had introduced into fact 2a, is deleted. T39-01 and T39-01b assert the two
middle states separately: the first produces `{33a}` and names nothing as skipped, the second produces
`{33b}` and names `PATH_CONFORMANCE`.

## C39-2 — parse-time rejection is fact 26, and I4 is not applicable

A registered decoder that refuses the object because a member repeats is a **parse-time** rejection:
no usable object exists, so no identity set is formed and I4 has no opportunity to run. It is therefore

* fact **26** (`RAW_SCHEMA_OR_DOMAIN_REJECTED`), not fact 25b;
* I4 `NOT_APPLICABLE`, not `NOT_EVALUATED`, hence **no** 33b from the same rejection;
* for a repeated **identity** member, specifically **no** fact 27 — there was nothing to compare.

T39-02 and T39-02b assert the non-identity and identity variants. The five-state applicability table
is in **§6.1.2 Step 1, boundary 3** — this sentence named §5.4 when v3.10 was submitted; the table was
always in boundary 3 and the reference is corrected here (review §10, item 1).

## C39-3 — the evidence standard for "the call was established"

C39-3 was the sharpest condition: v3.9 registered how the decision procedure *consumes* a
gate-invocation state but never registered how that state is *derived* from a record, and it required
the derivation to keep "could not be established" apart from "did not happen".

Registered now, as the derivation rule:

* none of the three pre-call fields, in any combination, establishes the invocation;
* the invocation is established when the call returns, or when an exception verified to have been
  raised **inside** the call is observed;
* P1 absence cannot be used as evidence that the call did not happen.

Three states, all failing closed, two distinct statements: `GATE_INVOCATION` (established that the call
did not happen) and `GATE_INVOCATION_VERIFICATION` (the record cannot establish whether it happened).
The `unverifiable` state is allowed to say only *"the invocation cannot be established from the record"*
and is forbidden to say *"the gate was never invoked"*.

**A defect this condition exposed in my own code, disclosed rather than smoothed over.** The suite case
T39-03c failed on its first run: `decide_from_evidence()` was passing `ev["gate_invocation"] ==
"established"` into the decision procedure, which collapsed all three states into a boolean, so
`unverifiable` was reported as `not_invoked` — precisely the confusion C39-3 names, reintroduced by a
convenience wrapper after the three-state logic had been written correctly one layer down. The fix is to
pass the recorded value through unchanged. This is the second time in two versions that a rule was added
in one place and not swept through the paths that feed it; the test existed only because the condition
asked for the state to be derived, not consumed.

## C39-4 — P2 applicability is (stage × handler registration)

A point whose handler had not been registered yet never existed for that phase, so an absent record is
`NOT_APPLICABLE` and does not fire fact 18/19. Applicability is read from the recorded handler
registration, never inferred from the absence of the record.

| state | facts |
|---|---|
| handler registered, normal exit, record absent | `{19, 33b}` — unioned, both reported |
| handler not registered, record absent | `{33b}` only |

The observer's registration order is fixed normatively as *immediately after the baseline check
returns*, so the ordering cannot be chosen afterwards to explain an absence.

## C39-5 — §11 and the change-table filename

§11 now points at v3.10 and at this file.

## C39-6 — the tool-manifest mismatch: measured, not asserted

astra wrote that it has no access to the files and would not invent a mismatch value. Measured here
instead of argued:

| registered object | registered | recomputed from disk | result |
|---|---|---|---|
| `tools.observer` | `abe1e4d9…` | `abe1e4d9…` | match |
| `tools.canonicaliser` | `55e08bfc…` | `55e08bfc…` | match |
| `tools.decide` | `e0285eb0…` | `8e3511ea…` (v3.9), `471bb558…` (v3.10) | **MISMATCH** |
| `extractor` | `41035227…` | `41035227…` | match |
| `preregistration` | `a0778dc3…` | resolves to v3.8, not the candidate | superseded |

The mismatch is real and it is mine: the registered identity was computed from the v3.8 decision
procedure, and the procedure has been rewritten twice since. Under the rule this version registers in
fact 2a, a run executed against this manifest would correctly report **F08**.

The manifest is deliberately **not** edited now. Rewriting a frozen manifest so that a measurement
looks consistent is the failure mode the never-overwrite rule exists to prevent, and freezing is not
authorised. Reconciliation is a single freeze-time act on the final approved version, recorded as a
requirement table in §11. Until then §11 asserts nothing about a current matching identity set, and the
v3.9 sentence claiming all four tools matched is deleted — it was false when written.

---

## What the new tests found that the text had not

Beyond T39-03c above, the executable form found that **fact 33b never named the check it was about**.
Three separate places in the text require the name (`§6.4.2`, T38-04, T39-03) and no mechanism carried
it: every skipped check collapsed to the bare fact, so a finding could not say *which* verification was
missing. The name is now carried as **report metadata beside the fact, never as a fact**
(`named_check`, `incomplete_checks`), and a case asserts the invariance that makes the distinction
safe: supplying names changes neither the failure set, nor the verdict, nor the primary code.

## Deliberately unchanged

No arm, run, observation point, column, detector or scoring rule was added or altered. The registered
design (four arms, annex A, `ON_P`, 16 runs) is untouched. `FROZEN_INPUTS.json`, the gate originals and
both cores are byte-identical to v3.9. No gate was copied, modified or executed at any point in this version; the only things run were preparation-stage synthetic tests and the registered historical artefact re-computations reported above.