# Changes v3.5 → v3.6

Governing review: `astra_prereg_v35_review.md` (26,467 bytes, **NOT APPROVED**). Its closing list is
C35-1 … C35-7; this table is organised by those IDs so that each can be checked off against the
section it names. The experiment design is untouched: four arms, annex A, `ON_P`, P1/P2, 16 runs, the
conservative classes, and every earlier closure (R07a, R09a's original type collision, R10a, R10b's
directory boundaries, R11a's nine-column structure and manifest lifecycle, R12, R13).

Nothing was executed. No gate was copied, edited or run; `query_marker` was not called; no scoring
was performed. Every verification below is a preparation-stage check on tools and documents.

---

## C35-1 — numeric domain, `top3` wording

| what | change |
|---|---|
| binary64 equivalence | §9.1 now registers the reviewer's clause verbatim: a retained floating-point value **is** the finite IEEE 754 binary64 value produced by the registered decoder; distinct JSON spellings that decode to the same binary64 value are explicitly equivalent; comparison is **without tolerance**; non-finite decoded values are F10 |
| signed zero | `-0.0` and `0.0` are **not** collapsed — `repr` keeps them distinct, and that is registered as the behaviour rather than left to be discovered |
| `top3` wording | the Shape paragraph said `[string, number]` while the type table said `[string, integer]`; both now say `[string, integer]` |
| repeated member name | the registered decoder now refuses a repeated object member at parse time (F10). The default `json` behaviour keeps the last occurrence silently, which would let a value be overwritten before the whitelist examined it |
| `NaN` / `Infinity` literals | refused at parse time (F10); no canonical form could represent them |
| implementation | `dist/observer/canonicalise.py`: added `load_raw()` with `object_pairs_hook` and `parse_constant`; `main()` now decodes through it |

Verified against the implementation, six semantics:

| input | required | result |
|---|---|---|
| `0.5` vs `0.50000000000000001` | equal | same canonical bytes |
| `0.5` vs `0.5000000000000001` | different | different canonical bytes |
| `-0.0` vs `0.0` | per registered rule | different (`"-0.0"` / `"0.0"`) |
| `1e400` | F10 | F10 (`non-finite`) |
| repeated member | F10 at parse | F10 |
| `NaN` literal | F10 at parse | F10 |

**Byte stability re-checked, because a tightening that moved a legal input's hash would have been a
second definition smuggled in as a fix.** The registered artefacts are unchanged:
GATE153 `optic_v12` → `f75d1851…`, GATE82 → `36981c26…`; and the §5.7 GATE153 artefact
`REGRESSION_BASELINE_153.json` → `7f573b2b…`, also unchanged. `.v2` stands, no version bump.

**A defect found while checking this, not raised by the reviewer.** §9.1's version table listed a
`.v1`/`.v2` hash pair per gate **without naming the raw input**, and the prose beside it quoted
`correct=139, total=153`. §5.7 registers a *different* GATE153 artefact —
`REGRESSION_BASELINE_153.json`, 143/153 — so checking the two numbers against each other produced an
apparent contradiction that was really an unattributed number. Every row now carries the raw path and
its SHA-256, and every value is reproducible (the `.v1` column from
`fc27eef:dist/observer/canonicalise.py`, the `.v2` column from the current file). The three
registered pairs, all re-measured for this table:

| gate | raw input | raw SHA-256 | `.v2` | rows | aggregate |
|---|---|---|---|---|---|
| 153 | `optic_v12_ab_20261214/out/g153_BASE_ON_P.json` | `4013bff0…` | `f75d1851…` | 153 | 139/153, 0.908497 |
| 153 | `panel_ops_20261203/REGRESSION_BASELINE_153.json` | `c0ac6a2b…` | `7f573b2b…` | 153 | 143/153, 0.934641 |
| 82 | `optic_v12_ab_20261214/out/g82_BASE_ON_P.json` | `231e6500…` | `36981c26…` | 82 | 59/82, 0.719512 |

The two GATE153 rows are two different historical artefacts of one gate. Neither corrects the other,
and the qualification does not depend on which one is "the" GATE153 score, because §5.7's comparison
is field-level.

---

## C35-2 — actual location unavailable vs verified-but-no-S1-counterpart

The reviewer's counterexample (entry module, name in S3, **verified** path outside both scopes, no S1
counterpart) was answered by two incompatible sentences in §7. The root cause was vocabulary, not
priority: "no handle on the location" and "here is the location and it is not a frozen object" were
both called *identity unavailable*.

| marker | v3.5 | v3.6 |
|---|---|---|
| §7 precedence table | 6 rows keyed on the observation, both F05 senses merged | 6 rows keyed on **two independent questions**: was the location established at all, and what is its relation to the frozen scopes |
| §5.5 case table | 4 rows, one F05 row | 5 rows: "location cannot be verified at all" → F05 with **no location statement**; "verified inside an S2 scope, no frozen identity" → F05 **with the path recorded** |
| §5.1 runtime rules | "resolves outside both scopes and the name is in S3 → F04" | split into entry (F03, label kept, `counted_as_f04 = false`) and non-entry (F04) |
| `OTHER_SIDE_OBSERVED` | listed, and §6.3 already defined it as resolving to the *other protected directory* | now tied explicitly: resolving outside both scopes satisfies `NAME_SHADOWING` **only**, never `OTHER_SIDE_OBSERVED` |

Three consequences are registered as rules, each of which was reachable under v3.5: a verified
location is never F05; `OTHER_SIDE_OBSERVED` requires the other protected directory; the general
codes are recorded but not stacked on the entry.

---

## C35-3 / C35-4 — the decision table became a decision procedure

The reviewer's decisive objection: §6.1.2 allowed one evidence state to receive **both**
`VALID_RUN` and `INVALID_RUN`, and **could not produce F02**, a registered Stage I hard failure. Both
are consequences of the *form* — combinations written as rows.

| aspect | v3.5 | v3.6 |
|---|---|---|
| form | 15 rows of combinations | **31 atomic facts** + an explicit composition rule |
| `VALID_RUN` | a positive row matched on output/point presence | a **result**: empty failure set **and** all required evidence verified. There is no `VALID_RUN` row |
| coexistence | "no row offers two primary codes" — a property of the rows, not of the states | union of all independent triggers, with the entry-module subsumption as the only de-duplication |
| primary | specificity prose | a **registered fixed total order** `F12 > F08 > F01 > F02 > F03 > F04 > F05 > F11 > F10`, applied only to reporting; compatible with the two examples the document already committed to |
| primary reason | most rows `—` | dedicated code if registered, **else the F number itself** — a registered fallback |
| F02 | unreachable | reachable (fact 6) |
| incoherent states | silently answered | **refused**; the registered incoherent pairs are enumerated, not left to prose |
| coverage argument | "which combinations did we think of" | fact list = Stage I predicate list; the composition rule is defined for any subset |
| executable form | none | `dist/observer/decide.py` + `dist/observer/test_decide_synthetic.py` |

The eight synthetic states the reviewer asked to be checked, as produced by `decide.py`:

| # | synthetic evidence | failure set | primary | verdict |
|---|---|---|---|---|
| 1 | legal output, entry on the wrong side | {F03} | F03 | `INVALID_RUN` |
| 2 | P2 missing + a retained value outside its declared domain | {F10,F11} | F11 | `INVALID_RUN` |
| 3 | both points missing, legal output exists | {F11} | F11 | `INVALID_RUN` |
| 4 | points and output complete, abnormal termination established | {F10} | F10 | `INVALID_RUN` |
| 5 | launch refused by an empty environment variable | {F08} | F08 | `INVALID_RUN` |
| 6 | scoring exception, output unparseable | {F10} | F10 | `INVALID_RUN`, `SCORING_EXCEPTION` + `CANONICALISATION_REJECTED`, no `ITEM_SET_MISMATCH` |
| 7 | entry verified outside both scopes, no S1 counterpart | {F03} | F03 | `INVALID_RUN`, label `NAME_SHADOWING` |
| 8 | copy violates the registered diff | {F02} | F02 | `INVALID_RUN` |

53 assertions pass. The ones that a row table could not have made:

- every Stage I code reachable, **F02 included**;
- no single registered fact yields `VALID_RUN`;
- an empty failure set with all required evidence verified does yield `VALID_RUN`, and without that
  evidence does not;
- over all **1024** coherent subsets of a ten-fact representative set, exactly one primary, always the
  minimum of the failure set under the registered order;
- 13 registered incoherent pairs are all refused, and an unregistered fact is refused rather than
  ignored.

**The defect is demonstrated, not described.** The same test file transcribes v3.5's row logic and
asserts that it (a) returns two different verdicts for state 1, (b) contains no code able to produce
F02, and (c) has no rule at all for a state with two independent failures. So "the old arrangement
was wrong" is a failing assertion, not an opinion.

**Two facts added so the F10/F11 separation survives the rewrite (R11a 4.4.D).** The reviewer's list
of missing states included two tool-construction rows — "canonical construction produced a field
§9.1 does not register" and "raw passed but no rendering rule exists for a field" — both F11, and it
required that they never be merged back into F10. They are now facts 30 and 31, and five assertions
guard the distinction: each yields F11 alone; a raw rejection plus a construction defect yields
{F10,F11} with F11 primary and both reason codes retained; and every F11 fact reaches F11 and none
reaches F10. Without them the table would have been incomplete in exactly the way the reviewer warned
about, and a fault in our own code could have been reported as a fault in the run.

---

## C35-5 — applicability stage, and absence is not an inference

| v3.5 | v3.6 |
|---|---|
| §6.1.2 rows said "P1 was not reached" / "P2 was not reached" on the strength of a missing record | "**No verifiable P1 observation record was available**"; a stronger statement needs independent evidence and is its own fact |
| "absent" was one bucket | §6.1.1 separates three: **required but absent** / **present but unusable** / **not applicable because launch was refused**. Only the first two are failures |
| a refused launch would also have raised F10/F11 for evidence that never had a chance to exist | the third bucket is explicit: evidence is marked `not applicable`, the pre-launch failure is the whole finding; the incoherent combination is refused by the decision procedure |
| §5.2 rule 4 required absence "plus its cause" | the cause **may be `unknown`** — requiring a caused name would force the controller to invent one |

---

## C35-6 — the four direct conflicts

| conflict | v3.5 | v3.6 |
|---|---|---|
| 1 — P1 `sys.path` moment | §6.1: after `run_path` returns; §6.4.1: "when the gate's module body begins executing" | §6.4.1 now says the same thing as §6.1: the measured interpreter's path state **when `runpy.run_path` has returned to the observer** |
| 2 — absence → "not reached" | see C35-5 | see C35-5 |
| 3 — `SCORING_EXCEPTION` vs `ITEM_SET_MISMATCH` | table allowed the pair, prose forbade it | one four-row table, registered verbatim from the review; `ITEM_SET_MISMATCH` requires a comparison that ran and failed |
| 3b — §5.6 last sentence | "F10 firing without such an exception stands as a completeness failure" | **withdrawn**. F10 alone establishes no reason code and no item-set claim |
| 4 — `os._exit()` | "P1 exists whenever `os._exit()` is reached" in the same cell as "may be present or absent" | "may be present or absent, **depending on when termination occurred relative to the verified P1 write**" |

Also in this round, from R12's text-sync items: §5.6's "preparation-stage static mapping extraction"
became "**preparation-stage execution of the registered mapping-construction fragment**" (the `exec`
does execute it), and §5.7's GATE153 withheld list no longer includes `genes`, a field GATE153 does
not emit.

---

## C35-7 — file identities of the frozen text

| v3.5 | v3.6 |
|---|---|
| §11 named `PREREG_WAVE15A_v3_3.md` and `CHANGES_v3_2_to_v3_3.md` while claiming they were corrected | `PREREG_WAVE15A_v3_6.md` and `CHANGES_v3_5_to_v3_6.md`, and `build_frozen_inputs.py` now reads the v3.6 path |
| §9.1 registered `dist/observer/canonicalise.py`; §11 listed `tools/canonicalise.py` as hashed | §11 now has a tool-identity table: observer, canonicaliser and decision procedure are all executed **from `dist/observer/`** and hashed there; `tools/` holds the extractor and the freeze builder. There is no `tools/canonicalise.py` |
| `decide.py` was new and unhashed | hashed under `tools.decide` |

`FROZEN_INPUTS.json` rebuilt: the diff against v3.5's file is exactly two keys, `preregistration`
(path and hash) and `tools` (added `decide`). S1 inventory, S3 names, extractor hash, extractor
validation and the expected multisets are unchanged. 21 files, 7 shared names, 3 serving-only,
4 repository-only.

---

## Test state after this revision

| suite | result |
|---|---|
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_decide_synthetic.py` | **53/53** (new) |
| `dist/observer/test_observer_synthetic.py` | 36/36 (measured, not carried over) |
| `tools/test_extract_synthetic.py` | all pass |
| numeric-domain semantics (six cases) | 6/6 (new) |
| real-artefact canonical hashes | unchanged on all three registered inputs |

## What is still not done, and is not claimed

- No gate copied, edited or run; no `query_marker` call; no scoring.
- No arm, no `ON_P`, no annex A execution, no P1/P2 record, no manifest.
- The repository-side baseline does not exist yet; the two reference scores still cannot attest
  repository-side migration on their own.
- `hist_20261203` chain identity remains `historical_execution = INFERRED`, provenance **not
  established** — unchanged from v3.5 and not upgraded by anything here.