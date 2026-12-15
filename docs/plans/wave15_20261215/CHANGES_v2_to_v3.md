# Changes: preregistration v2 → v3

Against `astra_prereg_v2_review.md` R01–R06. No arm, repetition or run added: still 2 gates ×
4 arms × 2 processes = 16.

## R01 — A1 does not measure annex A's fallback

| | |
|---|---|
| v2 said | "no claim that an unset variable reproduces original behaviour — that is A1's job to measure" |
| wrong because | A1 executes the **shipped** line, which contains no `os.environ.get`. A1 never touches annex A, so it cannot measure annex A's fallback |
| v3 says | §4.2: A1 measures copy fidelity only — in-place original vs byte-identical copy, same target, same conditions. The fallback default is exercised by **no arm** and is listed in §14.6 as an untested property |
| consequence | no claim of backward compatibility for annex A anywhere in the document |

## R02 — protected-module reference, observation boundaries, observer influence

| item | v3 |
|---|---|
| protected reference | §5.1 freezes the four originals, both cores, and every module resolving under either `mcp_server`, with expected path prefixes per side; pre-frozen vs runtime-actual both stored, freeze never rewritten |
| three snapshots unrealisable | **C05.2 was a real defect and is fixed by redesign, not rewording**: both gates execute scoring at module top level, so "after import, before scoring" does not exist. §6.1 registers **two** points — P1 `runpy.run_path` returns, P2 `atexit` — and states the limit (an import replaced before P1 is not distinguished by identity at P1) |
| "three snapshots prove no continuous mixing" | deleted; §6.2 quotes the ruling's R02-B wording verbatim and §1 states the strongest supportable sentence |
| A0→A1 bounds observer influence | **deleted** (§6.3). A shared observer effect cancels in the comparison. A0→A1 measures copy fidelity only; observer effect is recorded as unquantified |
| "why it cannot be faked" | renamed to "evidence source and verification method" (§6.4); no trusted-execution model claimed |
| `EYEKB_ROOT` as read evidence | §3 splits **configured data** from **data actually read** and claims only the former |
| finding classes | §6.2 separates `OTHER_SIDE_OBSERVED`, `IDENTITY_REPLACED`, `SAME_SIDE_SET_CHANGED`, `EVIDENCE_MISSING`; the third may never be written as proven mixed loading (F04 row) |

## R03 — canonical payload closed

| item | v3 |
|---|---|
| identity inside the hashed bytes | §9.1 gives the schema as `[identity, …]` with identity as the **first element of the hashed content**, not only the sort key |
| "11 items" ambiguity | §9.1 states two schemas: GATE153 2 + 6, GATE82 2 + 9. No forced alignment |
| aggregate fields | §9.1 fixes `total`/`correct`/`acc` (153) and `total`/`n` (82) as payload members compared **after** per-item levels, never substituting for them |
| `purity` rounding vs exact comparison | `format(x,'.6f')` replaced by `repr(float(x))` — shortest round-trip, lossless, no rounding rule introduced |
| `top3` | carried as emitted, serialised by `repr`, no cross-gate normalisation (ruling §14.4) |

## R04 — comparison level renamed, C07 claim narrowed

`§9.3` level 4 is now **per-item supporting evidence**, not per-item score, and §5.3 states both
what the static read closes (per-item *output* exists, so item-level comparison is implementable)
and what it does not (per-item *output* is not per-item *score*; the two gates' `top3` second
elements are not the same quantity).

## R05 — per-run verdict separated from per-batch classification

`§9.4` now has two levels. Per run: `INVALID_RUN` or `VALID_RUN_PENDING_BATCH`, written into that
run's manifest at run end. Per gate per batch: `NON_REPRODUCIBLE` / `HARNESS_QUALIFICATION_FAILED` /
`VALID_MATCH_OBSERVED` / `VALID_DIFFERENCE_OBSERVED`, written once after the gate's 8 runs. A batch
missing a valid run is `INCOMPLETE`, which is not one of the four. Storage model updated to match
(§11).

## R06 — nineteen textual inconsistencies

| location | fix |
|---|---|
| §2 | C07 now cites §5.3 |
| §3 | `genes` now cites §5.3 |
| §4.2 | A1 rewritten per R01 |
| §4.3 | four archived configurations mapped to their switches in the main text |
| §5.1 | `full set` → **multiset with multiplicities** |
| §5.1 | "no seed needed" → static finding quoted as a static finding, with the registered strategy stated |
| §5.2 | per-run verdict, per R05 |
| §6.4 | heading changed |
| §6.3 | A0/A1 observer bound removed |
| §8 | title → "Comparison pairs and failure classification" |
| §9.3 | level 4 renamed |
| §9.3 / §9.4 | all F06/F07 pairs cited, including A0 vs A2 |
| §9.4 | "one primary class per run" → per gate per batch |
| §11 | one storage model, explicit per-run file naming |
| §11 | output root carries `qualification_id` |
| CHANGES C03 | "A1 measures it" deleted |
| CHANGES C05 | observer-influence claim narrowed |
| CHANGES C07 | closure limited to static confirmation of per-item output |
| CHANGES scope | "no gate modified" → originals untouched; **copies carry annex A only** |

## Scope statement, restated

No fifth arm. No `ON_A` arm. No `OFF_*` simulation on the repository side. No code × data
cross-factor design. No third repetition. No substitute knowledge base. No change to any core, gate
or scoring logic. Originals are not modified; copies differ from their originals by annex A and
nothing else. 16 qualifying process runs.

## One thing v3 does not resolve, and does not paper over

If the identity keys prove non-unique at freeze time, the `occurrence_index` fallback in v2 had a
circularity: the index was defined by the gate's emission order, which cannot be known without
running the gate. v3 removes the fallback and instead states that a non-unique key **stops the
freeze and returns to review** (§14.3).