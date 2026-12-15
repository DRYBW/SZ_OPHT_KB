# Change table — v3.6 → v3.7

Organised by the seven closing conditions of `astra_prereg_v36_review.md` §13, in its order.
Nothing was executed: no gate copied, edited or run, no `query_marker` call, no scoring, no
qualification run.

Verification state at the time of writing:

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **76/76** (was 53) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| registered historical artefacts, canonical SHA-256 | `f75d1851…`, `7f573b2b…`, `36981c26…` — unchanged |
| registered tool hashes vs files on disk | 5/5 match, 0 stale |

---

## C36-1 — F05 contradicts itself; wrong-side and no-frozen-identity must coexist

**Deleted.** §7 consequence 1: "A verified location is never F05." It denied §7's own fourth row.

**Replaced.** Within an S2 scope, a verified location whose required frozen source identity cannot be
established **is** F05 and the observed path is retained; an entirely unverifiable location is F05 with
no location claim; and a location outside both protected scopes is **not** F05 at all — it is F03 or F04,
whether or not an S1 counterpart exists.

**Narrowed.** §5.5's "An unresolvable identity is F05 regardless of the path's location" now applies
only inside the two domains its own table registers. Without that restriction an outside-both-scopes
observation could re-enter F05 through this sentence after §7 had assigned it F03/F04.

**Separated.** The wrong-side rows no longer require "both hashes matching".
`OTHER_SIDE_OBSERVED` is established by a verified wrong-side location independently of hash
availability; hash verification and frozen-source identification are separate predicates. Entry
de-duplication handles F03-versus-F04 attribution only and does not swallow an independently
established F05.

**Registered outcomes** (five states, identical in §5.5, §7 and §6.1.2):

| state | failure set |
|---|---|
| entry, outside both scopes, verified, no S1 counterpart | `{F03}` |
| non-entry in S3, outside both scopes, verified | `{F04}` |
| non-entry, inside same-side S2, no frozen identity | `{F05}` |
| non-entry, inside other-side S2, no frozen identity | `{F04, F05}` |
| location unverifiable | `{F05}`, no location claim |

Also corrected: §5.5 "The four cases" → five; §5.6 title "three claims withdrawn" → four.

---

## C36-2 — Stage I coverage: gate originals, per-arm copy identity, uncovered missing evidence

**New fact 32** — a registered gate original or protected core differs from its frozen hash, at the
registered pre-run and post-run moments. Gate originals are not S1 members, so facts 4–5 could not
express them; without fact 32 §7's registered F01 trigger was unreachable.

**Fact 6 rewritten** — F02 is now "a copy differs from the expected copy identity registered for that
arm": A1 requires byte identity with the original; A2 and B require exactly the registered annex A
transformation. Both directions that v3.6 could not decide are now decided, and both fail:
**A1 that applies the annex A line** (its only difference is the line A2 is allowed) and **A2 that
omits it** (no extra difference at all). §7's F02 row was aligned to the same wording.

**New fact 33** — the bounded fallback the reviewer asked for: an applicable evidence field required by
the document that is absent or unverifiable, with no more specific fact covering it, is F11 with the
field named explicitly. `not applicable` fields never enter it; fields covered by facts 18–25 are
reported under those facts.

**`INVALID_RUN ⇒ F(E) ≠ ∅`** is now stated and holds by construction; the only exception is a state
registered as incoherent, which is refused rather than decided. The document no longer claims
exhaustiveness by assertion and instead claims exactly what is verifiable: every §7 failure condition
has at least one fact that can fire it.

**Fact 25 split by required evidence state** — 25a absent (necessary evidence `absent`) and 25b present
but not parseable (`present, unusable`), with the two states explicitly distinct and mutually
exclusive, sharing one registered fact number because they share one reason code and one claim.

**Facts 18–19 vs 23** — 18/19 now say "the record is absent — no record exists at all"; 23 says "a
record exists but is truncated, corrupt or cannot be verified". They remain different findings with
different permitted sentences.

---

## C36-3 — primary reason inside one primary F; empty-set quantifier

**Registered second order.** Among all established facts contributing the reported primary F number,
the primary reason comes from the **lowest registered fact ID**; a dedicated code is used if that fact
has one, otherwise the F number itself. All other reasons and facts remain recorded. It is defined over
fact IDs, not over visitation order, so permuting the input cannot move it.

Registered consequences: `{25a/25b, 28}` → `CANONICALISATION_REJECTED`; `{18, 21}` →
`OBSERVATION_MISSING`; `{10, 11}` → `OTHER_SIDE_OBSERVED`; `{18, 30}` → `OBSERVATION_MISSING`.

**Quantifier corrected.** The 1024-subset property is now stated as: the empty subset is `VALID_RUN`
with **no** primary; each of the **1023 non-empty coherent subsets** yields exactly one primary (the
minimum under the registered order) and exactly one primary reason.

---

## C36-4 — launch status separated from refusal ground; four applicability stages

**Fact 3 narrowed** to "a registered environment or configuration precondition failed and the controller
refused the launch". A refusal caused by F12 or F02 does not fire it.

**Launch refusal is an independent input**, with the ground deciding the code: document hash → `{F12}`;
copy identity → `{F02}`; environment/config precondition → `{F08}`; several grounds → their union.
Implementing a refusal never adds a code; a refusal with no established ground is an
evidence-collection defect, not F08.

**Four evidence-application stages registered** — `CONTROLLER_PRELAUNCH`, `OBSERVER_PRE_GATE`,
`GATE_INVOCATION`, `POST_GATE` — as a table of what evidence applies at each. `OBSERVER_PRE_GATE` is
the state v3.6 could not express: the §6.2 baseline runs **in the measured process**, which has already
started, so its exit record is required and its evidence is applicable. P2 availability is decided by
whether the P2 handler had been registered when the baseline refused; records already produced are
retained. No new observation point and no new run is introduced.

---

## C36-5 — reasons are independently triggered and unioned

**`only` deleted.** The four-row reason table's third row said "`SCORING_EXCEPTION` only" while the
first said "`SCORING_EXCEPTION` + `CANONICALISATION_REJECTED`"; a state satisfying both had two
registered answers. Each reason is now defined by the single fact that establishes it, and the codes
are unioned. Not performing an identity comparison excludes `ITEM_SET_MISMATCH` and nothing else.

**`CANONICALISATION_REJECTED` scope restricted.** It is recorded when the raw output is absent,
unparseable, or fails a registered raw admissibility check — never for a construction defect. Fields
that pass the raw checks but cannot be rendered are F11 under facts 30–31.

**Scoring-exception completeness claim narrowed.** "The eligible set is by construction larger than the
emitted set" is withdrawn. A scoring exception **can** prevent subsequent eligibility evaluation or
output production; a difference between the eligible and emitted identity multisets is asserted only
when the registered comparison was performed and established it. F10's trigger strength is unchanged.

---

## C36-6 — frozen tool identity and the real nested diff

**Corrected claim.** `tools/build_frozen_inputs.py` is **not** registered in `FROZEN_INPUTS.json`; it is
a preparation script that does not execute during a run. Only tools that execute are frozen. §11's
directory tree now says so, and the false "(hashed in FROZEN_INPUTS)" parenthetical is gone.

**Real nested diff v3.5 → v3.6**, replacing the prose that said only "one entry added":

| JSON path | v3.5 | v3.6 | reason |
|---|---|---|---|
| `preregistration.path` | `PREREG_WAVE15A_v3_3.md` | `PREREG_WAVE15A_v3_6.md` | filename moved with the version |
| `preregistration.sha256` | `51dff7c6…` | `dd598fa6…` | text updated |
| `tools.canonicaliser.sha256` | `cb09b9a8…` | `b7ad06bd…` | `load_raw()` and the closed numeric domain added |
| `tools.decide.path` | absent | `dist/observer/decide.py` | new tool |
| `tools.decide.sha256` | absent | `ffaacca7…` | new tool |

Everything else is byte-identical between the two versions. Measured now: all five registered hashes
match the files on disk, 0 stale. The one defect was the change-table prose, not a stale registration.

---

## C36-7 — complete canonical payload dominates Stage II; cross-arm pairing

**Registered relation.** For every registered within-gate comparison — F06, F07, F09 and A2-versus-B —
equality is equality of the **complete registered canonical payload**; every retained field
participates. The ordered levels are diagnostic and cannot override a payload difference.

**Diagnostic list completed** instead of replaced: added `tissue` (GATE153), `truth` and `tissue`
(GATE82), and all registered `agg` members. A pair differing only in `tissue` is now F06 under the
registered relation; v3.6 admitted an implementation that called it `VALID_MATCH_OBSERVED`.

**Cross-arm pairing under F09.** Compare **all four cross-arm repetition pairs**; a difference is
recorded if at least one registered pair differs. If F09 also holds, the cross-arm difference is
retained descriptively with no causal attribution to copying or parameterisation. Index pairing is
admissible only if registered before the runs. Neither form adds a process run.

**T36-15 / T36-16 / T36-17** are registered in §9.3, where they are decided, rather than in the failure
table: `tissue`-only → F06; A2/B `truth`-only → `VALID_DIFFERENCE_OBSERVED`; F09 plus a cross-arm
difference → `NON_REPRODUCIBLE` with the difference retained.

---

## Tests added

`test_decide_synthetic.py` grew from 53 to **76** assertions. New coverage, all pure synthesis:

- the reviewer's T36-01 … T36-14 states with failure set, primary, **primary reason** and verdict;
- `T36-14`: empty failure set is `VALID_RUN` with **no** primary, while the same set without the
  required evidence is F11 — the quantifier stated as an assertion;
- `T36-07b` / `T36-08b` / `T36-09b`: no refusal other than the environment precondition reaches F08;
- over all **1023** non-empty coherent subsets of a ten-fact representative set: exactly one primary and
  exactly one primary reason, always the lowest-numbered contributing fact;
- permutation invariance of `failures`, `primary`, `primary_reason`, `reasons`, `verdict`;
- `F3`: v3.6's reason sentence is transcribed and asserted to admit **two** primary reasons for one
  state, and v3.7 is asserted to return one while keeping the other in `all_reasons`.

The v3.5 comparison assertions are retained unchanged.

## Files changed

| file | change |
|---|---|
| `PREREG_WAVE15A_v3_7.md` | this version (renamed from `PREREG_WAVE15A_v3_6.md`) |
| `CHANGES_v3_6_to_v3_7.md` | this file |
| `dist/observer/decide.py` | facts 32 and 33 added, 25 split into 25a/25b, fact 3 narrowed, per-arm copy identity, `FACT_IDS` and the same-F reason order, fact-33 fallback in step 4 |
| `dist/observer/test_decide_synthetic.py` | 76 assertions |
| `dist/observer/canonicalise.py` | docstring version reference `v3_4` → `v3_7` (no model change; payload bytes unchanged) |
| `tools/build_frozen_inputs.py` | reads `PREREG_WAVE15A_v3_7.md` |
| `FROZEN_INPUTS.json` | rebuilt; 5/5 hashes match |