# Changes: preregistration v3.2 → v3.3

Against `astra_prereg_v32_review.md`. **No arm, repetition or run changed: still 2 gates × 4 arms × 2
= 16.** Four arms, annex A, `ON_P`, P1/P2, the conservative result classes, full identity-multiset
equality for F10 and the 16 runs are preserved as astra directed.

astra conditionally approved v3.2's design and opened seven conditions. Coverage:

| astra | where it landed | nature |
|---|---|---|
| R07a | §7 stage column + "which failures stop execution"; §9.4 reason codes | classification rule |
| R09a | §5.4 raw whitelist and mapping; §5.4.1 three uniqueness checks; §14.3 | spec determinism |
| R10a | §5.1 three sets S1/S2/S3; §6.2 baseline uses S3 only | detector correctness |
| R10b | §5.1 normal-hit conjunction; §5.5 member comparison and file types; §6.3 `NAME_SHADOWING`; §6.4 F03 exact rule | detector/spec consistency |
| R11a | header; §5.2 controller records; §6.4.1 evidence timing; §11 version refs and non-overwrite | audit chain |
| R12 | §2 authority text verbatim; §5.6 extractor and three withdrawals; §14.8 | inventory provenance |
| R13 | §3.1 runtime mutation boundary; §6.3; §7; §11 prohibitions; §14.7 | claim boundary |

## The two conditions that were real defects, not documentation drift

**R10a could have rejected all 16 runs before they started.** The repository inventory contains
`__init__.py` and `__main__.py`. If inventory basenames were used as globally forbidden module names,
the pre-run baseline would find `sys.modules["__main__"]` — present in every Python process — and
refuse. `runpy.run_path(..., run_name="__main__")` then *replaces* that entry with the gate under
test, so after P1 the check would be flagging the gate itself. §5.1 now defines three sets that were
conflated in v3.2: S1 = the 21 on-disk files (F01), S2 = anything resolving under either directory
(identity observation), S3 = four explicitly registered import-semantic names (F04, pre-run baseline).
`__init__` and `__main__` stay in S1 and are excluded from S3 by construction.

I checked the existing `observer.py` against this: it uses a hardcoded four-name set, so the failure
mode astra predicted is not in the code. It is not in the code for the *wrong* reason — a four-name
set under-covers what v3.2 had promised (21-file scope), which is the opposite defect. §6.2 now binds
the implementation to S3, and S2 is path-based so coverage is not lost as a result.

**R07a made `NON_REPRODUCIBLE` unreachable by construction.** v3.2 registered F09 as a hard failure
and separately wrote "a stop halts the affected qualification". Take them together and the first
discrepancy between two repetitions halts the batch after two runs; §9.4 I1 then fails and the batch
can only be `INCOMPLETE`. The classification Stage II exists to produce could never be issued — and
`NON_REPRODUCIBLE` is *defined* as "every required run valid, two repetitions disagree". §7 now has
an explicit stage column: F01–F05, F08, F10–F12 are Stage I (per-run, stop the run); F06, F07, F09
are Stage II (evaluated only once all eight runs are registered, and early discovery does not change
the plan). "Stopping at the first match" governs only the issued class, never the record.

## Three claims of mine withdrawn (R12)

astra's wording: *"你给出的 GATE153 行号已经直接否定了'所有判定都在调用之前'这一具体论据"*. It is right.
`query_marker` is at `:283`, `ct in T2G` at `:292-294`. My own line table refuted my sentence.

1. **"Every inclusion decision precedes the query_marker call."** Withdrawn. The narrower survivable
   claim — the T2G test reads only `ct` and source literals, never `rank` or `pred`, so it is
   *data*-independent — is registered as an argument, not an assertion about order.
2. **`src` as a row field of GATE153.** Withdrawn. `:296` has it; `:345-347` does not. Cross-validation
   compares five fields, not six. I found this by reading the artefact's actual keys.
3. **"A mismatch means the extractor has a bug."** Withdrawn. A mismatch is *provenance or replication
   consistency unresolved* and suspends the freeze; the artefact is never the answer key and the
   extractor is never tuned until it agrees.

One consequence is registered rather than removed: a raised `query_marker` call drops that item before
the T2G test, so the emitted set can be smaller than the eligible set. §9.4 therefore separates
`SCORING_EXCEPTION` from `ITEM_SET_MISMATCH` so an infrastructure failure is not reported as tampering.

## R13 — the boundary I had no instrument for

GATE82 `:90-91` rebinds `kb._load_marker_dbs` at import time; GATE153 `:121`/`:170` do the same kind
of thing. Disk hashes are unchanged, so every F01/F03 check still passes — and every sentence of the
form "the core was unmodified during execution" would nonetheless be false. Per astra: no new
detector, explicit disclosure, and the wording is now registered in §3.1 with four forbidden
sentences, carried into §11, and named in F01 as **on-disk** modification only.

## Extractor state at the time of this version

`tools/extract.py` is written and tested: 25 synthetic assertions pass, and two real bugs were found
by them (a `sum()` over tuples in the comparison report; and a test expectation that was wrong in a
way that confirmed the gate's key layout is `p{pi}|{study}|{ct}`, so `src` in the gate's internal
record is the part prefix, not the legend code).

Cross-validation, restricted to fields persisted before the scoring call:

| gate | compared fields | result |
|---|---|---|
| GATE153 | `study, ct, n, want, tissue` | **153/153 identical**, 0 discrepancies |
| GATE82 | `probe, cluster, n, purity, truth, tg, tissue` | **82/82 identical**, 0 discrepancies |

Both deterministic across two generations. Both gates are **byte-identical** between `panel_ops` and
`FROZEN_ARCHIVE` (`GATE153.py` `387c1e04…`, `GATE82.py` `70b33125…`), so the gate that produced each
historical artefact is the gate in the archive — that is what makes the comparison addressable at all.

Per astra, this agreement is consistency within the compared scope and **not** correctness: a stable
repetition of the same error hashes identically. The record is `frozen/EXTRACTOR_VALIDATION.json`,
referenced by hash from `FROZEN_INPUTS.json`.

## Nothing else moved

§4 arms and annex A, §4.3 environment matrix, §5.1 input freezing, §8 comparison pairs, §9.1 payload
schemas, §9.2 repetitions, §9.3 comparison order, §10 `NON_REPRODUCIBLE` handling, §12 reuse rule,
§13 scope: unchanged from v3.2 apart from the cross-references the seven conditions required.

One wording tightening astra called a precision improvement rather than a blocker: §6.1 no longer says
P2 "observes the post-cleanup state", because reverse `atexit` order does not establish that all
cleanup completed.