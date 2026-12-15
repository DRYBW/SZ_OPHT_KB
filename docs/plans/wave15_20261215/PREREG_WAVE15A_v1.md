# Wave 1.5-A — Evaluation Harness Qualification: Preregistration v1

Date: 2026-12-15
Status: **DRAFT — not approved, nothing executed.** No gate has been copied, edited or run.
Governing ruling: `docs/plans/wave1_20261215/astra_step1conflict_review.md`

---

## 0. Freeze rule

This document is submitted for approval. Once approved its SHA-256 is recorded and it becomes
immutable. Any change to arms, frozen inputs, failure conditions or acceptance rules requires a
new version submitted as a fresh preregistration. No field may be reclassified after scores are
seen.

---

## 1. Question

Can the 153/82 reference gates be made to score a **named** core, and is the mechanism that does
so faithful — i.e. does it (a) not disturb behaviour when pointed at the serving core, (b) load
only the named core and its siblings, with no mixed loading or implicit fallback, and (c) repeat
deterministically?

This is a qualification of the **instrument**. It is not an equivalence measurement between the
two cores, and it does not answer whether the repository has caught up.

---

## 2. Authorisation boundary

| action | this preregistration |
|---|---|
| read the four gate originals, compute their SHA-256, static diff | performed already, permitted |
| write this preregistration | permitted |
| attach the proposed one-line diff | permitted (annex A) |
| build a rewritten executable copy of a gate | **requires approval of this document** |
| run a rewritten copy | **requires approval of this document** |
| modify a formal gate in place | **not requested, not approved** |
| modify any core or scoring logic | **not requested, not approved** |
| treat any qualification run as the formal repository baseline | **forbidden by §12** |

---

## 3. Objects under test

| object | root | how identity is recorded |
|---|---|---|
| serving core | `/mnt/D/EyeKB/mcp_server` | `__file__`, `__spec__.origin`, `realpath`, file SHA-256 |
| repository core | `/home/ubuntu/EYEKB_REPO/mcp_server` | same |

Both cores resolve `EYEKB_ROOT = Path(__file__).resolve().parents[1]`, at `eyekb_core.py:20` on
both sides, so pointing the gate at a root also changes which `kb/` is read. **This is accepted
and must be measured, not assumed**: §6 requires the knowledge-base root actually used, per arm.

**The comment on that line cannot be used as evidence.** Both copies carry the comment
`# /mnt/D/EyeKB` on `eyekb_core.py:20`; on the repository copy that comment is wrong, because
`__file__` there resolves to `/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py` and `EYEKB_ROOT`
becomes `/home/ubuntu/EYEKB_REPO`. Verified by reading both files. The repository's `kb/` is
therefore what a repository-side arm reads, whatever the comment says, and §6 records the resolved
path rather than the comment.

---

## 4. Arms

Naming follows the ruling §4.1. **A1 and A2 are not merged** — the ruling permits merging only if
file content and execution conditions are identical, and here they are not (A1 leaves the line
untouched, A2 changes it). Keeping them separate is what allows a copying effect to be told apart
from a parameterisation effect.

| arm | gate | core root passed | purpose |
|---|---|---|---|
| A0 | original, in place | none (hardcoded serving) | original behaviour reference |
| A1 | temporary copy, line untouched | none (hardcoded serving) | does relocating the file change behaviour |
| A2 | temporary copy, line changed | serving, passed explicitly | does the mechanism preserve scoring semantics |
| B | same copy as A2 | repository, passed explicitly | does the target switch, and does it isolate and repeat |

Every arm runs twice, in two separate processes (§9).

### 4.1 The change, in full (annex A)

```python
- sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
+ sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
```

One line, per gate, at `GATE153.py:13` and `GATE82.py:20`. Default reproduces the original
behaviour exactly, so an unset variable and A1 are the same execution. `os` is already imported at
both sites (verified). Nothing else in either file changes.

---

## 5. Frozen inputs

Frozen before any arm runs; recorded in `MANIFEST.json` with SHA-256.

| item | frozen as |
|---|---|
| gate originals | full SHA-256 of all four copies (serving pair + archived generator pair) |
| temporary copy | full SHA-256, plus the character-level diff against its original |
| core sources | serving `eyekb_core.py` and repository `eyekb_core.py`, full SHA-256 |
| knowledge base | root path used, plus SHA-256 of every marker db actually loaded |
| test set / scoring input | path, SHA-256, row count |
| functional switches | the four `EYEKB_ACT_*` values and `EYEKB_STATE_GUARD` as set per arm; all other `EYEKB_*` cleared |
| interpreter | `sys.version`, `sys.executable`, resolved path |
| dependencies | `numpy` version, and versions of everything the gate imports |
| working directory | absolute path per arm; **identical across arms** |
| randomness | seed fixed and recorded; if either gate draws a random number, that is disclosed here before running |
| scoring fields | `total`, `correct`, `acc`, and `by_src` / `by_study` breakdowns |
| comparison granularity | see §9 |
| tolerance | none pre-approved → §10 uses observation classes, not equivalence classes |
| repetitions | 2 per arm, separate processes |
| mixed-loading scope | every module imported from a `mcp_server` directory must resolve to one side only (§6) |
| shared dependency allowlist | `numpy`, stdlib, `yaml` only |
| output location | `docs/plans/wave15_20261215/out/<arm>_r<k>/` |

If either gate is found to be non-deterministic at this point, that is declared **before** the
runs and analysed separately; it does not become a reason to loosen a criterion afterwards.

---

## 6. Identity verification

The observer must not alter scoring semantics: it records only, and its own effect is bounded by
A1 (§4).

| recorded per run | source |
|---|---|
| gate file used | absolute path + SHA-256 |
| target entry module | `kb.__file__`, `kb.__spec__.origin`, `realpath`, SHA-256 |
| every `mcp_server` module in `sys.modules` | name → resolved path → SHA-256 (this is the mixed-loading test) |
| knowledge-base root | the resolved `EYEKB_ROOT`, plus per-db SHA-256 |
| environment | interpreter, cwd, effective `sys.path` head, the `EYEKB_*` values set |
| scoring input | path + SHA-256 |
| output | `raw_output_sha256` and `canonical_scoring_payload_sha256` |

Any module resolving to a different side than the target = F04.

---

## 7. Hard failures (from ruling §4.2, with the detector named)

| # | condition | detector |
|---|---|---|
| F01 | unauthorised modification of a formal gate, core or scoring logic | `git status` on the repo + SHA-256 of all four gate copies, before and after |
| F02 | a temporary copy differs from annex A beyond the one line | character diff against annex A |
| F03 | loaded target entry is not the intended object | `realpath` of `kb.__file__` vs the arm's declared root |
| F04 | mixed loading or implicit fallback across the two directories | `sys.modules` scan (§6) |
| F05 | identity records insufficient to attribute the score | completeness check on the §6 table |
| F06 | A0 vs A1 differ beyond the preregistered rule | §9 comparison |
| F07 | A2 does not preserve scoring semantics for the serving target | A2 vs A0, §9 comparison |
| F08 | test set, data, config or environment changed without approval | SHA-256 of §5 items |
| F09 | repeat runs do not meet the §9 repetition rule | §9 |
| F10 | gate aborts, test item missing, output incomplete, parse failure | exit status + item count vs A0 |
| F11 | output overwritten, run record missing, evidence chain broken | manifest completeness |
| F12 | scoring rule, tolerance or normalisation altered to explain an observed result | version lock on this document |

A stop means the affected qualification or comparison stops. Logs may be kept and the cause
investigated without changing conditions. A stopped run may not be deleted, nor may retries be
selected on outcome.

---

## 8. Explicitly not hard failures (from ruling §4.3)

None of these decide anything on its own:

repository artefact hash equal to serving; repository artefact hash different from serving;
repository score lower; repository score higher; repository score identical; a single-item
difference; the two `eyekb_core.py` files differing in SHA-256.

**These may support a difference observation. They may not by themselves invalidate the
instrument.** `HARNESS_QUALIFICATION_FAILED` and equivalence failure are recorded as two separate
failure types.

---

## 9. Reproducibility and comparison granularity

**Two runs per arm, in two separate processes** — a single process cannot show that module caching
is not masking the switch.

Per arm:

```text
SHA256(raw_output_run_1) and SHA256(raw_output_run_2)             both recorded
SHA256(canonical_scoring_payload) per run                          both recorded
```

A run passes the repetition rule when its canonical scoring payload hashes match across the two
processes. Raw artefacts are kept even when the canonical payload matches.

**Same object → hashes may be required to match. Different object → hashes may never be required
to differ.** This asymmetry is the whole point of the ruling and is adopted verbatim: A0 vs A1 vs
A2 are three executions of one target and are compared by equality; B is a different target and is
only compared by recorded difference.

Comparison is by item, not by total. For each arm pair, compare in this order:

1. test item identities (set equality)
2. test item count
3. per-item verdicts
4. per-item scores
5. aggregate score
6. missing and anomalous items

Total equality with divergent per-item results is reported as **partial**, never as "same".

---

## 10. Result classes

Ruling §4.5 offers `VALID_EQUIVALENT` / `VALID_DIFFERENT`, and a more conservative pair to use
when no equivalence standard has been pre-approved. **No equivalence standard is pre-approved
here**, so the conservative pair is adopted:

| class | meaning | may establish the repository baseline |
|---|---|---|
| `INVALID_RUN` | identity, completeness or evidence chain failed | no |
| `HARNESS_QUALIFICATION_FAILED` | the instrument did not qualify | no |
| `NON_REPRODUCIBLE` | repetition rule not met | not accepted |
| `VALID_MATCH_OBSERVED` | valid run, scores match at the recorded granularity | yes |
| `VALID_DIFFERENCE_OBSERVED` | valid run, difference observed in the recorded scope | yes |

The last two both permit establishing the baseline. **Equal scores are not a precondition for
establishing it** — the baseline records where the repository stands, including where it is behind.

---

## 11. Artefacts

```text
docs/plans/wave15_20261215/
  PREREG_WAVE15A_v1.md          this document, SHA-256 recorded on approval
  MANIFEST.json                 §5 frozen values + §6 identity records, one entry per run
  out/<arm>_r<k>/               raw output, canonical payload, identity.json, stderr
  dist/gates/                   the temporary copies, plus the diff against originals
  REPORT_WAVE15A.md             written after the runs, never edited afterwards
```

---

## 12. Reuse rule

Qualification-run outputs are **not** promoted to the formal repository-side baseline. A separate
baseline run, under the approved instrument, is required. Choosing "no reuse" in advance removes
the option of deciding afterwards which run counts — which is the thing the ruling forbids.

---

## 13. What this preregistration does not authorise

- No change to any core, to any scoring logic, or to any gate in place.
- No Wave 2 work, no interface compatibility work.
- No claim that the repository matches, or does not match, the serving behaviour.
- No score inside a paper, a report or a chart.

---

## 14. Items I am proposing, flagged for the ruling

1. **`kb/` travels with the root.** Pointing the gate at the repository also points it at the
   repository's knowledge base. I propose to measure this (§6) and to report code-side and
   data-side differences separately rather than pretending the arm varies one thing. If the ruling
   prefers isolating code from data, that needs a separate design and I would not guess it.
2. **A1 and A2 not merged** (§4), with the reason stated, rather than merging for convenience.
3. **Conservative result classes** (§10) instead of the equivalence pair, because no equivalence
   standard exists to approve.
4. **The archived generator runs four configurations, not one.** `build_migration_baseline.py:44-51`
   records `ON_P` (no switches), `ON_A` (`EYEKB_STATE_GUARD=0`), `OFF_P` (`EYEKB_ACT_OPTIC=0`) and
   `OFF_A` (both). The `P`/`A` suffix is the state guard, the `ON`/`OFF` prefix is the optic switch.

   I propose qualifying the instrument on **`ON_P` only** — no switches set — across all four arms.
   Reason: this wave qualifies the instrument, not a business configuration; a mechanism that is
   faithful with nothing set is a qualified mechanism. Equivalence across the other three
   configurations belongs to the baseline measurement, not here.

   There is also a hard constraint that makes the balanced four-configuration design impossible
   anyway: **`EYEKB_ACT_OPTIC` does not exist in the repository core** (Wave 1 §5), so `OFF_P` and
   `OFF_A` cannot run as arm B at all. That is not a failure of the instrument and must not be
   recorded as one — it is outside the applicable domain of the repository core. If the ruling
   wants the two `ON_*` configurations both qualified, they are runnable on both sides and I will
   add them; the two `OFF_*` configurations are not representable on the repository side.