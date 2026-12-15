# Change table — v3.11 → v3.12

This version closes the single remaining blocking condition of `astra_prereg_v311_review.md`, **C311-1**
(scope of the P2 registration-evidence rule), and applies the one non-blocking textual correction that
review listed in §10. Nothing else is changed: no fact number, no stage, no observation point, no run, no
scoring rule.

**Execution state.** No gate was copied, modified or executed. No `query_marker` call, scoring operation or
qualification run was performed. Preparation-stage synthetic tests and the registered historical artefact
checks **were** performed, and are reported below. `FROZEN_INPUTS.json` was **not** rewritten.

Verification state at the time of writing:

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **160/160** (was 150) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| `tools/audit_crossrefs.py` | **CLEAN** — 34 section references resolve, every cited fact id is registered, every case label (**now T36–T39, T310 and T311**; the audit's label pattern previously stopped at `T310`, so this version's cases were outside its scope) is on both sides or on the documented exception list |
| registered historical artefacts, re-computed canonical SHA-256 | `f75d1851…` **MATCH**, `7f573b2b…` **MATCH**, `36981c26…` **MATCH** |
| `dist/observer/canonicalise.py` | **not modified** (git diff empty) |
| `dist/observer/decide.py` | `0ee5ef4e…` (was `030ff047…`); the registered `tools.decide` entry remains stale and is still disclosed as the one real mismatch (C39-6) |

---

## C311-1 — the two tables gave two answers for one evidence state

§6.1.2 Step 0 registers P2 applicability per stage, with `GATE_INVOCATION` and `POST_GATE` both
**applicable**. Immediately below it, the registration-evidence table allowed a `not_registered` or
unverifiable registration state to turn the same absent record into `NOT_APPLICABLE` or into fact 33a. The
registration table did not say where it applied, so both readings were conforming:

| output | reading A (stage first) | reading B (registration first) |
|---|---|---|
| facts | `{19}` or `{19, 33a}` | `{33a}` |
| failure set | `{F11}` | `{F11}` |
| primary fact | 19 | 33a |
| primary reason | `OBSERVATION_MISSING` | `F11` |
| verdict | `INVALID_RUN` | `INVALID_RUN` |

Same evidence, different primary reason — the blocking standard is met even where the verdict and the
F-number agree. The sharper form, T311-01b, is a wrapper defect that is reachable in practice: the
registration record states `not_registered` while the verified invocation proves the gate ran. Under
reading B that state produced **no fact at all** and came within reach of `VALID_RUN`.

### What was written

The reviewer's §5.1 text is registered verbatim as the scope rule, followed by the §5.3 minimal rule:

> Where gate invocation has been established, the P2 observation record is required under the
> `GATE_INVOCATION` and `POST_GATE` stage rules. Its absence establishes fact 19 independently of the
> availability or verification state of the handler-registration evidence.
>
> Where gate invocation has not been established, including both verified non-invocation and unverifiable
> invocation following a confirmed launch, P2 applicability is determined from the registered
> handler-registration evidence when the P2 record is absent.
>
> A verified non-registration does not waive an observation requirement already established independently
> by the applicable stage. A registration-evidence defect contributes fact 33a only where that
> registration field is independently required and no more specific fact covers the defect.
>
> Where P2 applicability is independently established by verified gate invocation, registration evidence
> is not additionally required solely to establish that applicability.
>
> These registration-evidence rules concern P2 only. They do not establish or remove the applicability of
> P1.

**The coexistence question is decided, not deferred.** Of the two designs the review allowed — `{19}` or
`{19, 33a}` — this version registers `{19}`, the option the review recommended and the one that follows from
the rule above: if registration evidence is not additionally required where the stage established
applicability, there is no independent field obligation to report as 33a for the same point.

**Fact 18 is removed from the table.** The row read "an absent record is facts 18/19"; P1 is a pre-call
observation point with no P2-handler-registration prerequisite, so the table now names **fact 19** only and
the two `no 18/19` cells read `no fact 19 from P2 absence alone`. P1 stays where C310-1 and the stage rules
already put it, and T311-01d asserts the half that could otherwise change silently: under a verified
invocation, a missing P1 record is fact 18 for every registration state.

### Implementation

`infer_facts` previously consulted `handlers[point]` for every absent record, so a verified invocation plus
an absent P2 record could produce `{33a}` or, with `not_registered`, nothing. The stage-established
obligation is now checked first and short-circuits the registration lookup:

```python
if gate_state == "established":
    f.add(absent_name)          # facts 18 / 19 by the applicable stage
    continue
```

Registration evidence is therefore consulted only where the stage leaves the requirement open — verified
non-invocation, or an invocation that could not be established (where C310-1 withholds fact 18 for P1 and
P2 keeps its own registered prerequisites). T310-02 / T310-02b are unchanged and still report `{33a, 33b}`;
T311-SCOPE asserts that explicitly, because a scope rule that reached too far would have silently
re-classified two closed rows.

### Registered synthetic cases

| case | state | facts | failure set | primary fact | reason |
|---|---|---|---|---|---|
| T311-01 | verified invocation, P2 absent, registration `unverifiable` | `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| T311-01b | as above, registration verified `not_registered` | `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| T311-01c | as above, registration never recorded | `{19}` | `{F11}` | 19 | `OBSERVATION_MISSING` |
| T311-01d | verified invocation, P1 absent, registration varied over all four values | `{18}` | `{F11}` | 18 | `OBSERVATION_MISSING` |
| T311-SCOPE | verified **non**-invocation, P2 absent, registration `unverifiable` | `{33a, 33b}` | `{F11}` | 33a | `F11` |

T311-01d and T311-SCOPE are consistency assertions on the scope boundary, not new observation points.
All five rows are preparation-stage synthetic evidence states; **the qualification run count remains 16.**

---

## Non-blocking correction (§10 of the review)

The v3.11 text said "Seven previously closed evidence states changed verdict under it" and then "would have
silently regressed eight closed rows". Both counts describe different objects. The sentence now reads:
"Seven distinct evidence states, represented by eight previously closed test rows, changed verdict under
that implementation … while silently regressing those eight rows."

---

## What this version does not claim

- It does not claim the implementation was ever wrong in the sense of having produced a wrong final verdict
  for T311-01; it produced a different **primary reason** than reading A, and for T311-01b it produced no
  fact where one was required.
- It does not register the current `tools.decide` hash as the frozen identity. The registered value is still
  `e0285eb0…` while the file on disk is `0ee5ef4e…`; that mismatch remains the disclosed freeze-time
  reconciliation of C39-6 and is not repaired by this version.
- It adds no fact, no stage, no observation point, no gate copy, no gate execution, no `query_marker` call,
  no scoring operation and no qualification run.