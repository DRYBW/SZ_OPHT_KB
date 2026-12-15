# Changes v3.4 → v3.5

Scope: closes the **R09a** blocker astra found in v3.4, and does the three conditions it restated for
**R10b**, **R11a** and **R12**. **No new arm, no extra run (still 16), no new detector, no change to
the scoring rules.** Nothing executed: no gate copied, edited, launched or scored, `query_marker` not
called.

Source: `astra_prereg_v34_review.md` (11,162 chars, first attempt).

---

## R09a — the blocker, found by refuting my own text, not my code

astra did not accept R09a and gave a constructible counterexample. It is real, and it was a hole in
the **specification**, which is worse than a hole in the code because a reader implementing the text
would have reproduced it.

With floats carried as `repr` strings:

| raw JSON | raw type | canonical (v3.4) |
|---|---|---|
| `1.0` | float | `"1.0"` |
| `"1.0"` | string | `"1.0"` |

Two admissible raw inputs, one canonical byte sequence, before hashing even begins. v3.4 §9.1 said
"floats go through `repr` and are carried as JSON strings" and never said which JSON types are
admissible at a retained position, so nothing excluded the string.

**Fix: Option A, the closed raw type domain** — the option astra preferred, and which it predicted
could keep the `.v2` bytes unchanged. It could, and it does. Every retained field now declares exactly
one admissible JSON type, extends to nested aggregate leaves whose leaf sets are compared exactly, and
is enforced **before** any rendering. Registered verbatim:

> For any two admissible raw inputs that differ in a retained value or its registered JSON type, the
> canonical payloads shall differ, except where an equivalence is explicitly preregistered. A type
> mismatch outside the admissible domain shall be rejected as F10 before canonicalisation.

The declaration is the rule; the artefact measurement is corroboration, not the source. astra required
that distinction explicitly ("类型规则以规范性条款登记，不能仅写成 artefact 测量事实").

Consequences that now follow rather than being separate rules: `1.0` is F10 where an integer is
declared; `1` is F10 where a float is declared; `"1.0"` is F10 at every numeric position; `true` is F10
where `ok` is integer (GATE82) and `1` is F10 where `ok` is boolean (GATE153); a nested object whose
leaf set differs in either direction is F10.

**The six tests astra required, as run:**

| test | required | result |
|---|---|---|
| retained `1.0` vs `"1.0"` | one F10, or different bytes | **F10** on the string |
| nested aggregate `1.0` vs `"1.0"` | same | **F10** both ways |
| retained `true` vs `1` | same | **F10** both ways |
| retained `1` vs `1.0` | same | **F10** on the float |
| only excluded fields change | identical bytes | **identical** |
| same real artefact before/after | report bytes + version handling | **no byte change**: 153 `f75d1851…`, 82 `36981c26…`; `.v2` stands, no version bump |

That last row is the one that matters: closing the domain did not move the bytes for legal input,
because the real artefacts already carry the declared types. A tightening that changed a legal input's
hash would have been a second definition smuggled in as a fix.

Suite: **33/33** on v3.5 code; **11 of those cases fail on the v3.3 code**, so the suite bites.

## R10b — both boundaries, now single-valued

**Boundary one (directory member vs runtime identity).** §5.5's limit to `*.py` directly inside a
registered directory was already accepted; the problem was a later sentence that re-expanded F01 to
"resolves inside a registered scope but is not in S1". Four cases are now closed and that table is the
only rule: registered-type `.py` not in S1 → F01; S1 file deleted/renamed/hash-changed → F01; a
non-S1 type merely present → **not F01**; an observed S2 module with no obtainable frozen identity →
**F05** with the path and reason recorded. F01's file-type scope is not widened.

**Boundary two (shadowing vs entry-module failure).** astra supplied the intersection: a module named
`eyekb_core`, name in S3, resolving outside both scopes, **and** being that arm's entry. Under v3.4
that satisfied `NAME_SHADOWING` (F04) and F03 at the same time. Now: observation facts may satisfy
several predicates and **all are recorded**; the **primary** attribution is deterministic and follows
specificity (entry takes F03, the general codes are not stacked); `OTHER_SIDE_OBSERVED` and
`NAME_SHADOWING` survive as evidence labels marked `counted_as_f04 = false`; independent facts still
stack (a disk hash mismatch stays F01). Inability to obtain an identity is F05 and is never upgraded
to `NAME_SHADOWING` or F03 — "we could not look" and "we looked and it was elsewhere" are different
observations, and only the second names a location.

## R11a — one normative decision table

astra agreed with the direction and widened the scope: the conflicts are spread over six places
(§5.2, §6.1, §6.3, §6.4, §7, §9.4), not two. §8 keeps the comparison relations.

**New §6.1.2 is the single normative decision table**, in astra's prescribed column shape: evidence
state, source, moment, necessary evidence present/absent/unavailable, primary F, co-existing F, reason
code, per-run verdict, strongest claim allowed. §5.2, §6.1.1, §6.3, §6.4, §7 and §9.4 now derive from
it and say so; where one disagrees, the table governs and that passage is a defect.

Two properties are the point of it: **no row offers two primary codes**, and **no row lets an absence
become an inference** — every absent/unavailable row restricts the strongest claim to what the missing
record would have shown, never to a conclusion about which core loaded or whether scoring was affected.

Its four constituent conflicts, each fixed:

1. **Termination vs missing observation.** The termination table now states *expected availability
   only* and is explicitly not a verdict source; §6.1.1 assigns one F code per **fact**, and multiple
   facts may hold (uncaught exception with P1 absent is F10 **and** F11). v3.4 wrote SIGKILL as
   "P1/P2 both absent", which was wrong: a SIGKILL arriving after P1 landed leaves a valid record, and
   a rule that assumed it away would discard real evidence. No termination mode overrides evidence
   that exists.
2. **F10 over-assigned to `ITEM_SET_MISMATCH`.** v3.4 gave every F10 without a scoring exception that
   label, so a payload with a correct identity multiset and one out-of-domain value would have been
   reported as an identity-set mismatch — a false accusation about the one thing that was right. The
   reason codes are now non-exclusive: `ITEM_SET_MISMATCH` **requires** the item-set comparison to have
   run and failed; `CANONICALISATION_REJECTED` covers unusable values and asserts nothing about the
   item set; an unparseable output cannot be an item-set mismatch because no item set was obtained.
3. **`gate_path_passed` timing.** "Immediately before `run_path` returns control" is a different event
   from "immediately before invoking `run_path`", and cannot be obtained at all when `run_path` never
   returns — the case the evidence exists for. Replaced with the pre-call rule and a four-step order
   as three separate fields.
4. **`sys.path` claim.** §4.3 required the path before and after the annex A insertion; no observation
   point can establish those adjacent instants, and A0/A1 do not apply annex A at all. §4.3 is narrowed
   to the four recorded moments (controller pre-launch, observer pre-`run_path`, P1, P2), with the
   controller's own `sys.path` explicitly not representing the measured interpreter's.

Plus the manifest sealing sequence astra required, separating the exit event from sealing: append-only
event log → controller inspects which evidence exists → controller generates and seals the manifest
once → afterwards only appended corrections referencing the sealed manifest's hash.

## R12 — three propositions, per-gate field scope, and the independence statement

**Three propositions registered separately** instead of two: independent extraction / historical
consistency / historical provenance, each with its required evidence, what it can support, and its
status. Provenance is **not established** and is recorded as such in
`frozen/EXTRACTOR_VALIDATION.json` under `provenance_strength`, with astra's registered sentence
verbatim, so a later reader cannot upgrade consistency into provenance by quoting the file.

**§5.7 registers the cross-validation scope per gate and per field** — identity fields, approved
additional fields, per-field basis for independence, artefact path and SHA-256, provenance status and
the inconsistency rule. GATE82 was previously implausible to check because only GATE153's five fields
were written down. Artefacts: GATE153 `REGRESSION_BASELINE_153.json` (`c0ac6a2b…494e73`), GATE82
`g82_BASE_ON_P.json` (`231e6500…336cd9`).

**The exec boundary is stated positively**: range `GATE153.py:34-117`, 84 lines, SHA-256
`9e361493e01290067aea6fd22f844cbc652c16047f120b5442004a0f09c21765`, audited line by line rather than
by keyword absence, with the permitted constructs enumerated exhaustively — including the two local
`def`s, the `for` loops and the single `ARGS` conditional, which are inside the audited scope rather
than quietly excluded from it.

**The incoherence astra named is resolved.** "Independent of gate execution" is claimed; "independent
of the scoring result" is claimed; "independent of gate source" is **not**, because `want` and `tg`
come from that source's literals. Saying all three would have been incoherent, and §2 now says
explicitly that "without executing either gate" is about execution, not about reading.

**Temporal justification withdrawn everywhere.** `extract.py`'s `CORE_INDEPENDENT_FIELDS` comment and
the `why_withheld` field in every comparison record said fields were safe because they were "produced
before the single `query_marker` call". That is false for at least one of them and astra rejected it as
a basis. Both now read: fields **whose values have been established to be independent of prediction
outcomes**, with an explicit note that the row JSON may be emitted after scoring.

---

## Verification performed (run, not claimed)

| check | result |
|---|---|
| `test_canonicalise_synthetic.py` on v3.5 code | **33/33 pass** |
| same suite on the v3.3 code | **11 fail** — the suite has teeth |
| six R09a closing tests | all pass as tabulated above |
| real artefacts after the tightening | 153 `f75d1851…`, 82 `36981c26…` — **unchanged from v3.4** |
| `tools/test_extract_synthetic.py` | ALL PASSED |
| `guard_identity_unique` negatives | 6/6 refused |
| `make_validation_record.py` re-run | regenerated with `provenance_strength`; determinism re-verified |
| `FROZEN_INPUTS.json` rebuilt | 21 files: serving 10, repo 11; shared 7, single-side 3+4 |

## Still open

| item | status |
|---|---|
| R09a | this revision is my answer to astra's six closing tests; only the reviewer can close it |
| R10b / R11a / R12 | rewritten to astra's restated conditions; awaiting verdict |
| gate copy / gate launch / `query_marker` / scoring / 16 runs | **still not authorised, still not done** |
| freeze | requires approval; nothing downstream can begin before it |