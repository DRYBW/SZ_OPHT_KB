# Change table — v3.8 → v3.9

Organised by the four closing conditions of `astra_prereg_v38_review.md` §10 (C38-1 … C38-4).
Nothing was executed: no gate copied, edited or run, no `query_marker` call, no scoring, no
qualification run. No formal artefact was modified.

Verification state at the time of writing:

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **111/111** (was 90) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| registered historical artefacts, re-computed canonical SHA-256 | `f75d1851…` **MATCH**, `7f573b2b…` **MATCH**, `36981c26…` **MATCH** |
| `dist/observer/canonicalise.py` | **not modified** (git diff empty) |

The three MATCH lines are re-computed, not copied: `canonicalise.py g153 …` and `g82 …` were run
against the three registered raw artefacts after the decision procedure changed. The canonical
construction is untouched, so the payloads are byte-identical — which is the claim, not an assumption.

---

## C38-1 — identity intersections and the scope of the incoherence check

**§7's three impossible intersections deleted.** Two rows that read `F03 (F05 also if fact 15 holds)`
and `F04 (F05 also if fact 15 holds)` for a location *outside both protected scopes*, and one row that
read `F05, and F04 when fact 10 or 11 also holds` for the non-entry case, all specified intersections
that are identically false for one observation: fact 15 requires the location inside an S2 scope, facts
8 and 11 require it outside both. The document had already registered `8/15` and `11/15` as incoherent,
so these rows contradicted its own table. They now read `F03`, `F04`, and
`F05, plus F04 when fact 10 also holds for the same observation`.

**Fact 15's co-firing corrected.** It named facts 7 and 10 and excluded 11; it now names **7, 9 and 10**
for an entry / other-side-entry / non-entry module, and states that it cannot coexist with **fact 8 or
fact 11** on the same observation. Fact 9 was the state T37-02 itself demonstrates.

**§5.1's general `file identity cannot be obtained → F05` narrowed** to the two states facts 14 and 15
actually register, so it cannot be read as covering an outside-both-scopes observation again.

**§5.1's row reference replaced.** "Rows two and three are the wrong-side entries" was wrong; the
passage now names the rows by condition and adds the statement that the two *outside-both-scopes* rows
cannot coexist with fact 15.

**The incoherence check is now scoped, in the document and in the code.** Four exclusive pairs are
registered with the scope in which they conflict — `21a/21b` same launch attempt, `25a/25b` same raw
output, `8/15` and `11/15` same module-location observation — and the section states that facts
established by *different* observations are unioned normally. `decide.py` splits them into
`INCOHERENT` (global, object-exists-once-per-run pairs) and `INCOHERENT_PER_OBSERVATION`, and decides
the latter from an `obs` mapping. The default is refusal, so an unlabelled pair is still refused; the two
facts are treated as one observation unless both carry explicit and different identifiers.

> **This was a real defect in v3.8's implementation, not only in its prose.** The pair
> `INSIDE_S2_NO_FROZEN_IDENTITY` / `NONENTRY_OUTSIDE_BOTH_SCOPES_S3` sat in the single flat list, so a
> run in which two different modules established facts 15 and 11 would have been refused as incoherent.
> T38-01 is that state and it is now decided: `{F04, F05}`, primary F04, `NAME_SHADOWING`.

**Primary removed from §7's contribution table.** The same-side wrong-entry row no longer says
`, primary F03`; the worked example (facts `{9,15}` → `{F03,F05}` → primary F03, reason F03) follows the
table, where astra asked for it.

---

## C38-2 — completion states, §6.4.2, partial prerequisites, tool identity

**The `FAIL` mapping rewritten and derived.** v3.8 wrote `I1 → 33b`, `I2 → 12/13`, `I3 → 27` and omitted
`I4`; three of the four were wrong. The rule is now a table derived from `§5.4.1`:

| check | scope | completed failure contributes |
|---|---|---|
| `§5.4.1 I1` multiplicity | freeze | stop the freeze — no per-run fact |
| `§5.4.1 I2` sort-key uniqueness | freeze | stop the freeze — no per-run fact |
| `§5.4.1 I3` element types | freeze | stop the freeze — no per-run fact |
| raw identity-element admissibility | per run | fact 26 (F10) |
| `§5.4.1 I4` multiset comparison | per run | fact 27 (F10) |

**§6.4.2 written.** It did not exist; fact 33b cited it. It now registers completion evidence for every
applicable Stage I verification, the twelve check families, and the three consequences — chiefly that a
family's `PASS` is *not* inferred from its inputs: correct hash values do not show the hashes were
compared.

**The quantifiers reconciled.** Fact 33b ranges over *a required and evaluable Stage I check*, while
`§5.4.1` lists four checks of which one runs per run. §6.1.2 now says the two quantifiers are the same
one and points at §6.4.2.

**`NOT_EVALUATED` covers three cases** — never started; started but produced no verifiable
determination (interrupted, internal exception, unexplained result); completion not verifiable. No fifth
state was added.

**A third boundary added: partial prerequisites.** I4's applicability is fixed by I4's own three
necessary conditions (raw parses, identities obtainable, frozen multiset verifiable), so an illegal
**non-identity** field does not remove it. The five registered outcomes are tabulated, and the
fail-fast alternative is explicitly *not* left to the implementation.

**Tool identity attributed.** Fact 2a now names "the registered execution-tool identities defined in
§11". A verified mismatch (observer, canonicaliser, decision procedure) is **F08** — the run executed an
unregistered harness — even when the changed tool produces identical canonical bytes. An unverifiable
identity is 33a, an unperformed comparison is 33b, and a changed `freeze builder` fires nothing. `§7`'s
F08 detector gained both this and fact 2b, with the comparison base fixed to the arm's frozen path rather
than field-to-field.

**Fact 2b's `moment` corrected** from `pre-launch` to `OBSERVER_PRE_GATE — immediately before
`run_path``, because `gate_path_passed` is obtained inside the started process.

**The two test layers separated.** `infer_facts()` is new: it takes an evidence state and derives the
fact set, so 33b is *produced* rather than handed in. §6.1.2 registers the two layers explicitly and says
why v3.8's `primary_fact == CHECK_NOT_COMPLETED` assertion — on an input of `facts = {33b}` — proved only
that the composer selected what it was given.

---

## C38-3 — lifecycle

**§5.2 rule 1 rewritten.** "A run with a start record and no exit record" is now "an **established**
measured-process launch requires a verifiable exit record. Its absence establishes fact 21a. **A
registered launch attempt alone does not establish that requirement**", with the two other launch states
named (33b for an unverifiable launch, 21b for a child established not to exist).

**§5.2 rule 2 rewritten.** Observation-record absence is assessed **only for points applicable under
§6.1.2 Step 0**; a point whose stage was never reached is `not applicable`, not missing.

**§5.2's append-only log must carry the distinction.** A start line with a timestamp cannot support the
21a / 21b / 33b split, so step 1 of the seal sequence now requires the launch record to distinguish
attempt-registered, child-created-confirmed and child-created-absent, plus whether the outcome could be
verified at all.

**§9.4's `TERMINATION_UNKNOWN` definition rewritten** on the same basis, and it now states that a launch
established not to have created a child never produces it.

**The gate invocation is a necessary lifecycle condition.** A qualification run cannot be `VALID_RUN`
unless the registered gate invocation was established; an unexplained failure to reach the gate is fact
33b naming `GATE_INVOCATION`. The five states are tabulated so a refusal keeps its own code — fact 17
still reports `{F05}` alone and does not acquire the new F11. `VALID_RUN` is now stated as the
conjunction `launch_confirmed ∧ gate_invocation_established ∧ all_applicable_checks_completed ∧
all_required_evidence_verified ∧ F(E)=∅`, and asserted as a property in both layers.

**`GATE_INVOCATION` / `POST_GATE` baseline cells changed** from `present` to *required, with its actual
availability and verification state recorded*, so a run that reached the gate and lost its baseline
record no longer falls outside every stage row (T38-08).

**`decide()` grew `gate_invocation_established`.** `False` produces 33b naming `GATE_INVOCATION`;
`None` (undeclared) is treated as not established, so the default is fail-closed and `VALID_RUN`
requires a positive statement.

---

## C38-4 — text and regression synchronisation

| item | change |
|---|---|
| §5.6 | the withdrawn "F10 fires and …" → reason-code routing tail deleted; fact 28 and the union of independent reasons retained |
| §6.1.2 Step 3 | `{facts 18, 21}` → `{facts 18, 21a}` |
| §6.1.2 Step 3 | natural order among sub-numbered facts registered (`2a<2b<3`, `21a<21b<22`, `25a<25b<26`, `33a<33b`) |
| §7 F11 | now lists facts 21a, 21b, 33a and 33b explicitly, with §6.4.2 as a detector source |
| §9.4 | `I1`/`I2` qualified as `§9.4 Stage I I1/I2`, with one sentence separating them from `§5.4.1 I1–I4` |
| §7 | `I1 (§9.4)` → `§9.4 Stage I I1` |
| change-table scope | the old `F09 ⇒ F06 ∧ F07` summary is limited to the arms concerned (§8 unchanged) |
| §9.1/§11 cross-references | two section numbers that belong to **external reviews** (`§14.3` of the v3 review, `§11.1` of the v3.6 review) are now marked as such, so neither reads as an internal reference |

**Synthetic states extended to the reviewer's T38 set.** T38-01, 01b, 02, 03, 04, 04b, 05, 05b, 06a,
06b, 07, 08, 09 and 10 are registered in §9.3 and asserted in the suite. `T37-06` is superseded by
`T38-06a/06b` and the two facts-layer assertions formerly labelled `T37-06` are relabelled accordingly.
The boundary of the executable claim is now stated in the document: `T36-15`–`T36-17` are **Stage II**
statements and `T37-10`/`T37-11` are the **mathematical** argument of §8 — reporting either as per-run
tests would misdescribe what they prove.

---

## What was deliberately not changed

- The four arms, annex A's single registered modification, `ON_P`, P1/P2, 16 runs, the nine columns.
- The F-number total order and the lowest-fact-ID primary-reason order.
- The `obs`-keyed coherence rule does **not** relax any registered exclusion: an unlabelled pair is still
  refused, and a labelled one is accepted only when the identifiers differ.
- `canonicalise.py`, `observer.py`, `extract.py`, `FROZEN_INPUTS.json` and every registered artefact.
- No new observation point, no new arm, no extra run, no gate copy, no scoring rule change.

## Authorisation state (unchanged)

| action | state |
|---|---|
| modify the preregistration draft and this change table | permitted — done |
| correct the preparation-stage decision tools | permitted — done |
| pure synthetic regressions | permitted — done |
| re-check historical artefacts and registered hashes | permitted — done |
| freeze v3.9 | **not granted** |
| copy a gate | **not granted** |
| start an original or copied gate | **not granted** |
| call `query_marker` | **not granted** |
| score | **not granted** |
| the 16 qualification runs | **not granted** |
| modify any formal gate, core or scoring logic | **not granted** |