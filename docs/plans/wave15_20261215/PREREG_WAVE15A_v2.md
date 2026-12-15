# Wave 1.5-A — Evaluation Harness Qualification: Preregistration v2

Date: 2026-12-15
Supersedes: `PREREG_WAVE15A_v1.md`
Status: **DRAFT — awaiting review. Nothing executed, no gate copied, edited or run.**
Governing rulings: `astra_step1conflict_review.md`, `astra_prereg_review.md`

v1 was conditionally approved (four-arm design, annex A one-line change, `ON_P` scope,
conservative result classes all approved). This version implements the ten conditions C01–C10 and
adds the static finding that closes C07. Change table: `CHANGES_v1_to_v2.md`.

---

## 0. Freeze rule

Approval records the SHA-256 of this document; it then becomes immutable. Any change to arms,
frozen inputs, failure conditions, canonicalisation or acceptance rules is a new version submitted
as a fresh preregistration. No field may be reclassified after scores are seen.

**Rule adopted verbatim from the ruling (§5.5):**

> A `NON_REPRODUCIBLE` result is final for the affected qualification batch and cannot be converted
> into a passing result by additional retries. Diagnostic runs are permitted under separate run
> identities and must not be selected or substituted into the original repetitions. Any change to
> qualification conditions requires a new preregistration and an independent qualification batch
> linked to the original failure. All prior runs, failures and evidence must remain available. A
> later passing batch does not erase an earlier non-reproducibility observation.

---

## 1. Question

Can the 153/82 reference gates be made to score a **named** core, and is the mechanism faithful —
does it (a) leave behaviour unchanged for the serving target, (b) load only the named core and its
siblings with no mixed loading or implicit fallback, and (c) repeat deterministically?

This qualifies the **instrument**. It is not an equivalence measurement between the two cores.

---

## 2. Authorisation boundary

| action | status |
|---|---|
| read the four gate originals, compute SHA-256, static diff | performed, permitted |
| static read of gate output construction and available fields | performed, permitted (C07, §5.4) |
| write this preregistration | permitted |
| build a rewritten executable copy of a gate | **requires approval of this document** |
| run a rewritten copy | **requires approval of this document** |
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

**Limit on what a `kb/` difference may be said to mean (C02).** A difference observed between arms
B and A2 may be reported as (i) an observed difference in the composition of the scored object and
(ii) an observed difference in the data actually read, recorded with resolved paths and file
hashes. It **may not** be attributed to "the knowledge base caused this", because the arms differ
in core source and in data at once and no design here separates them. Where a per-item difference
exists, GATE82's `genes` field (§5.4) allows the differing item to be described at gene level;
that is a description of the difference, still not a causal attribution.

**The comment on that line is not evidence.** Both copies carry `# /mnt/D/EyeKB` at
`eyekb_core.py:20`; on the repository copy it is wrong. Verified by reading both. §6 records the
resolved path, never the comment.

---

## 4. Arms and their file identities (C01)

Four arms, two gates, two repetitions each, **16 qualifying process runs** (2 gates × 4 arms × 2).
Additional control runs by the observer must be registered in advance and are never counted among
the 16.

| arm | gate file executed | core root passed | mutation of the annex A line |
|---|---|---|---|
| A0 | original in place, `/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py`, `GATE82.py` | none (hardcoded serving) | none — originals untouched |
| A1 | `dist/gates/<gate>.a1.py`, byte-identical copy | none (hardcoded serving) | **none** — the line is left as shipped |
| A2 | `dist/gates/<gate>.a2.py` | serving, passed explicitly | changed per annex A |
| B | same file as A2 | repository, passed explicitly | changed per annex A |

A1 and A2 are not merged: their file contents differ, which is exactly the difference that lets a
copying effect be told apart from a parameterisation effect.

### 4.1 Annex A — the change, in full

```python
- sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
+ sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
```

At `GATE153.py:13` and `GATE82.py:20`, nothing else. `os` is already imported on both sides
(`GATE153.py:12`, `GATE82.py:17`, both `import sys, os, json, collections`), verified by reading.

**No claim is made that an unset variable reproduces original behaviour.** That is A1's job to
measure, and it is recorded as a measurement, not asserted as a property (C03).

### 4.2 Per-arm environment matrix (C03)

Every run records all rows; a blank is a run defect, not an absence.

| variable | A0 | A1 | A2 | B |
|---|---|---|---|---|
| `EYEKB_GATE_CORE_ROOT` | not set | not set | `/mnt/D/EyeKB/mcp_server` | `/home/ubuntu/EYEKB_REPO/mcp_server` |
| `EYEKB_ACT_OPTIC` | unset | unset | unset | unset |
| `EYEKB_STATE_GUARD` | unset | unset | unset | unset |
| `EYEKB_ACT_CHOROID`, `_ANTSEG`, `_ONFIBRO`, `_SUBTYPE`, `_CL56`, `_K9`, `_V6` | unset | unset | unset | unset |
| every other `EYEKB_*` in `os.environ` | cleared | cleared | cleared | cleared |
| cwd | identical across arms | identical | identical | identical |
| interpreter, resolved exec path | recorded per run | recorded | recorded | recorded |

**Applicable domain of this qualification (C03): `ON_P` only** — no functional switch set. Two of
the four archived configurations (`OFF_P`, `OFF_A`) set `EYEKB_ACT_OPTIC`, a switch the repository
core does not implement (Wave 1 §5); they are therefore not representable on the B side at all.
That is a boundary of the domain, recorded as such, and is not a failure of the instrument.

Evidence produced here is valid only inside this domain. It says nothing about the `ON_A`, `OFF_P`
or `OFF_A` configurations.

---

## 5. Frozen inputs, in two separated objects (C04, C07, C08)

Two files, because one file cannot be simultaneously a pre-run freeze and a post-run record.

### 5.1 `FROZEN_INPUTS.json` — written and hashed before the first qualifying run

| item | frozen as |
|---|---|
| gate originals (all four copies: serving pair + archived generator pair) | full SHA-256 |
| annex A text | the exact two lines, character for character |
| expected copy identities | the SHA-256 each of `dist/gates/*.a1.py`, `*.a2.py` must have, derived from the originals plus annex A |
| core sources | full SHA-256 of both `eyekb_core.py` |
| test set / scoring input | absolute path, SHA-256, item-count per gate |
| **expected test-item identity lists** | the full set of `(study, ct)` for GATE153 and `(probe, cluster)` for GATE82, extracted at freeze time from the input the gate reads, hashed |
| interpreter | `sys.version`, `sys.executable`, resolved path |
| dependencies | `numpy`, `pandas`, `yaml` versions |
| cwd | absolute path |
| randomness | no seed control needed: `grep` finds `random` and `np.random` **zero times** in either gate. Recorded as a static read, not a runtime proof |
| comparison granularity, serialisation, excluded fields | §9 |
| tolerances | none; exact comparison on the canonical payload |
| repetitions | 2 per arm, separate processes |
| mixed-loading scope | §6 |
| shared dependency allowlist | stdlib, `numpy`, `pandas`, `yaml` |
| output root | `docs/plans/wave15_20261215/out/` |
| measurement tool versions | observer and canonicaliser file SHA-256 (C08) |

**Protected-code scope (C04).** F01 watches: the four gate originals, both `eyekb_core.py`, and the
chain the gates import — every module resolving under either `mcp_server` directory, captured per
run by the §6 scan. Pre-frozen = the hashes above; runtime-actual = the §6 `sys.modules` scan. The
two are compared and both stored; the freeze is never rewritten to match what actually happened.

### 5.2 `MANIFEST.json` — written per run, after the fact

References `FROZEN_INPUTS.json` by SHA-256, then records, per run: `qualification_id`, `run_id`,
arm, gate, repetition index, the §6 identity table, actual output hashes, and the result class.
A manifest may not be created covering all runs after the fact; each is written when its run ends.

### 5.3 Test-item evidence is available (closes C07)

Static read of the two gates' output construction:

| gate | payload fields | per-item fields in `rows` |
|---|---|---|
| `GATE153.py:339-349` | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| `GATE82.py:135-138` | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

Both gates therefore emit per-item verdicts with the wanted label, the predicted label, the cell
count, the top-3 and — for GATE82 — the first twelve genes. Per-item comparison is implementable at
every level of §9; it is not an aspiration. The frozen item lists in §5.1 are the completeness
reference for F10, so "missing item" is detected against a list fixed before the run rather than
against whatever a previous arm happened to produce.

`top3` in GATE153 is `[[class, rank_position]]`; in GATE82 it is `[[gene_or_class, value]]`. The
canonical payload therefore records `top3` **as emitted**, without reinterpreting its second
element, so that a comparison cannot silently become a comparison of two different quantities.

---

## 6. Identity verification (C05)

The observer records and does not intervene; its own influence is bounded by the A0→A1 comparison
rather than assumed to be zero. Every observation point is listed in `FROZEN_INPUTS.json` with the
observer's own SHA-256, and the observer's source is stored in `dist/observer/`.

| recorded per run | mechanism | why it cannot be faked by the gate |
|---|---|---|
| gate file actually executed | `sys.argv[0]` + own SHA-256 computed by the observer | observer computes it, not the gate |
| target entry module | `kb.__file__`, `kb.__spec__.origin`, `realpath`, SHA-256 | read from the imported module object |
| **every `mcp_server` module holding a slot in `sys.modules`** | name → resolved path → SHA-256, at three moments: after gate import, after scoring, at process exit | three snapshots catch a late fallback that a single final snapshot misses |
| knowledge-base root | resolved `EYEKB_ROOT`, plus SHA-256 of every marker db the run read | from the core's own resolved attributes, not from the comment |
| data actually read | per-db path + SHA-256 | ditto |
| environment | interpreter, cwd, effective `sys.path` head, every `EYEKB_*` set | captured before the gate's first import |
| output | `raw_output_sha256`, `canonical_payload_sha256` | computed by observer after the process exits |

Any module whose resolved path lies under the other side's `mcp_server` = F04. Any of the three
snapshots disagreeing with each other = F04 (a module appearing or being replaced mid-run).

**The three-snapshot rule replaces v1's single final snapshot**, which the review identified as
proving only "no anomaly was observed at the end".

---

## 7. Hard failures, with the detector that catches them (C04)

| # | condition | detector |
|---|---|---|
| F01 | unauthorised modification of a formal gate, a core, or imported scoring code | pre/post SHA-256 of the four gate originals and both cores; plus the §6 module scan against the allowlist |
| F02 | a copy differs from annex A application beyond the one line | byte diff against the expected copy identity frozen in §5.1 |
| F03 | loaded target entry is not the intended object | `realpath(kb.__file__)` vs the arm's declared root |
| F04 | mixed loading, implicit fallback, or mid-run module substitution | three-snapshot `sys.modules` scan; disagreement between snapshots is itself F04 |
| F05 | identity records insufficient to attribute the score | completeness check on every §6 row, per run |
| F06 | A0 vs A1 differ | §9 comparison, full granularity |
| F07 | A1 vs A2 differ, or A0 vs A2 differ | §9 comparison — this is the parameterisation-semantics test |
| F08 | frozen input, config or environment changed without approval | SHA-256 of every §5.1 item, checked before each run |
| F09 | a single arm's two repetitions differ on the canonical payload | §9 repetition rule |
| F10 | gate aborts, item missing, item extra, output incomplete, parse failure | exit status; item identity list vs the §5.1 frozen list; field presence per §5.3 |
| F11 | output overwritten, run record missing, evidence chain broken | per-run directory existence, `run_id` uniqueness, manifest written at run end |
| F12 | scoring rule, tolerance, canonicalisation or normalisation altered to explain a result | this document's SHA-256 vs the approved one, checked before each run |

A stop halts the affected qualification or comparison. Logs are kept, the cause may be
investigated without changing conditions, and a stopped run may not be deleted or retried
selectively.

---

## 8. Not failures — with the comparison pair named (C09)

Each row names the pair it applies to; an unqualified "difference" is not admitted.

| observation | compared pair | classification |
|---|---|---|
| repetition mismatch within one arm | A0r1/A0r2, A1, A2, Br1/Br2 | F09, not a difference observation |
| copying effect | A0 vs A1 | F06 |
| parameterisation semantics | A1 vs A2, and A0 vs A2 | F07 |
| target switch | qualified A2 vs qualified B | `VALID_DIFFERENCE_OBSERVED` or `VALID_MATCH_OBSERVED` |

None of the following is a failure by itself: repository artefact hash equal to serving; different;
repository score lower; higher; identical; a single-item difference; the two `eyekb_core.py` files
differing. **A missing test item on the B side is a completeness problem (F10), not an admissible
single-item scoring difference.**

`partial` — total equal but per-item verdicts divergent — is a **descriptive label in the
difference report only**. It is not a sixth result class and cannot let an A-arm pass.

---

## 9. Repetition, canonical payload and exact comparison (C06)

### 9.1 Canonical scoring payload

Defined here so that what is hashed is fully specified.

| gate | unique test-item identity | fields in the payload, in this order |
|---|---|---|
| GATE153 | `(study, ct)` | `want`, `n`, `pred`, `ok`, `top3`, `tissue` |
| GATE82 | `(probe, cluster)` | `truth`, `tg`, `n`, `purity`, `pred`, `ok`, `top3`, `genes`, `tissue` |

- **Identity uniqueness is verified at freeze time**, not assumed. If either key proves non-unique
  on the actual input, the identity becomes `(key, occurrence_index)` where the index is the
  item's position among rows sharing that key in the gate's own emission order. The choice is made
  once, at freeze, recorded in `FROZEN_INPUTS.json`, and applies to all arms. `(A,A,B)` vs
  `(A,B,B)` therefore cannot compare equal.
- **Ordering**: rows sorted by the identity tuple, ascending, lexicographic on the string form.
- **Numbers**: `n`, `ok` as integers. `purity` as `format(x, '.6f')`. `top3` second elements kept
  as emitted, serialised by `repr`. No rounding is applied to anything else.
- **Serialisation**: UTF-8, `json.dumps(payload, sort_keys=True, ensure_ascii=False,
  separators=(',', ':'))`.
- **Excluded from the payload, stored only in the identity record**: arm, run id, timestamps, target
  root, module paths, file hashes, output directory.
- **Tolerance**: none. Values compare exactly on this representation.

### 9.2 Repetition

Two runs per arm in **two separate processes**. The repetition rule is equality of
`canonical_payload_sha256` within an arm. Raw output is stored regardless.

`raw_output_sha256` is also recorded, because a difference there with an equal canonical payload is
itself informative (it would locate non-scoring volatility). It is never the pass criterion.

### 9.3 Comparison, and the asymmetry

**Same object → hashes may be required to match. Different object → hashes may never be required to
differ.** Adopted verbatim from the ruling.

Six levels, in this order, for every pair: item identity set → item count → per-item verdict →
per-item score fields → aggregate (`total`/`correct`/`acc`, or `n` for GATE82) → missing and
anomalous items. Agreement is claimed only at the granularity actually compared.

### 9.4 Result class assignment, deterministic order (C09)

| order | condition | class |
|---|---|---|
| 1 | identity, frozen condition, completeness or evidence chain failed | `INVALID_RUN` |
| 2 | valid run, arm repetition rule not met | `NON_REPRODUCIBLE` |
| 3 | valid and repeatable, but A0/A1 or A1/A2 semantics failed | `HARNESS_QUALIFICATION_FAILED` |
| 4 | all qualification conditions hold, A2 and B agree at the recorded granularity | `VALID_MATCH_OBSERVED` |
| 5 | all qualification conditions hold, a valid difference is observed | `VALID_DIFFERENCE_OBSERVED` |

One primary class per run; **every triggered F number is stored**, and the primary class may not
hide a second failure. Where direct evidence of wrong-target loading, mixed loading or fallback
exists, the instrument-level finding is recorded as qualification failure **in addition** to the
run being invalid.

**GATE153 and GATE82 qualify separately.** One passing does not carry the other; a passing gate's
evidence stands on its own while the other is failed.

---

## 10. `NON_REPRODUCIBLE` handling (C10)

- The affected arm's result in that batch is final. No third run to pick a pair, no majority vote,
  no best-of, no discarding the odd one out, no post-hoc tolerance, no overwriting with a later run.
- **Diagnostic runs** are allowed: separate `run_id`, flagged `DIAGNOSTIC_ONLY`, citing the original
  batch and the F09, all results kept, never counted as a repetition, never used for the baseline.
  Diagnostic purpose and intended count or stopping rule are registered before they run.
- **Changed conditions** require a new preregistration and a new batch, registered with
  `qualification_id`, `parent_qualification_id`, `parent_result`, `trigger`, `diagnosis`,
  `changed_conditions`, `preregistration_sha256`, `evidence_location`. A change shared by all four
  arms means re-running all four for that gate.
- **Unchanged conditions, new batch**: may be applied for, not automatically granted. A coincidental
  pair of matching runs does not erase an observed non-reproducibility; the new preregistration must
  state how the historical counter-example is handled.

---

## 11. Artefacts

```text
docs/plans/wave15_20261215/
  PREREG_WAVE15A_v2.md          this document; SHA-256 recorded on approval
  CHANGES_v1_to_v2.md           change table against v1
  FROZEN_INPUTS.json            §5.1, hashed before the first run
  MANIFEST.json                 §5.2, entries appended per run
  dist/gates/*.a1.py, *.a2.py   the copies, plus diff against originals
  dist/observer/                observer + canonicaliser source, hashed
  out/<arm>_<gate>_r<k>/        raw output, canonical payload, identity.json, stderr
  REPORT_WAVE15A.md             written once, after the runs
```

**Report permissions.** Internal qualification evidence and audit reports **may** contain scores,
per-item verdicts and differences — without them F06/F07 cannot be reviewed. They may not be used
as a formal baseline, as a business conclusion, as an external paper result, or in a public chart.
The two are stated separately so that neither is read as forbidding the other.

---

## 12. Reuse rule

Qualification-run output is **not** promoted to the formal repository-side baseline. A separate
baseline run under the approved instrument is required. Choosing "no reuse" in advance removes the
option of deciding afterwards which run counts.

---

## 13. What this preregistration does not authorise

No change to any core, scoring logic, or gate in place. No Wave 2. No claim that the repository
matches or does not match serving behaviour. No score in a paper, a report or a chart outside the
internal qualification record described in §11.

---

## 14. Open questions for the ruling

1. **Nesting a `kb/` difference inside the same arms.** The ruling approved measuring it and
   reporting composition and data differences, and forbade independent causal attribution (§3). I
   have written it that way. If the ruling wants the two separated experimentally rather than
   reported separately, that is a different design and I would not invent it.
2. **`ON_P` only** — approved; §4.2 records the domain boundary and says the evidence is void
   outside it.
3. **Freeze-time uniqueness check.** I cannot verify `(study, ct)` and `(probe, cluster)`
   uniqueness without reading the actual scoring input, which is a read of data, not of code. I
   propose to do that read at freeze time and record it in `FROZEN_INPUTS.json` before any run. If
   that read is itself considered part of the experiment, it needs explicit permission.
4. **`top3` semantics.** GATE153's second element and GATE82's second element are not the same kind
   of quantity (verified by reading both). I keep them as emitted rather than reinterpret either.
   If the ruling needs them normalised for comparability, that is a change to the payload
   definition and I would rather be told than choose.