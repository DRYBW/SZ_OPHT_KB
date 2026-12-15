# Change table — v3.7 → v3.8

Organised by the four closing conditions of `astra_prereg_v37_review.md` §10 (C37-1 … C37-4).
Nothing was executed: no gate copied, edited or run, no `query_marker` call, no scoring, no
qualification run.

Verification state at the time of writing:

| suite | result |
|---|---|
| `dist/observer/test_decide_synthetic.py` | **90/90** (was 76) |
| `dist/observer/test_canonicalise_synthetic.py` | 33/33 |
| `dist/observer/test_observer_synthetic.py` | full pass |
| `tools/test_extract_synthetic.py` | full pass |
| registered historical artefacts, canonical SHA-256 | `f75d1851…`, `7f573b2b…`, `36981c26…` — unchanged |
| registered tool hashes vs files on disk | 5/5 match, 0 stale |

---

## C37-1 — identity intersections and chapter synchronisation

**§5.1 withdrawn and rewritten.** The wrong-side row no longer requires "both hashes matching", and the
entry row no longer says "F03 only". Both now state that a verified wrong-side location establishes
`OTHER_SIDE_OBSERVED` on its own, and that entry precedence resolves F03-versus-F04 over the same
object and nothing else, so an independently established F05 remains counted.

**§7's six-row table changed column semantics.** The column headed "primary F" is now "failure
contributed", and the table says explicitly that the primary is §6.1.2 Step 3's business. This is what
made T37-02 report F05 alone: an entry verified as the wrong file inside its own S2 satisfied fact 9 and
fact 15, which is `{F03, F05}`, while that column offered F05.

**A row was added** for the case the six-row table had no line for: an entry, verified inside a
permitted S2 scope, whose path is not the registered entry path, with no frozen source identity —
`{F03, F05}`, primary F03. astra accepts this set.

**Fact 15's co-firing corrected.** It named facts 10 and 11 for the same observation, but fact 15
requires the location inside an S2 scope and fact 11 requires it outside both — the intersection is
empty. It now names fact 7 (entry) and fact 10 (non-entry), and the 11/15 pair is registered as
**incoherent** and refused (test T37-09).

---

## C37-2 — check execution state and frozen-object attribution

**Fact 33 extended by 33b — the freeze blocker.** Every check §5.4.1 registers now carries a recorded
completion state:

| state | meaning | effect |
|---|---|---|
| `PASS` | executed, condition holds | no fact |
| `FAIL` | executed, specific failure determined | the fact that failure registers |
| `NOT_APPLICABLE` | no opportunity to run, by stage or prerequisite | no fact; never enters 33b |
| `NOT_EVALUATED` | should and could have run, but did not, or completion unverifiable | **fact 33b → F11**, naming the check |

Two boundaries registered, because they are what keep 33b from becoming a blanket F11:

1. **Prerequisite absent → that evidence's own fact, not 33b.** Unparseable raw output is fact 25b
   (F10); 33b is not added. A check cannot be reported as skipped when there was nothing to run it on.
2. **Everything available and the check skipped → 33b.** This is the state that previously produced an
   empty failure set and let `VALID_RUN` be reachable with I4 never executed.

**Fact 2 narrowed and split.** "A frozen input, config or environment value differs" was wider than
F08's meaning: a gate original is stored in `FROZEN_INPUTS.json`, so changing one satisfied fact 2 (F08)
*and* fact 32 (F01) and reported `{F08, F01}` against the registered `{F01}`.

- **2a** now covers §4.3's registered scoring inputs, execution configuration and environment, plus
  applicable pre/post input-integrity comparisons, and states that **storage in `FROZEN_INPUTS.json` does
  not by itself make an object an F08 object**.
- **2b** registers **gate execution-path conformance**: the actual execution path must resolve to the
  gate path registered for that arm, and a verified mismatch is F08 **even when the two files are
  byte-identical**. Bytes identical is the expected state for A0/A1, so byte comparison alone cannot
  detect an A1 run that executed A0's file; missing or unverifiable path evidence remains F11 under facts
  20/33b.

Union semantics are preserved: a changed gate original **and** an independent configuration mismatch is
`{F01, F08}` with primary F08.

---

## C37-3 — launch lifecycle

**`OBSERVER_PRE_GATE` generalised** to "the measured process has started and gate invocation has not yet
occurred", with the baseline required only **once its collection stage has been reached**, recording its
actual availability and verification state. The state v3.7 could not express — process started, baseline
never written — is now decided:

| evidence | outcome |
|---|---|
| baseline complete, found an S3 name | fact 17 → F05 |
| baseline due and absent or unverifiable | fact 33b → F11, naming `baseline` |
| process also terminated abnormally (fact 29) | F10 added independently; primary F11 |
| no scoring call occurred | no `SCORING_EXCEPTION` created |

**Launch intent separated from launch.** §5.2 writes the controller's start event *before* launching, so
that record establishes an attempt, not a child. Three states are registered:

| state | consequence |
|---|---|
| launch attempt registered | nothing by itself |
| child launch confirmed | exit record required; absence is fact 21a (`TERMINATION_UNKNOWN`) |
| launch failure established | **fact 21b (F11)**, and **no** termination-unknown claim |

`21a`/`21b` are registered as incoherent together, since a launch cannot both be established and
established-not-to-have-happened. A state where even launch success cannot be established is fact 33b,
not evidence about a termination outcome. This also gives Step 0's "refusal with no established ground"
a decision path rather than an investigation note alone.

---

## C37-4 — textual synchronisation and pure-synthesis regressions

Every item in the review's §8 table:

| location | fixed by |
|---|---|
| change table C36-1 line claiming a wrong F05 trigger | rewritten: outside both scopes is F03/F04 regardless of S1 |
| §5.1 "both hashes match" | withdrawn |
| §5.1 entry "F03 only" | withdrawn |
| §5.6 "would then be smaller" | replaced with the conditional statement; `SCORING_EXCEPTION` is not an exclusive route |
| §6.1.2 Step 1 "exhaustive for Stage I" | replaced with the bounded coverage claim |
| fact 15 with the impossible fact-11 intersection | corrected; pair registered incoherent |
| nine-column note "only row 5 has one" | lists facts 5, 7 and 15 |
| "Fact 34 separates an unparseable output" | "Fact 25b… (25a)" |
| Step 0 note saying `{F12, F08}` reports primary F08 | corrected: **F12** |
| Step 3 fallback list missing F08 | F08 added |
| "twenty Stage I states" | replaced by "every Stage I state listed above" |
| §11 "only tools that execute are frozen" | states the extractor **is** frozen (it produces the expected identity multisets and the inventory cannot be audited without it) while the builder is not |

**And one correction of my own that the review flagged**: the `{F12, F08}` primary was reported as F08 in
the v3.7 change table and covering note. Under the registered order it is F12. Corrected in both
documents.

**Tests added** — `test_decide_synthetic.py` 76 → **90** assertions, all pure synthesis, no gate, no
scoring:

| id | assertion |
|---|---|
| T37-01 | entry wrong side, verified, no frozen identity → `{F03,F05}`, primary F03 |
| T37-02 | entry wrong file inside its own S2, no frozen identity → `{F03,F05}`, primary F03 |
| T37-03 / 03b / 03c | I4 never executed → `{F11}` named; unparseable raw → `{F10}` only, no extra F11; a skipped check cannot be `VALID_RUN` |
| T37-04 / 04b | gate original alone → `{F01}` with no blanket F08; with an independent config mismatch → `{F01,F08}` primary F08 |
| T37-05 | A1 executes A0's path with identical bytes → `INVALID_RUN` on F08, not F02 |
| T37-06 / 06b | baseline due but absent after start → `{F10,F11}` primary F11, and no `SCORING_EXCEPTION` |
| T37-07 / 07b | confirmed launch failure → F11 with no `TERMINATION_UNKNOWN`; an established launch with no exit record still is `TERMINATION_UNKNOWN` |
| T37-08 | `{F12,F08}` → primary **F12** |
| T37-09 | inside-S2 and outside-both-scopes for one observation → refused as incoherent |

T37-10 and T37-11 are Stage II comparisons and are registered in §9.3: with the all-four-pairs rule, an
arm whose own repetitions differ necessarily differs from every other arm, so F06 and F07 hold as a
**mathematical consequence** of F09 and must not be reported as independent copying or parameterisation
evidence.

## Files changed

| file | change |
|---|---|
| `PREREG_WAVE15A_v3_8.md` | this version (renamed from `PREREG_WAVE15A_v3_7.md`) |
| `CHANGES_v3_7_to_v3_8.md` | this file |
| `CHANGES_v3_6_to_v3_7.md` | the C36-1 sentence the review identified |
| `dist/observer/decide.py` | facts 2a/2b, 21a/21b, 33a/33b; three new incoherent pairs; `FACT_IDS` for the new names |
| `dist/observer/test_decide_synthetic.py` | 90 assertions |
| `dist/observer/canonicalise.py` | docstring version reference → v3_8 (no model change; payload bytes unchanged) |
| `tools/build_frozen_inputs.py` | reads `PREREG_WAVE15A_v3_8.md` |
| `FROZEN_INPUTS.json` | rebuilt; 5/5 hashes match |