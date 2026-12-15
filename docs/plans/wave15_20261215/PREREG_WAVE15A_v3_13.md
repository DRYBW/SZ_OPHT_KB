# Wave 1.5-A — Evaluation Harness Qualification: Preregistration v3.13

Date: 2026-12-15
Supersedes: `PREREG_WAVE15A_v3_12.md`
Status: **FREEZE CANDIDATE — normative review complete (`C311-1` CLOSED), identity reconciliation pending.** No gate was copied, modified or executed. No `query_marker` call, scoring operation or qualification run was performed. Preparation-stage synthetic tests and the registered historical artefact checks were performed.
Governing rulings: `astra_step1conflict_review.md`, `astra_prereg_review.md`,
`astra_prereg_v2_review.md`, `astra_prereg_v3_review.md`, `astra_prereg_v32_review.md`,
`astra_prereg_v33_review.md`, `astra_prereg_v34_review.md`, `astra_prereg_v35_review.md`,
`astra_prereg_v36_review.md`, `astra_prereg_v37_review.md`, `astra_prereg_v38_review.md`,
`astra_prereg_v39_review.md`, `astra_prereg_v310_review.md`, `astra_prereg_v311_review.md`, `astra_prereg_v312_review.md`,
`qwen38flash_prereg_v3_review.md`

Change table: `CHANGES_v3_12_to_v3_13.md`.

**Closes:** nothing outstanding. `astra_prereg_v312_review.md` closed **C311-1** and recorded that the
normative design review is **complete**: no new blocking condition, no T312 counterexample, no requirement
to submit another design round. The principle the review states at its end is the one the last two rounds
implemented together:

> **Evidence insufficient to establish a prerequisite must not manufacture an evidence obligation that
> depends on it, and an obligation already established by independent evidence must not be withdrawn
> because a different prerequisite cannot be verified.**

This version is therefore the **freeze-candidate text**: it applies only the three non-blocking errata
(E312-1, E312-2, E312-3) that the review permitted at final-text preparation, plus one correction to the
cross-reference audit's own coverage claim. No fact, stage, observation point, test expectation, detector,
scoring rule or run count changes, so nothing here reopens a closed condition and nothing needs a new
normative review.

**The three permitted errata, applied (`astra_prereg_v312_review.md` §6).**

- **E312-1 — P1's position in the lifecycle.** Two places called P1 a *pre-call* observation point. P1 is
  the observation point taken after `run_path` returns; the three fields recorded before the call are the
  execution-file identity record. The wording now says so, and the C310-1 rule reads "a P1 observation
  record or raw scoring output". The conclusion — P1 does not depend on P2 handler registration — is
  unchanged; its basis is that the two observation points have different applicability rules.
- **E312-2 — the registration field T311-01d varies.** The registered registration field belongs to P2.
  The case now varies **that** field and asserts fact 18 in every case. The decision procedure's
  `handlers[point]` map is generic; for P1 that key is an internal parameter of the synthetic harness with
  no registered counterpart, so a separate assertion pins its inertness instead of implying a registered
  P1 field. The implementation now reads no registration field for P1 in any state, which is what makes
  the statement exact rather than merely documented.
- **E312-3 — the claim T311-01b licenses.** "The verified invocation proves the gate ran and the point was
  reached" claimed more than the design supports: a verified invocation establishes that the P2 record was
  **required**, not that the handler ran or that the point was reached. The sentence now asserts only the
  requirement, which is also the strongest claim fact 19 carries.

**One correction to this version's own audit coverage.** The cross-reference audit's label pattern stopped
at `T310`, so v3.12's `T311` cases were outside the check it reported as CLEAN, and the pattern also could
not match a lettered label such as `T311-SCOPE`. The review accepted the reported result while noting that
limitation (§8.1). The pattern now matches suffixed and lettered labels alike, and four labels that are
property assertions rather than per-run rows (`T38-LAYER`, `T38-VALID`, `T39-NAME`, `T310-SUBORDER`) are
declared explicitly instead of being dropped silently. The audit's CLEAN statement is worth exactly the
scope it declares, so the scope is now declared.

**Preserved without re-discussion:** the four arms, annex A, `ON_P`, P1/P2, the conservative result
classes, 16 runs, the atomic-fact-plus-composition structure, the nine columns, the F-number total
order, the lowest-fact-ID reason order, `F02`-versus-`F08` division of labour, raw-F10 versus
tool-construction-F11, the binary64 equivalence domain, `.v2` canonical schema, the complete canonical
payload comparison, and every decision astra closed in the v3.8 review — the verified-wrong-side F04,
the entry F03/F04 local attribution, the coexistence of a same-side wrong entry with an unobtainable
identity, fact 2a's narrowed scope, fact 2b's F08, the 21a/21b split, `{F12,F08}` primary F12, the
extractor-versus-builder distinction, and the T37-10/T37-11 four-pair argument.

**What v3.11 left open that this version fixes (C311-1).**

(a) **Two registered tables gave two answers for one evidence state.** §6.1.2 Step 0 registers P2
applicability per stage, with `GATE_INVOCATION` and `POST_GATE` both **applicable**. Immediately below it,
the registration-evidence table lets a `not_registered` or unverifiable registration state turn the same
absent record into `NOT_APPLICABLE` or into fact 33a. astra's T311-01 is exactly this state: verified
invocation, P2 absent, registration unverifiable. One conforming reading reports `{19}` with primary reason
`OBSERVATION_MISSING`; the other reports `{33a}` with primary reason `F11`. Same evidence, different primary
reason. T311-01b is the sharper form: a verified `not_registered` against a verified invocation produced no
fact at all, and the run came within reach of `VALID_RUN`.

(b) **The fix is a scope rule, not a new fact.** The registration table now says where it applies: it
governs only the case in which the stage has **not** already established that the observation point was
required. Where a verified invocation has established it, the absent record establishes fact 19 on its own
and the registration evidence cannot withdraw it. No fact number, stage, observation point or run is added.

(c) **The coexistence question is decided, not left open.** astra offered `{19}` and `{19, 33a}` and
recommended the first. This version registers the first, with the rule that makes it derivable: where P2
applicability is independently established by a verified invocation, registration evidence is not
additionally required solely to establish that applicability, so no separate registration-field obligation
(fact 33a) exists for the same point in that state.

(d) **The table's cross-control of fact 18 is removed.** The table previously read "an absent record is
facts 18/19". P1 is the observation point taken after `run_path` returns and has no P2-handler-
registration prerequisite, so the
table now names fact 19 only. With the stage deciding P1 (C310-1 withholds fact 18 in the unverifiable
state; a verified invocation establishes it), the registration field has no effect on P1 in either state —
asserted by T311-01d so the removal cannot silently change an old row.

(e) **Non-blocking.** The v3.11 text said "seven previously closed evidence states" and then "eight closed
rows". Both are true of different objects; the sentence now states which is which.

**What v3.10 got wrong that v3.11 fixed (retained as provenance).**

(a) **Step 0 had no row for a confirmed launch whose invocation cannot be established.** The stage table
requires, for `OBSERVER_PRE_GATE`, that the call has *not yet occurred*, and for `GATE_INVOCATION` that it
*has*. `launch_confirmed ∧ gate_invocation = unverifiable` is expressible in neither. That is not a
cosmetic gap: it leaves two conforming readings — file the run under the pre-gate stage, which asserts
internally that the call did not happen, or treat P1 and the scoring output as required, which adds facts
18 and 25a and changes both the failure set and the primary reason. The rule is now registered explicitly,
and T310-01/T310-01b assert that P1/raw absence contributes nothing in this state while independently
established findings survive.

(b) **P2 applicability was a function of the registration state, and that state had only two values,
neither of them evidenced.** Once applicability depends on whether the handler was registered, the
registration record is itself a claim requiring evidence — and my own change table had said applicability
is read from the record precisely so it would not be inferred. But the table offered only `registered`
and `not_registered`, so a run whose registration evidence was required and unverifiable could be filed
either way. It is now fact **33a**, the two qualities (absent, unverifiable) are kept apart in the report,
and silence is read fail-closed. T310-02/T310-02b assert it, and they run through the convenience wrapper
so the state cannot be collapsed at the entry point again.

**Two defects in the decision procedure that the new cases exposed, disclosed rather than smoothed over.**

(c) **The 33a/33b tie was not deterministic.** The document had registered the sub-order `33a < 33b`, but
the code compared only the fact *number*, which both facts share. The reported primary fact therefore
depended on the order the caller happened to supply facts in, and T310-02 — which requires 33a — would
have passed or failed by luck. The registered sub-order is now implemented and a case asserts it from both
input orders. This is the same failure mode as C39-3: a rule written in one place and not carried to the
code path that consumes it.

(d) **Applicability was being consulted for records that were present.** The first implementation of
C310-2 raised fact 33a whenever the registration state for a point was unrecorded — including runs whose
record was present and complete, where the point evidently existed and no applicability question arises.
Seven distinct evidence states, represented by eight previously closed test rows, changed verdict under
that implementation. Applicability is now consulted only to interpret an **absent** record. I record this
because the first version would have passed a careless test suite looking only at the new cases, while
silently regressing those eight rows.

**What v3.9 got wrong that v3.10 fixed (retained as provenance).**

(a) **The execution-path evidence had three values where four states exist.** Absent evidence, present
but unverifiable evidence, a comparison that was not executed, and a comparison that executed and
disagreed were being collapsed. The first is fact 20, the second is 33a, the third is 33b, the fourth is
fact 2b → F08, and they are mutually exclusive. The self-contradictory phrase `completed comparison that
was never performed`, which v3.9 introduced into fact 2a, is deleted.

(b) **A parse-time decoder rejection was routed to an unparseable-output fact.** A repeated member
violates a registered admissibility rule on bytes that are perfectly present, so it is fact 26 and not
25b; and because rejection is parse-time, no usable object exists, so `I4` is `NOT_APPLICABLE` rather
than skipped, and the same rejection may not also fire 33b — nor fact 27, since no identity set was ever
formed to compare.

(c) **The gate-invocation state was registered where it is consumed, not where it is derived.** v3.9
said which fact the decision procedure produces from the state but never said what evidence establishes
the state. The derivation is now registered: no combination of the three pre-call fields establishes it;
the call returning, or an exception verified to have been raised inside the call, does; and P1 absence
cannot be used against it. `unverifiable` shares the fact and the code with `not_invoked` but may state
only that the invocation could not be established.

(d) **P2 applicability was not a function of anything.** A point whose handler had not been registered
yet never existed for that phase, so its absent record is not applicable and must not fire fact 19. The
registration order is fixed normatively at "immediately after the baseline check returns" so that the
order cannot be chosen afterwards to explain an absence.

(e) **Fact 33b never named the check it was about.** Three places in the text require the name and no
mechanism carried it. The name is now registered as report metadata beside the fact — never a fact
itself — with the invariance that makes it safe to add: names change neither the failure set, nor the
verdict, nor the primary code.

(f) **§11 closed with a present-tense claim that all four registered tool hashes matched.** They did not.
Measured: `tools.decide` registered `e0285eb0…` against a file at `8e3511ea…`. A false match claim is
worse than a reported mismatch, and the sentence is deleted. The mismatch itself is left for freeze-time
reconciliation, because rewriting a frozen manifest to make a measurement look consistent is exactly
what the never-overwrite rule forbids.

**What v3.8 got wrong that v3.9 fixed (retained as provenance).**

(A) **The `FAIL` mapping in §6.1.2 was written from memory and three of its four entries were wrong.**
It said `I1 → fact 33b`, `I2 → fact 12/13`, `I3 → fact 27`, and omitted `I4`. Facts 12/13 are module
identity replacement and same-side set change and have nothing to do with a sort-key collision; fact 27
is a completed multiset comparison that failed and cannot express an illegal identity element type; and
a completed `I1` cannot establish "the check did not complete". The mapping is now **derived** from
`§5.4.1` and stated as a table: the three freeze-stage checks stop the freeze and create no per-run
fact, raw identity-element admissibility is fact 26, and `I4` is fact 27.

(B) **Fact 33b's source column cited a §6.4.2 that did not exist, and its quantifier was wider than any
registered list.** Its predicate ranged over *a required and evaluable Stage I check* while `§5.4.1`
registers four checks, only one of which runs per run. **§6.4.2 is now written**, registering completion
evidence for every applicable verification and stating the point that makes 33b decidable rather than
decorative: *a check consuming recorded fields can have all of its inputs present and equal while the
comparison itself never ran*. Presence of a field is never evidence that a comparison over it ran.

(C) **§7 still carried three impossible intersections.** Two rows added `F05 when fact 15 holds` to a
location *outside both scopes*, and one added `F04 when fact 11 holds` — but fact 15 requires the
location inside an S2 scope and facts 8/11 require it outside both, so for one observation each pair is
identically false. The document had already registered `8/15` and `11/15` as incoherent, so those rows
contradicted its own table. They are deleted, and the same-side wrong-entry row no longer states a
primary inside a contribution table; the worked example now follows the table.

(D) **Fact 15 named the wrong co-firing set.** It said fact 15 coexists with fact 7 or 10 and never with
fact 11, omitting **fact 9** — the state T37-02 itself demonstrates (entry, verified inside its own S2,
not the registered entry path, no frozen source identity → `{F03, F05}`, primary F03). Fact 15 now names
7, 9 and 10, and states that it cannot coexist with **8** or **11** on the same observation.

(E) **The incoherence check was written as a property of the run, not of an observation.** Two different
modules can establish fact 11 and fact 15 in one run with no contradiction; a check keyed on the run's
face-value fact set would refuse that coherent state (astra's T38-01). The four exclusive pairs are now
registered with their **scopes** — same launch attempt, same raw output, same module-location
observation — and the implementation keys them by observation, refusing the pair when it cannot be shown
that the two facts came from different observations.

(F) **The sharpest escape in this version: a run that never called the gate could be `VALID_RUN`.**
Baseline complete and verified, no refusal ground, all applicable checks done, process exits normally —
every predicate evaluates to "no failure", the failure set is empty, and nothing required the gate to
have been invoked at all. T38-07 is that state. `VALID_RUN` now requires
`launch_confirmed ∧ gate_invocation_established ∧ all_applicable_checks_completed ∧
all_required_evidence_verified ∧ F(E)=∅`, and an unexplained failure to reach the gate is fact 33b
naming `GATE_INVOCATION`. A refusal keeps its own ground, so fact 17 still reports `{F05}` alone.

(G) **`GATE_INVOCATION` and `POST_GATE` still asserted the baseline was present.** A baseline write that
failed while the wrapper continued, or lost evidence, fell into no stage row at all (T38-08). Both rows
now record the baseline as *required, with its actual availability and verification state recorded* —
the same treatment `OBSERVER_PRE_GATE` already received.

(H) **A changed runtime execution tool had no registered attribution.** A canonicaliser whose verified
identity differs from its §11 registration, producing identical canonical bytes, satisfied no predicate
and could be reported as `F11` or as nothing. Fact 2a now names the registered execution-tool identities
explicitly: a verified mismatch is **F08** (the run executed an unregistered harness), an unverifiable
identity is 33a, an unperformed comparison is 33b, and a changed `freeze builder` fires nothing because
it is not part of that identity.

(I) **The test suite covered only one of the two layers.** v3.8 asserted
`primary_fact == CHECK_NOT_COMPLETED` on an input that *was already* `facts = {33b}`, which demonstrates
only that the composer selected what it was handed. A separate **evidence → facts** layer (`infer_facts`)
now derives the fact set from an evidence state, so the state v3.7 could not express — every field
present, prerequisites usable, `I4` never executed — is shown to produce 33b without 33b being supplied.

(J) **Three definitions still used the old start-record wording.** §5.2 rule 1 and §9.4's
`TERMINATION_UNKNOWN` both said "a start record with no exit record", and §5.2 rule 2 demanded an
observation record for points whose stage was never reached. Both now require an **established launch**
and assess absence only for points applicable under Step 0. §5.2's append-only log is also required to
distinguish attempt-registered from child-created-confirmed from child-created-absent, because a
timestamped start line cannot support the 21a / 21b / 33b distinction.

(K) **Two bare identifier sets collided.** `§9.4`'s batch-integrity conditions were written `I1`/`I2`,
the same names `§5.4.1` uses for two freeze-stage identity checks. Every reference is now qualified
(`§5.4.1 I2`, `§9.4 Stage I I2`), and §9.4 says which is which in one sentence.

(L) **§5.6 kept the tail of a routing rule that had been withdrawn.** The paragraph still routed "F10
fires and the stderr shows a scoring exception" to a reason code, which is exactly the over-classification
withdrawn two paragraphs earlier. The tail is deleted; the fact and its independently established reasons
are unioned, and no reason code flows from a bare F10.

(M) **§5.1 referred to table rows by number.** "Rows two and three are the wrong-side entries" was wrong
before the last edit and wrong after it. The passage now refers to the rows by their condition, and states
explicitly that the two *outside-both-scopes* rows cannot coexist with fact 15 on one observation.

**Fixed in v3.8, still held here.**

(i) **§5.1 still carried the two conditions C36-1 was supposed to remove.** It required "both hashes
matching" for a wrong-side observation and wrote "F03 only" for a wrong-side entry, while fact 7 already
allowed F05 to coexist. Both are withdrawn; a verified wrong-side location establishes
`OTHER_SIDE_OBSERVED` on its own, and entry precedence resolves F03-versus-F04 only.

(j) **Fact 15's co-firing named an impossible intersection.** It said fact 15 co-fires with fact 10 or 11
for the same observation, but fact 15 requires the location inside an S2 scope and fact 11 requires it
outside both. It now names facts **7, 9 and 10**, and the 11/15 pair is registered as incoherent.

(k) **§7's six-row table said "primary F".** A table of contributions cannot name the primary, and that
column is how an entry verified as the wrong file inside its own S2 came to be reported as F05 alone
while §6.1.2 said `{F03, F05}`. The column is now "failure contributed" and the primary is §6.1.2's.

(l) **The single most important escape: every field present, a required check never run.** §5.4.1
registers I4, fact 27 only fires when the comparison *was performed and failed*, and `VALID_RUN` requires
every applicable predicate to have been evaluated — so a harness defect that skipped I4 left an empty
failure set and could produce `VALID_RUN`. Fact 33 is extended by **33b**, and every check now carries a
recorded completion state (`PASS` / `FAIL` / `NOT_APPLICABLE` / `NOT_EVALUATED`), with the boundary that
a check whose prerequisite evidence is missing is covered by that evidence's own fact, not by 33b.

(m) **Fact 2's "frozen input" was wider than F08's meaning.** A gate original is stored in
`FROZEN_INPUTS.json`, so changing one satisfied both fact 2 (F08) and fact 32 (F01) and reported
`{F08, F01}`, contradicting the registered `{F01}`. Fact 2 is narrowed to §4.3's scoring inputs,
execution configuration and environment, and says explicitly that storage in `FROZEN_INPUTS.json` does
not by itself make an object an F08 object.

(n) **A1 could execute A0's file and pass.** Bytes identical is the *expected* state for A0/A1, so byte
comparison cannot detect a wrong execution path. Fact 2b registers gate execution-path conformance as
F08, independent of byte identity.

(o) **`OBSERVER_PRE_GATE` required a baseline that may never have been written.** Defined as "process
started, gate not yet invoked", with the baseline required only once its collection stage is reached, and
an explicit table for baseline-present-found-S3 (F05) versus baseline-due-but-absent (F11).

(p) **Launch intent was treated as launch.** §5.2 writes the start event before launching, so fact 21
called a failed `fork` "termination unknown". Facts 21a/21b now separate an established launch from an
established launch failure, and the latter makes no termination claim.

(q) **The `{F12, F08}` primary was misreported as F08** in the v3.7 change table and in my covering note.
Under the registered order it is **F12**. Corrected here and in the change table.

**Earlier versions, still true of this one.**

(a) **F05 was defined by two sentences that denied each other.** §7 registered "verified inside an S2
scope, no frozen source identity → F05" and then wrote "a verified location is never F05". The excluded
case was the S2-broader-than-S1 case the document had registered on purpose. §7 now defines F05 by
frozen source identity rather than by whether a location was verified, and the wrong-side rows no longer
require both hashes — otherwise a genuinely established F04 disappeared whenever a hash lookup failed.

(b) **The fact list was called exhaustive while three §7 triggers had no fact.** A registered gate
original changing on disk produced no F01 (gate originals are not S1 members); an A1 copy that applies
the annex A line and an A2 copy that omits it both failed to satisfy the "beyond the one registered
line" wording; and a required field absent with no specific predicate produced `INVALID_RUN` with an
empty failure set and no primary. Facts 32 and 33 close these, and the document now claims
`INVALID_RUN ⇒ F(E) ≠ ∅` instead of claiming exhaustiveness by assertion.

(c) **A refusal was defined as F08.** Because "a pre-launch check refused the launch" was a fact, every
refusal added F08 — so an F12 refusal reported `{F12, F08}` with primary F08, and an F02 refusal
reported `{F02, F08}`, contradicting the document's own `{F02}` state. Refusal is now an independent
input; the ground decides the code.

(d) **`OBSERVER_PRE_GATE` could not be expressed.** The pre-run baseline runs in the measured process,
so "the measured process never started" does not describe it. Four evidence-application stages are now
registered, and this one keeps its exit record.

(e) **Primary reason was undecidable within one F number.** A scoring exception plus an unparseable
output are both F10 with dedicated codes, and v3.6 permitted either as primary. A second registered
order — lowest contributing fact ID — now decides it, without changing the failure set, the verdict, or
which reasons are recorded.

(f) **"`only`" reintroduced the exclusivity the same section had removed**, and
`CANONICALISATION_REJECTED` was still defined as "whenever the payload could not be constructed", which
absorbed the tool-construction defects that facts 30–31 were added to separate.

(g) **§9.3's comparison list did not cover the whole canonical payload.** A pair differing only in
`tissue` was F06 for one implementation and `VALID_MATCH_OBSERVED` for another. Equality of the complete
canonical payload is now the registered relation, and the levels are diagnostic only.

(h) **§11 declared a tool hashed that is not in `FROZEN_INPUTS.json`.** The builder is a preparation
script; the claim was false and the change table simplified a nested diff into "one entry added".

---

## 0. Freeze rule

Approval records the SHA-256 of this document; it then becomes immutable. Any change to arms,
frozen inputs, failure conditions, canonicalisation or acceptance rules is a new version.

Ruling §5.5, verbatim:

> A `NON_REPRODUCIBLE` result is final for the affected qualification batch and cannot be converted
> into a passing result by additional retries. Diagnostic runs are permitted under separate run
> identities and must not be selected or substituted into the original repetitions. Any change to
> qualification conditions requires a new preregistration and an independent qualification batch
> linked to the original failure. All prior runs, failures and evidence must remain available. A
> later passing batch does not erase an earlier non-reproducibility observation.

---

## 1. Question, and what the evidence can support

Can the 153/82 reference gates be made to score a **named** core, and does the instrument load only
the named core and its siblings, with no evidence of mixed loading, wrong target or fallback **at
the registered observation points P1 and P2**?

**Stated limit.** A positive result supports only: *within the registered observation scope, no
evidence of mixed loading, wrong target or fallback was found.* It does **not** support "no
transient mixed loading existed at any instant", and it does **not** support "all implicit fallback
is excluded".

This qualifies the **instrument**, not an equivalence between the cores.

---

## 2. Authorisation boundary

| action | status |
|---|---|
| read the gate originals, compute SHA-256, static diff | performed, permitted |
| static read of output construction, path handling, available fields | performed, permitted (C07, C4) |
| read the actual scoring input to verify identity keys and multiplicities | permitted (ruling §14.3 **of the v3 review**, not of this document) |
| derive the expected identity multiset independently from those inputs (R12) | permitted — preparation only |
| cross-validate that inventory against **approved fields** of an existing artefact (R12) | permitted, bounded (§5.3) |
| test the preparation tools on synthetic records | permitted |
| write this preregistration | permitted |
| write identity-extraction, observation and comparison tools | permitted — preparation only |
| build a rewritten executable copy of a gate | requires approval |
| run a rewritten copy | requires approval |
| modify a formal gate in place | not requested, not approved |
| modify any core or scoring logic | not requested, not approved |
| treat a qualification run as the formal repository baseline | forbidden (§12) |

**Authority of the frozen inventory (R12).** The preregistered text:

> The expected identity multiset must be derivable independently from the registered scoring inputs
> and the preregistered identity definition, without executing either gate, invoking scoring, or
> using prediction outcomes to determine membership.
>
> Existing historical artefacts may provide supplementary verification evidence for fields whose
> independence from scoring has been established. Their provenance, hashes, applicable versions and
> comparison scope must be recorded.
>
> Historical artefacts must not supply missing identities, resolve identity ambiguity, determine
> inclusion, or override the independently derived inventory.
>
**"Without executing either gate" is a statement about execution, not about reading.** §5.6 takes its
truth-mapping literals by exec'ing `GATE153.py:34-117`, which is gate-source-derived but is not gate
execution and is not scoring. The fragment's hash, its line-by-line audit and its permitted construct
types are registered there, and §5.7 states which independence is claimed and which is explicitly not
claimed, so that "independent of execution" is never read as "independent of source".

> An unexplained discrepancy suspends freezing pending investigation. Agreement establishes
> consistency with the historical reference within the verified scope and does not independently
> establish correctness.
>
> Extractor source identity, input identity, deterministic generation evidence and validation
> results form part of the frozen evidence chain.

Consequence, stated plainly because it is easy to violate in practice: **the artefact is never the
answer key.** A discrepancy is filed as *provenance or replication consistency UNRESOLVED*, and
freezing stops. The five candidate causes to investigate are, at minimum: input version, gate
version, artefact completeness, my static reading of field semantics, and the extractor's
implementation. The extractor is not to be edited until it agrees.

---

## 3. Objects under test

| object | root | identity recorded as |
|---|---|---|
| serving core | `/mnt/D/EyeKB/mcp_server` | `__file__`, `__spec__.origin`, `realpath`, file SHA-256 |
| repository core | `/home/ubuntu/EYEKB_REPO/mcp_server` | same |

Both sides define `EYEKB_ROOT = Path(__file__).resolve().parents[1]` at `eyekb_core.py:20`, so
pointing a gate at a root also selects that side's `kb/`.

**Comments are not evidence.** Both copies carry `# /mnt/D/EyeKB` at `eyekb_core.py:20`; on the
repository copy that comment is wrong. Verified by reading both files.

**Configured data versus data actually read.** A resolved `EYEKB_ROOT` and a hash of the marker
files it names establish what the run was *configured* to read. They do not prove those files were
consumed by the scoring path. Both are recorded as *configuration-derived evidence*; no more is
claimed.

**What a `kb/` difference may be said to mean.** A B-versus-A2 difference may be reported as (i) an
observed difference in object composition and (ii) an observed difference in the data the
configuration names, with paths and hashes. It **may not** be attributed to the knowledge base as a
cause: core source and data vary together and no arm separates them.

### 3.1 Runtime mutation boundary (R13)

A gate is not a passive reader of the core. `GATE82.py:90-91` rebinds a core-module attribute at
import time:

```python
_orig = kb._load_marker_dbs
kb._load_marker_dbs = lambda library="all": (PATCHED if (library or "all").lower() == "all" else _orig(library))
```

`GATE153.py:121` and `:170` do the same kind of thing through `load_dbs()` and a second rebinding.
On disk nothing changes, so every file hash in §5.1 still matches — and that is exactly the reason
the following boundary has to be written down rather than assumed:

> **Runtime mutation boundary.** GATE82 contains a gate-defined runtime assignment to a core-module
> attribute (`GATE82.py:90-91`). The registered file-integrity and module-identity checks do not
> establish runtime immutability of module objects, attributes, callables or in-memory state.
> Qualification findings apply to the gate as shipped, including its registered runtime behaviour.
> No claim of unmodified runtime core behaviour is permitted.

Boundary in two directions:

- **File identity is preserved and is checked.** The 21 inventory files keep their paths and hashes;
  F01 and F03 verify exactly that and nothing more.
- **In-memory identity is neither checked nor claimed.** Python keeps module object identity
  independent of file identity, and a rebound attribute leaves no disk trace. This preregistration
  registers **no detector** for runtime attribute writes (R13: not required, and adding one would
  open an unregistered qualification question about what writes are permitted, when, and to what).

Forbidden sentences in the report, in any language:

- `core was unmodified during execution`
- `the original core behaviour was preserved`
- `no runtime modification occurred`
- `the gate exercised the unpatched core`

Reversal condition: if a later question requires proving that a specific original function was the
one called, or that an attribute was not replaced during the run, then P1/P2 plus file hashes are
insufficient evidence and a new preregistration is required. The existing scope cannot be stretched
to cover it.

---

## 4. Arms, annex A, and the copy-fidelity control

Four arms, two gates, two repetitions each: **16 qualifying process runs**. Observer control runs
are registered in advance and never counted among the 16.

| arm | gate file executed | core root passed | state of the annex A line |
|---|---|---|---|
| A0 | original in place, `/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py`, `GATE82.py` | none | shipped form |
| A1 | `dist/gates/<gate>.a1.py`, byte-identical copy | none | **shipped form** — no annex A |
| A2 | `dist/gates/<gate>.a2.py` | serving, explicit | annex A applied |
| B | same file as A2 | repository, explicit | annex A applied |

### 4.1 Annex A — the change, in full

```python
- sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
+ sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
```

At `GATE153.py:13` and `GATE82.py:20`, nothing else. `os` is already imported on both sides
(`GATE153.py:12`, `GATE82.py:17`), verified by reading.

**Annex A is unchanged from v3 and its semantics below are definitional, not a code change.**

| `EYEKB_GATE_CORE_ROOT` | result |
|---|---|
| unset | falls back to the literal `/mnt/D/EyeKB/mcp_server` |
| **empty string** | **forbidden — F08 before the run starts** |
| a path | that path, inserted at `sys.path[0]` |

The empty-string rule exists because `os.environ.get(k, d)` returns `""` for a variable set to
empty, and `sys.path.insert(0, "")` puts the **current working directory** first in the search
path — which would load modules out of cwd and produce exactly the mixed loading this
qualification is meant to exclude. A0 and A1 do not read the variable at all; A2 and B set it to a
non-empty absolute path.

### 4.2 What A1 measures, and the static evidence that it can measure it (R01, C4)

A1 executes the shipped line, which contains no `os.environ.get`. **Nothing in this
preregistration measures annex A's fallback default**, and no backward-compatibility claim is made.
A1 measures one thing:

> Under the registered conditions, does an in-place original and a byte-identical copy of it,
> placed in a different directory, both pointed at the serving target, produce the same registered
> output?

**A1's validity depends on the copies being path-insensitive, and that was checked statically.**
`grep` over both gates for `__file__`, `os.path.dirname`, `abspath`, `chdir`, `os.getcwd`,
`subprocess`, `multiprocessing` and `Path(` returns **zero hits in either file**. How each gate
locates its data:

| gate | input | output |
|---|---|---|
| GATE153 | `NPZ = ARGS[0]`, then `glob(os.path.join(NPZ, "part_*.npz"))` — command-line argument | `--json <path>` |
| GATE82 | `CACHE = "/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache"` (`GATE82.py:24`), then `os.path.join(CACHE, tag + ".tsv")` — absolute constant | `--json <path>` |

Neither gate derives any path from its own location, and neither spawns a process. Relocating the
file therefore cannot change what is read or written. **A0 versus A1 is a copy-fidelity test with
no path confound**, and this static record is what makes it one.

If a later reading of either gate contradicts this, F06's interpretation is void and the batch
stops.

### 4.3 Per-arm environment matrix (C5)

Every row is recorded per run; a blank is a run defect.

| item | A0 | A1 | A2 | B |
|---|---|---|---|---|
| `EYEKB_GATE_CORE_ROOT` | unset | unset | `/mnt/D/EyeKB/mcp_server` | `/home/ubuntu/EYEKB_REPO/mcp_server` |
| `EYEKB_GATE_CORE_ROOT` empty | forbidden (F08) | forbidden | forbidden | forbidden |
| every `EYEKB_*` functional switch | unset | unset | unset | unset |
| other `EYEKB_*` in environ | cleared | cleared | cleared | cleared |
| `PYTHONPATH` | cleared, and its prior value recorded | same | same | same |
| `PYTHONHOME` | cleared, prior recorded | same | same | same |
| `PYTHONHASHSEED` | set to `0`, recorded | same | same | same |
| `PYTHONSTARTUP`, `PYTHONNOUSERSITE` | `PYTHONSTARTUP` cleared; `PYTHONNOUSERSITE=1` | same | same | same |
| `sitecustomize` / `usercustomize` | recorded: `python -S` **not** used, so `site` is active; the resolved `sitecustomize`/`usercustomize` paths are recorded and must be outside both `mcp_server` directories | same | same | same |
| `sys.path` | full list recorded at four moments only — controller pre-launch, observer immediately before `run_path`, P1, P2 (§6.4.1). **Not** a trajectory of the annex A insertion: that is not observable here, and A0/A1 do not apply annex A at all | same | same | same |
| cwd | `docs/plans/wave15_20261215/`, identical for all arms, and verified to contain none of `eyekb_core.py`, `eyekb_states.py`, `eyekb_tree_matrix.py`, `tree_matrix_helper.py` | same | same | same |
| interpreter, resolved exec path | recorded | recorded | recorded | recorded |

**Input write protection.** Before and after every run, SHA-256 is taken of: every `part_*.npz`
under the NPZ directory, every `probe_cache/*.tsv`, `markers_v4.1_clean.json`, the crosswalk file,
and the literature-db pointer. Any change = F08. If any of these is a SQLite file, the presence and
hash of its `-wal` and `-shm` sidecars are recorded too.

**Applicable domain: `ON_P` only.** The archived generator defines four configurations
(`build_migration_baseline.py:44-51`): `ON_P` (no switches), `ON_A` (`EYEKB_STATE_GUARD=0`),
`OFF_P` (`EYEKB_ACT_OPTIC=0`), `OFF_A` (both). `P`/`A` is the state guard, `ON`/`OFF` the optic
switch. The repository core does not implement `EYEKB_ACT_OPTIC`, so `OFF_P`/`OFF_A` are not
representable on the B side — a domain boundary, not a failure. **Evidence here is void outside
`ON_P`.**

---

## 5. Frozen inputs

### 5.1 `FROZEN_INPUTS.json` — written and hashed before the first qualifying run

| item | frozen as |
|---|---|
| gate originals (serving pair + archived generator pair) | full SHA-256 |
| annex A text | the exact two lines |
| expected copy identities | the SHA-256 each of `dist/gates/*.a1.py`, `*.a2.py` must have |
| core sources | full SHA-256 of both `eyekb_core.py` |
| scoring input | absolute path, SHA-256, item count per gate |
| expected test-item identity **multiset** | full `(study, ct)` multiset for GATE153 and `(probe, cluster)` multiset for GATE82, with multiplicities, extracted at freeze time and hashed |
| interpreter, dependency versions | `sys.version`, `sys.executable`, resolved path; `numpy`, `pandas`, `yaml` versions |
| cwd, environment | the §4.3 matrix as executed |
| randomness | static finding: `grep` finds `random` and `np.random` **zero times** in either gate. Registered strategy: no seed set, none needed; if non-reproducibility appears, F09 rules apply without reinterpretation |
| canonicalisation | §9.1, including the schema strings `g153.v2` and `g82.v2` |
| repetitions | 2 per arm, separate processes |
| protection list | §6 |
| shared dependency allowlist | stdlib, `numpy`, `pandas`, `yaml` |
| output root | `docs/plans/wave15_20261215/out/<qualification_id>/` |
| tool identities | SHA-256 of observer, extractor, canonicaliser and decide sources |

**Protected scope — three separate sets, defined separately (R10a).**

The protected set is **not** "whatever a run happens to import"; that cannot be frozen in advance.
But it is also **not one set**. v3.2 conflated three different things under one heading, and the
conflation produced a failure mode that would have rejected every run before it started: the
repository inventory contains `__init__.py` and `__main__.py`, so treating inventory basenames as
globally forbidden module names would flag `sys.modules["__main__"]` — which every Python process
has, and which `runpy.run_path(..., run_name="__main__")` then *replaces with the gate itself*.
The pre-run baseline would refuse, and all 16 runs would be F05 for a reason having nothing to do
with core loading. The three sets are therefore registered as three sets:

| set | definition | used by |
|---|---|---|
| **S1 — on-disk protected inventory** | every Python source file present within the two registered `mcp_server` directory scopes at freeze time, with relative path, resolved path, SHA-256 and side | F01 (disk integrity) |
| **S2 — runtime path protection scope** | a module whose resolved path lies under either `mcp_server` directory, whatever its name | source and identity observation (§6) |
| **S3 — name-shadowing check set** | a short, explicitly enumerated list of names with target-import semantics, registered below | F04, pre-run baseline (§6.2) |

S1 is the full 21 files:

| side | files |
|---|---|
| serving (10) | `calllog`, `eyekb_core`, `eyekb_states`, `eyekb_tree_matrix`, `rewrite_cn`, `server`, `softflags`, `species_route`, `tree_matrix_helper`, `verify_db_path_guard` |
| repository (11) | `__init__`, `__main__`, `calllog`, `corpus_stats`, `eyekb_core`, `eyekb_states`, `ontology_layer`, `rewrite_cn`, `server`, `softflags`, `species_route` |

Seven names exist on both sides, three are serving-only, four repository-only. **Every file's
SHA-256 is frozen.** Freeze does not need to know which of them will be imported:

> It freezes every Python source file present within the registered directory scope at freeze time,
> independently of whether that file will be imported.

(That is the whole claim. It does **not** claim that all code Python could execute comes from these
21 files — `.pyc` caches, site-packages, extension modules and anything outside the two directory
scopes are outside its reach, and F01 says nothing about them.)

S3 is registered by name, and it is deliberately short — four names, not 21 and not 11:

```
eyekb_core, eyekb_states, eyekb_tree_matrix, tree_matrix_helper
```

`__init__` and `__main__` are **excluded from S3 by construction**: they are file-organisation
conventions, not globally unique import identities. They remain in S1 and are covered by disk
integrity and by S2 path checks like any other file. `server`, `calllog`, `softflags`,
`species_route`, `rewrite_cn` are also excluded from S3 — they are common enough to collide with
unrelated dependencies, and no arm of this qualification depends on their import identity. This
asymmetry is the point: S1 and S2 protect the files, S3 protects only the names whose import
identity actually matters here.

Runtime rules over S1/S2/S3:

| case | handling |
|---|---|
| resolves to a frozen S1 file, hash matches, **and** lies on the arm's permitted side, **and** no other identity rule is violated | normal |
| resolves to a frozen S1 file, hash differs | **F01** — modified on disk |
| a file of the registered S1 type and directory depth is absent from the frozen member set, discovered by directory-member comparison (§5.5) | **F01** — un-frozen protected source appeared |
| file identity cannot be obtained at all, or a verified S2 location has no corresponding frozen source identity (the two states facts 14 and 15 register) | **F05** |
| resolves to the wrong side, **and the module is not that arm's entry module** | **F04** — `OTHER_SIDE_OBSERVED`. Hash availability is **not** a precondition: a verified wrong-side location establishes `OTHER_SIDE_OBSERVED` on its own. Any independently established F05 remains counted |
| resolves to the wrong side, and the module **is** that arm's entry module | **F03** — `OTHER_SIDE_OBSERVED` is still recorded, as a label with `counted_as_f04 = false`, not as a second F code. **Any independently established F05 remains counted**: entry precedence resolves F03-versus-F04 over the same object and nothing else |
| resolves outside both S2 scopes but the name is in S3, **and the module is not that arm's entry module** | **F04** — `NAME_SHADOWING` |
| resolves outside both S2 scopes, the name is in S3, **and the module is that arm's entry module** | **F03** — entry precedence, §7. `NAME_SHADOWING` recorded as a label, `counted_as_f04 = false` |

The two rows whose relation reads **"on the frozen wrong side"** are the wrong-side entries. They must
be read together with §6.1.2 facts 7, 9, 10 and 15: the frozen wrong side is itself an S2 scope, so for
**one and the same observation** a verified wrong-side location and the absence of a corresponding
frozen source identity can both hold, and then the failure set is `{F03, F05}` for an entry module and
`{F04, F05}` for a non-entry module. By contrast, the two rows reading **"outside both protected
scopes"** cannot coexist with fact 15 on the same observation, because fact 15 requires the location to
be inside an S2 scope; §7 therefore no longer registers that intersection. v3.7 required "both hashes
matching" here and wrote "F03 only"; both contradicted fact 7 and both are withdrawn.

The first row is the one v3.2 got wrong: *resolves to a frozen file with a matching hash* is
necessary but not sufficient. A B-arm run that loaded a legitimate serving-side file would have
satisfied v3.2's wording while being exactly the mixed loading this qualification exists to detect.
Conjunction of all four conditions is now required before `normal` may be written.

Runtime-actual identity is stored separately and never merges back into the freeze.

**Identity multiplicity.** Multisets, not sets: a set would let `(A,A,B)` and `(A,B,B)` compare
equal.

### 5.2 `MANIFEST_<arm>_<gate>_r<k>.json` — one per run, written when that run ends

References `FROZEN_INPUTS.json` by SHA-256, then records `qualification_id`, `run_id`, arm, gate,
repetition index, the §6 identity record, output hashes, the pre/post input hashes of §4.3, and the
**per-run verdict** (§9.4). No manifest may be created covering all runs after the fact.

**A dead process cannot be its own auditor (R11a).** v3.2 said the manifest is "written when that
run ends" and separately registered `os._exit()`, crash and SIGKILL as termination modes. Those two
statements are incompatible: in all three modes the measured process may never reach its own write.
The writing responsibility therefore moves to the controller, which runs outside the measured
process:

| responsibility | holder |
|---|---|
| record that run *r* **started**, with its `run_id`, arm, gate, repetition and start time | controller, **before** launching the measured process |
| write the measured process's exit status and termination mode | controller, **after** the process ends, in every termination mode including SIGKILL |
| write the observation record, canonical payload and output hashes | the observer inside the run, when it can |
| decide whether a missing observation record existed | controller, by comparing its own start/exit record against the artefacts present on disk |

Rules that follow, and that bind the controller. The verdicts these rules produce are read off the
single normative decision procedure in §6.1.2, which governs if this list and that section ever disagree:

1. An **established measured-process launch** requires a verifiable exit record. Its absence establishes
   fact 21a, registered as `TERMINATION_UNKNOWN`, not as a completed run. It is `INVALID_RUN` under
   `§9.4 Stage I I2` (the batch-integrity condition, distinct from the `§5.4.1 I2` sort-key check), and
   the batch is `INCOMPLETE`. **A registered launch attempt alone does not establish this requirement.**
   An attempt whose outcome cannot be verified is fact 33b naming launch verification; an attempt
   established not to have created a child is fact 21b. Neither makes a termination claim.
2. A **required** observation record being absent is registered as `OBSERVATION_MISSING`, naming which
   registered point is missing (P1, P2 or both). Absence is assessed **only for observation points that
   are applicable under §6.1.2 Step 0**: a point whose stage was never reached is `not applicable`
   (§6.1.1), not missing, and never produces this reason.
3. **`OBSERVATION_MISSING` is F11** — it is a data-availability failure, not an inference about
   core loading, and it must never be written as evidence of anything about which core was loaded.
4. A missing observation record **may not be reconstructed**. Writing a manifest that asserts an
   observation point was reached, when no artefact from that point exists, is fabrication. The
   correct record is absence plus its cause, and **the cause may be `unknown`** (C35-5). A format
   that requires a cause to be named would force the controller to invent one, which is the same
   fabrication in a smaller field.
5. **Sealing is a separate event from recording the exit (R11a, problem 4).** v3.3 wrote that the
   controller "may not edit a manifest after its run's exit record is written", which fuses two
   different moments and would forbid the controller from doing the check it exists to do. The
   sequence is now fixed, in this order:

   | step | owner | artefact |
   |---|---|---|
   | 1 | controller | launch-outcome and exit events appended to an append-only JSONL, one line per event. The launch record must distinguish **attempt registered**, **child creation confirmed**, and **child creation established not to have occurred**, and must separately record whether the launch outcome could be verified at all. A start line that carries only a timestamp cannot support the distinction §6.1.2 draws between facts 21a, 21b and 33b, and §5.2 therefore requires the finer record |
   | 2 | controller | inspects which evidence for that run actually exists and is verifiable |
   | 3 | controller | generates the final manifest **once** and seals it, recording the evidence found at step 2 |
   | 4 | controller | after sealing, the manifest is immutable; any correction is a **new** record that references the sealed manifest's hash and states what it corrects |

   The exit event is written at the process's end; the manifest is sealed after step 2. A manifest
   sealed before the evidence check would have to be edited afterwards, and a manifest sealed after
   the fact covering runs it did not observe is forbidden by the rule above.

### 5.3 Per-item output is available; per-item score is not (C07 scope)

| gate | payload fields | per-item fields in `rows` |
|---|---|---|
| `GATE153.py:339-349` | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| `GATE82.py:135-138` | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

Per-item *output* exists, so item-level comparison is implementable and a frozen multiset can serve
as F10's completeness reference. Per-item *output* is **not** per-item *score*: the two gates'
`top3` second elements are not the same kind of quantity. The comparison level is therefore named
**per-item supporting evidence** (§9.3 level 4). No cross-gate normalisation is introduced.

#### 5.4 Raw schema is closed at the raw level; canonical is a construction (R09a)

v3.2 wrote "a key that appears in neither the schema nor the excluded list is F10" without saying
*which* object's schema. Raw JSON and canonical payload are not the same schema — raw rows carry
`study` and `ct`, canonical rows carry `identity`; raw top level carries `total`/`correct`/`acc`,
canonical carries `agg`; and `schema` exists only in canonical, because the canonicaliser writes it.
Checking raw against the canonical schema would flag legitimate fields; checking only after
construction would miss raw fields the construction silently dropped.

F10 is therefore defined on the **raw** object, against the closed raw whitelist below.

**This subsection defines the raw whitelist and nothing else. The raw-to-canonical construction
is defined in exactly one place, §9.1, and is not restated here.** A second hand-written table of
the same construction is not a convenience: it is a second definition, and two definitions drift.
R09b was opened because v3.3 §5.4 carried one, and it disagreed with §9.1 in four places that
change the canonical bytes:

| v3.3 §5.4 said | §9.1 and the artefacts say | effect if a run followed §5.4 |
|---|---|---|
| `agg` for 153 = `{total, correct, acc, topn, twin}` | `topn`/`twin` are excluded; `by_src`/`by_study` are inside `agg` | changing only `by_study` would not move the hash → **astra FC1 violated**; changing `topn` would move it → **FC2 violated** |
| `agg` for 82 = `{mode, collapse, sets, total, n, acc}` with `mode`/`collapse` nowhere else | identical membership, but §9.1 v3.3 placed `mode`/`collapse` at the top level of the payload | two legal layouts for one input → **FC3 violated** |
| per-row `identity` + `evidence` as **named** dicts | rows are **positional** arrays, identity first | same input, two byte sequences → **FC3 violated** |
| `top3[1]` through `repr(float)` | `top3[1]` is **`int` on both gates** (measured: 396/396 and 242/242 occurrences) | int `10` would encode as `"10.0"` → **FC5 violated** |

The table is withdrawn in full and is not replaced by a corrected copy. The raw whitelist is kept
because it is genuinely raw-level information that §9.1 does not contain:

| gate | level | raw whitelist (closed) |
|---|---|---|
| 153 | top | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` |
| 153 | row | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| 82 | top | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` |
| 82 | row | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

Rules, all checkable on the raw file before canonicalisation:

1. A raw top-level or row-level key **not** in its whitelist is **F10**. This is a raw-level check
   and does not consult the canonical schema.
2. A whitelisted key that is **missing** from the raw object is **F10**.
3. `schema` is never read from raw and never compared across gates.
4. If the construction produces a canonical field that §9.1 does not list, that is a construction
   defect and the run is **F11**, not F10. No canonical-level field is checked in this subsection.
5. It must not be possible for an unregistered raw field to disappear through the excluded list.
   This is not left to prose: the canonicaliser asserts at import time that
   `aggregates ∪ {rows} ∪ excluded == whitelist`, with `excluded ⊆ whitelist` and
   `aggregates ∩ excluded = ∅`. If those identities fail, the tool refuses to load rather than
   run with a gap. A field outside the whitelist is therefore always F10 and can never be
   silently dropped — astra FC4.

#### 5.4.1 Identity multiplicity, sort-key uniqueness, element types, and run-time multiset (R09b)

Four checks were previously written as three, and the first of them was wrongly described as
"the multiset check of §5.1, restated at the item level". **That sentence is withdrawn. Multiset
equality does not imply uniqueness of identity:**

```text
expected = {A: 2, B: 1}
observed = {A: 2, B: 1}
```

The multisets are equal and no identity is unique. The four checks are registered separately, with
the stage each one runs at:

| # | check | stage | failure |
|---|---|---|---|
| I1 | every expected identity has multiplicity exactly 1 | freeze | stop the freeze (§14 item 3) |
| I2 | derived sort key is unique across distinct identities | freeze | stop the freeze |
| I3 | identity element types are in the registered set, with no coercion | freeze | stop the freeze |
| I4 | the observed identity multiset equals the frozen expected multiset | per run | F10 |

**I3 — the registered type rule, which v3.3 referred to but never gave.** An identity element must
already be a JSON string in the raw object. `str()` is **not** applied to identity values. This is
the rule that stops `None` from becoming the string `"None"` and passing as a plausible identity:
`None`, numbers, booleans, lists and empty strings are each **F10**, not coerced. The measured raw
data contains 153/153 and 82/82 string identity elements and no empty ones, so the rule is
satisfied by construction on the current inputs and is a guard, not a repair.

**I1 and I2 are different checks and the implementation keeps them different.** The sort key is
`"|".join(identity)` and it is **derived, not stored**: the payload stores the identity as a list.
Storing the joined string would make I1 and I2 the same set lookup, and it would also make a
legitimate identity that contains `|` indistinguishable from a genuine duplicate:

| identity | sort key |
|---|---|
| `("A\|B", "C")` | `A\|B\|C` |
| `("A", "B\|C")` | `A\|B\|C` |

Under the v3.3 code these two distinct rows were reported as `duplicate identity 'A|B|C'` — a
wrong diagnosis, since the fix for a duplicate is to look for a repeated item, while the fix for a
collision is to change the separator or the sort-key construction. The v3.4 implementation runs I1
first and only then I2, so a collision is reported as a **sort-key collision** naming both
identities, and a duplicate is reported as a **duplicate identity**. Reversing that order would
relabel every genuine duplicate as a collision.

The sort algorithm is not changed. Collision is a stop condition, not something to break by
inventing an index — that is the `occurrence_index` error, and it is not being reintroduced in
another form. The current raw data has no `|` inside any identity, so the collision path is latent
on these inputs; it is tested on synthetic input because a latent path that is never exercised is
not a control.

---

### 5.5 Directory-member comparison, and which file types it covers (R10b)

F01 has two kinds of work and v3.2 registered only one of them. Re-hashing the 21 inventory files
proves the state of those 21; it says nothing about a 22nd file that appeared after freeze.

| mechanism | what it detects | covers |
|---|---|---|
| re-hash each S1 entry at P1 and P2 vs its frozen hash | in-place edit of a registered file, including a same-side sibling whose path and name are unchanged | 21 registered files |
| compare the **directory member set** of each registered scope at P1 and P2 against the frozen member set | a file added after freeze, a registered file deleted, a file renamed | every file of the registered type in both scopes |
| resolve each observed protected module and compare against S2/S1 | a module imported from an unexpected place | whatever actually gets imported |

The member comparison is over **Python source files only**, matching S1's type scope: `*.py` directly
inside each registered directory. The following are **not** F01, and must not be reported as
inventory modification:

- `__pycache__/` and `*.pyc` — normal interpreter output, and their appearance is expected
- editor and OS artefacts: `*.swp`, `*~`, `.DS_Store`, lock files
- files of other types: `*.json`, `*.md`, `*.txt`, `*.so`, data files

**S2 is wider than S1, and v3.3 left the classification open (R10b, remaining problem 1).** S1 is
21 registered `*.py` files directly inside two directories. S2 is *whatever actually gets imported
from those directories*, which can be a subdirectory module, a `*.so`, or a file that is not in S1
at all. v3.3 said both "the member comparison covers `*.py` directly inside each registered
directory" and "F01 if it resolves inside a registered scope but is not in S1", and for a module
observed inside a protected directory with no S1 source identity those two give different answers.
The five cases are closed here, and this table is the only rule:

| case | verdict |
|---|---|
| a `*.py` file of the registered type, at the registered directory level, that is **not** in S1 (added after freeze) | **F01** |
| a registered S1 file **deleted**, **renamed**, or whose **hash changed** | **F01** |
| a file of a **non-S1 type** (`.pyc`, `.so`, `.json`, …) merely present in a registered directory | **does not trigger F01** |
| an actually observed module whose resolved location **cannot be verified at all** | **F05**, and **no statement about location is made** |
| an actually observed module whose location **is verified to lie inside an S2 scope**, but for which no frozen source identity can be obtained | **F05**, recording the observed path |

The fourth and fifth rows are separated deliberately (C35-2). `verify_location = false` and
`verify_location = true, inside S2, identity unobtainable` are different observations: the first
supports no location claim at all, the second supports "the file was here, but I could not tie it to
a frozen identity". v3.5 collapsed both into "identity unavailable", which is what let the F05 row
and the F03 row of §7 describe the same state.

What the F05 rows are *not*: they are not a route to F01 for a `.so`. **Within the domains the two
F05 rows register** — a location that cannot be verified at all, or a verified location inside an S2
scope with no frozen identity — identity failure is F05, because F01 is an inventory-integrity
statement about the 21 registered source files and their directory members, and a `.so` was never an
inventory member. That domain restriction was missing in v3.5, where "regardless of the path's
location" let an outside-both-scopes observation re-enter F05 through this sentence after §7 had
already assigned it F03 or F04; §7's table now governs those cases.

The two F05 rows are the conservative failures, and they are deliberately conservative: a run can be
refused even though it would have scored normally. That is consistent with the rest of this design.
Where a row above holds **and** another already-defined identity failure also holds, both are
recorded — the table does not suppress a second failure. **This does not widen F01's file-type
scope**: a non-S1 type never becomes F01 by appearing.

**How a member-set difference must be reported.** This is the one failure whose cause is
deliberately *not* narrowed by this design:

> A protected source inventory integrity failure was observed.

is permitted. This is not:

> The changed file affected scoring.

The second sentence needs causal evidence the design does not collect. A change to a file no run
ever imported still invalidates the run, by explicit choice, and the report must say so rather than
imply the change mattered.

### 5.6 The extractor, and four claims withdrawn (R12)

The expected identity multiset is produced by `tools/extract.py`, whose source SHA-256 is frozen in
`FROZEN_INPUTS.json` and whose validation record is `frozen/EXTRACTOR_VALIDATION.json`, referenced
by hash from `FROZEN_INPUTS.json`. It never imports a core and never calls `query_marker`; it exits
non-zero if a protected module is already in `sys.modules`. Its truth-mapping literals are taken by
`exec`-ing `GATE153.py:34-117` in a namespace with no `open`, after asserting that range contains no
`query_marker`, no `_load_marker_dbs` and no `open(` — transcription drift is a real failure mode
and a hash over the source is a better contract than retyping 80 lines.

**The freeze-stage identity checks are in the tool, not only in this document (R09b).**
`guard_identity_unique()` runs on the expected set immediately before the frozen file is written,
and enforces I1 (multiplicity 1), I2 (sort-key uniqueness) and I3 (non-empty JSON string identity
elements, no coercion). It exits non-zero and writes nothing on failure, so a defect cannot reach a
frozen file and be discovered later. v3.3 registered these checks in prose while the extractor
contained none of them: the current frozen files happen to be unique (153/153 and 82/82), which is
the absence of the defect, not evidence of the check. It now holds by construction.

**Historical provenance is asserted at the strength the evidence supports (R12).** I wrote in the
v3.3 change table that because both gates are byte-identical between `panel_ops` and
`FROZEN_ARCHIVE`, "the gate that produced each historical artefact is the gate in the archive". That
does not follow, and the sentence is withdrawn. The registered statement replaces it verbatim:

> The currently inspected gate files are byte-identical across the two locations. The historical
> artefacts agree with the independently derived inventory within the registered comparison scope.
> Historical execution-source identity has not been independently established.

Three propositions are registered separately, because "reproducible" and "attributable" are not the
same claim and merging them is how one silently becomes the other (R12):

| proposition | required evidence | what it supports | status here |
|---|---|---|---|
| **independent extraction** — the expected inventory can be rebuilt without running a gate | registered inputs, extraction rules, extractor identity and validation record | the frozen expected set is reproducible from stated rules | **established** for the registered field scope (§5.6, `EXTRACTOR_VALIDATION.json`) |
| **historical consistency** — the historical artefacts agree with that inventory | a bounded comparison over approved fields | agreement within the compared fields only | **established** in scope: 153/153, 82/82 |
| **historical provenance** — the historical artefacts are attributable to the program and inputs that produced them | a verifiable link between historical input, generating program, version and artefact | the comparisons may be attributed to those conditions | **not established** — no historical execution record, no manifest from that run, no source hash recorded by the then-generator |

Current file hashes, current inputs matching historical results, and the present ability to rebuild the
same identity set are each insufficient for the third proposition. The first two holding while the
third is unknown is the normal case, not a defect.

Nothing is re-run to close this, and no historical comparison is discarded. The three-part split is
recorded in `frozen/EXTRACTOR_VALIDATION.json` as a field stating the strength of the link between
the historical artefacts and the current source, so that a later reader cannot upgrade consistency
into provenance by quoting the file without reading it.

**The `exec`'d fragment is registered by hash and by permitted construct (R12).** §2 authorises
independent inventory extraction that does not execute the gate; §5.6 exec's a slice of
`GATE153.py`. "It contains no `query_marker`, no `_load_marker_dbs` and no `open(`" is a negative
test and does not by itself show the slice is only mapping construction, so the slice is now
registered positively:

| item | value |
|---|---|
| range | `GATE153.py:34-117`, 84 lines |
| SHA-256 of the exec'd text | `9e361493e01290067aea6fd22f844cbc652c16047f120b5442004a0f09c21765` |
| audit method | line-by-line inspection of all 84 lines, not keyword absence |
| permitted constructs, exhaustively | dict / list / set / str literals; comments; two local `def`s (`t2g`, `k2g`) that only write into the dicts in the same namespace; `for` loops over literal sequences; dict item assignment; `dict.setdefault`; one conditional on `ARGS` selecting `T2G_M` over `T2G_O` |
| explicit non-content | no `import`, no `open`, no attribute access reaching any module, no call to `query_marker` or `_load_marker_dbs`, no scoring, no knowledge-base access |
| conclusion | the slice is a deterministic mapping construction, so exec'ing it is **preparation-stage execution of the registered mapping-construction fragment**, not gate execution |

The hash is not a convenience: if the range drifts, the exec'd text's SHA-256 changes and the
registered value no longer matches, so a drifted slice is detectable rather than silently different.
The one conditional in the slice is not a loophole — `ARGS` is supplied as `[]` and the resulting
`twin_applied = false` is recorded in every frozen file's `truth_block`, so which branch was taken is
visible in the artefact.

**Withdrawn 1 — "every inclusion decision precedes the single `query_marker` call".** It does not.
GATE153 calls `query_marker` at `:283` and tests `ct in T2G` at `:292-294`, so the later test
follows the call. My table of line numbers refuted my own sentence. What survives is narrower and
has to be argued rather than asserted: the `T2G` test reads only `ct` (from the key) and `T2G`
(source literals), never `rank` or `pred`, so it is **data-independent** of the score. Source order
does not establish that, and the claim is withdrawn.

**Withdrawn 2 — `src` as a row-level field of GATE153.** There is no `src` in the emitted rows.
The gate's internal record carries `src` (`:296`); its `rows` construction (`:345-347`) does not.
Cross-validation therefore compares `study, ct, n, want, tissue` for GATE153 — five fields, not six.
I found this by reading the artefact's actual keys, which is the right way round: the artefact was
authoritative about field presence and my prose was not.

**Withdrawn 3 — "a mismatch means the extractor has a bug".** A mismatch means *provenance or
replication consistency is unresolved*, and it suspends freezing. The artefact is not an answer key
and the extractor is not tuned until it agrees. Candidate causes to investigate, at minimum: input
version drift, gate version drift, artefact incompleteness, a wrong static reading of field
semantics, and the extractor's own implementation. Agreement, conversely, is consistency within the
compared scope and is not correctness — a stable repetition of the same error hashes identically.

One control dependency survives all of this and is registered rather than papered over: **if a
`query_marker` call raises, that item never reaches the `ct in T2G` test and never appears in the
gate's rows.** A scoring exception can prevent subsequent eligibility evaluation or output production. The
exception establishes fact 28 and contributes `SCORING_EXCEPTION`; a difference between the observed
and frozen identity multisets is reported only when the registered comparison was performed and
established it. Other independently established failures and reasons remain recorded, and the two
reasons are **unioned** rather than selected between (§9.4). No routing from a bare F10 to a reason
code is registered here: F10 covers at least five distinct facts, and the reason comes from whichever
fact fired, never from the code alone.

**Withdrawn 4 — "F10 firing without such an exception stands as a completeness failure" (C35-6).**
That sentence was the v3.4 over-classification reintroduced in the same document that fixed it. F10
covers at least five distinct facts — absent or unparseable output, a value outside its declared
domain, a genuine item-set difference, a shortfall with no exception, and an abnormal termination
after complete records — and only one of them is a completeness finding. F10 by itself therefore
establishes **no** reason code and **no** claim about the item set; the reason codes are assigned by
the fact table in §6.1.2, and `ITEM_SET_MISMATCH` requires that the multiset comparison was actually
performed and failed.

### 5.7 Cross-validation scope, registered per gate and per field (R12)

The available fields of §5.3 are not the approved comparison fields. They are registered separately
here, for both gates, because a single list for GATE153 leaves GATE82's scope implicit.

**GATE153** — historical artefact `/mnt/D/EyeKB/plans/panel_ops_20261203/REGRESSION_BASELINE_153.json`,
SHA-256 `c0ac6a2b9d5bd9b6682b29a528c146c7b6d25980715a837f1d6eff2e9b494e73`, 153 items.

| field | role | basis for independence from the prediction outcome |
|---|---|---|
| `study` | identity element | provenance label carried from the NPZ input, not computed from a similarity |
| `ct` | identity element | cell-type key of the input matrix |
| `n` | compared | cell count of the group, from the input matrix |
| `want` | compared | looked up in `T2G`, which is built from source literals keyed by `ct`; reads no `rank`/`pred` |
| `tissue` | compared | carried from the input metadata |

Withheld: `pred`, `ok`, `top3` — not established to be independent of the prediction outcome.
(`genes` is not withheld here because GATE153 does not emit that field at all; §5.3 registers its
row fields and `genes` is not among them. C35-6, R12 text sync.)

**GATE82** — historical artefact `/mnt/D/EyeKB/plans/optic_v12_ab_20261214/out/g82_BASE_ON_P.json`,
SHA-256 `231e6500a6bf6487f134650679f3618b2b57892637c149982a7dafffb2336cd9`, 82 items.

| field | role | basis for independence from the prediction outcome |
|---|---|---|
| `probe` | identity element | set/tag name of the probe table |
| `cluster` | identity element | cluster id within the probe |
| `n` | compared | cell count of the cluster |
| `purity` | compared | computed from the probe table's own columns before any mapping is scored |
| `truth` | compared | the probe table's curated label column |
| `tg` | compared | target group, mapped from `truth` by source literals |
| `tissue` | compared | carried from the probe table |

Withheld: `pred`, `ok`, `top3`, `genes` — same reason.

For both gates: a mismatch **suspends the freeze** and leaves the status unresolved; the historical
artefact is never an answer key and the extractor is never tuned until it agrees. Provenance status for
both artefacts is **not established** (§5.6, third proposition) and is recorded in
`frozen/EXTRACTOR_VALIDATION.json`, not inferred from the agreement.

**What "independent" means here, stated once (R12).** The extractor is independent of **gate
execution** — it never runs a gate, never imports a core, never calls `query_marker`. It is
independent of **the scoring result** — no field it emits is derived from `rank` or `pred`. It is
**not** independent of the gate source: its truth-mapping literals are taken from `GATE153.py:34-117`
at the frozen hash above. Claiming all three would be incoherent, since the last one is what supplies
`want` and `tg`. The three propositions of §5.6 are therefore kept apart: extraction is independent of
execution and of scoring, and historical provenance is separately unestablished.

---

## 6. Observation points, limits and controls (C3)

### 6.1 Points, and why two

Both gates execute their scoring at module top level: importing the file **is** the scoring. A
"after import, before scoring" instant does not exist.

| id | event | relative to scoring |
|---|---|---|
| P1 | `runpy.run_path(<gate>)` returns to the observer | after |
| P2 | observer's `atexit` handler | after gate cleanup |

**P1 sees the modules that are in `sys.modules` at the moment P1 runs, and nothing more.** A module
imported earlier and then removed or replaced before P1 is **not** distinguishable by identity at
P1. This is the stated limit of the two-point design; it is not softened elsewhere in this document.

**atexit ordering is defined.** The observer registers its P2 handler **before** calling
`runpy.run_path`. `atexit` runs handlers in reverse registration order, so the gate's own handlers
run first and the observer's P2 runs after gate cleanup — P2 observes the state after the gate's
later-registered `atexit` handlers have run, when those handlers run normally. The reverse-order rule
is sound; what it cannot establish is that *all* forms of cleanup have completed, so P2 is not
described as observing a "cleaned-up" process.

**The termination table states expected availability, not verdicts (R11a, problem 1).** v3.3 fused the
two, so the same missing observation could be routed to different F codes depending on which
termination mode an implementer believed it had inferred. Separation is now explicit: this table says
what is *expected* to exist; §6.1.1 says what each kind of missing evidence *is*.

| termination | P1 expected | P2 expected | exit record expected |
|---|---|---|---|
| normal exit | present | present | present |
| `SystemExit(0)` raised by the gate | **absent** (`run_path` does not return) | present | present |
| `SystemExit(non-zero)` | absent | present | present |
| uncaught exception | absent | present | present |
| `os._exit()` | **may be present or absent, depending on when termination occurred relative to the verified P1 write** — `atexit` is skipped, so P2 is lost, but nothing about `os._exit()` itself removes a P1 record that was already durably written | absent (atexit skipped) | present |
| crash / SIGKILL | **may be present or absent** — the signal can arrive after P1 has landed | absent | present if the controller observed the child's exit |

v3.3 wrote SIGKILL as "P1/P2 both absent". That was wrong and it was the kind of wrong that changes a
verdict: a SIGKILL arriving after P1 was durably written leaves a valid P1 record, and a rule that
assumed it away would discard real evidence. **No termination mode overrides evidence that actually
exists.** The final verdict is computed from the records found on disk and verified, not from the
termination mode; the table is used only to say whether an absence is *surprising*.

#### 6.1.1 Missing and unusable evidence — one table, multiple facts may hold (R11a, problem 1)

The decision procedure in §6.1.2 is normative. This subsection states the distinctions that a single "absent"
column would erase (C35-5). There are three of them, and only the first two are failures:

| distinction | meaning | handling |
|---|---|---|
| **required but absent** | the evidence was due to be produced and no record exists | the fact is registered, and the F code follows the fact |
| **present but unusable** | a record exists but is truncated, corrupt or cannot be verified | registered as its own fact, F11; it is **not** treated as absent, because "it was written and cannot be read" and "it was never written" are different findings |
| **not applicable because launch was refused** | a pre-launch check failed, so the measured process never started and this evidence had no opportunity to exist | **not** registered as a failure. The evidence is marked `not applicable` in the "necessary evidence" column. The pre-launch failure is recorded and is the whole finding |

The third row is the one that has to be explicit. An empty `EYEKB_GATE_CORE_ROOT` is already F08
before launch; P1, P2, the scoring output and the exit record therefore cannot exist. A design that
treated their absence as evidence would add F10 and F11 to every refused launch, and could describe
a run that never started as one that terminated abnormally — inventing the most alarming finding in
the vocabulary out of the most mundane refusal.

Two further rules, both needed because a record can be missing for reasons other than "the point was
not reached":

- **An absence does not become an inference.** The strongest claim a missing P1 record supports is
  "no verifiable P1 observation record was available". It does **not** support "P1 was not
  reached": the point may have been reached and the write interrupted or corrupted. A stronger
  statement requires independent evidence that execution did not arrive there, and that evidence is
  recorded as its own fact.
- **Multiple independent facts stack.** Each is recorded; none suppresses another. What is
  deterministic is the *reported primary*, which §6.1.2 selects by a fixed total order — the order
  changes reporting, never the facts, the failure set or the verdict.

A clean `SystemExit(0)` that wrote no scoring output is **F10 and F11** — exit status 0 is not
evidence that output exists. An uncaught exception that leaves P1 absent is F10 and F11 for the
same reason: the process failed, and a registered observation point produced nothing.

### 6.1.2 The single normative decision procedure (R11a, C35-3, C35-4, C35-5)

Every earlier subsection that described evidence and every subsection that assigned an F code is
**derived from this section**. §5.2, §6.1, §6.1.1, §6.3, §6.4, §7 and §9.4 define fields, sources,
moments and comparison relations; they do not decide verdicts independently. Where one of them
appears to disagree with this section, this section governs and that passage is a defect.

**Why this is no longer a table of combinations.** v3.5 presented combinations as rows, and that
form has two defects the reviewer demonstrated rather than argued:

1. A positive `VALID_RUN` row and an independent failure row could both match one evidence state —
   complete legal output *and* an entry module on the wrong side satisfied both, so the same state
   received two different verdicts.
2. A row set written against observed combinations cannot be shown to cover the ones not thought of,
   and in fact **no v3.5 row could produce F02**, although §7 registers F02 as a Stage I hard failure.

A table of *facts* plus a *composition rule* fixes both, because coverage stops being a question of
which combinations were imagined: the fact list is the list of Stage I predicates, and the
composition rule is defined for any subset of it.

**Step 0 — did the gate run at all, and at which stage does evidence apply?** Whether a launch was
refused is an **independent input**, not a fact that carries its own failure code. A refusal is a
lifecycle state; it says nothing by itself about *why*. v3.6 registered "a pre-launch check refused the
launch" as a fact yielding F08, which silently added F08 to every refusal — so a preregistration-hash
change that stopped the launch produced `{F12, F08}`, and a copy-identity refusal produced `{F02, F08}`,
contradicting the states that document itself registered as `{F12}` and `{F02}`. The added F08 is the
defect whatever primary it yields: under the registered order `{F12, F08}` reports **F12**, while
`{F02, F08}` reports F08 — which is exactly how a copy-identity refusal came to be reported under the
wrong code. The v3.7 review noted that my change table had repeated F08 as the primary of `{F12,F08}`;
that was wrong, and F12 is correct.

The rule is therefore:

| refusal ground | failure set |
|---|---|
| this document's frozen hash changed | `{F12}` |
| copy identity does not match the arm's expected copy | `{F02}` |
| a registered environment or configuration precondition failed (e.g. `EYEKB_GATE_CORE_ROOT` empty, cwd shadowing an S3 name) | `{F08}` |
| several independent grounds hold at once | the union of the grounds that actually hold |

Implementing a refusal never adds a code on its own. A refusal with no established ground is recorded
as an evidence-collection defect and investigated; it is **not** reported as F08.

Evidence that had no opportunity to exist is `not applicable`, not absent (§6.1.1). For that decision,
the four stages below are registered. They are **evidence-application stages, not experimental
conditions**: no new observation point, and no new run, is introduced by them.

| stage | measured process | controller launch evidence | observer baseline | `run_path` | P1 | scoring output | process exit record | refusal ground |
|---|---|---|---|---|---|---|---|---|
| `CONTROLLER_PRELAUNCH` | never started | refusal recorded | **not applicable** | never called | not applicable | not applicable | not applicable | decided by the specific check (step 0) |
| `OBSERVER_PRE_GATE` | **started** | started record | **required once its collection stage has been reached** — record its actual availability and verification state | never called | not applicable | not applicable | **required** | F05 when the baseline exists and found an S3 name; F11 under fact 33b when it was due and is absent or unverifiable |
| `GATE_INVOCATION` | started | started record | **required; its actual availability and verification state is recorded** | called | applicable | applicable | required | — |
| `POST_GATE` | started | started record | **required; its actual availability and verification state is recorded** | returned or raised | applicable | applicable | required | — |

`OBSERVER_PRE_GATE` is defined as **"the measured process has started and gate invocation has not yet
occurred"**, not as "the baseline exists". v3.7 wrote the baseline as `present`, which left a real state
unexpressible: the observer starts the measured process, then fails before writing a baseline. Nothing
in the four rows covered it, so the document could not say whether the missing baseline was F11 or not
applicable, whether P1 or raw output should be demanded, or whether F05 could be inferred.

**When the launch is confirmed but the invocation cannot be established, no stage row decides the
case (C310-1).** None of the four rows can express `launch_confirmed ∧ gate_invocation = unverifiable`:
the pre-gate row requires that the call has *not yet occurred*, and the invocation row requires that it
*has*. Folding such a run into the pre-gate row would assert, as an internal fact of the implementation,
that the call did not happen — the one statement §6.4.1 forbids for this state. The registered rule is:

> Where the launch is confirmed but the gate invocation is unverifiable, the run is invalid under
> **fact 33b naming `GATE_INVOCATION_VERIFICATION`**. The record shall not assert either that the
> invocation occurred or that it did not occur. Absence of P1 or of raw scoring output shall **not**
> independently establish fact 18 or fact 25a unless the applicability of the corresponding evidence
> requirement is independently established. Independently verified evidence and independently
> established failures remain assessable. Exit evidence remains required, and P2 applicability is
> determined from its own registered prerequisites.

Three consequences follow, and T310-01 / T310-01b assert them:

1. Facts 18 and 25a are **not** available from absence alone in this state. A run whose call cannot be
   shown either way cannot be said to have been required to have produced a P1 observation record or raw
   scoring output, so the absence supports the invocation-verification finding and nothing further.
2. Evidence that is independently established stays assessable — a baselining failure, an abnormal
   termination, an executed comparison that disagreed, and a P2 requirement whose own prerequisite is
   registered all still fire their facts.
3. The exit record remains required. This state does not relax the lifecycle requirement in §5.2.

This adds no fifth stage, no new observation point, no new run and no new fact number.

| what the evidence establishes | outcome |
|---|---|
| the baseline exists, is complete, and did find an S3 name | **fact 17 → F05** |
| the baseline was due (its collection stage was reached) and is absent or unverifiable | **fact 33b → F11**, naming `baseline` |
| the process also terminated abnormally, per fact 29 | F10 is added independently; primary stays F11 |
| no scoring call occurred | **no** `SCORING_EXCEPTION` is created, because there is no scoring-call evidence |

**Launch intent is not launch.** §5.2 writes the controller's start event *before* launching the
measured process, so that record establishes that an attempt was registered — not that a child existed.
Three states are therefore distinguished, and facts 21a / 21b carry them:

| state | record | consequence |
|---|---|---|
| launch attempt registered | start event present | nothing by itself |
| child launch confirmed | start event + confirmation the child was created | exit record required; its absence is fact 21a (`TERMINATION_UNKNOWN`) |
| launch failure established | start event + evidence no child was created | **fact 21b (F11)**; **no** termination-unknown claim about a process that never existed |

A state where even the success of the launch cannot be established supports only "the launch state could
not be verified", which is fact 33b; it is not evidence of a termination outcome. This also gives
step 0's "refusal with no established ground" an actual decision path instead of an investigation note
alone: an evidenced refusal is decided by its ground, and an unverifiable launch basis is an
evidence-collection defect under 33b.

This row is the one v3.6 could not express at all: the pre-run baseline of §6.2 is executed **by the
observer**, so when it finds an S3 module the measured process has already started, and §6.1.1's third
cell ("the measured process never started") does not cover it — its evidence would have been discarded
as inapplicable when it is in fact applicable.

**P2 applicability across the whole stage (C39-4).** v3.9 decided P2's applicability only for the
baseline-refusal case, which left the newer "normal exit, gate never called" state undecided: with the P2
handler already registered, both `{33b}` and `{19, 33b}` were readable from the text, and the second one
reports a different primary reason (`OBSERVATION_MISSING` instead of `F11`). P2's applicability is
therefore registered per stage **and** per handler state:

| stage | P2 handler state | P2 applicability |
|---|---|---|
| `CONTROLLER_PRELAUNCH` | — | **`NOT_APPLICABLE`** — the measured process never started |
| `OBSERVER_PRE_GATE` | handler **not yet registered** | **`NOT_APPLICABLE`** — the point had no opportunity to exist |
| `OBSERVER_PRE_GATE` | handler **already registered** | **applicable** — a normal exit with no record is fact 19 |
| `OBSERVER_PRE_GATE` | registration required to be recorded, but the registration evidence is absent or unverifiable (C310-2) | **applicability cannot be established from the record.** Fact **33a** identifies the defective registration evidence; absence of P2 does **not** establish fact 19 |
| `GATE_INVOCATION` | — | applicable |
| `POST_GATE` | — | applicable |

Two consequences are registered, and both follow from facts about the crash rather than from being chosen:

- A state that reached `OBSERVER_PRE_GATE` with the handler registered and then exited normally **with**
  a missing P2 record is `{19, 33b}`, primary reason `OBSERVATION_MISSING`. The gate-invocation defect and
  the missing observation point are independent facts and are unioned.
- The same state with the handler **not yet registered** is `{33b}` alone, and the record's absence
  contributes nothing, because a point that never existed is `not applicable`, not absent (§6.1.1).

**The registration state is itself evidence, and it can be defective (C310-2).** Making applicability a
function of the registration state makes that state a claim that needs evidence. The rows above therefore
distinguish three recorded values, not two, and one absence:

| recorded registration state | what it means | fact |
|---|---|---|
| `registered` | the registration was recorded and verified | an absent P2 record establishes fact **19** |
| `not_registered` | the registration was recorded and verified as not having happened | `NOT_APPLICABLE`, no fact |
| `unverifiable` | registration was required to be recorded, the evidence is present and cannot be verified | **33a**, naming the field; no fact 19 from P2 absence alone |
| absent / never recorded | same as `unverifiable` | **33a**, naming the field; no fact 19 from P2 absence alone |

> A prescribed registration order does not by itself establish that registration completed in an
> individual run. Where the registration evidence is required and is unavailable or unverifiable, and no
> more specific fact accounts for that evidence defect, **fact 33a** applies. The record shall not infer
> either registration or non-registration from the absence of P2.

**Scope of the P2 registration-evidence rule (C311-1).** The table above and the paragraph that follows it
were, in v3.11, readable against the stage table directly above them, which registers P2 as applicable for
`GATE_INVOCATION` and `POST_GATE`. Two conforming readings of one evidence state were therefore available.
The scope is now registered:

> **Where gate invocation has been established, the P2 observation record is required under the
> `GATE_INVOCATION` and `POST_GATE` stage rules. Its absence establishes fact 19 independently of the
> availability or verification state of the handler-registration evidence.**
>
> **Where gate invocation has not been established, including both verified non-invocation and
> unverifiable invocation following a confirmed launch, P2 applicability is determined from the registered
> handler-registration evidence when the P2 record is absent.**
>
> **A verified non-registration does not waive an observation requirement already established independently
> by the applicable stage. A registration-evidence defect contributes fact 33a only where that registration
> field is independently required and no more specific fact covers the defect.**
>
> **Where P2 applicability is independently established by verified gate invocation, registration evidence
> is not additionally required solely to establish that applicability.**
>
> **These registration-evidence rules concern P2 only. They do not establish or remove the applicability of
> P1.**

Three consequences are registered rather than left to the implementer:

- **The coexistence question is decided.** With a verified invocation, a missing P2 record reports **fact
  19 alone**. The alternative — `{19, 33a}` — would require an unconditional, independent obligation to
  preserve the registration field, and no such obligation is registered. Choosing `{19}` keeps the
  failure set at `{F11}` and the primary reason at `OBSERVATION_MISSING`, which is what the stage row
  already implies.
- **A verified `not_registered` cannot empty the failure set.** T311-01b: the harness records that the
  handler was never registered, while the verified invocation independently establishes that the P2
  observation record was required. The stage established the obligation; the field cannot remove it. This is the state in which
  v3.11's two readings diverged most sharply, because the second reading produced no fact at all.
- **P1 is outside the table.** Removing the "facts 18/19" cross-control leaves P1 where C310-1 and the
  stage rules already put it: a verified invocation plus a missing P1 record establishes fact 18 whatever
  the registration field says, and an unverifiable invocation after a confirmed launch withholds fact 18
  altogether. T311-01d asserts the first half so the removal cannot change an old row silently.

**Silence is read in the fail-closed direction.** A run that does not record the registration state cannot
claim the point was registered. This is the same principle as C310-1 one level down — when the
evidence cannot establish a prerequisite, the applicability of what depends on it is decided by the
evidence, not by convenience. The two evidence qualities (absent, unverifiable) share fact 33a and are
kept apart in the report, because a field that was required and never written is a different operational
defect from a field that was written and cannot be verified.

The observer's registration order is **fixed before the run**, not reconstructed afterwards: the P2
handler is registered immediately after the baseline check returns. That ordering is what makes the two
rows above decidable without inspecting a crash after the fact, and it is registered here so it cannot be
chosen per case later. It is a requirement on the run, **not** evidence about it: T310-02 registers a
state in which the prescribed order was followed and the registration evidence is still unverifiable.
Fact 17 is unaffected: a baseline that found an S3 name and refused still reports
`{F05}` when P2 is either not applicable or its evidence is complete.

**Step 1 — atomic facts.** A fact is registered only if the observation record establishes it. The
following table is the registered Stage I fact list; it is the nine-column structure astra accepted,
applied to facts instead of combinations. Its coverage claim is the bounded one stated below the table,
not an assertion that no state can escape it.

| evidence state (atomic fact) | source | moment | necessary evidence | primary F | co-existing F | reason code | per-run verdict | strongest claim allowed |
|---|---|---|---|---|---|---|---|---|
| 1. this document's SHA-256 differs from its frozen value | controller | pre-launch | present | **F12** | — | `F12` | `INVALID_RUN` | the conditions themselves changed; no scoring claim is admissible |
| 2a. a **registered scoring input, execution configuration, environment condition within the scope of §4.3, or registered execution-tool identity defined in §11** differs from its registered value, or an applicable pre/post input-integrity comparison fails | §4.3 checks, §11 registered tool identities | pre/post | present | **F08** | — | `F08` | `INVALID_RUN` | the run did not execute the registered configuration. **An object is not independently classified under F08 merely because its identity is stored in `FROZEN_INPUTS.json`** — gate originals and copies keep their dedicated predicates (facts 6, 2b, 32). The tool identities are the one object class this fact names explicitly: a verifiable mismatch between a frozen execution tool (observer, canonicaliser, decision procedure) and the identity registered in §11 means the run executed an unregistered harness. **An unverifiable tool identity is 33a, and a required and evaluable comparison that was never performed is 33b**; a changed `freeze builder` fires nothing by itself, because it is not part of the registered execution-tool identity |
| 2b. the **actual gate execution path** does not resolve to the gate path registered for that arm, **even when the two files are byte-identical** | §4.3, §6.4.1 `gate_path_declared` vs `gate_path_passed` | `OBSERVER_PRE_GATE` — immediately before `run_path` | present | **F08** | — | `F08` | `INVALID_RUN` | the arm did not execute its registered gate. **This fact is only the fourth of four execution-path states**: an absent `gate_path_passed` is fact 20, a present but unverifiable path field is fact 33a, and a path-conformance comparison that was required and evaluable but did not complete is fact 33b — none of those three is this fact (the four are tabulated immediately below the fact table). Without this fact, an A1 run that executed A0's file with identical bytes would be indistinguishable from a correct A1 run. **The comparison base is the frozen path registered for that arm**, not the two manifest fields against each other — both could be filled with the same wrong value |
| 3. a registered **environment or configuration precondition** failed and the controller refused the launch (e.g. `EYEKB_GATE_CORE_ROOT` empty, cwd shadowing an S3 name) | §4.3, §6.2 | `CONTROLLER_PRELAUNCH` | downstream evidence `not applicable` | **F08** | — | `F08` | `INVALID_RUN` | the measured process was never started; no run evidence exists and none is claimed. **A refusal caused by F12 or F02 does not fire this fact** (step 0) |
| 4. a `*.py` of the registered type and depth appeared inside a registered scope after freeze | disk + observer | P1/P2 | present | **F01** | — | `F01` | `INVALID_RUN` | a protected source inventory integrity failure was observed |
| 5. a registered S1 file was deleted, renamed, or its SHA-256 differs from the frozen value | disk + observer | P1/P2 | present | **F01** | **F03** if the changed file is that arm's entry — a different fact about the same object | `F01` | `INVALID_RUN` | as row 4; causality for scoring is **not** claimed |
| 6. a gate copy differs from the **expected copy identity registered for that arm**: A1 requires byte identity with the registered original; A2 and B require the exact registered annex A transformation and no other byte difference | byte diff vs that arm's expected copy identity (§5.1) | pre-launch | present | **F02** | — | `F02` | `INVALID_RUN` | the copy differs from the identity registered for **that arm**. Two consequences v3.6 could not express: **A1 that applies the annex A line fails** even though its only difference is the one line A2 is allowed; **A2 that omits the annex A line fails** even though it has no extra difference at all |
| 7. that arm's entry module resolves to the other protected side (**hash availability is not a precondition**; if no frozen source identity corresponds to it, F05 also fires) | observer | P1/P2 | present | **F03** | **F05** when no frozen source identity corresponds to the observed path — a different fact about the same object | `F03` | `INVALID_RUN` | the entry was not the intended object. Label `OTHER_SIDE_OBSERVED` recorded, `counted_as_f04 = false` |
| 8. that arm's entry module resolves to a **verified** location outside both protected scopes, and its name is in S3 | observer | P1/P2 | present | **F03** | — | `F03` | `INVALID_RUN` | the entry resolved to a verified location outside both protected scopes. Label `NAME_SHADOWING` recorded, `counted_as_f04 = false` |
| 9. that arm's entry module is not the intended object for any other reason (wrong hash, wrong file in the same directory) | observer | P1/P2 | present | **F03** | — | `F03` | `INVALID_RUN` | the entry was not the intended object |
| 10. another protected module resolves to the other side | observer | P1/P2 | present | **F04** | — | `OTHER_SIDE_OBSERVED` | `INVALID_RUN` | that module came from the other side. Label `OTHER_SIDE_OBSERVED` |
| 11. a **non-entry** module whose name is in S3 resolves to a verified location outside both scopes | observer | P1/P2 | present | **F04** | — | `NAME_SHADOWING` | `INVALID_RUN` | a name in S3 resolved outside both protected scopes. Label `NAME_SHADOWING` |
| 12. a protected module's identity differs between P1 and P2 | observer | P1↔P2 | present | **F04** | — | `IDENTITY_REPLACED` | `INVALID_RUN` | identity was replaced between the two points. Label `IDENTITY_REPLACED` |
| 13. a same-side protected module appeared or disappeared between P1 and P2 | observer | P1↔P2 | present | **F04** | — | `SAME_SIDE_SET_CHANGED` | `INVALID_RUN` | the same-side set changed between the two points; **not** written as mixed loading. Label `SAME_SIDE_SET_CHANGED` |
| 14. an observed module's resolved location **cannot be verified at all** | observer | P1/P2 | present, unavailable | **F05** | — | `F05` | `INVALID_RUN` | identity could not be determined; **no statement about location is made** |
| 15. an observed module's location **is verified inside an S2 scope — same side or other side —** but no frozen source identity corresponds to it | observer | P1/P2 | present | **F05** | for the **same** observation it may coexist with **fact 7** (other-side entry), **fact 9** (entry that is the wrong file inside its own S2) or **fact 10** (other-side non-entry), and it can never coexist with **fact 8** or **fact 11** — fact 15 needs the location inside an S2 scope while facts 8 and 11 each need it outside both. Facts established by **other** observations remain counted and are unioned normally | `F05` | `INVALID_RUN` | the observed path is recorded; it could not be tied to a frozen identity |
| 16. the expected entry module does not appear in a **complete** observation record | observer | P1/P2 | present | **F05** | — | `F05` | `INVALID_RUN` | the expected module was absent from a complete record |
| 17. the pre-run baseline contained a module whose name is in S3 | observer | before `run_path` | present | **F05** | — | `F05` | `INVALID_RUN` | the process was already contaminated before the gate ran |
| 18. the P1 observation record is **absent** — no record exists at all | controller | P1 | **absent** | **F11** | — | `OBSERVATION_MISSING` | `INVALID_RUN` | no verifiable P1 record was available; **not** "P1 was not reached". A record that exists but cannot be read is fact 23, not this fact |
| 19. the P2 observation record is **absent** — no record exists at all | controller | P2 | **absent** | **F11** | — | `OBSERVATION_MISSING` | `INVALID_RUN` | no verifiable P2 record was available; **not** "P2 was not reached". A record that exists but cannot be read is fact 23, not this fact |
| 20. `gate_path_passed` was not recorded before the call | observer | before call | **absent** | **F11** | — | `OBSERVATION_MISSING` | `INVALID_RUN` | the executed-file argument was not recorded |
| 21a. a measured-process **launch was established** and no required process-exit record is available | controller | run end | **absent** | **F11** | — | `TERMINATION_UNKNOWN` | `INVALID_RUN` | termination unknown; the run is not treated as complete |
| 21b. a **launch attempt was registered and the child process was established not to have been created** | controller | pre-launch | present | **F11** | — | `F11` | `INVALID_RUN` | the launch record or execution infrastructure is the defect. **No termination-unknown claim is made**, because there is independent evidence that no child existed |
| 22. the manifest is missing or cannot be verified | controller | run end | **absent** | **F11** | — | `F11` | `INVALID_RUN` | no verifiable manifest exists for this run; the batch cannot be classified |
| 23. a **P1 or P2** record exists but is truncated, corrupt, or cannot be verified | controller | P1/P2 | **present, unusable** | **F11** | — | `F11` | `INVALID_RUN` | a record exists and is not usable as evidence; **not** the same finding as absence (facts 18–19), and not the same permitted sentence |
| 24. output was overwritten, `run_id` collided, or the evidence chain is broken | controller | any | present | **F11** | — | `F11` | `INVALID_RUN` | the evidence chain for this run is broken |
| 25. required output is **absent (25a)** or **exists but does not parse (25b)** | raw | — | **25a: absent / 25b: present, unusable** | **F10** | — | `CANONICALISATION_REJECTED` | `INVALID_RUN` | no canonical payload exists, so there is **no** completeness claim either way. The two evidence states are labelled separately and cannot both hold; they share one registered fact number because they share one reason code and one claim |
| 26. raw schema or declared type-domain check failed (extra or missing field, non-finite number, repeated member, value outside its declared domain) | raw | — | present, unusable | **F10** | — | `CANONICALISATION_REJECTED` | `INVALID_RUN` | the value is not admissible; **not** an item-set finding |
| 27. the identity multiset comparison **was performed and failed** | raw vs frozen | — | present | **F10** | — | `ITEM_SET_MISMATCH` | `INVALID_RUN` | items were missing or extra relative to the frozen set |
| 28. the run's stderr shows an exception raised from the scoring call | stderr + raw | — | present | **F10** | — | `SCORING_EXCEPTION` | `INVALID_RUN` | infrastructure failure in the scoring call; **not** tampering |
| 29. the process terminated abnormally after the recorded evidence | controller | run end | present | **F10** | — | `TERMINATION_ABNORMAL` | `INVALID_RUN` | the process terminated abnormally; the records already written are still used |
| 30. canonical construction produced a field that §9.1 does not register (§5.4 rule 4) | construction | — | present | **F11** | — | `F11` | `INVALID_RUN` | the construction produced an unregistered field; a **tool** defect, not a payload finding |
| 31. a field passed the raw checks, but no rendering rule exists for it (§9.1) | construction | — | present | **F11** | — | `F11` | `INVALID_RUN` | the harness could not render a field; a **tool** defect, not a payload finding |
| 32. a **registered gate original** or a protected core differs from the hash frozen for it (pre-run and post-run) | pre/post SHA-256 of the four gate originals and both cores | `CONTROLLER_PRELAUNCH` and `POST_GATE` | present | **F01** | — | `F01` | `INVALID_RUN` | a protected executable object changed on disk. **Gate originals are not S1 members**, so facts 4–5 cannot express this; fact 32 is what makes §7's registered F01 trigger reachable |
| 33a. an applicable **evidence field** required by this document is absent or unverifiable, and no more specific fact covers it | §6.4 field inventory | any | **absent or unusable** | **F11** | — | `F11` | `INVALID_RUN` | the named field is missing or unverifiable; the field is identified explicitly. A field marked `not applicable` never enters this fact, and a field covered by facts 18–25 is reported under that fact instead |
| 33b. a **required and evaluable Stage I check was not completed**, or its completion cannot be verified, and no more specific fact accounts for that defect | §5.4.1 check list, §6.4.2 completion records | any | **absent or unusable** | **F11** | — | `F11` | `INVALID_RUN` | the named check was not evaluated. This is the state that blocked v3.7: every raw field present, I4 never executed, failure set empty, and `VALID_RUN` otherwise reachable. **Bounded the same way as 33a** — a check that could not run because its prerequisite evidence is missing is covered by that evidence's own fact (an unparseable raw is fact 25b and does **not** additionally fire this fact) |

**The four execution-path states (C39-1).** v3.9's fact 2b cell said an unverifiable path was covered by "facts 20 / 33b", which omitted 33a and let one evidence state produce two different atomic fact sets in two conforming implementations. The states are now disjoint and registered:

| evidence state | fact | path-comparison state |
|---|---|---|
| `gate_path_passed` **absent** | **20** | `NOT_APPLICABLE` — nothing to compare |
| `gate_path_passed` **present but unverifiable** | **33a** — an applicable evidence field is unusable and no more specific fact covers it | `NOT_APPLICABLE` — a comparison over unusable evidence has no opportunity to run |
| required path evidence **complete and verifiable**, comparison **did not complete** | **33b** | `NOT_EVALUATED` |
| comparison **completed**, actual path differs from the registered path | **2b** → F08 | `FAIL` |

The third and fourth states are what separate "we could not check" from "we checked and it was wrong"; only the fourth is an F08. The second state is deliberately **33a rather than 33b**, because a field that exists and cannot be read is a field problem, not a skipped-check problem, and 33b's own boundary says a check that could not run for want of usable prerequisite evidence is covered by that evidence's fact.

The nine columns are the ones astra accepted, applied to facts rather than combinations; no column was
added. Two of them now carry different content, and the difference is the whole point: **`co-existing
F`** is no longer "the other codes this row might mean" but the registered co-firing for that single
fact — fact 5 when the changed file is that arm's entry, fact 7 when an entry is verified on the wrong
side with no frozen identity, and fact 15 when an S2 location has no frozen identity and fact 7, 9 or 10
also holds, and **`per-run verdict`** is
`INVALID_RUN` on every fact, because a fired fact can never produce a valid run — `VALID_RUN` is step 4's
result, not a row.

Rows 25a/25b, 30, 31 and 33 keep the distinctions the reviewer required: **a raw rejection is F10, a
tool-construction defect is F11, and the two are never merged.** An inadmissible payload and a harness
that cannot render an admissible payload are different findings, and merging them would report a fault
in our own code as a fault in the run.

**Coverage of the fact list, stated as the claim it actually is.** v3.6 called the table exhaustive
while three registered §7 triggers had no fact: gate-original integrity (now fact 32), per-arm copy
identity for the A1-applies and A2-omits directions (fact 6, restated), and required evidence that is
absent without a more specific predicate (fact 33a). Fact 25b separates an unparseable output from an
absent one (25a). The claim this version makes is the one the reviewer said was missing: **every failure
condition §7 registers has at least one fact that can fire it**, and **`INVALID_RUN` implies a non-empty
failure set**:

```text
INVALID_RUN  ⇒  F(E) ≠ ∅
```

The single exception is a state registered as incoherent, which is refused rather than decided (below).
A missing field with no more specific predicate lands on fact 33a, and a required check that was never
evaluated lands on fact 33b, so the implication holds by construction and does not depend on every
field or every check having its own combination row.

**Check-completion states (C37-2, corrected in C38-2).** Fields alone are not enough: a run can present
every raw field and still never have compared the observed identity multiset against the frozen one.
Completion evidence is therefore required for **every applicable Stage I verification**, not only for
`§5.4.1`'s four identity checks — the quantifier fact 33b uses is *a required and evaluable Stage I
check*, and `§5.4.1` registers only four of them, of which only I4 runs per run. The two quantifiers are
now the same one: §6.4.2 registers the completion-evidence family for each applicable verification, and
every one of them carries a completion state, recorded per run:

| check state | meaning | effect on the decision |
|---|---|---|
| `PASS` | executed and the registered condition holds | contributes no fact |
| `FAIL` | the check completed and established a registered failure | **a freeze-stage failure stops the freeze under §5.4.1** (no run follows, so no per-run fact is created); **a per-run failure contributes its applicable registered Stage I fact**, per the table below |
| `NOT_APPLICABLE` | by stage or by prerequisite evidence, the check had no opportunity to run | contributes no fact, and never enters fact 33b |
| `NOT_EVALUATED` | the check should and could have run and did not produce a verified conforming or non-conforming result — (1) never started, (2) started but produced no verifiable determination (interrupted, internal exception, unexplained result), or (3) whether it completed cannot be verified | **fact 33b (F11)**, naming the check |

**Which fact a completed failure contributes.** v3.8 wrote this mapping from memory and three of its four
entries were wrong, so it is now derived from `§5.4.1` and stated as a table rather than a sentence:

| check | scope | completed failure contributes |
|---|---|---|
| `§5.4.1 I1` — every expected identity has multiplicity exactly 1 | freeze | **stop the freeze** (no per-run fact) |
| `§5.4.1 I2` — derived sort key is unique across distinct identities | freeze | **stop the freeze** (no per-run fact) |
| `§5.4.1 I3` — identity element types are in the registered set, no coercion | freeze | **stop the freeze** (no per-run fact) |
| raw identity-element admissibility — every identity element is already a JSON string | per run | **fact 26** (F10) |
| `§5.4.1 I4` — observed identity multiset equals the frozen expected multiset | per run | **fact 27** (F10) |

The three corrections matter individually: **facts 12/13 are module identity replacement and same-side
set change** and have nothing to do with a sort-key collision; **fact 27 is a completed multiset
comparison that failed** and cannot express an illegal identity element type; and **a completed I1 cannot
establish fact 33b**, because a check that ran and decided has not failed to complete. Freeze-stage
results are referenced from the per-run manifest rather than re-executed per run, so a freeze-stage
`FAIL` appears in the manifest as an inherited stop, not as a new fact.

Three boundaries are registered, because they are what make fact 33b safe rather than a blanket F11:

1. **Prerequisite absent → the prerequisite's own fact, not 33b.** If the raw output is absent or
   unparseable, I4 cannot be evaluated; that is fact 25a/25b (F10), and fact 33b is **not** added. A
   check cannot be reported as skipped when there was nothing to run it on.
2. **Everything available and the check skipped → 33b.** Raw legal, observed identity obtainable, frozen
   inventory available, and I4 nevertheless not performed: this is F11, and without 33b the failure set
   would be empty and `VALID_RUN` reachable.
3. **Partial prerequisites available → I4's applicability follows I4's own necessary conditions, not raw
   admissibility in general.** I4 needs exactly three things: the raw parses reliably; the identity
   fields can be obtained completely and unambiguously; the frozen expected multiset is verifiable. A
   failure of some **non-identity** field does not by itself remove I4's applicability. The registered
   outcomes are therefore:

   | raw state | I4 state | failure set |
   |---|---|---|
   | does not parse | `NOT_APPLICABLE` | fact 25b → `{F10}` |
   | an **identity element** is illegal, so no legal identity set can be formed | `NOT_APPLICABLE` | fact 26 → `{F10}` |
   | a non-identity field is illegal, identity complete, I4 ran and agreed | `PASS` | fact 26 → `{F10}` |
   | a non-identity field is illegal, identity complete, I4 ran and disagreed | `FAIL` | facts 26 + 27 → `{F10}` |
   | a non-identity field is illegal, identity complete, I4 did not complete | `NOT_EVALUATED` | facts 26 + 33b → `{F10, F11}` |

   **A registered decoder rejection is fact 26, not fact 25b (C39-2).** The distinction matters because the
   two facts carry the same F number but different claims and different I4 consequences. A rejection by the
   registered decoder for a **repeated object member** or a **specifically registered prohibited numeric
   literal** establishes **fact 26**. Where that rejection prevents the production of a reliably parsed raw
   object, I4 is **`NOT_APPLICABLE`**, and **no secondary fact 25b or 33b is contributed by that same
   rejection**. Ordinary syntactic damage — a truncated document that never formed an object — remains fact
   25b. The registered states are:

   | raw state | facts | failure set | I4 |
   |---|---|---|---|
   | JSON truncated, no object can be formed | `{25b}` | `{F10}` | `NOT_APPLICABLE` |
   | a non-identity member is repeated, registered decoder rejects the object | `{26}` | `{F10}` | `NOT_APPLICABLE` |
   | an identity member is repeated, registered decoder rejects the object | `{26}` | `{F10}` | `NOT_APPLICABLE` |
   | object parses normally, a non-identity field has an illegal type, I4 not executed | `{26, 33b}` | `{F10, F11}` | `NOT_EVALUATED` |
   | object parses normally, a non-identity field has an illegal type, I4 comparison failed | `{26, 27}` | `{F10}` | `FAIL` |

   The first three rows leave no reliably parsed object available to I4. In the last two rows, parsing
   succeeded and the identity fields remain usable, so I4 remains applicable. That is the boundary 3 rule
   already states: an illegal **non-identity** field leaves the identity set usable, so I4 stays
   applicable; a parse-time rejection — whether the repeated member is an identity element or not —
   leaves no usable object at all, so I4 has no opportunity to run. Without this paragraph one evidence
   state — a repeated non-identity member — could be read as `{26}` or as `{26, 33b}`, and the second
   reading changes the primary F from F10 to F11.

   A registered fail-fast strategy would be acceptable instead, but then it must be decided in advance
   which raw failures remove I4's applicability, and the implementation must agree with that decision.
   This document registers the three-condition rule above; it does not leave the choice to the
   implementation.

**Step 2 — local attribution, then union.** Two rules, in this order:

1. **Specificity within the same object.** The entry module is a special case of both the wrong-side
   and the shadowing observations, so rows 7–9 take F03 and rows 10–11 are **not counted** when the
   same object is the entry module. The general fact is not deleted: its evidence label is recorded
   with `counted_as_f04 = false`, so no satisfied predicate disappears from the record and no
   recorded label can be read as a counted failure. This is the only subsumption in the table, and
   it applies only to the same object.
2. **Union across independent facts.** Everything not subsumed is counted, and nothing is
   suppressed. A disk hash difference and an identity observation are different facts about
   different objects and both stand; so do a missing record and a payload defect.

**Step 3 — reported primary, by a fixed total order.** The failure set and the verdict are already
determined. A single *reported* primary is then chosen from the failure set by this order:

```text
F12  >  F08  >  F01  >  F02  >  F03  >  F04  >  F05  >  F11  >  F10
```

(earlier in the list = reported as primary). The order is registered, not derived per case, and its
rationale is stated so that it can be disputed rather than merely obeyed: the conditions of the
experiment come before its execution, the integrity of the objects comes before conclusions drawn
from their identity, and evidence availability comes before content judgement — you cannot rule on a
payload you did not obtain.

The order can be checked against the two examples this document already committed to: a run missing
both observation points with no output reports **F11** as primary (F11 precedes F10), and a run whose
entry file changed on disk reports **F01** (F01 precedes F03). Both hold.

**Primary reason code — a second registered order, inside the primary F.** v3.6 selected a primary
*F number* and then said "when the primary fact has a dedicated reason code, that code is the primary
reason". That sentence cannot decide the case where several facts carry the same F number, and astra's
counterexample is exact: a scoring exception with an unparseable output establishes fact 25b
(`CANONICALISATION_REJECTED`) and fact 28 (`SCORING_EXCEPTION`); both are F10; both have dedicated
codes; both readings satisfied v3.6. The same hole exists for `{OBSERVATION_MISSING, TERMINATION_UNKNOWN}`
(both F11) and for `{OTHER_SIDE_OBSERVED, NAME_SHADOWING}` (both F04).

The rule is therefore a second order, registered in advance:

> Among all established facts contributing the reported primary F number, the primary reason is taken
> from the fact with the **lowest registered fact ID**. If that fact has a dedicated reason code, that
> code is the primary reason; if it does not, the failure number itself is the primary reason (`F01`,
> `F02`, `F03`, `F05`, `F08`, `F11`, `F12`). **All other established reasons and facts remain recorded.**

**Natural order among sub-numbered facts.** Fact IDs now carry `a`/`b` suffixes, so "lowest registered
fact ID" requires its ordering to be stated rather than assumed:

```text
2a < 2b < 3
21a < 21b < 22
25a < 25b < 26
33a < 33b
```

This changes no registered F order. It only makes `primary_fact` determinate when one base number has
several sub-numbered members.

Consequences, all registered rather than derived per case:

- `{facts 25a/25b, 28}` → primary F10, **primary reason `CANONICALISATION_REJECTED`** (fact 25 precedes
  fact 28), with `SCORING_EXCEPTION` retained in `all_reasons`.
- `{facts 18, 21a}` → primary F11, **primary reason `OBSERVATION_MISSING`** (fact 18 precedes fact 21a),
  with `TERMINATION_UNKNOWN` retained.
- `{facts 10, 11}` → primary F04, **primary reason `OTHER_SIDE_OBSERVED`** (fact 10 precedes fact 11),
  with `NAME_SHADOWING` retained.
- `{facts 18, 30}` → primary F11, **primary reason `OBSERVATION_MISSING`** (fact 18 precedes fact 30),
  with the second reason rendered as the failure number `F11`.

The order only selects what is *reported as* primary. It cannot change the failure set, the verdict, or
which reasons are recorded, and it is defined over fact IDs rather than over the order an implementation
happens to visit facts — so permuting the input does not move it. A different same-code order may be
registered instead; what is not permitted is leaving it undecided until a difference appears.

**Step 4 — verdict.** There is no positive `VALID_RUN` rule and no `VALID_RUN` row.

> `VALID_RUN` is issued only when the **full conjunction registered in this step** holds:
> `launch_confirmed ∧ gate_invocation_established ∧ all_applicable_checks_completed ∧
> all_required_evidence_verified ∧ F(E) = ∅`. There is no shorter form of this rule anywhere in the
> document; §9.4's `VALID_RUN` row and every summary refer to this conjunction rather than restating a
> subset of it. Otherwise the run is `INVALID_RUN`. **`INVALID_RUN` therefore always carries a non-empty
> failure set**: a state whose applicable evidence is incomplete lands on fact 33, not on a bare verdict
> (§Step 1, `INVALID_RUN ⇒ F(E) ≠ ∅`).

**Qualification lifecycle condition (C38-3).** Evidence completeness is not sufficient on its own: a run
can complete every check it was asked to perform and never perform the one act the qualification exists
to measure. The following is registered as a necessary lifecycle condition — not as a new stage, a new F
number, or a new observation point:

> A qualification run cannot be `VALID_RUN` unless the **registered gate invocation was established**.
> Where the measured process started and the gate was not invoked, the run is invalid. An established
> refusal is attributed to its registered ground (Step 0). An unexplained failure to proceed to the
> required gate invocation is a harness-completion defect under **fact 33b, naming `GATE_INVOCATION`**.

The cases are separated, because a refusal must not acquire a spurious F11:

| state | failure set |
|---|---|
| the baseline found an S3 name and the harness refused the call on that ground | fact 17 → `{F05}` |
| the baseline was due and is absent or unverifiable, so nothing could proceed | fact 33b naming `baseline` → `{F11}` |
| the baseline completed, no refusal ground holds, the process exited normally and the gate was never called | fact 33b naming `GATE_INVOCATION` → `{F11}`, **not** `VALID_RUN` |
| the gate was invoked and the process then terminated abnormally | the applicable facts already registered |
| the launch itself failed | fact 21b → `{F11}` |

`VALID_RUN` is therefore the conjunction below, and every conjunct is independently decidable:

```text
VALID_RUN  ⇒  launch_confirmed
           ∧  gate_invocation_established
           ∧  all_applicable_checks_completed
           ∧  all_required_evidence_verified
           ∧  F(E) = ∅
```

This conjunction is asserted directly in the synthetic tests, so it is a property of the implementation
rather than a sentence about the implementation.

**Incoherent states are refused, not answered.** Some fact combinations cannot both hold. For these the
procedure raises and the run is recorded as an evidence-collection defect to be investigated. It does
**not** produce a verdict, because any verdict would be a fabricated observation.

**Incoherence is a property of one observation, not of the run's face-value fact set (C38-1).** This is
the distinction v3.8 left to prose, and it decides a real case: two different modules in one run can
establish fact 11 and fact 15 without any contradiction, and an implementation that refuses the pair
outright would reject a perfectly coherent evidence state. The registered exclusive pairs and their
scopes are:

| mutually exclusive facts | the scope within which they cannot both hold |
|---|---|
| `21a` / `21b` | the same launch attempt |
| `25a` / `25b` | the raw output produced for the same requirement |
| `8` / `15` | the same module-location observation |
| `11` / `15` | the same module-location observation |

Two consequences follow, and both are tested:

- A run whose `eyekb_states` observation establishes fact 11 while a second protected module's
  observation establishes fact 15 is **coherent**: failure set `{F04, F05}`, primary `F04`, reason
  `NAME_SHADOWING`. It is decided, not refused.
- One and the same observation claiming both an inside-S2 location (fact 15) and an outside-both-scopes
  location (fact 8 or fact 11) is **incoherent** and is refused.

The registered incoherent pairs are enumerated in the executable form (below), not left to prose, and the
implementation keys them by observation rather than by the run's face-value fact set.

**The synthetic states, extended to the reviewer's T36 set.** These are preparation-stage checks: they
read no gate, call no scoring, and execute nothing from the knowledge base. The first eight are the
states astra asked for in the v3.5 review; the rest are the seventeen it required in §11.1 of the v3.6
review. (All external-review section numbers are marked as such; none refers to this document.)
`T36-14` is the case that shows why the quantifier matters: the empty failure set is
`VALID_RUN` with **no** primary.

| # | synthetic evidence | failure set | primary | primary reason | verdict |
|---|---|---|---|---|---|
| 1 / T36-01 | output entirely legal, entry module on the wrong side | {F03} | F03 | `F03` | `INVALID_RUN` |
| 2 | P2 record missing **and** a retained raw value outside its declared domain | {F10, F11} | F11 | `OBSERVATION_MISSING` | `INVALID_RUN` |
| 3 | both observation records missing, but a legal output exists | {F11} | F11 | `OBSERVATION_MISSING` | `INVALID_RUN` |
| 4 | both records and output complete, abnormal termination established | {F10} | F10 | `TERMINATION_ABNORMAL` | `INVALID_RUN` |
| 5 | launch refused by an empty environment variable | {F08} | F08 | `F08` | `INVALID_RUN` |
| 6 / T36-10 | scoring exception with unparseable output | {F10} | F10 | `CANONICALISATION_REJECTED` | `INVALID_RUN`, `{SCORING_EXCEPTION, CANONICALISATION_REJECTED}`, **no** `ITEM_SET_MISMATCH` |
| 7 | entry path verified outside both scopes, no S1 counterpart | {F03} | F03 | `F03` | `INVALID_RUN`, label `NAME_SHADOWING` |
| 8 | copy violates the arm's registered copy identity, everything else normal | {F02} | F02 | `F02` | `INVALID_RUN` |
| T36-02 | non-entry, inside the other-side S2, no frozen identity | {F04, F05} | F04 | `OTHER_SIDE_OBSERVED` | `INVALID_RUN` |
| T36-03 | registered gate original hash changed, all S1 unchanged | {F01} | F01 | `F01` | `INVALID_RUN` |
| T36-04 | A1 wrongly applies the annex A line | {F02} | F02 | `F02` | `INVALID_RUN` |
| T36-05 | A2 omits the annex A line | {F02} | F02 | `F02` | `INVALID_RUN` |
| T36-06 | `gate_sha256` absent, everything else complete | {F11} | F11 | `F11` | `INVALID_RUN` |
| T36-07 | F12 refuses the launch | {F12} | F12 | `F12` | `INVALID_RUN`, **no** F08 added |
| T36-08 | F02 refuses the launch | {F02} | F02 | `F02` | `INVALID_RUN`, **no** F08 added |
| T36-09 | observer baseline refuses the gate over an S3 module | {F05} | F05 | `F05` | `INVALID_RUN`, exit record still required |
| T36-11 | P1 record absent **and** exit record absent | {F11} | F11 | `OBSERVATION_MISSING` | `INVALID_RUN`, `TERMINATION_UNKNOWN` retained |
| T36-12 | two F04-dedicated reasons hold at once | {F04} | F04 | `OTHER_SIDE_OBSERVED` | `INVALID_RUN`, `NAME_SHADOWING` retained |
| T36-13 | raw admissible, rendering rule missing | {F11} | F11 | `F11` | `INVALID_RUN`, **no** raw-rejection reason |
| T36-14 | no failure, all required evidence verified | ∅ | **none** | **none** | `VALID_RUN` |
| T37-01 | entry on the wrong side, verified, no frozen identity | {F03, F05} | F03 | `F03` | `INVALID_RUN` |
| T37-02 | entry proven to be the wrong file inside its own S2, no frozen identity | {F03, F05} | F03 | `F03` | `INVALID_RUN` |
| T37-03 | raw and frozen inventory all present, I4 required but never executed | {F11} | F11 | `F11` | `INVALID_RUN`, check `I4` named |
| T37-03b | raw unparseable, so I4 cannot be evaluated, everything else complete | {F10} | F10 | `CANONICALISATION_REJECTED` | `INVALID_RUN`, **no** additional F11 |
| T37-04 | a gate original changed on its own | {F01} | F01 | `F01` | `INVALID_RUN`, **no** blanket F08 |
| T37-04b | gate original changed **and** an independent configuration mismatch | {F01, F08} | F08 | `F08` | `INVALID_RUN` |
| T37-05 | A1 executed A0's path, byte hashes identical | {F08} | F08 | `F08` | `INVALID_RUN`, **not** F02 |
| T38-06a | process started, baseline due but absent, gate never invoked, **exit 0** | {F11} | F11 | `F11` | `INVALID_RUN`, **no** `SCORING_EXCEPTION`, **no** termination claim |
| T37-07 | launch intent registered, child established not to exist | {F11} | F11 | `F11` | `INVALID_RUN`, **no** `TERMINATION_UNKNOWN` |
| T37-08 | F12 holds together with a genuine independent F08 | {F12, F08} | **F12** | `F12` | `INVALID_RUN` |
| T37-09 | one observation claimed inside an S2 **and** outside both scopes | — | — | — | **refused as incoherent**, not answered |
| T38-01 | two **different** modules establish fact 11 and fact 15 respectively | {F04, F05} | F04 | `NAME_SHADOWING` | `INVALID_RUN` — **decided, not refused**; coherence is per observation |
| T38-01b | one and the same observation establishes facts 8 and 15 | — | — | — | **refused as incoherent** |
| T38-02 | two distinct expected identities derive the same sort key (freeze stage) | — | — | — | **freeze STOP** at `§5.4.1 I2`; **no** per-run fact, and **neither** fact 12 nor fact 13 |
| T38-03 | a raw identity element is `null`; every other field legal | {F10} | F10 | `CANONICALISATION_REJECTED` | `INVALID_RUN` via fact 26; **no** fact 27, and **no** additional 33b because I4 is `NOT_APPLICABLE` |
| T38-04 | all required pre- and post-run input hashes present **and equal**, the comparison itself never performed | {F11} | F11 | `F11` | `INVALID_RUN`, fact 33b naming `INPUT_INTEGRITY_COMPARISON` |
| T38-04b | a check started and was interrupted, prerequisites complete, no dedicated failure fact | {F11} | F11 | `F11` | `INVALID_RUN`, fact 33b naming that check |
| T38-05 | a **non-identity** field is illegal, identities complete, I4 never run | {F10, F11} | F11 | `F11` | `INVALID_RUN`, facts 26 + 33b; I4 is `NOT_EVALUATED`, **not** `NOT_APPLICABLE` (§6.1.2 boundary 3) |
| T38-05b | as T38-05, **and** I4 actually ran and disagreed | {F10} | F10 | `CANONICALISATION_REJECTED` | `INVALID_RUN`, `ITEM_SET_MISMATCH` retained (facts 26 + 27); **no** 33b |
| T38-06b | as T38-06a **and** abnormal termination established | {F10, F11} | F11 | `F11` | `INVALID_RUN`, `TERMINATION_ABNORMAL` retained |
| T38-07 | baseline complete and verified, no refusal ground, gate **never invoked**, exit 0, exit record verified | {F11} | F11 | `F11` | `INVALID_RUN`, fact 33b naming `GATE_INVOCATION` — **`VALID_RUN` unreachable** |
| T38-08 | gate invoked, P1/P2/raw complete, normal exit, **baseline record absent** | {F11} | F11 | `F11` | `INVALID_RUN`; the missing baseline supports **no** contamination claim in either direction, and all other valid evidence is retained |
| T38-09 | a frozen execution tool's identity is verified to differ from its §11 registration, and the changed tool produces identical canonical bytes | {F08} | F08 | `F08` | `INVALID_RUN` — **not** F11; an unverifiable tool identity would be 33a instead, and a changed `freeze builder` fires nothing |
| T38-10 | only arm B is internally inconsistent; A0, A1 and A2 agree across both repetitions | — *(batch-level)* | — | — | batch `NON_REPRODUCIBLE` via F09, with **no** F06/F07 forced |
| T39-01 | `gate_path_passed` present but **unverifiable**, everything else complete | {F11} | F11 | `F11` | facts `{33a}` only — **no** fact 20, **no** 33b, **no** F08; the comparison is `NOT_APPLICABLE` |
| T39-01b | path evidence complete and verifiable, the conformance comparison **never executed** | {F11} | F11 | `F11` | facts `{33b}` naming the path comparison — the field problem and the skipped comparison are different facts |
| T39-02 | a **non-identity** member is repeated, the registered decoder rejects the object | {F10} | F10 | `CANONICALISATION_REJECTED` | facts `{26}`, I4 `NOT_APPLICABLE`; **no** 25b and **no** 33b from the same rejection |
| T39-02b | an **identity** member is repeated, the registered decoder rejects the object | {F10} | F10 | `CANONICALISATION_REJECTED` | facts `{26}`; **no** 27 and **no** 33b — no identity set was ever formed to compare |
| T39-03 | the three pre-call fields correct, step 4 never happened, normal exit | {F11} | F11 | `F11` | fact 33b naming `GATE_INVOCATION`; the pre-call fields do not establish invocation |
| T39-03c | as T39-03 but the record **cannot establish** whether the call happened | {F11} | F11 | `F11` | same fact and same code, but the name is `GATE_INVOCATION_VERIFICATION` — "could not be established" must not be reported as "did not happen" (§6.4.2 consequence 4) |
| T39-03b | execution **entered** the call, verified in-call exception, P1 absent | {F10, F11} | F11 | `OBSERVATION_MISSING` | invocation **established**; the run is judged on its actual P1/raw/termination facts and **must not** be classified as an unexplained non-invocation |
| T39-04 | gate not invoked, P2 handler **already registered**, normal exit, P2 record absent | {F11} | F11 | `OBSERVATION_MISSING` | facts `{19, 33b}` — both, unioned |
| T39-04b | as T39-04 but the P2 handler was **not yet registered** | {F11} | F11 | `F11` | fact `{33b}` only; a point that never existed is `not applicable`, so fact 19 does not fire |
| T39-05 | a current execution tool's hash differs from the registered manifest entry | — *(freeze-time)* | — | — | freeze-consistency check **fails**; if the mismatch is verified at run time it is **F08** under fact 2a. Measured today: `tools.decide` registered `e0285eb0…` vs actual `8e3511ea…` (v3.9), `471bb558…` (v3.10), `030ff047…` (v3.11), `0ee5ef4e…` (v3.12), `991e1b9a…` (v3.13) |
| T310-01 | launch confirmed, all pre-call fields and path conformance verified, exit 0, **invocation unverifiable**, P1 absent, P2 registered and complete, raw absent | {F11} | F11 | `F11` | facts `{33b}` naming `GATE_INVOCATION_VERIFICATION`; **no** fact 18, **no** 25a, and never `GATE_INVOCATION` |
| T310-01b | as T310-01, P2 registered and its record absent | {F11} | F11 | `OBSERVATION_MISSING` | facts `{19, 33b}` — the independently established P2 requirement survives; primary fact 19 |
| T310-02 | invocation established **not invoked**, P2 registration evidence present but **unverifiable**, P2 record absent | {F11} | F11 | `F11` | facts `{33a, 33b}`; **no** fact 19 — P2 absence may not infer registration or non-registration; primary fact 33a, `uncovered_fields = {P2_HANDLER_REGISTRATION: unverifiable}` |
| T310-02b | as T310-02, registration evidence **required but absent** | {F11} | F11 | `F11` | facts `{33a, 33b}`, primary fact 33a; the quality `absent` is kept distinct from `unverifiable` in the report |
| T311-01 | **verified invocation**, P2 record **absent**, registration evidence **unverifiable**, every other field legal and complete | {F11} | F11 | `OBSERVATION_MISSING` | facts `{19}` **alone**, primary fact 19; **no** 33a for the registration field — the applicable stage already established the obligation (C311-1) |
| T311-01b | as T311-01, registration verified **`not_registered`** while the invocation is verified | {F11} | F11 | `OBSERVATION_MISSING` | facts `{19}`; a verified non-registration does **not** waive the stage-established obligation, and the run is never `VALID_RUN` |
| T311-01c | as T311-01, registration evidence **never recorded at all** | {F11} | F11 | `OBSERVATION_MISSING` | facts `{19}`; silence is neither `registered` nor a licence to drop the requirement, and creates no 33a for the same point |
| T311-01d | verified invocation, **P1** record absent, the **P2 handler-registration evidence** varied over all four registered states | {F11} | F11 | `OBSERVATION_MISSING` | facts `{18}` in every case — the table no longer cross-controls fact 18, and the decision procedure consults no registration field for P1 at all. The generic `handlers[point]` key is an internal parameter of the synthetic harness with no registered P1 counterpart, and its inertness is asserted separately |
| T311-SCOPE | verified **non**-invocation, P2 absent, registration evidence unverifiable | {F11} | F11 | `F11` | facts `{33a, 33b}`, unchanged: where the stage does not establish the requirement, the registration evidence still decides applicability |


**What the executable form covers, stated as the bounded claim it is.** The table above registers the
per-run states; the test suite asserts them and additionally carries a number of sub-assertions the table
does not enumerate (they test one property of a main state each, and are labelled with a `b`/`c`/`d` suffix).
The executable form reports the skipped check in `named_check` (the one the primary finding is about) and
in `incomplete_checks` (all names the record supports), and the defective 33a field in `uncovered_fields`
together with its evidence quality (`absent` / `unverifiable`), so the two qualities never collapse into
one. Every name list is sorted, so a report is reproducible without depending on the order facts were
supplied in (§8 of the v3.10 review; no freeze condition is attached to it). The suite asserts that none
of these report fields can alter the failure set, the verdict or the primary code — the invariance
required by §6.4.2 consequence 4 — and that the 33a/33b tie is decided by the registered sub-order rather
than by input order.

**Five registered states are deliberately not per-run synthetic tests, in two groups** (C38-4):

| group | entries | where the normative statement actually lives |
|---|---|---|
| **Stage II** batch conditions | `T36-15`, `T36-16`, `T36-17` | §9.3 — the comparison rules that decide them; they are batch outcomes, not per-run verdicts |
| **mathematical argument** | `T37-10`, `T37-11` | the exhaustive four-pair argument; the **normative** statement of the four-pair comparison is in **§9.3**, not §8 (§8 classifies failures) |

Two further entries sit on the same boundary for a different reason, and are marked in the table: **T38-02**
is a **freeze-stage** state (a sort-key collision stops the freeze and produces no per-run fact at all),
and **T38-10** is **batch-level** (a single arm's internal inconsistency, decided by F09 rather than by any
per-run rule). **T39-05** is the third case of that kind and is explicit: it is a **freeze-consistency**
check, not a per-run state. Its run-time form — a verified mismatch between an execution tool and its §11
registration — is fact 2a → F08 and *is* asserted; what is not a per-run test is the freeze-stage
comparison against the manifest, which stops a freeze rather than generating a run verdict. Reporting any
of these eight as ordinary per-run tests would misdescribe what they prove.

**Two layers of coverage are asserted separately (C38-4).** A test whose input is already a fact set
cannot show that the evidence-to-fact step is right. v3.8's `primary_fact == CHECK_NOT_COMPLETED`
assertion was of exactly that weaker kind: with `facts = {33b}` as the input it demonstrates only that
the composer selected the fact it was handed. The two layers are therefore tested apart:

1. **evidence → facts.** The input is an evidence state — raw availability and parse outcome, identity
   extractability, frozen-inventory availability, I4 completion state, launch and exit records, baseline
   presence, gate-invocation establishment — and the assertion is on the **fact set produced**. This is
   what shows v3.7's gap is closed: a state where every raw field is present, every identity is
   extractable and I4 is `NOT_EVALUATED` must produce fact 33b, with 33b never handed in.
2. **facts → failure set → primary → verdict.** The input is a fact set, and the assertions are the
   composition rules, the registered total order, the same-F reason order and the `VALID_RUN`
   conjunction.

**The section has an executable form.** `dist/observer/decide.py` implements facts 1–33, the
subsumption rule, the total order, the same-F reason order, the reason fallback, the `VALID_RUN`
conjunction and the per-observation incoherence refusal.
`dist/observer/test_decide_synthetic.py` asserts every Stage I state listed above plus the properties a
row table could not have: every Stage I code reachable (F02 included), no single fact yielding
`VALID_RUN`, and — over all 1024 subsets of a ten-fact representative set — the empty subset yields
`VALID_RUN` with **no** primary while **each of the 1023 non-empty coherent subsets yields exactly one
primary**, always the minimum under the registered order, and **exactly one primary reason**, always the
one from the lowest-numbered contributing fact. It also permutes the input order and asserts that
`failure_set`, `primary`, `primary_reason`, `all_reasons` and `verdict` are unchanged. The same script
transcribes v3.5's row logic and asserts that it produces two verdicts for state 1, and v3.6's reason
sentence and asserts that it produces two admissible primary reasons for the same state — so each defect
being fixed is demonstrated by a failing assertion rather than described.

The prose and the implementation are separate artefacts that must agree; where they disagree, this
section governs and the implementation is the defect. Neither is permitted to introduce an F code or
a fact that is not in the §7 list.

### 6.2 Pre-run baseline, and what it protects against

Before `runpy.run_path`, the observer records and **verifies**:

1. the full `sys.modules` key list — and **required: it contains no module whose name is in S3**
   (§5.1). If the observer itself or the environment has preloaded one, that is F05, because the
   run's identity record would no longer be attributable.
2. the full `sys.path`, `os.environ`, `PYTHONPATH`, `PYTHONHOME`, `PYTHONHASHSEED`, cwd.
3. the researcher's own observation tooling **does not import any module in S3**; this is checked by
   the same assertion as (1).

**What the baseline must not check (R10a).** It must not compare against S1's file inventory or
against the 21 inventory basenames. `sys.modules["__main__"]` exists in every Python process, and
`runpy.run_path(..., run_name="__main__")` replaces it with the gate under test. A baseline keyed on
inventory names would refuse every run for a reason unrelated to core loading — and after
`run_path`, it would be flagging the gate itself. The baseline uses S3 and only S3. Modules whose
resolved path lies under either `mcp_server` directory are handled by S2 at P1/P2 (§6.3), not by the
pre-run baseline.

### 6.3 What the record supports

Adopted from the ruling's R02-B, with P1/P2 substituted:

> The registered observation points establish the observed protected-module identities at those
> points. They do not establish continuous absence of transient mixed loading between them. The
> A0/A1 comparison tests copy fidelity under the registered observation conditions and does not
> independently identify observer effects.

**A0→A1 cannot bound observer influence.** A shared observer effect appears in both arms and cancels
in the comparison. Observer effect is recorded as **unquantified**. Report classes, never merged:

| class | meaning |
|---|---|
| `OTHER_SIDE_OBSERVED` | a protected module resolving under the other side's directory |
| `NAME_SHADOWING` | a module whose name is in S3 resolving outside both protected scopes |
| `IDENTITY_REPLACED` | a protected module's identity differing between P1 and P2 |
| `SAME_SIDE_SET_CHANGED` | a same-side protected module appearing or disappearing between P1 and P2 — fails under the conservative rule, never written as mixed loading |
| `EVIDENCE_MISSING` | a registered point produced no record |

`NAME_SHADOWING` is listed here and in §7 F04 because §5.1 assigns name shadowing to F04 while
v3.2's F04 enumerated only the other three classes. That gap is now closed in both places.

Every class in this table is a statement about **module identity at P1/P2**. None of them is a
statement about module contents, attributes or in-memory state — see the runtime mutation boundary,
§3.1.

### 6.4 Recorded per run — evidence source and verification method

| recorded | source | verification |
|---|---|---|
| gate file executed | captured **before** `run_path` (§6.4.1) | vs §5.1 expected copy identity |
| target entry module | `kb.__file__`, `kb.__spec__.origin`, `realpath`, SHA-256 | equals the frozen absolute path and SHA-256 of that side's `eyekb_core.py` (§7 F03) — **not** a directory-prefix test |
| protected modules in `sys.modules` | scan at P1 and P2 | vs S2/S1 and vs each other; `normal` requires the full conjunction of §5.1 |
| configured knowledge base | resolved `EYEKB_ROOT` + SHA-256 of named dbs | configuration-derived evidence only (§3) |
| environment | pre-run baseline (§6.2) | vs §4.3 |
| input integrity | pre/post SHA-256 (§4.3) | equality required |
| output | `raw_output_sha256`, `canonical_payload_sha256` | recorded |

#### 6.4.1 When the executed-file identity is taken, and why it cannot be taken later (R11a)

v3.2 wrote "observer reads `sys.argv[0]`, hashes it". `runpy.run_path` restores `sys.argv[0]` when
it returns, so an observer reading it at P1 could hash **its own** path and record the observer as
the gate. The identity is therefore captured at four ordered steps, as three separate evidence
fields — no additional observation point is introduced:

| step | who | evidence | what it can support |
|---|---|---|---|
| 1 | controller | `gate_path_declared` — from the arm's registered configuration, before launch | what the run was *told* to execute |
| 2 | observer | `gate_path_passed` — the exact argument, before the call | what was actually passed to `runpy` |
| 3 | observer | `gate_sha256` — computed from `gate_path_passed`, before the call | the file's content at launch time |
| 4 | — | `runpy.run_path(gate_path_passed)` is invoked | — |

**`gate_path_passed` must be taken immediately before invoking `runpy.run_path`, inside the wrapper,
using the exact argument that will be passed to the call.** v3.3 said "immediately before `run_path`
returns control", which is a different event. It cannot serve as a pre-launch rule, and it cannot be
obtained at all when `run_path` never returns — which is precisely the case this evidence exists for.
That wording is withdrawn. The three fields are written separately; none is inferred from another.

P1 and P2 may not be used as sources for `gate_path_*`. A run whose `gate_path_passed` is absent is
`OBSERVATION_MISSING` and F11 — it is not reconstructed from `argv[0]` at P1.

**The `sys.path` claim is narrowed to what the records support (R11a, problem 3).** §4.3 previously
required the path "before the annex A line and again after the insert". No observation point in this
design can establish the state at those two adjacent instants inside the gate, and A0/A1 do not apply
annex A at all, so that requirement described evidence the design does not collect. §4.3 is amended
to match the four moments actually recorded:

| evidence | moment | supports |
|---|---|---|
| `sys.path` | controller, pre-launch | the controller's own path state — **not** the measured interpreter's |
| `sys.path` | observer, immediately before `run_path` | the measured interpreter's path at launch |
| `sys.path` | P1 | the measured interpreter's path state **when `runpy.run_path` has returned to the observer** |
| `sys.path` | P2 | the path state after gate cleanup handlers have run |

The controller's own `sys.path` does **not** represent the measured interpreter's `sys.path`; they are
different processes. A claim of the form "`sys.path` contained X during scoring", or "the annex A
insertion was observed as it happened", is not supported by any of these records and must not be made.
No gate-internal instrumentation is added to close the gap: that would be a new perturbation, and the
required action was to narrow the sentence, not to widen the instrument.

**What establishes `gate_invocation_established` (C39-3).** v3.9 made `VALID_RUN` depend on this state and
exercised the decision procedure against it, but never registered **which obtained evidence makes it
true**. The first three steps above produce their evidence *before* the call; the fourth step **is** the
call, so the pre-call fields cannot
establish it, and equally a missing P1 record cannot refute it. The rule is:

> `gate_invocation_established` requires verifiable evidence attributable to the registered run that
> execution **entered** the registered `run_path` call. Pre-call path and hash records alone do not
> establish it, however complete and consistent they are. A verified return from the call establishes it.
> Verified evidence of an exception arising **during** the call may also establish it. Absence of a P1
> record does not establish non-invocation.

Three states are registered, and only the first can reach `VALID_RUN`:

| state | established by | what it supports |
|---|---|---|
| `established` | a verified return from `run_path`, or verified evidence of an exception raised during the call | invocation happened; P1/raw/termination facts are assessed normally |
| `established not invoked` | positive evidence that execution did not enter the call — the observer returns normally before step 4 with no exception and no refusal ground | the gate was **not** invoked; fact 33b names `GATE_INVOCATION` |
| `unverifiable` | the run's evidence cannot decide whether the call was entered | **only** "gate invocation could not be established from the available evidence" — **never** "the gate was never invoked" |

The third state shares F11 with the second but must keep a different evidence statement. Reporting
"never invoked" from evidence that merely fails to show an invocation is the same error as reporting a
location from a path that could not be verified: it asserts something the record does not contain. A
refusal ground still decides its own code under Step 0 and does not acquire F11.

This is an evidence-to-state rule, not a demand to instrument the gate: no P3 point, no gate-internal
probe and no change to any gate is introduced by it.

---

#### 6.4.2 Completion evidence for every applicable Stage I verification (C38-2)

Fact 33b has two quantifiers that v3.8 had left inconsistent: its source column pointed at a `§6.4.2`
that did not exist, and its predicate ranged over *a required and evaluable Stage I check* while
`§5.4.1` registers only four identity checks. This subsection closes both. The rule is:

> **Completion evidence is required for every applicable Stage I verification**, including evidence
> acquisition and comparison checks whose successful completion is **not** established by the presence
> of their input fields alone.

The clause after the comma is the substantive one. Every check that consumes recorded fields — an input
integrity comparison, a gate execution-path conformance check, a directory-member comparison — can have
**all** of its inputs present and equal while the comparison itself was never performed. Presence of
fields is evidence that a field was written; it is never evidence that a comparison over that field ran.
Where completion is claimed, the record states which check completed and how the completion was
established.

Completion may be recorded **per check family**, provided one family's `PASS` covers every applicable
member of that family. The families are:

| family | what its completion evidence must cover |
|---|---|
| frozen object checks | the originals, the registered copies, and the applicable frozen tool identities |
| configuration checks | the §4.3 environment and execution configuration |
| input integrity | the pre/post input-integrity comparison |
| baseline | the §6.2 pre-run baseline |
| gate execution identity | the path actually passed, and its content identity |
| protected inventory | the S1 hashes and the directory membership |
| runtime identity | S2/S3, entry identity, the P1↔P2 comparison |
| observation evidence | P1/P2 availability and verification |
| raw admissibility | the §5.4 and §9.1 raw rules |
| identity multiset | `§5.4.1 I4` |
| canonical construction | the §9.1 construction |
| lifecycle evidence | launch, exit, and manifest evidence |

Four consequences are registered:

1. **A family's `PASS` is not inferred from its inputs.** A correct set of hash values does not show
   that the hashes were compared; a present `gate_path_passed` field does not show that it was compared
   against the registered path.
2. **A missing member of an applicable family cannot be covered by the family's other members.** The
   family-level record is a convenience for reporting, not a licence to treat one member's completion as
   another's.
3. **A `NOT_APPLICABLE` family never enters fact 33b**, and a family that could not run because its own
   prerequisite evidence is absent is reported under that evidence's fact (§6.1.2 boundary 1), not here.
4. **Fact 33b names the specific check** (C39-3). A finding that says only "some check did not complete"
   is not decidable by the reviewer and not attributable by us, so the name is part of the finding. The
   name is **report metadata, never an additional fact**: the fact table stays atomic (33b and nothing
   else), the failure set, the verdict and the primary code are unchanged by it, and a suite that hands
   names in and then compares failure sets must show exactly that invariance. The name is read off the
   same completion record that establishes the incompleteness — it is not chosen afterwards. Where the
   skipped check is the gate invocation, the two states carry **different names**: `GATE_INVOCATION`
   when the run establishes that the call did not happen, and `GATE_INVOCATION_VERIFICATION` when the
   record cannot establish whether it happened. Both fail closed under the same fact and the same code;
   the name is what prevents the second from being reported as the first.

No experimental check, observation point, run or column is added by this subsection: it makes
already-registered checks carry verifiable completion evidence, which is what fact 33b requires in order
to be decidable rather than a blanket `F11`.

---

## 7. Hard failures

This section defines what each F number **means**. It does not decide verdicts: which codes fire for a
given evidence state, and which one is primary, is read off the single normative decision procedure in §6.1.2.

| # | condition | detector | stage |
|---|---|---|---|
| F01 | unauthorised **on-disk** modification of a gate, a core, or **any file in S1**, or an un-frozen protected source file inside a registered scope | pre/post SHA-256 of the four gate originals and both cores (**this covers gate originals, which are not S1 members — fact 32**); **plus every S1 file re-hashed at P1 and P2 against its frozen hash** (catches a same-side sibling edited in place, which a directory-prefix rule cannot); **plus a directory-member comparison of `*.py` only** against the frozen member set (§5.5) — re-hashing 21 files cannot detect a 22nd | I |
| F02 | a gate copy differs from the **expected copy identity registered for that arm**: A1 requires byte identity with the registered original; A2 and B require the exact registered annex A transformation and no other byte difference | byte diff against the per-arm expected copy identity frozen in §5.1 | I |
| F03 | loaded target entry is not the intended object | `realpath(kb.__file__)` **equals the frozen absolute path of that side's `eyekb_core.py`**, and its SHA-256 equals the frozen hash — not "resolves under the right directory", which would admit any other file in the same directory | I |
| F04 | `OTHER_SIDE_OBSERVED`, **`NAME_SHADOWING`**, `IDENTITY_REPLACED`, or `SAME_SIDE_SET_CHANGED` under the conservative rule | §6.3 classes | I |
| F05 | identity record unobtainable — an observed module's location cannot be verified at all, **or** a verified location inside an S2 scope has no frozen source identity corresponding to it, **or** the expected entry is absent from a complete record, **or** the pre-run baseline contained a module whose name is in S3 | §6.1 termination table; §6.2 assertion 1; facts 14–17 | I |
| F06 | A0 vs A1 differ | §9.3 | **II** |
| F07 | A1 vs A2 differ, or A0 vs A2 differ | §9.3 | **II** |
| F08 | frozen input, config or environment changed without approval — including `EYEKB_GATE_CORE_ROOT` set to empty, cwd shadowing a module name in S3, any pre/post input hash mismatch, **the actual gate execution path not resolving to the path registered for that arm even when both files are byte-identical (fact 2b)**, or **a registered execution tool whose verified identity differs from its §11 registration (fact 2a)** | §4.3 checks; **§6.4.1 gate execution-path conformance (fact 2b), compared against the frozen path registered for that arm rather than field-to-field**, because two manifest fields can both be filled with the same wrong value; **§11 registered tool identities (observer, canonicaliser, decision procedure)** — an unverifiable tool identity is 33a and an unperformed comparison is 33b, not this code; a changed `freeze builder` fires nothing | I |
| F09 | one arm's two repetitions differ on the canonical payload | §9.2 | **II** |
| F10 | gate aborts, item missing or extra, unexpected payload field, non-finite or non-convertible number, output incomplete, parse failure | §5.4 raw whitelist; §9.1 rules; §6.1 table | I |
| F11 | output overwritten, run record or observation record missing (`OBSERVATION_MISSING`), evidence chain broken, manifest missing, **an established launch whose required exit record is missing (`TERMINATION_UNKNOWN`, fact 21a)**, **a launch attempt established not to have created a child (fact 21b)**, **an applicable evidence field required by this document absent or unverifiable with no more specific fact covering it (fact 33a)**, **a required and evaluable Stage I check not completed or whose completion cannot be verified (fact 33b)** — including a registered gate invocation that was due and never happened, a baseline that was due and absent, and an input-integrity comparison never performed while all its fields were present — or **a tool-construction defect: a field §9.1 does not register, or an admissible field with no rendering rule (facts 30–31)** | controller launch-outcome and exit records (§5.2), `run_id` uniqueness, §6.4 field inventory, **§6.4.2 completion records for every applicable Stage I verification** | I |
| F12 | scoring rule, tolerance, canonicalisation altered to explain a result | this document's SHA-256 before every run | I |

**Which failures stop execution, and which wait for the batch (R07a).** The stage column is not
decoration. v3.2 registered F09 as a hard failure and separately wrote "a stop halts the affected
qualification", and together those two sentences destroyed the classification they were meant to
protect: the first discrepancy between two repetitions would halt the batch after two runs, so
`§9.4 Stage I I1` would never be satisfiable and the batch could only be `INCOMPLETE` —
`NON_REPRODUCIBLE` would be unreachable by construction. The rule is therefore:

- **Stage I failures (F01–F05, F08, F10–F12)** are per-run integrity failures. They invalidate *that
  run*. The affected comparison may not proceed, and a run that failed Stage I is `INVALID_RUN`.
- **Stage II conditions (F06, F07, F09)** are batch-comparison outcomes. They are evaluated **only
  after all eight runs of a batch have been registered**. Discovering a comparison difference early
  does **not** change the registered eight-run plan, does not reduce the run count, and does not
  authorise skipping the remaining runs.
- "Stopping at the first match" in Stage II governs only which **final class** is issued under the
  §9.4 priority order. It never suppresses the recording of other conditions that were actually met:
  if a batch satisfies F09 *and* F07, both are recorded and the priority order picks the issued
  class.
- A batch that later becomes `INCOMPLETE` for an unrelated reason **keeps** the observed repetition
  discrepancy in its record. Evidence already observed does not disappear because the batch failed
  for another reason.

A Stage I stop halts the affected run and its comparison. Logs are kept, the cause may be
investigated without changing conditions, and a stopped run may not be deleted or retried
selectively. A Stage II finding halts nothing until the batch is complete.

**Entry-module precedence, split by what was actually established (R10b, C35-2).** v3.3 said in §5.1
that a wrong-side module is F04, and in this section that a wrong-side *entry* module is F03. Both
descriptions of the same event cannot stand, because two observer implementations could then emit
different F-code sets for identical evidence, which is astra's second falsification condition for
R10b.

v3.5 closed that by precedence but left a second intersection open, and astra's counterexample is
exact: a module named `eyekb_core` that **is** that arm's entry, has a name in S3, resolves to a
**verified** path outside both protected scopes, and has **no frozen S1 counterpart**. Two
sentences applied to it — "entry module resolving outside both scopes → F03" and "no frozen S1
counterpart → F05, it does not become F03". The defect was in the vocabulary, not the priority: 
"no handle on the location" and "here is the location, and it is not a frozen object" were both
being called *identity unavailable*.

The decision is now two independent questions, and this table is the only rule:

| location established? | relation to the frozen scopes | module role | failure contributed | evidence labels | strongest claim |
|---|---|---|---|---|---|
| **no** — cannot be verified at all | unknown | any | **F05** | — | identity could not be determined; **no location statement** |
| yes | outside **both** protected scopes | **that arm's entry**, name in S3 | **F03** | `NAME_SHADOWING`, `counted_as_f04 = false` | the entry resolved to a verified location outside both scopes |
| yes | outside **both** protected scopes | non-entry, name in S3 | **F04** | `NAME_SHADOWING` | a name in S3 resolved outside both scopes |
| yes | inside a **permitted S2** scope, verified, but the path is **not** the registered entry path | **that arm's entry** | **F03**, plus **F05** when no frozen source identity corresponds to it | — | the entry was a verified file that is not the registered one |
| yes | inside an **S2** scope, but no frozen source identity corresponds to it | **non-entry** | **F05**, plus **F04** when fact 10 also holds for the same observation | — | the observed path is recorded; it could not be tied to a frozen identity |
| yes | on the **frozen wrong side** | **that arm's entry** | **F03**, plus **F05** if no frozen source identity corresponds to it | `OTHER_SIDE_OBSERVED`, `counted_as_f04 = false` | the entry was not the intended object |
| yes | on the **frozen wrong side** | non-entry | **F04**, plus **F05** if no frozen source identity corresponds to it | `OTHER_SIDE_OBSERVED` | that module came from the other side |

This table says which failure each observation **contributes**; it does not name the primary. The
primary is §6.1.2 Step 3's business, and this column used to say "primary F", which is how an entry
verified as the wrong file inside its own S2 came to be reported as F05 alone while §6.1.2 said
`{F03, F05}`.

The worked example astra required (T37-02) is therefore stated after the table rather than inside it:

```text
entry module, verified inside its own S2, path is not the registered entry path, no frozen source identity
facts        = {9, 15}
failure set  = {F03, F05}
primary      = F03          (F03 precedes F05 in the registered order)
primary reason = F03        (fact 9 carries no dedicated reason code)
```

Two empty intersections that v3.8 still carried are gone with this table. A row that added **F05 when
fact 15 holds** to a location **outside both scopes** can never match, because fact 15 requires the
location to be inside an S2 scope and the same observation cannot be both; the document had already
registered `8/15` and `11/15` as incoherent, so those rows contradicted its own incoherence table. The
same applies to the non-entry row that added F04 when fact 11 holds. Facts established by **different**
observations continue to be unioned.

Three consequences are registered explicitly, because each was reachable under v3.5:

1. **F05 is about frozen source identity, not about whether a location was verified.** A verified
   location **outside both protected scopes** does not trigger F05 solely because no frozen S1
   counterpart exists — that is F03 or F04 per the table. **Within an S2 scope, a verified location for
   which the required frozen source identity cannot be established triggers F05, and the observed
   location is retained.** An entirely unverifiable location also triggers F05, without any location
   claim. v3.5 wrote "a verified location is never F05", which flatly contradicted its own fourth row
   and is withdrawn: the two rows it excluded are exactly the S2-broader-than-S1 case the document
   registered on purpose.
2. **`OTHER_SIDE_OBSERVED` requires the other protected directory, and does not require hash
   availability.** A module resolving *outside* both scopes satisfies `NAME_SHADOWING` only; it may not
   be given `OTHER_SIDE_OBSERVED` on the strength of being outside. Conversely, a verified wrong-side
   location establishes `OTHER_SIDE_OBSERVED` independently of whether both hashes could be obtained:
   hash verification and frozen-source identification are separate predicates, and requiring both
   hashes would silently delete a genuinely established F04 whenever the hash lookup failed. Entry
   de-duplication handles only the F03-versus-F04 attribution over the same object; it does not swallow
   an independently established F05.
3. **The general codes are not stacked on the entry.** A single observation may satisfy several
   predicates — astra's case satisfies three — and all satisfied predicates are **recorded**, but
   the entry takes F03 and the general facts are marked `counted_as_f04 = false`. A recorded label
   is never dropped, and never read as a counted failure.

The five states astra required to agree across chapters resolve as follows, and §6.1.2 is the only
place that decides them:

| state | failure set |
|---|---|
| entry, outside both scopes, verified, no S1 counterpart | `{F03}` |
| non-entry in S3, outside both scopes, verified | `{F04}` |
| non-entry, inside the same-side S2, no frozen identity | `{F05}` |
| non-entry, inside the other-side S2, no frozen identity | `{F04, F05}` |
| location entirely unverifiable | `{F05}`, no location claim |

Independent facts about **different objects** still stack, because they are different findings: a
protected source file differing from its frozen hash is F01 and coexists with an F03 about the entry.
A `.so` or subdirectory module observed inside a protected directory with no S1 identity is F05 and
never becomes F01, because F01 is a statement about the 21 registered source files and their
directory members.

---

## 8. Comparison pairs and failure classification

| observation | pair | classification |
|---|---|---|
| repetition mismatch within an arm | A0r1/A0r2, A1, A2, Br1/Br2 | F09 |
| copying effect | A0 vs A1 | F06 |
| parameterisation semantics | A1 vs A2 **and** A0 vs A2 | F07 |
| target switch | qualified A2 vs qualified B | §9.4 B3/B4 |

Not failures by themselves: repository artefact hash equal to serving; different; repository score
lower; higher; identical; a single-item difference; the two `eyekb_core.py` files differing.
**A missing B-side item is a completeness problem (F10).** `partial` (total equal, per-item verdicts
divergent) is a descriptive label only — never a class, and it cannot let an A-arm pass.

---

## 9. Canonical payload, repetition, comparison, classification

### 9.1 The canonical payload, closed (C2 / R09b)

**This is the only normative definition of the construction.** §5.4 defines the raw whitelist and
explicitly does not restate this. The implementation is `dist/observer/canonicalise.py`, whose
source SHA-256 is frozen in `FROZEN_INPUTS.json`; where this section and the implementation differ,
that is a defect in one of them and neither is quietly preferred — it stops the freeze.

**Envelope. Exactly three top-level keys, both gates. No gate-specific top level.**

```text
{
  "schema": "<gate>.v2",
  "rows":   [ [identity, <evidence in the declared order>], ... ],
  "agg":    { <every whitelisted non-row, non-excluded field> }
}
```

`agg` is the reduced top level, not a curated list of "aggregates". For GATE153 it holds
`total, correct, acc, by_src, by_study`; for GATE82 it holds `mode, collapse, total, n, acc, sets`.
This is a deliberate change from v3.3, which placed `mode` and `collapse` at the payload's top level
for GATE82 only. One envelope and one structural rule cannot drift the way two can; `mode` and
`collapse` affect the score and must be inside the hashed bytes either way. Recorded as a change,
not as a silent fix.

**Sorted-key enumeration, so neither gate's row layout is implied:**

| gate | `schema` | identity (position 0) | evidence, in order |
|---|---|---|---|
| 153 | `g153.v2` | `[study, ct]` | `want, n, pred, ok, top3, tissue` |
| 82 | `g82.v2` | `[probe, cluster]` | `truth, tg, n, purity, pred, ok, top3, genes, tissue` |

**Identity.** A **list** of exactly the declared keys, in the declared order, each element a JSON
string. The sort key `"|".join(identity)` is **derived and not stored**. Multiplicity (I1), sort-key
uniqueness (I2), element types (I3) and the per-run multiset check (I4) are the four separate checks
of §5.4.1. No `str()` coercion is applied to identity values; `None`, numbers, booleans, lists and
empty strings are F10.

**Excluded by name, both gates:** `topn`, `twin` (GATE153 only, the only gate that has them). They
are dropped from the payload, and **changing only them must leave `canonical_payload_sha256`
unchanged** — astra FC2. No other field is excludable. Combined with §5.4 rule 5, an unregistered
field can never take this route out.

**The raw type domain of every retained field is closed and normative (R09a, Option A).** Rendering
"type-directed from the lexical form" was not enough on its own, and v3.4 was refuted by a concrete
counterexample: with floats carried as `repr` strings, a retained field holding the float `1.0` and
the same field holding the **string** `"1.0"` both rendered `"1.0"`, so two admissible raw inputs
produced identical canonical bytes. No hash collision is needed — the payloads were already equal
before hashing. That is FC1 failing, and it is a specification hole: the v3.4 text never said which
JSON types are admissible at a retained position.

The closing condition, registered verbatim:

> For any two admissible raw inputs that differ in a retained value or its registered JSON type, the
> canonical payloads shall differ, except where an equivalence is explicitly preregistered. A type
> mismatch outside the admissible domain shall be rejected as F10 before canonicalisation.

The admissible domain is declared per field, extends to nested aggregate leaves, and is enforced
before any rendering. **A field admits exactly one JSON type**, so a float and a string that print
the same can never meet in the payload:

| gate | field | admissible raw type | canonical rendering |
|---|---|---|---|
| 153 | `want`, `pred`, `tissue` | string | as-is |
| 153 | `n` | integer | integer |
| 153 | `ok` | **boolean** | `true` / `false` |
| 153 | `top3` | list of `[string, integer]` | order kept |
| 153 | `total`, `correct` | integer | integer |
| 153 | `acc` | float | `repr` as a JSON string |
| 153 | `by_src[*]` | exactly `{groups, ok, cells}`, each integer | as-is |
| 153 | `by_study[*]` | exactly `{groups, ok}`, each integer | as-is |
| 82 | `truth`, `tg`, `pred`, `tissue` | string | as-is |
| 82 | `n` | integer | integer |
| 82 | `purity` | float | `repr` as a JSON string |
| 82 | `ok` | **integer 0/1** | integer |
| 82 | `top3` | list of `[string, integer]` | order kept |
| 82 | `genes` | list of string | order kept |
| 82 | `mode` | string | as-is |
| 82 | `collapse` | boolean | `true` / `false` |
| 82 | `total`, `n` | integer | integer |
| 82 | `acc` | float | `repr` as a JSON string |
| 82 | `sets[*]` | exactly `{clusters, ok}`, each integer | as-is |

Consequences that follow from the table and are not separate rules: `1.0` is **F10** where an integer
is declared; `1` is **F10** where a float is declared; `"1.0"` is **F10** at every numeric position;
`true` is **F10** where `ok` is declared integer (GATE82) and `1` is **F10** where `ok` is declared
boolean (GATE153); a nested object whose leaf set differs from the declared one is **F10** in both
directions. The declaration is the rule — the fact that the present artefacts happen to contain
exactly these types is corroboration, not the source of the rule.

**Numbers are rendered type-directed from the JSON lexical form.**

**Measured on the artefacts, as corroboration of the declaration above.** 153 rows: `study`/`ct`/
`want`/`pred`/`tissue` string, `n` int, `ok` **bool**, `top3` list of `[string, int]`. 82 rows:
`probe`/`cluster`/`truth`/`tg`/`pred`/`tissue` string, `n` int, `purity` float, `ok` **int 0/1**,
`top3` list of `[string, int]`, `genes` list of string. The measurement is not the authority; it is
what tells us the declaration is the right one for these gates rather than an invented one.

Two consequences are registered rather than smoothed over:

1. **`ok` differs in type between gates** — `bool` on 153, `int` on 82. Both are carried as-is. `ok`
   is never compared across gates (§9.3 level 3 compares within a gate), so the difference cannot
   manufacture a false equality.
2. **v3.3's per-field exception for `top3[1]` is withdrawn.** It claimed the value is non-integer on
   both gates and must pass through `repr(float)`. It is `int` on both gates — 396/396 occurrences
   on 153, 242/242 on 82. Under the old rule the integer `10` would have been encoded `"10.0"` while
   §9.1's "int as-is" produced `10`: two compliant readings of one input, which is exactly FC5.
   There is now no per-field numeric exception at all; the type-directed rule covers every field.

**Shape is validated, not coerced.** `top3` must be a list of 2-element lists `[string, integer]`,
carried in **emitted order and never re-sorted**; `genes` must be a list of strings, order kept.
(The type table above said `[string, integer]` and this paragraph previously said `[string, number]`;
the two are now one statement, C35-1.)
`mode` must be a string and `collapse` must be a boolean — v3.3's `str(v)` / `bool(v)` coercion is
withdrawn, because `bool(1)` would have accepted an int where the gate emits a JSON boolean and
hidden a drift. A rendering rule that does not exist for a field is F11 (construction defect), not
a guess.

**The numeric equivalence domain, registered (C35-1).** v3.5 registered that each retained position
admits exactly one JSON type, and that closed the `1.0` vs `"1.0"` collision. It did not say what a
*retained floating-point value is*, and astra constructed the gap exactly: `0.5` and
`0.50000000000000001` are both legal JSON floats of the declared type, and under a "values compare
exactly" rule an implementer could legitimately read either "the decimal numbers differ, so F10" or
"the decoded values are equal, so the payloads are equal". A specification that admits either reading
has not decided the case. It is now decided, in the direction closest to the implementation and
without introducing `Decimal`:

> Integer and floating-point token classes are distinguished before rendering. A retained
> floating-point value is defined as the finite IEEE 754 binary64 value produced by the registered
> JSON decoder. Distinct JSON numeric spellings that decode to the same binary64 value are explicitly
> equivalent. Canonicalisation compares the resulting floating-point representations **without
> tolerance**. Non-finite decoded values are rejected as F10.

Signed zero is **not** collapsed: Python `repr` keeps `-0.0` and `0.0` as distinct renderings, and
that is registered as the behaviour rather than left to be discovered. This introduces no statistical
tolerance — floating-point representation equivalence and scoring comparison tolerance are separate
things, and the second remains absent.

**A repeated object member is F10 at parse time (C35-1).** The default `json` decoder keeps the last
occurrence of a repeated key, silently. Before the whitelist ever sees the object, a value could
therefore be overwritten — and two raw files differing only in member repetition would canonicalise
identically, one of them carrying a value the schema never examined. The registered decoder refuses a
repeated member, and refuses the non-JSON literals `NaN`, `Infinity` and `-Infinity`, because no
canonical form could represent them. Both are F10.

The four required semantics were run against the implementation:

| input | required | result |
|---|---|---|
| `0.5` vs `0.50000000000000001` | equal under the registered binary64 rule | **same canonical bytes** |
| `0.5` vs `0.5000000000000001` | different bytes | **different canonical bytes** |
| `-0.0` vs `0.0` | per the registered signed-zero rule | **different** (`"-0.0"` vs `"0.0"`), registered as such |
| `1e400` | F10, never enters the payload | **F10** (`non-finite`) |
| repeated member name | F10 at parse | **F10** |
| `NaN` literal | F10 at parse | **F10** |

None of these changed the bytes of a legal input: all three registered real artefacts still canonicalise
to `f75d1851…` (GATE153, `optic_v12`), `7f573b2b…` (GATE153, `panel_ops` baseline) and `36981c26…`
(GATE82), which is why `.v2` stands.

**Ordering.** `rows` sorted ascending by the derived sort key, compared by Unicode code point (not
locale). All object keys emitted sorted via `json.dumps(sort_keys=True)`. No tie-break exists: a
duplicate stops the freeze (I1) and a collision stops the freeze (I2).

**Serialisation.** UTF-8,
`json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False)`.

**Tolerance.** None. Values compare exactly on this representation.

**Version and the v1 supersession.** The payload schema string moved `g153.v1`/`g82.v1` →
`g153.v2`/`g82.v2` because the identity representation changed and therefore the bytes changed; a
schema version that does not move when the bytes move is worthless. No qualification run has ever
been executed, so no baseline, manifest or artefact references a `.v1` hash.

**A canonical hash without its raw input is not attributable (C35-7, and a defect found while fixing
it).** v3.5's table listed a `.v1` and a `.v2` hash per gate without naming the raw file, and the
prose beside it quoted `correct=139, total=153`. While checking that number against §5.7 the two did
not match, because §5.7 registers a **different** GATE153 artefact — `REGRESSION_BASELINE_153.json`,
which reports 143/153. Both artefacts are legitimate; the table simply did not say which one each
hash belonged to, and a reader could not have told. Every row below therefore carries its raw input
and that input's SHA-256, and every value is reproducible from the current tree (the `.v1` column from
`fc27eef:dist/observer/canonicalise.py`, the `.v2` column from the current file):

| gate | raw input | raw SHA-256 | `.v1` (superseded, do not use) | `.v2` (current) | rows | aggregate |
|---|---|---|---|---|---|---|
| 153 | `/mnt/D/EyeKB/plans/optic_v12_ab_20261214/out/g153_BASE_ON_P.json` | `4013bff0b980d213406d4b3619acea4cb9f4dbd596bcdd0e9f6128ddcbf1d5ef` | `dd5f26db03351d05828526daf824f21ba2cc4f0079e634dbcd0eb35285933e51` | `f75d18512854f900d6323bcde5463e1580ab6f490f438905c5afb4a10ec7aa64` | 153 | `correct=139`, `acc=0.908497` |
| 153 | `/mnt/D/EyeKB/plans/panel_ops_20261203/REGRESSION_BASELINE_153.json` — the §5.7 cross-validation artefact | `c0ac6a2b9d5bd9b6682b29a528c146c7b6d25980715a837f1d6eff2e9b494e73` | `144ffa4be4d5ae4960f237e4a1437fad2df2c6c21307d0c153f61e23cd992afb` | `7f573b2bc0ba4313d7fa8e6b50128e43926e7397ea4a73942bee327b0db705da` | 153 | `correct=143`, `acc=0.934641` |
| 82 | `/mnt/D/EyeKB/plans/optic_v12_ab_20261214/out/g82_BASE_ON_P.json` — the §5.7 cross-validation artefact | `231e6500a6bf6487f134650679f3618b2b57892637c149982a7dafffb2336cd9` | `9bc8990a137055f84edd75be5be3699ffbfef9516e28097d7211e7dbe31458fd` | `36981c26ce9950d5ff46c55b574189969bfa0a2ef591e306a16898fd38b124cb` | 82 | `correct=59`, `acc=0.719512` |

The two GATE153 rows are **two different historical artefacts of the same gate**, not two
measurements of one file: the `optic_v12` daily artefacts report 139/153, the `panel_ops`
`REGRESSION_BASELINE_153` reports 143/153, and 143/153 with `acc=0.934641` is the figure that matches
the Wave 1 `GATES_FINAL.json`. Neither is a correction of the other, and the qualification does not
depend on which of them is "the" GATE153 score — §5.7's comparison is field-level, not score-level.
Quoting a single canonical hash as "the GATE153 result" is what produced the mismatch; that phrasing
is withdrawn.

**The v1→v2 change is confined to what it claims.** Diffing the two payloads on the same raw input:
for all 153 and all 82 rows the evidence bytes (`row[1:]`) are identical, `agg` is identical, and
the old `row[0]` equals `"|".join(new_row[0])`. Only the identity representation and the `schema`
string changed. `agg` still reports `correct=139, total=153, acc=0.908497` for the `optic_v12`
artefact and `total=59, n=82, acc=0.719512` for the GATE82 artefact — the same values v3.5 recorded
for those two inputs, which is what "a representation fix, not a data change" means here. This is
**not** the Wave 1 figure: Wave 1 reported 143/153, `acc=0.934641`, and that belongs to the
`panel_ops` `REGRESSION_BASELINE_153.json` artefact (the `7f573b2b…` row above). The two are different
historical artefacts of the same gate; neither is a correction of the other.

**The six closing tests astra required for R09a, as run:**

| test | required | result |
|---|---|---|
| retained field `1.0` vs `"1.0"` | one side F10, or different bytes | **F10** on the string (`acc: declared float`) |
| nested aggregate leaf `1.0` vs `"1.0"` | same | **F10** both ways (`by_study[*].ok: declared int`; leaf-set check) |
| retained field `true` vs `1` | same | **F10** both ways (`ok` is `int` on 82, `bool` on 153) |
| retained field `1` vs `1.0` | same | **F10** on the float where int is declared |
| only an excluded field (`topn`, `twin`) changes | identical bytes | **identical** |
| same real artefact before/after the tightening | report byte difference and schema handling | **no byte change** on any of the three registered inputs: 153 `f75d1851…`, 153 (`panel_ops`) `7f573b2b…`, 82 `36981c26…`; `.v2` stands, no further version bump |

The suite is 33/33 on the current code and 11 of those cases fail on the v3.3 code. The last row is
the one worth keeping: closing the type domain did **not** move the bytes for legal input, because
the real artefacts already carry the declared types. A tightening that had changed the hash of a
legal input would have been a second definition smuggled in as a fix.

**Determinism is not correctness.** Two runs over the same raw file give the same hash (§9.2); that
establishes a pure function, not a correct one. Correctness of the construction rests on the
declared rules above being the ones a reader would implement, which is what the synthetic suite
tests, and on the reviewer accepting that reading.

### 9.2 Repetition

Two runs per arm, **two separate processes**. Pass criterion: equality of
`canonical_payload_sha256` within an arm. Raw output stored regardless; a differing
`raw_output_sha256` with an equal canonical payload is recorded as informative, never as the fail
criterion.

### 9.3 Comparison order

**Same object → hashes may be required to match. Different object → hashes may never be required
to differ.**

**The final relation, registered first because everything below it is diagnostic (C36-7).**

> For every registered within-gate comparison — including F06, F07, F09 and the A2-versus-B
> comparison — equality is defined as **equality of the complete registered canonical payload**. Every
> retained field participates. The ordered comparison levels below provide diagnostic localisation and
> reporting, and **cannot override a difference in the canonical payload**.

Without this sentence v3.6 admitted two implementations that disagree on the final class: §9.1 retains
`tissue` for GATE153 and `truth`/`tissue` for GATE82, but §9.3's enumerated list named neither, so a
pair differing only in `tissue` was F06 under a full-payload implementation and `VALID_MATCH_OBSERVED`
under a list-only implementation. The list is therefore completed, not replaced:

1. item identity multiset equality
2. item count
3. per-item verdicts (`ok`, `want`/`tg`, `pred`)
4. **per-item supporting evidence** (`top3`, `genes`, `purity`, `n`)
5. **per-item descriptive fields** — GATE153 `tissue`; GATE82 `truth`, `tissue`
6. aggregate fields — **every registered `agg` member**, including `by_src`, `by_study`, `sets`
7. missing and anomalous items

Agreement is claimed only at the granularity actually compared. A field absent from levels 1–7 is still
part of the canonical payload, so a difference in it is still a payload difference; the list exists to
say *where* the difference is, never to decide *whether* one exists.

**Cross-arm pairing when an arm's own repetitions disagree (C36-7).** If F09 holds, the cross-arm
comparison still has to be defined, because "compare the arms" does not say which repetition to compare:

> For each registered cross-arm comparison, compare **all four cross-arm repetition pairs**. A cross-arm
> difference is recorded if **at least one** registered pair differs. If F09 also holds, the cross-arm
> difference is retained descriptively and **no causal attribution** to copying or parameterisation is
> made.

With four repetitions per pair of arms (2 × 2) this is exhaustive and needs no choice after the fact. The
alternative — pairing by repetition index — is also admissible, but must be registered before the runs;
what is not permitted is selecting a pairing after seeing which one produces a difference. Neither form
adds a process run: this is offline comparison of records that already exist.

**The three Stage II states of the reviewer's set, registered where they are decided.** T36-15, T36-16
and T36-17 are comparisons, not failure-table states, so they are registered here rather than in §6.1.2:

| id | synthetic state | registered outcome |
|---|---|---|
| T36-15 | A0 and A1 differ only in `tissue` | **F06**, because equality is equality of the complete canonical payload; a list-only implementation that reported no difference would be reporting against this rule |
| T36-16 | A2 and B differ only in `truth` (GATE82) | **`VALID_DIFFERENCE_OBSERVED`**, a valid difference rather than a qualification failure, because the A-versus-B comparison is B3/B4 in §9.4 and not F06/F07 |
| T36-17 | A0's two repetitions differ **and** some cross-arm pairs differ | **F09 holds and the batch class is `NON_REPRODUCIBLE`**; the cross-arm difference is retained descriptively under the all-four-pairs rule above, with F06/F07 recorded if they are established and no causal attribution made |
| T37-10 | A0 `[X, Y]`, the other three arms `[X, X]` | F09, **and F06 and F07 also hold**, because the all-four-pairs rule makes any internally inconsistent arm differ from every other arm. Final class `NON_REPRODUCIBLE`. **The F06/F07 results are not independent evidence of a copying or parameterisation failure** — they follow from the arm's own inconsistency — and the report must say so |
| T37-11 | A0 `[X, Y]`, A1 `[X, Y]` | F09 and F06 both hold by the same rule even though the two arms match repetition by repetition. Recorded descriptively, with no copying attribution, and no index-pairing substitute adopted after the fact |

### 9.4 Per-run verdict and per-batch classification (C1 — rewritten, one priority order)

Per-run verdicts and reason codes are those of the single normative decision procedure in §6.1.2. This subsection
adds only the batch-level rules, which the table does not cover.

**Per run** (`MANIFEST_<arm>_<gate>_r<k>.json`, written at run end):

| verdict | condition |
|---|---|
| `INVALID_RUN` | any of F01–F05, F08, F10, F11, F12 fired |
| `VALID_RUN` | **the full conjunction of §6.1.2 Step 4** — launch confirmed, gate invocation established, every applicable check completed, every required evidence obtained and verified, and the failure set empty. A result, not a match; no subset of those five conditions is sufficient |

`INVALID_RUN` is recorded with reason codes. They are **not mutually exclusive** — v3.4 made them
exclusive and thereby mislabelled most F10 failures, which is astra's R11a conflict 2: F10 covers gate
abort, missing or extra items, unexpected or missing fields, non-finite numbers, parse failure and
incomplete output, yet every F10 without a scoring exception was recorded as `ITEM_SET_MISMATCH`. A
payload with a perfectly correct identity multiset and one illegal numeric value would have been
reported as an identity-set mismatch — a false accusation about the one thing that was right.

| reason | the independently established fact that adds it | what it does **not** assert |
|---|---|---|
| `SCORING_EXCEPTION` | the run's stderr shows an exception raised from the scoring call. A scoring exception **can** prevent subsequent eligibility evaluation or output production, so a shortfall is an infrastructure failure rather than an integrity finding — but the exception alone does not establish that any eligible item was lost | that any item is missing, extra, or excluded. A difference between the eligible and emitted identity multisets is asserted **only** when the registered comparison was performed and established that difference |
| `ITEM_SET_MISMATCH` | the identity multiset comparison **was performed and failed**: items missing, items extra, or an identity present in one run's payload and not the frozen expected set | any cause. It requires the comparison to have been performed and to have failed, and asserts nothing about infrastructure |
| `CANONICALISATION_REJECTED` | the raw output is **absent, unparseable, or fails a registered raw admissibility check** (type outside the declared domain §9.1, non-finite number, repeated member name, unexpected or missing field) | anything about the item set, and **nothing about the harness**. A construction defect in our own code is F11 under facts 30–31 and never produces this reason |
| `TERMINATION_UNKNOWN` / `TERMINATION_ABNORMAL` | an **established launch** with no required exit record (fact 21a), or an abnormal termination established after the recorded evidence (fact 29) | that any particular item was or was not scored. A registered launch **attempt** alone does not support the unknown-termination claim, and a launch established not to have created a child never produces it (fact 21b) |

**The reason codes are independent and are unioned (C36-5).** v3.6's four-row table said
"`SCORING_EXCEPTION` only" in one row and "`SCORING_EXCEPTION` + `CANONICALISATION_REJECTED`" in
another, so a state satisfying both rows — a scoring exception, an unparseable output, and no identity
comparison — had two different registered answers. The word `only` reintroduced exactly the exclusivity
the same section claimed to have removed. It is deleted, and each reason is now defined by the single
fact that establishes it:

| evidence obtained | reason codes | not permitted |
|---|---|---|
| scoring exception, output does not parse | `SCORING_EXCEPTION` + `CANONICALISATION_REJECTED` | `ITEM_SET_MISMATCH` |
| scoring exception, output parses, an actual comparison confirmed a shortfall | `SCORING_EXCEPTION` + `ITEM_SET_MISMATCH` | attributing the difference to tampering, a silent exclusion, or any other unproven cause |
| scoring exception, no identity comparison was performed | `SCORING_EXCEPTION` | `ITEM_SET_MISMATCH` — and **nothing else is excluded**; any other independently established reason still applies |
| no scoring exception, an actual comparison failed | `ITEM_SET_MISMATCH` | inferring an infrastructure cause |

`ITEM_SET_MISMATCH` is recorded **only** when the item-set comparison ran and disagreed. An unparseable
output cannot be an item-set mismatch, because no item set was obtained to compare. `CANONICALISATION_REJECTED`
follows the fact that the raw output was inadmissible and no construction-defect fact.

The reason codes are **not mutually exclusive** and no causal order between them may be inferred: a
run may carry several, and the record states each fact it actually has.

The distinction between `SCORING_EXCEPTION` and `ITEM_SET_MISMATCH` still exists for its original
reason: a single raised `query_marker` call would otherwise turn an infrastructure failure into an
accusation of tampering, in the one place where this design cannot prove independence from source
order. Nothing here weakens F10 — a shortfall with no exception is still a hard failure, and an
unusable value is still a hard failure; only the *label* is now allowed to say which.

**Per gate, after that gate's 8 runs — integrity gate first, then classification.** The two stages
are strictly ordered and never overlap.

**Stage I — integrity.** These are the **batch-integrity** conditions of this subsection. The identifiers
`I1`–`I4` of `§5.4.1` are unrelated identity checks, and any reference to either set is written with its
section so the two are never confused: `§5.4.1 I2` is the sort-key uniqueness check, `§9.4 Stage I I2` is
the condition that no run is invalid. A batch may be classified only if **all** of:

- `§9.4 Stage I I1`. all 8 required runs exist, each with a manifest, a complete §6 identity record and a verdict;
- `§9.4 Stage I I2`. no run is `INVALID_RUN`.

If **either** of these two conditions fails, the batch state is **`INCOMPLETE`**. **No class from Stage II is issued**,
because a batch missing or invalidating a required run cannot support a reproducibility or
equivalence finding.

`INCOMPLETE` is a **state, not a class**. Its handling:

- it is recorded permanently for that `qualification_id` and is never converted into a class;
- the cause is registered (`missing` / `invalid`, with the F number);
- a replacement batch under the same preregistration may be started **only if** the cause is
  identified and involves no change of qualification conditions; otherwise §10 (new preregistration)
  applies;
- the failed batch's runs remain available and are never reused as repetitions in the replacement.

**Stage II — classification**, reached only when both Stage I conditions hold, evaluated in this order and
stopping at the first match:

| order | condition | batch class |
|---|---|---|
| B1 | within any arm, the two repetitions' canonical payloads differ (F09) | `NON_REPRODUCIBLE` |
| B2 | A0 vs A1 differ (F06), or A1 vs A2 differ, or A0 vs A2 differ (F07) | `HARNESS_QUALIFICATION_FAILED` |
| B3 | all qualification conditions hold and A2 vs B agree at the recorded granularity | `VALID_MATCH_OBSERVED` |
| B4 | all qualification conditions hold and a valid difference is observed | `VALID_DIFFERENCE_OBSERVED` |

`NON_REPRODUCIBLE` therefore means exactly one thing — *every required run was valid, and one arm's
two repetitions disagree*. It can never be produced by a missing or invalid run; that is
`INCOMPLETE`. Every triggered F number is stored alongside the class; the class may not hide a
second failure.

**GATE153 and GATE82 qualify separately.** One passing does not carry the other.

---

## 10. `NON_REPRODUCIBLE` handling

Per §0 (ruling §5.5). No third run to pick a pair; no majority vote; no best-of; no post-hoc
tolerance; no overwriting with a later run. Diagnostic runs need separate ids, `DIAGNOSTIC_ONLY`,
citation of the original batch and F09, and a purpose and stopping rule registered before they run.
Changed conditions need a new preregistration and a linked batch with `qualification_id`,
`parent_qualification_id`, `parent_result`, `trigger`, `diagnosis`, `changed_conditions`,
`preregistration_sha256`, `evidence_location`. Unchanged conditions may re-apply for a new batch
but are not automatically granted one.

---

## 11. Artefacts

```text
docs/plans/wave15_20261215/
  PREREG_WAVE15A_v3_13.md                      this document; its SHA-256 is the frozen version
  CHANGES_v3_12_to_v3_13.md                    the change table for this version
  FROZEN_INPUTS.json                           references EXTRACTOR_VALIDATION.json by SHA-256
  frozen/EXTRACTOR_VALIDATION.json             extractor source, inputs, determinism, cross-check
  frozen/frozen153.json  frozen/frozen82.json  the expected identity multisets
  tools/extract.py                                (hashed in FROZEN_INPUTS as `extractor`)
  tools/build_frozen_inputs.py                    (a preparation script; NOT a frozen tool identity)
  dist/observer/observer.py                       (hashed in FROZEN_INPUTS)
  dist/observer/canonicalise.py                   (hashed in FROZEN_INPUTS)
  dist/observer/decide.py                         (hashed in FROZEN_INPUTS)
  qualifications/<qualification_id>/
    MANIFEST_<arm>_<gate>_r<k>.json
    CONTROLLER_<qualification_id>.jsonl        start/exit record per run (§5.2)
    batch_<gate>_CLASSIFICATION.json          or batch_<gate>_INCOMPLETE.json
  dist/gates/*.a1.py  *.a2.py                  copies + diff vs originals
  out/<qualification_id>/<arm>_<gate>_r<k>/    raw output, canonical payload, identity, stderr
  REPORT_WAVE15A.md
```

**Tool identity — one file, one path (C35-7).** v3.5 registered the canonicaliser in §9.1 as
`dist/observer/canonicalise.py` and in this section as `tools/canonicalise.py`. Only the first exists.
The registered identity is:

| tool | the file that is executed | hashed in `FROZEN_INPUTS.json` |
|---|---|---|
| observer | `dist/observer/observer.py` | yes, under `tools.observer` |
| canonicaliser | `dist/observer/canonicalise.py` | yes, under `tools.canonicaliser` |
| decision procedure | `dist/observer/decide.py` | yes, under `tools.decide` |
| extractor | `tools/extract.py` | yes, as the top-level `extractor` entry with its validation record |

`tools/build_frozen_inputs.py` writes this file. It is a preparation script and is **not** registered as
a frozen tool identity, because it does not execute during a run and freezing it would add a condition
unrelated to the experiment. The registered tool identities comprise the observer, canonicaliser and decision procedure used by
the qualification harness, together with the extractor required by the frozen-inventory evidence
chain. The extractor is a preparation-stage tool and **is** frozen, because the expected identity
multisets are its output and cannot be audited without it. The freeze builder is a preparation utility
outside this registered list. That statement
is the correction to v3.6, which wrote that both files under `tools/` were hashed in
`FROZEN_INPUTS.json`; the builder is not in the file, and the parenthetical was false.

**The real nested change from v3.5 to v3.6 (C36-6).** v3.6's change table said only that `tools.decide`
was added, which could not describe a nested difference. The verified diff is:

| JSON path | v3.5 | v3.6 | reason |
|---|---|---|---|
| `preregistration.path` | `PREREG_WAVE15A_v3_3.md` | `PREREG_WAVE15A_v3_6.md` | the filename moved with the version |
| `preregistration.sha256` | `51dff7c6…` | `dd598fa6…` | text updated |
| `tools.canonicaliser.sha256` | `cb09b9a8…` | `b7ad06bd…` | `load_raw()` and the closed numeric domain were added |
| `tools.decide.path` | absent | `dist/observer/decide.py` | new tool |
| `tools.decide.sha256` | absent | `ffaacca7…` | new tool |

Everything else is unchanged: `extractor`, `tools.observer`, `scopes`, `s3_names`, `s1_inventory`,
`s1_counts`, `s1_total`, `name_overlap`, `expected_identity_multisets` and `not_covered` are byte-level
identical between the two versions. **That table is provenance for the v3.5→v3.6 change and nothing more**
(C39-6). It is not evidence about the current candidate, and v3.9 was wrong to close the paragraph with a
present-tense claim that all four registered tool hashes match the files on disk.

**Measured state of the current candidate, and the one real mismatch (C39-6).** The registered
`tools.decide` identity is stale, because the decision procedure was modified to close C38-1 … C38-4.
Recomputed against the files on disk at the time of writing:

| registered object | registered SHA-256 | recomputed from disk | result |
|---|---|---|---|
| `preregistration` → `PREREG_WAVE15A_v3_8.md` | `a0778dc3…` | `a0778dc3…` | **matches the v3.8 file** — but v3.8 is no longer the candidate; `PREREG_WAVE15A_v3_13.md` is, and it is **not** registered |
| `tools.observer` | `abe1e4d9…` | `abe1e4d9…` | match |
| `tools.canonicaliser` | `55e08bfc…` | `55e08bfc…` | match |
| `tools.decide` | `e0285eb0…` | `8e3511ea…` (v3.9) → `471bb558…` (v3.10) → `030ff047…` (v3.11) → `0ee5ef4e…` (v3.12) → **`991e1b9a…`** (v3.13) | **MISMATCH** |
| `extractor` | `41035227…` | `41035227…` | match |

The `tools.decide` mismatch is a fact, not an inference: the registered value was computed from the v3.8
decision procedure and the file has since been rewritten five times — for v3.9, v3.10, v3.11, v3.12 and v3.13. The measured value therefore **moves with every candidate**, which is exactly why the
reconciliation below is a single freeze-time act on the final approved version and why no intermediate value
is registered here. Under the rule this version registers in fact
2a, a run executed against this list would report **F08** — the harness would be running an identity the
manifest does not describe. F08 is the correct attribution, and *because* it is correct the frozen object
must be reconciled before freezing rather than after.

**Therefore no current-version hash-match claim is made.** The historical v3.5-to-v3.6 diff is retained as
provenance evidence. The current candidate preregistration identity and the execution-tool identities
require reconciliation and verification **before** freezing, and until that verification is complete this
section asserts nothing about them. The existing `FROZEN_INPUTS.json` is deliberately **not** overwritten
or edited now: freezing is not authorised, and rewriting a frozen manifest to make a measurement look
consistent is the failure mode the never-overwrite rule exists to prevent. The reconciliation is a
freeze-time step, performed once, on the final approved version:

| object | requirement at freeze time |
|---|---|
| `preregistration.path` | points at the final approved version |
| `preregistration.sha256` | equals that version's hash |
| `tools.observer.sha256` | equals the file's hash |
| `tools.canonicaliser.sha256` | equals the file's hash |
| `tools.decide.sha256` | equals the **modified** file's hash |
| `extractor` | keeps the existing frozen evidence chain, re-verified |

Until then the honest statement is: three of four registered tool identities match; the decision procedure
does not; the preregistration entry resolves to the superseded version. A reader who needs a current
matching identity set will not find one in this repository today, and this section says so instead of
implying otherwise.

There is no `tools/canonicalise.py` and no distribution copy of it: the file under `dist/observer/` is
both the source and the executed artefact, so no source-versus-distribution identity question arises
for it. `tools/` holds the extractor and the freeze builder; `dist/observer/` holds the three
observation-side tools. A path named in the text that does not exist is a defect in the text, and this
table is the list to check against.

**Frozen inputs are never overwritten (R11a).** A later `qualification_id` that needs new frozen
inputs writes `FROZEN_INPUTS_<qualification_id>.json` alongside, never over the existing file, and
each manifest references the hash of the file its own batch used. The frozen inputs of a completed
batch stay readable forever, because a manifest whose reference cannot be resolved is a broken
evidence chain (§7 F11) and an unreviewable audit trail.

**Version references resolve to real files.** v3.2's §11 still listed `PREREG_WAVE15A_v3_1.md` and
`CHANGES_v3_to_v3_1.md` while §0 required the hash of "this document", so an auditor following the
tree would land on the wrong governing text. Both references are corrected above, and the header's
governing-rulings list now names every ruling this version implements.

**Report permissions.** Internal qualification evidence and audit reports **may** contain scores,
per-item verdicts and differences — without them F06/F07 cannot be reviewed. They may not become a
formal baseline, a business conclusion, an external paper result or a public chart.

**Report prohibitions carried in from §3.1.** No report of this qualification may state or imply
that the core was unmodified during execution, that original core behaviour was preserved, that no
runtime modification occurred, or that the gate exercised an unpatched core. The registered
evidence covers on-disk file identity only.

---

## 12. Reuse rule

Qualification output is **not** promoted to the formal repository-side baseline. A separate baseline
run under the approved instrument is required.

---

## 13. Out of scope

No change to any core, scoring logic or gate in place. No Wave 2. No claim that the repository
matches or does not match serving behaviour. No score outside the internal record of §11.

---

## 14. Open items

1. **`kb/` difference** — reported as observation, causality refused (§3).
2. **`ON_P` only** — approved; §4.3 voids evidence outside it.
3. **Non-unique identity key** — freeze stops, returns to review, new version. No index is invented.
   This now covers three **freeze-stage** checks, not one: I1 identity multiplicity, I2 derived
   sort-key uniqueness, and I3 identity element types (§5.4.1). The fourth check, I4, is the
   per-run identity-multiset comparison and is not a freeze condition. A joined-key collision
   stops the freeze exactly like a repeated identity does, and it is reported as a collision
   rather than as a duplicate, because a non-injective sort key would otherwise let the gate's
   emission order back into the canonical payload.
4. **`top3`** — carried as emitted, one level named supporting evidence.
5. **Observation mechanism** — P1/P2 as specified. A `sys.meta_path` import recorder was proposed in
   v3 and **not adopted**; under ruling C3 it may only run as a separately-identified diagnostic and
   may not change the 16 qualifying runs' classification.
6. **annex A fallback default is untested** — no arm exercises it; no backward-compatibility claim.
7. **Runtime attribute mutation is outside the evidence scope (R13)** — GATE82 rebinds
   `kb._load_marker_dbs` at import time. File hashes cannot see it, no detector is registered, and no
   claim of runtime immutability is made (§3.1). If a later question needs proof that a specific
   original function was called, this scope cannot supply it and a new preregistration is required.
8. **The expected identity inventory is independently derived, and historical artefacts are
   corroboration only (R12)** — authority sits with `tools/extract.py` over the registered inputs;
   historical artefacts may cross-check the fields whose independence from scoring has been
   established, may never add, remove, disambiguate or override a member, and an unexplained
   discrepancy suspends the freeze rather than being diagnosed as a tool bug (§5.6).
9. **One control dependency is registered and not removed** — if a `query_marker` call raises, that
   item never reaches the `ct in T2G` test and never reaches the gate's rows, so the emitted set can
   be smaller than the eligible set. §9.4 separates `SCORING_EXCEPTION` from `ITEM_SET_MISMATCH` for
   exactly this case. It is disclosed rather than designed away, because designing it away would
   require instrumenting the scoring path, which is not authorised.