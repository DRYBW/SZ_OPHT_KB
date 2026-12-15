# Changes v3.3 → v3.4

Scope: **R09b** in full, plus the parts of `R07b`, `R10c`, `R11b`, `R12a` and `R12b` that are
conditions rather than new detectors. **No new arm, no extra run (still 16), no new detector, no
change to the scoring rules, no change to the conservative result classes.** Nothing was executed:
no gate copied, edited, launched or scored, and `query_marker` was not called.

Source of the conditions: `astra_prereg_v33_review.md` (18,814 chars, retrieved on the first
attempt of the fixed retry loop at 16:28).

---

## R09b — the canonical payload had three mutually inconsistent definitions

**The finding.** v3.3 §5.4 carried a hand-written mapping table for the raw→canonical construction
while §9.1 carried the construction itself, and the implementation carried a third variant. They
disagreed in four places, two of which change which runs count as reproducible.

| # | v3.3 §5.4 | §9.1 / artefacts | consequence if a run followed §5.4 |
|---|---|---|---|
| 1 | `agg` for 153 = `{total, correct, acc, topn, twin}` | `topn`/`twin` excluded; `by_src`/`by_study` inside `agg` | only `by_study` differing would **not** move the hash (astra FC1 violated); only `topn` differing **would** (FC2 violated) |
| 2 | `mode`/`collapse` only ever in `agg` | same membership, but §9.1 put them at the payload top level for 82 | two legal layouts for one input (FC3) |
| 3 | per-row `identity` + `evidence` as **named** dicts | **positional** arrays, identity first | two byte sequences for one input (FC3) |
| 4 | `top3[1]` through `repr(float)`, "not an integer on both gates" | `int` on both — 396/396 and 242/242 occurrences measured | int `10` encoded `"10.0"` vs `10` (FC5) |

**The fix, and why it is a deletion rather than a correction.** §5.4 now defines the raw whitelist
and nothing else, and says so; the construction is defined once, in §9.1. A corrected second table
would still be a second definition. §5.4 keeps only what is genuinely raw-level information.

**Implemented as a load-time assertion, not a promise.** `canonicalise.py` asserts at import that
`aggregates ∪ {rows} ∪ excluded == whitelist`, with `excluded ⊆ whitelist` and
`aggregates ∩ excluded = ∅`. If a future edit drops a field from the aggregates without adding it
to the excluded list, the tool refuses to load. An unregistered raw field can therefore never
disappear through the excluded list (astra FC4).

## R09b — identity was stored as the sort string, merging two registered checks

The v3.3 code did `row[0] = "|".join(identity)` and used the same value as the sort key. Two
consequences, both real:

- "identity multiplicity is 1" and "the derived sort key is unique" became the same set lookup,
  so the two checks the preregistration listed separately were one check in fact.
- two **distinct** identities `("A|B","C")` and `("A","B|C")` were reported as
  `duplicate identity 'A|B|C'` — the wrong diagnosis, since a duplicate is fixed by finding the
  repeated item while a collision is fixed by changing the separator or the key construction.

Now: identity is stored as a **list**, the sort key is **derived and not stored**, I1 runs before
I2, and a collision is reported as `sort-key collision` naming both identities. Reversing that
order would relabel every genuine duplicate as a collision.

## R09b — four registered checks, with the stage of each

v3.3 listed three and described the first as "the multiset check of §5.1, restated at the item
level". That sentence is withdrawn: `expected = {A:2, B:1}` and `observed = {A:2, B:1}` are equal
multisets and neither has unique identities.

| # | check | stage | failure |
|---|---|---|---|
| I1 | expected identity multiplicity is exactly 1 | freeze | stop the freeze |
| I2 | derived sort key unique across distinct identities | freeze | stop the freeze |
| I3 | identity elements are non-empty JSON strings, **no coercion** | freeze | stop the freeze |
| I4 | observed identity multiset equals the frozen expected multiset | per run | F10 |

**I3 closes the `None` hole astra named.** v3.3 referred to "the registered coercion" without ever
giving the rule, and the code applied `str()`: `str(None)` is `"None"`, a plausible-looking
identity made from a missing value. Identity values must now already be strings; `None`, numbers,
booleans, lists and empty strings are each F10.

**I1/I2/I3 were absent from the extractor.** They existed only in prose. `tools/extract.py` now
enforces all three immediately before writing a frozen file and exits non-zero writing nothing.
The existing frozen files are unique (153/153, 82/82), which is the absence of the defect, not
evidence of the check.

## R09b — number rendering, and the `1` vs `1.0` falsification condition

The rule is now type-directed from the JSON lexical form and there is no per-field exception:

| raw text | Python type | canonical bytes |
|---|---|---|
| `1` | `int` | `1` |
| `1.0` | `float` | `"1.0"` (repr, carried as a JSON string) |
| `true` | `bool` | `true` |
| `NaN` / `Infinity` | float | **F10**, at any depth |

The input text fixes the type before canonicalisation begins, so two compliant implementations
cannot disagree — which is exactly astra's FC5. The serialiser runs with `allow_nan=False`, so a
value that escaped validation raises instead of writing a payload that cannot be re-parsed.

**Two type facts found by measuring the artefacts, not by assumption:**

- `ok` is `bool` on GATE153 and **`int` 0/1** on GATE82. Both carried as-is. `ok` is never compared
  across gates, so the difference cannot manufacture a false equality.
- `top3[1]` is `int` on **both** gates. v3.3 declared it non-integer and routed it through
  `repr(float)`; the declaration was false and the rule was the FC5 hole. Withdrawn, not corrected.

## R09b — coercion on `mode` / `collapse` withdrawn

v3.3 implemented `str(v)` for `mode` and `bool(v)` for `collapse`. `bool(1)` would accept an int
where the gate emits a JSON boolean and hide a drift. Both are now type-checked and refused on
mismatch.

## R09b — schema version moved, and the v1 hashes are superseded

The identity representation changed, so the bytes changed, so `g153.v1`/`g82.v1` →
`g153.v2`/`g82.v2`. A schema version that does not move when the bytes move is worthless.

| gate | `.v1` (superseded, must not be quoted) | `.v2` (current) | rows |
|---|---|---|---|
| 153 | `dd5f26db…85933e51` | `f75d1851…0ec7aa64` | 153 |
| 82 | `9bc8990a…31458fd` | `36981c26…38b124cb` | 82 |

**The change is confined to what it claims.** Diffing both payloads on the same raw input: all 153
and all 82 rows have byte-identical evidence (`row[1:]`), byte-identical `agg`, and
`old_row[0] == "|".join(new_row[0])`. Only the identity representation and the schema string moved.
`agg` still reports `correct=139, total=153, acc=0.908497` and `total=59, n=82, acc=0.719512`,
matching the Wave 1 numbers. This is a representation fix, not a data change.

No qualification run has ever been executed, so no baseline, manifest or artefact references a
`.v1` hash. The `.v1` hashes came from a self-test and are recorded here only so they cannot be
mistaken for results later.

## Verification performed (not claimed — run)

| check | result |
|---|---|
| `test_canonicalise_synthetic.py` on v3.4 code | **28/28 pass** |
| same suite on v3.4 **v3.3 code** (reverse check) | **17/28 pass, 11 fail** — the suite has teeth |
| collision case on v3.3 code | reports `duplicate identity 'A|B|C'`; on v3.4 reports `sort-key collision` |
| `NaN` inside `top3` on v3.3 code | **accepted** (would write invalid JSON); on v3.4 refused |
| `identity=None` on v3.3 code | **accepted** as `"None"`; on v3.4 refused |
| `mode=1` / `collapse=1` on v3.3 code | **silently coerced**; on v3.4 refused |
| real artefacts, twice each | 153 → `f75d1851…`, 82 → `36981c26…`, identical on repeat |
| v1↔v2 payload diff | evidence and `agg` byte-identical on all 235 rows |
| `tools/test_extract_synthetic.py` | **ALL PASSED** |
| `guard_identity_unique` negative cases | **6/6 refused** (duplicate, collision, `None`, int, empty, missing) |
| `FROZEN_INPUTS.json` rebuilt | 21 files: serving 10, repo 11; shared 7, single-side 3+4 |

**What this verification does not establish.** Determinism is not correctness: a stable repetition
of the same error hashes identically. The suite proves the construction is total, deterministic and
that the five registered falsification conditions cannot be met by a legal input under the current
code. It does not prove my reading of what the payload should contain is the right reading — that
is a review question, which is why the document is not frozen.

---

## Still open after v3.4

| item | status |
|---|---|
| R07b — cross-arm pairing rule | condition closed in v3.3 text; needs confirmation it is complete |
| R10c / R11b / R12a / R12b | partially closed; not addressed in this revision |
| gate copy / gate launch / `query_marker` / scoring | **still not authorised, still not done** |
| freeze of this document | requires approval; nothing downstream can start before it |