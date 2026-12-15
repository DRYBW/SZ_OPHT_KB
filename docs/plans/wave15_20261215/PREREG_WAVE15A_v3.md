# Wave 1.5-A — Evaluation Harness Qualification: Preregistration v3

Date: 2026-12-15
Supersedes: `PREREG_WAVE15A_v2.md`
Status: **DRAFT — awaiting review. Nothing executed, no gate copied, edited or run.**
Governing rulings: `astra_step1conflict_review.md`, `astra_prereg_review.md`, `astra_prereg_v2_review.md`

v2 was conditionally approved on design (four arms, annex A, `ON_P`, conservative classes, 16 runs
all kept). Six remaining conditions R01–R06 are implemented here. Change table:
`CHANGES_v2_to_v3.md`. **No arm, no repetition, no run added.**

---

## 0. Freeze rule

Approval records the SHA-256 of this document; it then becomes immutable. Any change to arms,
frozen inputs, failure conditions, canonicalisation or acceptance rules is a new version. No field
may be reclassified after scores are seen.

Ruling §5.5, adopted verbatim:

> A `NON_REPRODUCIBLE` result is final for the affected qualification batch and cannot be converted
> into a passing result by additional retries. Diagnostic runs are permitted under separate run
> identities and must not be selected or substituted into the original repetitions. Any change to
> qualification conditions requires a new preregistration and an independent qualification batch
> linked to the original failure. All prior runs, failures and evidence must remain available. A
> later passing batch does not erase an earlier non-reproducibility observation.

---

## 1. Question, and what the evidence can support

Can the 153/82 reference gates be made to score a **named** core, and is the mechanism faithful —
does it load only the named core and its siblings, with no mixed loading or implicit fallback
observed at the registered observation points, and repeat deterministically?

**Stated limit, from the ruling.** A positive result supports this sentence and no stronger one:
*within the registered observation scope, no evidence of mixed loading, wrong target or fallback
was found.* It does **not** support "no transient mixed loading existed at any instant during the
run", and it does **not** support "all implicit fallback is excluded".

This is a qualification of the **instrument**, not an equivalence measurement between the cores.

---

## 2. Authorisation boundary

| action | status |
|---|---|
| read the four gate originals, compute SHA-256, static diff | performed, permitted |
| static read of gate output construction and available fields | performed, permitted (C07) |
| read the actual scoring input to verify identity keys and multiplicities | **permitted by ruling §14.3** (read-only; no gate call, no scoring call, no prediction) |
| write this preregistration | permitted |
| write identity-extraction, observation and comparison tools | permitted — tool preparation only, no qualification scoring |
| build a rewritten executable copy of a gate | requires approval of this document |
| run a rewritten copy | requires approval of this document |
| modify a formal gate in place | not requested, not approved |
| modify any core or scoring logic | not requested, not approved |
| treat a qualification run as the formal repository baseline | forbidden (§12) |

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

**What a `kb/` difference may be said to mean.** A difference between arms B and A2 may be reported
as (i) an observed difference in the composition of the scored object and (ii) an observed
difference in the data the core's configuration points at, recorded with resolved paths and file
hashes. It **may not** be attributed to the knowledge base as a cause: core source and data vary
together and no arm here separates them.

**Configured data, versus data actually read.** A resolved `EYEKB_ROOT` and a hash of the marker
files it names establish what the run was *configured* to read. They do not by themselves prove
those files were consumed by the scoring path. This preregistration therefore records them as
*configuration-derived evidence*, and claims no more.

---

## 4. Arms and their file identities

Four arms, two gates, two repetitions each: **16 qualifying process runs** (2 gates × 4 arms × 2).
Observer control runs, if any, are registered before they run and never counted among the 16.

| arm | gate file executed | core root passed | state of the annex A line |
|---|---|---|---|
| A0 | original in place: `/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py`, `GATE82.py` | none (hardcoded serving) | shipped form, untouched |
| A1 | `dist/gates/<gate>.a1.py`, byte-identical copy of the original | none (hardcoded serving) | **shipped form** — the line is *not* annex A |
| A2 | `dist/gates/<gate>.a2.py` | serving, passed explicitly | annex A applied |
| B | same file as A2 | repository, passed explicitly | annex A applied |

### 4.1 Annex A — the change, in full

```python
- sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
+ sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
```

At `GATE153.py:13` and `GATE82.py:20`, nothing else. `os` is already imported on both sides
(`GATE153.py:12`, `GATE82.py:17`, both `import sys, os, json, collections`), verified by reading.

### 4.2 What A1 does and does not measure (R01 — corrected)

**A1 executes the shipped line, which contains no `os.environ.get`.** It therefore does not
exercise annex A's fallback path at all, and **nothing in this preregistration measures the
behaviour of annex A with the variable unset.** No claim of backward compatibility for annex A is
made or implied, and no arm is assigned that measurement.

A1 measures exactly one thing:

> Under the registered observation conditions, does an in-place original and a byte-identical copy
> of it, both pointed at the serving target, produce the same registered output?

That is copy fidelity. It is not an observation of the fallback default, and it is not an
identification of observer influence (§6).

A2 and B always pass the variable explicitly. The fallback default is exercised by no arm; it is
recorded in §14 as an untested property.

### 4.3 Per-arm environment matrix

Every run records every row; a blank is a run defect, not an absence.

| variable | A0 | A1 | A2 | B |
|---|---|---|---|---|
| `EYEKB_GATE_CORE_ROOT` | not set (and not read by the code) | not set (and not read by the code) | `/mnt/D/EyeKB/mcp_server` | `/home/ubuntu/EYEKB_REPO/mcp_server` |
| every `EYEKB_*` functional switch | unset | unset | unset | unset |
| every other `EYEKB_*` in `os.environ` | cleared | cleared | cleared | cleared |
| cwd | identical across arms | identical | identical | identical |
| interpreter, resolved exec path | recorded per run | recorded | recorded | recorded |

**Applicable domain: `ON_P` only** — no functional switch set. The archived generator defines four
configurations (`build_migration_baseline.py:44-51`):

| label | `EYEKB_ACT_OPTIC` | `EYEKB_STATE_GUARD` |
|---|---|---|
| `ON_P` | unset | unset |
| `ON_A` | unset | `0` |
| `OFF_P` | `0` | unset |
| `OFF_A` | `0`, `0` | `0` |

`P`/`A` is the state guard, `ON`/`OFF` is the optic switch. The repository core does not implement
`EYEKB_ACT_OPTIC` (Wave 1 §5), so `OFF_P` and `OFF_A` are not representable on the B side. That is
a boundary of the domain, not a failure of the instrument. **Evidence produced here is void outside
`ON_P`.**

---

## 5. Frozen inputs, in two separated objects

### 5.1 `FROZEN_INPUTS.json` — written and hashed before the first qualifying run

| item | frozen as |
|---|---|
| gate originals (serving pair + archived generator pair) | full SHA-256 |
| annex A text | the exact two lines, character for character |
| expected copy identities | the SHA-256 each of `dist/gates/*.a1.py`, `*.a2.py` must have |
| core sources | full SHA-256 of both `eyekb_core.py` |
| test set / scoring input | absolute path, SHA-256, item count per gate |
| expected test-item identity **multiset** | the full `(study, ct)` multiset for GATE153 and `(probe, cluster)` multiset for GATE82, **with multiplicities**, extracted at freeze time and hashed |
| interpreter | `sys.version`, `sys.executable`, resolved path |
| dependencies | `numpy`, `pandas`, `yaml` versions |
| cwd | absolute path |
| randomness | static finding: `grep` finds `random` and `np.random` **zero times** in either gate. Recorded as a static finding, not a runtime proof; the registered strategy is that no seed is set and none is needed, and if any run shows non-reproducibility the F09 rules apply without reinterpretation |
| comparison granularity, serialisation, excluded fields | §9 |
| tolerances | none; exact comparison on the canonical payload |
| repetitions | 2 per arm, separate processes |
| mixed-loading scope, protection list | §6 |
| shared dependency allowlist | stdlib, `numpy`, `pandas`, `yaml` |
| output root | `docs/plans/wave15_20261215/out/<qualification_id>/` |
| measurement tool identities | SHA-256 of observer, identity extractor and canonicaliser sources |

**Protected module set (R02).** Frozen reference: the four gate originals, both `eyekb_core.py`,
and every module that resolves under either `mcp_server` directory. The freeze records, per
protected module, the expected path *prefix* on each side. The runtime record (§6) captures actual
identities. Pre-frozen and runtime-actual are compared and both stored; the freeze is never
rewritten to match what happened.

**Identity multiplicity (R06).** Multisets, not sets, because a set loses occurrence counts and
would let `(A,A,B)` and `(A,B,B)` compare equal.

### 5.2 `MANIFEST.json` — one file per run, written when that run ends

References `FROZEN_INPUTS.json` by SHA-256, then records `qualification_id`, `run_id`, arm, gate,
repetition index, the §6 identity record, output hashes, and the **per-run verdict** (§9.4). A
manifest may not be created covering all runs after the fact.

### 5.3 Test-item evidence is available (C07 — scope narrowed per R04)

Static read of the gates' output construction:

| gate | payload fields | per-item fields in `rows` |
|---|---|---|
| `GATE153.py:339-349` | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| `GATE82.py:135-138` | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

**What this closes:** the gates do emit per-item verdicts with wanted label, predicted label, cell
count, top-3 and, for GATE82, the first twelve genes. Item-level comparison is therefore
implementable, and a frozen item multiset can serve as the completeness reference for F10 instead
of trusting whatever a previous arm produced.

**What this does not close, and is stated as such:** availability of per-item *output* is not
per-item *score*. GATE153's `top3` second element and GATE82's are not the same kind of quantity
(verified by reading both). Neither is a score on a common scale, and per R04 the comparison level
is named **per-item supporting evidence**, not per-item score.

`top3` is carried exactly as emitted; no cross-gate normalisation is introduced (ruling §14.4).

---

## 6. Identity verification (R02)

### 6.1 Observation points, and why two rather than three (C05.2)

Both gates **execute their scoring at module top level** — reading `GATE153.py` and `GATE82.py`
end to end, the scoring and the JSON write are module-level statements, not functions invoked under
`if __name__ == "__main__":`. A wrapper therefore cannot obtain a "after import, before scoring"
instant: importing the file *is* the scoring.

Registered observation points:

| id | program event | before or after scoring |
|---|---|---|
| P1 | `runpy.run_path(<gate>)` returns to the observer | after |
| P2 | `atexit` in the same process | after |

There is **no P0 in this design**. Loading that happens before P1 is not unobserved in its
totality — `sys.modules` accumulates, so every module imported earlier is present at P1 — but a
module that was imported **and then replaced or removed** before P1 would not be distinguished by
identity alone at P1. This is stated as the limit of the two-point design.

**A stronger option, submitted for ruling (§14.5), not assumed:** a `sys.meta_path` recorder
installed before `runpy.run_path` logs every find/exec with name, origin and monotonic timestamp,
which would catch transient and replaced imports at the cost of adding an observer inside the
import machinery. v3 is written so that P1/P2 is executable as-is; that option is not taken
without approval.

### 6.2 What the observation record supports

Adopted verbatim from the ruling's R02-B:

> The three snapshots establish the observed protected-module identities at the registered
> observation points. They do not establish continuous absence of transient mixed loading between
> those points. The A0/A1 comparison tests copy fidelity under the registered observation
> conditions and does not independently identify observer effects.

With P1/P2 substituted for "three snapshots", per §6.1.

Reported finding classes must be kept apart; the third may not be written as proven mixed loading:

| class | meaning |
|---|---|
| `OTHER_SIDE_OBSERVED` | a protected module resolving under the other side's directory |
| `IDENTITY_REPLACED` | a protected module's identity differing between P1 and P2 |
| `SAME_SIDE_SET_CHANGED` | a same-side protected module appearing or disappearing between P1 and P2 — fails under the conservative rule, but is not evidence of mixed loading |
| `EVIDENCE_MISSING` | a registered observation point produced no record |

### 6.3 A0→A1 does not bound observer influence (C05.4 — corrected)

If A0 and A1 are both observed by the same observer, a shared observer effect appears in both and
their equality hides it. A0→A1 therefore cannot identify, nor bound, observer influence. It
measures copy fidelity only (§4.2). The observer's effect is recorded as **unquantified** in this
preregistration.

### 6.4 Recorded per run — evidence source and verification method

The heading of this table is deliberately not "why it cannot be faked": no adversarial trusted-
execution model is established here.

| recorded | evidence source | verification method |
|---|---|---|
| gate file executed | observer reads `sys.argv[0]`, hashes it | compared to §5.1 expected copy identity |
| target entry module | `kb.__file__`, `kb.__spec__.origin`, `realpath`, SHA-256 | compared to the arm's declared root prefix |
| protected modules in `sys.modules` | observer scan at P1 and P2 | compared to the §5.1 protected set and to each other |
| knowledge base the configuration names | resolved `EYEKB_ROOT` + SHA-256 of named dbs | recorded as configuration-derived evidence only (§3) |
| environment | captured before the gate's first import | compared to §4.3 |
| output | observer hashes raw and canonical payload after exit | recorded |

---

## 7. Hard failures, with the detector that catches them

| # | condition | detector |
|---|---|---|
| F01 | unauthorised modification of a gate, a core, or imported scoring code | pre/post SHA-256 of the four originals and both cores; §6 scan against the allowlist |
| F02 | a copy differs from annex A application beyond the one line | byte diff against §5.1 expected copy identity |
| F03 | loaded target entry is not the intended object | `realpath(kb.__file__)` vs the arm's declared root |
| F04 | `OTHER_SIDE_OBSERVED` or `IDENTITY_REPLACED`, or `SAME_SIDE_SET_CHANGED` under the conservative rule | §6.2 classes; `SAME_SIDE_SET_CHANGED` is reported in its own class, never as mixed loading |
| F05 | identity record incomplete — a registered observation point produced nothing | per-run completeness check |
| F06 | A0 vs A1 differ | §9.3 comparison |
| F07 | A1 vs A2 differ, or A0 vs A2 differ | §9.3 comparison — the parameterisation-semantics test |
| F08 | frozen input, config or environment changed without approval | SHA-256 of every §5.1 item before each run |
| F09 | one arm's two repetitions differ on the canonical payload | §9.2 |
| F10 | gate aborts, item missing or extra, output incomplete, parse failure, process died before P1 | exit status; item multiset vs §5.1; field presence per §5.3 |
| F11 | output overwritten, run record missing, evidence chain broken | per-run directory, `run_id` uniqueness, manifest written at run end |
| F12 | scoring rule, tolerance, canonicalisation altered to explain a result | this document's SHA-256 before every run |

A stop halts the affected qualification or comparison. Logs are kept, the cause may be investigated
without changing conditions, and a stopped run may not be deleted or retried selectively.

---

## 8. Comparison pairs and failure classification (R06 title)

Every row names the pair; an unqualified "difference" is not admitted.

| observation | compared pair | classification |
|---|---|---|
| repetition mismatch within one arm | A0r1/A0r2, A1r1/A1r2, A2r1/A2r2, Br1/Br2 | F09 |
| copying effect | A0 vs A1 | F06 |
| parameterisation semantics | A1 vs A2, and A0 vs A2 | F07 |
| target switch | qualified A2 vs qualified B | `VALID_DIFFERENCE_OBSERVED` / `VALID_MATCH_OBSERVED` |

Not failures by themselves: repository artefact hash equal to serving; different; repository score
lower; higher; identical; a single-item difference; the two `eyekb_core.py` files differing.
**A missing B-side item is a completeness problem (F10), not an admissible single-item difference.**

`partial` — total equal, per-item verdicts divergent — is a descriptive label in the difference
report only: not a sixth class, and it cannot let an A-arm pass.

---

## 9. Canonical payload, repetition, comparison

### 9.1 Structure — identity is inside the hashed bytes (C06.1)

Two schemas, not one forced into alignment:

```text
GATE153   [identity, want, n, pred, ok, top3, tissue]                         # 2 identity + 6
GATE82    [identity, truth, tg, n, purity, pred, ok, top3, genes, tissue]     # 2 identity + 9
```

`identity` is the full frozen identity, including `occurrence_index` where applicable. It is both
the sort key and part of the hashed content — sorting alone would let two records with different
identities but equal payload bytes collide into one digest.

- **Ordering**: rows sorted by identity, ascending, lexicographic on the string form.
- **Numbers**: `n`, `ok` integers; `purity` as `repr(float(x))` — Python's shortest round-trip
  representation, so the comparison is exact and no rounding rule is introduced (C06.3). `top3`
  second elements serialised by `repr`, exactly as emitted.
- **Serialisation**: UTF-8, `json.dumps(payload, sort_keys=True, ensure_ascii=False,
  separators=(',', ':'))`.
- **Excluded, stored only in the identity record**: arm, run id, timestamps, target root, module
  paths, file hashes, output directory.
- **Tolerance**: none. Values compare exactly on this representation.
- **Aggregate comparison (R03)**: `total`/`correct`/`acc` for GATE153 and `total`/`n` for GATE82 are
  compared as part of the payload, after the per-item levels; they may never substitute for them.

### 9.2 Repetition

Two runs per arm, **two separate processes**. Pass criterion: equality of
`canonical_payload_sha256` within an arm. Raw output stored regardless; a differing
`raw_output_sha256` with an equal canonical payload is recorded as informative, never as the fail
criterion.

### 9.3 Comparison order

**Same object → hashes may be required to match. Different object → hashes may never be required to
differ.**

1. item identity **multiset** equality
2. item count
3. per-item verdicts (`ok`, `want`/`tg`, `pred`)
4. **per-item supporting evidence** (`top3`, `genes`, `purity`, `n`) — renamed per R04; not called a
   score
5. aggregate fields
6. missing and anomalous items

Agreement is claimed only at the granularity actually compared.

### 9.4 Two verdict levels (R05)

**Per run** (`MANIFEST.json`, written at run end):

| run verdict | condition |
|---|---|
| `INVALID_RUN` | F01–F05, F08, F10, F11, F12 — identity, frozen condition, completeness or evidence chain failed |
| `VALID_RUN_PENDING_BATCH` | none of the above; the run carries no cross-run claim yet |

**Per gate per qualification batch** (the final classification, written once after all four arms ×
two repetitions of that gate are complete):

| order | condition | batch class |
|---|---|---|
| 1 | any arm lacks two valid runs | `NON_REPRODUCIBLE` |
| 2 | A0/A1 differ, or A1/A2 differ, or A0/A2 differ | `HARNESS_QUALIFICATION_FAILED` |
| 3 | all qualification conditions hold, A2 vs B agree at the recorded granularity | `VALID_MATCH_OBSERVED` |
| 4 | all qualification conditions hold, a valid difference is observed | `VALID_DIFFERENCE_OBSERVED` |

`INVALID_RUN` in any required run of the batch also prevents a batch class from being issued at
all — the batch is reported as `INCOMPLETE`, which is separate from the four classes above. Every
triggered F number is stored; the batch class may not hide a second failure.

**GATE153 and GATE82 qualify separately.** One passing does not carry the other.

---

## 10. `NON_REPRODUCIBLE` handling

Per §0 (ruling §5.5, verbatim). Recorded consequences: the affected arm's result in that batch is
final; no third run to pick a pair, no majority vote, no best-of, no post-hoc tolerance, no
overwriting with a later run. Diagnostic runs need separate ids, a `DIAGNOSTIC_ONLY` flag, a
citation of the original batch and F09, and a purpose and stopping rule registered before they run.
Changed conditions need a new preregistration and a linked batch with the registered fields
(`qualification_id`, `parent_qualification_id`, `parent_result`, `trigger`, `diagnosis`,
`changed_conditions`, `preregistration_sha256`, `evidence_location`). Unchanged conditions may
re-apply for a new batch but are not automatically granted one.

---

## 11. Artefacts and storage model

One storage model, stated once (R06):

```text
docs/plans/wave15_20261215/
  PREREG_WAVE15A_v3.md
  CHANGES_v2_to_v3.md
  FROZEN_INPUTS.json                        written once, before the first qualifying run
  qualifications/<qualification_id>/
    MANIFEST_<arm>_<gate>_r<k>.json         one per run, written when that run ends
    batch_<gate>_CLASSIFICATION.json        one per gate, written after that gate's 8 runs
  dist/gates/*.a1.py  *.a2.py               the copies, plus diff against originals
  dist/observer/                            observer, extractor, canonicaliser sources (hashed)
  out/<qualification_id>/<arm>_<gate>_r<k>/ raw output, canonical payload, identity.json, stderr
  REPORT_WAVE15A.md                         written once, after all runs
```

**Report permissions.** Internal qualification evidence and audit reports **may** contain scores,
per-item verdicts and differences — without them F06/F07 cannot be reviewed. They may not become a
formal baseline, a business conclusion, an external paper result, or a public chart.

---

## 12. Reuse rule

Qualification output is **not** promoted to the formal repository-side baseline. A separate baseline
run under the approved instrument is required.

---

## 13. Out of scope

No change to any core, scoring logic, or gate in place. No Wave 2. No claim that the repository
matches or does not match serving behaviour. No score outside the internal record of §11.

---

## 14. Open items for the ruling

1. **`kb/` difference** — reported as observation, causality refused (§3). If experimental
   separation is wanted, that is a different design.
2. **`ON_P` only** — approved; §4.3 states the domain and voids evidence outside it.
3. **Freeze-time read of the scoring input** — permitted by ruling §14.3. I will verify key
   uniqueness/multiplicity there and write the multiset into `FROZEN_INPUTS.json` before any run.
   **If a key proves non-unique**, I will stop and submit a revised preregistration rather than
   invent an `occurrence_index` whose correspondence to the gate's emission order I cannot
   establish without running the gate (C06.2 — the circularity is real and is not resolved by
   guessing).
4. **`top3` normalisation** — none introduced; carried as emitted, one level named "supporting
   evidence" (§9.3).
5. **Observation mechanism.** Two points (P1/P2) are what the top-level-execution structure allows,
   and §6.2 states their limit. A `sys.meta_path` import recorder would catch transient and
   replaced imports; it is not assumed. Ruling requested: keep P1/P2, or approve the recorder.
6. **annex A fallback default is untested** (§4.2). No arm exercises it. If the ruling requires it
   measured, that is a new arm and a new preregistration.