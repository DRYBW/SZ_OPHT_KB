# Wave 1.5-A — Evaluation Harness Qualification: Preregistration v3.2

Date: 2026-12-15
Supersedes: `PREREG_WAVE15A_v3_1.md`
Status: **DRAFT — awaiting review. Nothing executed, no gate copied, edited or run.**
Governing rulings: `astra_step1conflict_review.md`, `astra_prereg_review.md`,
`astra_prereg_v2_review.md`, `qwen38flash_prereg_v3_review.md` (C1–C5, C6)

C1–C6 implemented; R07–R11 (astra) closed. R10 is the substantive addition. **No arm, no repetition, no run changed: still 2 gates × 4 arms × 2 = 16.**
Change table: `CHANGES_v3_to_v3_1.md`.

---

## 0. Freeze rule

Approval records the SHA-256 of this document; it then becomes immutable. Any change to arms,
frozen inputs, failure conditions, canonicalisation or acceptance rules is a new version.

Ruling §5.5, verbatim:

> A `NON_REPRODUCIBLE` result is final for the affected qualification batch and cannot be converted
> into a passing result by additional retries. Diagnostic runs are permitted under separate run
> identities and must not be selected or substituted into the original repetitions. Any change to
> qualification conditions requires a new preregistration and an independent qualification batch
> linked to the original failure. All prior runs, failures and evidence must remain available. A
> later passing batch does not erase an earlier non-reproducibility observation.

---

## 1. Question, and what the evidence can support

Can the 153/82 reference gates be made to score a **named** core, and does the instrument load only
the named core and its siblings, with no evidence of mixed loading, wrong target or fallback **at
the registered observation points P1 and P2**?

**Stated limit.** A positive result supports only: *within the registered observation scope, no
evidence of mixed loading, wrong target or fallback was found.* It does **not** support "no
transient mixed loading existed at any instant", and it does **not** support "all implicit fallback
is excluded".

This qualifies the **instrument**, not an equivalence between the cores.

---

## 2. Authorisation boundary

| action | status |
|---|---|
| read the gate originals, compute SHA-256, static diff | performed, permitted |
| static read of output construction, path handling, available fields | performed, permitted (C07, C4) |
| read the actual scoring input to verify identity keys and multiplicities | permitted (ruling §14.3) |
| write this preregistration | permitted |
| write identity-extraction, observation and comparison tools | permitted — preparation only |
| build a rewritten executable copy of a gate | requires approval |
| run a rewritten copy | requires approval |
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

**Configured data versus data actually read.** A resolved `EYEKB_ROOT` and a hash of the marker
files it names establish what the run was *configured* to read. They do not prove those files were
consumed by the scoring path. Both are recorded as *configuration-derived evidence*; no more is
claimed.

**What a `kb/` difference may be said to mean.** A B-versus-A2 difference may be reported as (i) an
observed difference in object composition and (ii) an observed difference in the data the
configuration names, with paths and hashes. It **may not** be attributed to the knowledge base as a
cause: core source and data vary together and no arm separates them.

---

## 4. Arms, annex A, and the copy-fidelity control

Four arms, two gates, two repetitions each: **16 qualifying process runs**. Observer control runs
are registered in advance and never counted among the 16.

| arm | gate file executed | core root passed | state of the annex A line |
|---|---|---|---|
| A0 | original in place, `/mnt/D/EyeKB/plans/panel_ops_20261203/GATE153.py`, `GATE82.py` | none | shipped form |
| A1 | `dist/gates/<gate>.a1.py`, byte-identical copy | none | **shipped form** — no annex A |
| A2 | `dist/gates/<gate>.a2.py` | serving, explicit | annex A applied |
| B | same file as A2 | repository, explicit | annex A applied |

### 4.1 Annex A — the change, in full

```python
- sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
+ sys.path.insert(0, os.environ.get("EYEKB_GATE_CORE_ROOT", "/mnt/D/EyeKB/mcp_server"))
```

At `GATE153.py:13` and `GATE82.py:20`, nothing else. `os` is already imported on both sides
(`GATE153.py:12`, `GATE82.py:17`), verified by reading.

**Annex A is unchanged from v3 and its semantics below are definitional, not a code change.**

| `EYEKB_GATE_CORE_ROOT` | result |
|---|---|
| unset | falls back to the literal `/mnt/D/EyeKB/mcp_server` |
| **empty string** | **forbidden — F08 before the run starts** |
| a path | that path, inserted at `sys.path[0]` |

The empty-string rule exists because `os.environ.get(k, d)` returns `""` for a variable set to
empty, and `sys.path.insert(0, "")` puts the **current working directory** first in the search
path — which would load modules out of cwd and produce exactly the mixed loading this
qualification is meant to exclude. A0 and A1 do not read the variable at all; A2 and B set it to a
non-empty absolute path.

### 4.2 What A1 measures, and the static evidence that it can measure it (R01, C4)

A1 executes the shipped line, which contains no `os.environ.get`. **Nothing in this
preregistration measures annex A's fallback default**, and no backward-compatibility claim is made.
A1 measures one thing:

> Under the registered conditions, does an in-place original and a byte-identical copy of it,
> placed in a different directory, both pointed at the serving target, produce the same registered
> output?

**A1's validity depends on the copies being path-insensitive, and that was checked statically.**
`grep` over both gates for `__file__`, `os.path.dirname`, `abspath`, `chdir`, `os.getcwd`,
`subprocess`, `multiprocessing` and `Path(` returns **zero hits in either file**. How each gate
locates its data:

| gate | input | output |
|---|---|---|
| GATE153 | `NPZ = ARGS[0]`, then `glob(os.path.join(NPZ, "part_*.npz"))` — command-line argument | `--json <path>` |
| GATE82 | `CACHE = "/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache"` (`GATE82.py:24`), then `os.path.join(CACHE, tag + ".tsv")` — absolute constant | `--json <path>` |

Neither gate derives any path from its own location, and neither spawns a process. Relocating the
file therefore cannot change what is read or written. **A0 versus A1 is a copy-fidelity test with
no path confound**, and this static record is what makes it one.

If a later reading of either gate contradicts this, F06's interpretation is void and the batch
stops.

### 4.3 Per-arm environment matrix (C5)

Every row is recorded per run; a blank is a run defect.

| item | A0 | A1 | A2 | B |
|---|---|---|---|---|
| `EYEKB_GATE_CORE_ROOT` | unset | unset | `/mnt/D/EyeKB/mcp_server` | `/home/ubuntu/EYEKB_REPO/mcp_server` |
| `EYEKB_GATE_CORE_ROOT` empty | forbidden (F08) | forbidden | forbidden | forbidden |
| every `EYEKB_*` functional switch | unset | unset | unset | unset |
| other `EYEKB_*` in environ | cleared | cleared | cleared | cleared |
| `PYTHONPATH` | cleared, and its prior value recorded | same | same | same |
| `PYTHONHOME` | cleared, prior recorded | same | same | same |
| `PYTHONHASHSEED` | set to `0`, recorded | same | same | same |
| `PYTHONSTARTUP`, `PYTHONNOUSERSITE` | `PYTHONSTARTUP` cleared; `PYTHONNOUSERSITE=1` | same | same | same |
| `sitecustomize` / `usercustomize` | recorded: `python -S` **not** used, so `site` is active; the resolved `sitecustomize`/`usercustomize` paths are recorded and must be outside both `mcp_server` directories | same | same | same |
| `sys.path` | full list recorded **before** the annex A line and again after the insert | same | same | same |
| cwd | `docs/plans/wave15_20261215/`, identical for all arms, and verified to contain none of `eyekb_core.py`, `eyekb_states.py`, `eyekb_tree_matrix.py`, `tree_matrix_helper.py` | same | same | same |
| interpreter, resolved exec path | recorded | recorded | recorded | recorded |

**Input write protection.** Before and after every run, SHA-256 is taken of: every `part_*.npz`
under the NPZ directory, every `probe_cache/*.tsv`, `markers_v4.1_clean.json`, the crosswalk file,
and the literature-db pointer. Any change = F08. If any of these is a SQLite file, the presence and
hash of its `-wal` and `-shm` sidecars are recorded too.

**Applicable domain: `ON_P` only.** The archived generator defines four configurations
(`build_migration_baseline.py:44-51`): `ON_P` (no switches), `ON_A` (`EYEKB_STATE_GUARD=0`),
`OFF_P` (`EYEKB_ACT_OPTIC=0`), `OFF_A` (both). `P`/`A` is the state guard, `ON`/`OFF` the optic
switch. The repository core does not implement `EYEKB_ACT_OPTIC`, so `OFF_P`/`OFF_A` are not
representable on the B side — a domain boundary, not a failure. **Evidence here is void outside
`ON_P`.**

---

## 5. Frozen inputs

### 5.1 `FROZEN_INPUTS.json` — written and hashed before the first qualifying run

| item | frozen as |
|---|---|
| gate originals (serving pair + archived generator pair) | full SHA-256 |
| annex A text | the exact two lines |
| expected copy identities | the SHA-256 each of `dist/gates/*.a1.py`, `*.a2.py` must have |
| core sources | full SHA-256 of both `eyekb_core.py` |
| scoring input | absolute path, SHA-256, item count per gate |
| expected test-item identity **multiset** | full `(study, ct)` multiset for GATE153 and `(probe, cluster)` multiset for GATE82, with multiplicities, extracted at freeze time and hashed |
| interpreter, dependency versions | `sys.version`, `sys.executable`, resolved path; `numpy`, `pandas`, `yaml` versions |
| cwd, environment | the §4.3 matrix as executed |
| randomness | static finding: `grep` finds `random` and `np.random` **zero times** in either gate. Registered strategy: no seed set, none needed; if non-reproducibility appears, F09 rules apply without reinterpretation |
| canonicalisation | §9.1, including the schema strings `g153.v1` and `g82.v1` |
| repetitions | 2 per arm, separate processes |
| protection list | §6 |
| shared dependency allowlist | stdlib, `numpy`, `pandas`, `yaml` |
| output root | `docs/plans/wave15_20261215/out/<qualification_id>/` |
| tool identities | SHA-256 of observer, extractor, canonicaliser sources |

**Protected scope — a finite static inventory plus a runtime rule (R10).**

The protected set is **not** "whatever a run happens to import"; that cannot be frozen in advance.
It is the finite inventory of every Python file that exists under the two `mcp_server` directories
at freeze time, each recorded with relative path, resolved path, SHA-256 and side:

| side | files |
|---|---|
| serving (10) | `calllog`, `eyekb_core`, `eyekb_states`, `eyekb_tree_matrix`, `rewrite_cn`, `server`, `softflags`, `species_route`, `tree_matrix_helper`, `verify_db_path_guard` |
| repository (11) | `__init__`, `__main__`, `calllog`, `corpus_stats`, `eyekb_core`, `eyekb_states`, `ontology_layer`, `rewrite_cn`, `server`, `softflags`, `species_route` |

Seven names exist on both sides, three are serving-only, four repository-only. **Every file's
SHA-256 is frozen.** Freeze does not need to know which of them will be imported — it freezes all
files that *could* be.

Runtime rules, applied to whatever actually appears in `sys.modules`:

| case | handling |
|---|---|
| resolves to a frozen file, hash matches | normal |
| resolves to a frozen file, hash differs | **F01** — modified in place |
| resolves under either `mcp_server` but is absent from the inventory | **F01** — an un-frozen protected source appeared; run invalid |
| file identity cannot be obtained | **F05** |
| resolves outside both directories but carries a protected module name | **F04** — name shadowing; run invalid |

Runtime-actual identity is stored separately and never merges back into the freeze.

**Identity multiplicity.** Multisets, not sets: a set would let `(A,A,B)` and `(A,B,B)` compare
equal.

### 5.2 `MANIFEST_<arm>_<gate>_r<k>.json` — one per run, written when that run ends

References `FROZEN_INPUTS.json` by SHA-256, then records `qualification_id`, `run_id`, arm, gate,
repetition index, the §6 identity record, output hashes, the pre/post input hashes of §4.3, and the
**per-run verdict** (§9.4). No manifest may be created covering all runs after the fact.

### 5.3 Per-item output is available; per-item score is not (C07 scope)

| gate | payload fields | per-item fields in `rows` |
|---|---|---|
| `GATE153.py:339-349` | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| `GATE82.py:135-138` | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

Per-item *output* exists, so item-level comparison is implementable and a frozen multiset can serve
as F10's completeness reference. Per-item *output* is **not** per-item *score*: the two gates'
`top3` second elements are not the same kind of quantity. The comparison level is therefore named
**per-item supporting evidence** (§9.3 level 4). No cross-gate normalisation is introduced.

---

## 6. Observation points, limits and controls (C3)

### 6.1 Points, and why two

Both gates execute their scoring at module top level: importing the file **is** the scoring. A
"after import, before scoring" instant does not exist.

| id | event | relative to scoring |
|---|---|---|
| P1 | `runpy.run_path(<gate>)` returns to the observer | after |
| P2 | observer's `atexit` handler | after gate cleanup |

**P1 sees the modules that are in `sys.modules` at the moment P1 runs, and nothing more.** A module
imported earlier and then removed or replaced before P1 is **not** distinguishable by identity at
P1. This is the stated limit of the two-point design; it is not softened elsewhere in this document.

**atexit ordering is defined.** The observer registers its P2 handler **before** calling
`runpy.run_path`. `atexit` runs handlers in reverse registration order, so the gate's own handlers
run first and the observer's P2 runs after gate cleanup — P2 therefore observes the post-cleanup
state.

| termination | P1 | P2 | classification |
|---|---|---|---|
| normal exit | present | present | normal |
| `SystemExit(0)` raised by the gate | absent (run_path does not return) | present | F05 — a registered point produced no record |
| `SystemExit(non-zero)` | absent | present | F10 |
| uncaught exception | absent | present | F10 |
| `os._exit()` | absent | **absent** (atexit skipped) | F05 |
| crash / SIGKILL | absent | absent | F05 |

### 6.2 Pre-run baseline, and what it protects against

Before `runpy.run_path`, the observer records and **verifies**:

1. the full `sys.modules` key list — and **required: it contains no protected module**. If the
   observer itself or the environment has preloaded one, that is F05, because the run's identity
   record would no longer be attributable.
2. the full `sys.path`, `os.environ`, `PYTHONPATH`, `PYTHONHOME`, `PYTHONHASHSEED`, cwd.
3. the researcher's own observation tooling **does not import any protected module**; this is
   checked by the same assertion as (1).

### 6.3 What the record supports

Adopted from the ruling's R02-B, with P1/P2 substituted:

> The registered observation points establish the observed protected-module identities at those
> points. They do not establish continuous absence of transient mixed loading between them. The
> A0/A1 comparison tests copy fidelity under the registered observation conditions and does not
> independently identify observer effects.

**A0→A1 cannot bound observer influence.** A shared observer effect appears in both arms and cancels
in the comparison. Observer effect is recorded as **unquantified**. Report classes, never merged:

| class | meaning |
|---|---|
| `OTHER_SIDE_OBSERVED` | a protected module resolving under the other side's directory |
| `IDENTITY_REPLACED` | a protected module's identity differing between P1 and P2 |
| `SAME_SIDE_SET_CHANGED` | a same-side protected module appearing or disappearing between P1 and P2 — fails under the conservative rule, never written as mixed loading |
| `EVIDENCE_MISSING` | a registered point produced no record |

### 6.4 Recorded per run — evidence source and verification method

| recorded | source | verification |
|---|---|---|
| gate file executed | observer reads `sys.argv[0]`, hashes it | vs §5.1 expected copy identity |
| target entry module | `kb.__file__`, `kb.__spec__.origin`, `realpath`, SHA-256 | vs the arm's declared root prefix |
| protected modules in `sys.modules` | scan at P1 and P2 | vs §5.1 protected set, and vs each other |
| configured knowledge base | resolved `EYEKB_ROOT` + SHA-256 of named dbs | configuration-derived evidence only (§3) |
| environment | pre-run baseline (§6.2) | vs §4.3 |
| input integrity | pre/post SHA-256 (§4.3) | equality required |
| output | `raw_output_sha256`, `canonical_payload_sha256` | recorded |

---

## 7. Hard failures

| # | condition | detector |
|---|---|---|
| F01 | unauthorised modification of a gate, core, or **any file in the §5.1 inventory** | pre/post SHA-256 of the four gate originals and both cores, **plus every inventory file hashed again at P1 and P2 and compared to its frozen hash** — a sibling edited in place with unchanged path and name is caught by the hash, which a directory-prefix rule cannot do; an un-frozen file appearing under either `mcp_server` is also F01 |
| F02 | a copy differs from annex A beyond the one line | byte diff vs §5.1 expected copy identity |
| F03 | loaded target entry is not the intended object | `realpath(kb.__file__)` **equals the frozen absolute path of that side's `eyekb_core.py`**, and its SHA-256 equals the frozen hash — not merely "resolves under the right directory", which would admit any other file in the same directory |
| F04 | `OTHER_SIDE_OBSERVED` or `IDENTITY_REPLACED`, or `SAME_SIDE_SET_CHANGED` under the conservative rule | §6.3 classes |
| F05 | identity record incomplete — a registered point produced nothing, or the pre-run baseline contained a protected module | §6.1 termination table; §6.2 assertion 1 |
| F06 | A0 vs A1 differ | §9.3 |
| F07 | A1 vs A2 differ, or A0 vs A2 differ | §9.3 |
| F08 | frozen input, config or environment changed without approval — including `EYEKB_GATE_CORE_ROOT` set to empty, cwd shadowing a protected module name, or any pre/post input hash mismatch | §4.3 checks |
| F09 | one arm's two repetitions differ on the canonical payload | §9.2 |
| F10 | gate aborts, item missing or extra, unexpected payload field, non-finite or non-convertible number, output incomplete, parse failure | §9.1 rules; §6.1 table |
| F11 | output overwritten, run record missing, evidence chain broken | per-run directory, `run_id` uniqueness, manifest at run end |
| F12 | scoring rule, tolerance, canonicalisation altered to explain a result | this document's SHA-256 before every run |

A stop halts the affected qualification or comparison. Logs are kept, the cause may be investigated
without changing conditions, and a stopped run may not be deleted or retried selectively.

---

## 8. Comparison pairs and failure classification

| observation | pair | classification |
|---|---|---|
| repetition mismatch within an arm | A0r1/A0r2, A1, A2, Br1/Br2 | F09 |
| copying effect | A0 vs A1 | F06 |
| parameterisation semantics | A1 vs A2 **and** A0 vs A2 | F07 |
| target switch | qualified A2 vs qualified B | §9.4 B3/B4 |

Not failures by themselves: repository artefact hash equal to serving; different; repository score
lower; higher; identical; a single-item difference; the two `eyekb_core.py` files differing.
**A missing B-side item is a completeness problem (F10).** `partial` (total equal, per-item verdicts
divergent) is a descriptive label only — never a class, and it cannot let an A-arm pass.

---

## 9. Canonical payload, repetition, comparison, classification

### 9.1 The canonical payload, closed (C2)

**Two schemas. Nothing is implied; anything not listed is excluded or fails.**

```text
GATE153   schema "g153.v1"
{
  "schema": "g153.v1",
  "rows": [ [identity, want, n, pred, ok, top3, tissue], ... ],
  "agg":  { "total": int, "correct": int, "acc": repr(float),
            "by_src":   { <name>: {"groups": int, "ok": int, "cells": int} },
            "by_study": { <name>: {"groups": int, "ok": int} } }
}

GATE82    schema "g82.v1"
{
  "schema": "g82.v1",
  "mode": "B0",
  "collapse": bool,
  "rows": [ [identity, truth, tg, n, purity, pred, ok, top3, genes, tissue], ... ],
  "agg":  { "total": int, "n": int, "acc": repr(float),
            "sets": { <name>: {"clusters": int, "ok": int} } }
}
```

- **`identity` is inside the hashed bytes** and is also the sort key. `(study, ct)` for GATE153,
  `(probe, cluster)` for GATE82. **There is no `occurrence_index` in v3.2** — see the rule below.
- **Excluded from the payload** (stored in the identity record only): arm, `run_id`, `qualification_id`,
  timestamps, target root, module paths, file hashes, output directory, `topn`, `twin`.
- **Unexpected field rule, with stated precedence.** A key named in the excluded list above is
  dropped silently. A key that appears in neither the schema nor the excluded list is **F10**. The
  canonicaliser never silently drops an *unknown* field; "excluded" and "unknown" are different
  sets, and `topn`/`twin` sit in the first. (v3.1 stated both rules without fixing their order —
  the implementation made the ambiguity visible, so it is fixed here rather than left to the code.)
- **Missing field rule:** any listed key absent → F10.
- **Ordering:** `rows` sorted ascending by the identity's canonical string
  `"|".join(str(x) for x in identity)` compared by Unicode code point (not locale). All object keys
  are emitted sorted by `json.dumps(..., sort_keys=True)`. Lists keep their order after row sorting;
  `top3` and `genes` keep their emitted order and are never re-sorted.
- **Tie-break:** not needed. If two rows share an identity, **freeze stops and the case returns to
  review** (§14.3) — no index is invented, because an index defined by the gate's emission order
  cannot be known without running the gate.
- **Numbers:** `int` as-is. `float` → `repr(x)` (shortest round-trip, lossless; no rounding rule is
  introduced). **`NaN` and `±inf` → F10.** Any non-finite `purity` therefore fails the run rather
  than being normalised. `numpy` scalar → `.item()` first, then the rule above. `Decimal` → F10.
- **`top3`** carried exactly as emitted (`[[class, rank_position]]` for 153, `[[label, value]]` for
  82); second elements serialised by `repr`.
- **Serialisation:** UTF-8, `json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',',':'))`.
- **Tolerance:** none. Values compare exactly on this representation.

### 9.2 Repetition

Two runs per arm, **two separate processes**. Pass criterion: equality of
`canonical_payload_sha256` within an arm. Raw output stored regardless; a differing
`raw_output_sha256` with an equal canonical payload is recorded as informative, never as the fail
criterion.

### 9.3 Comparison order

**Same object → hashes may be required to match. Different object → hashes may never be required
to differ.**

1. item identity multiset equality
2. item count
3. per-item verdicts (`ok`, `want`/`tg`, `pred`)
4. **per-item supporting evidence** (`top3`, `genes`, `purity`, `n`)
5. aggregate fields (including `by_src`, `by_study`, `sets`)
6. missing and anomalous items

Agreement is claimed only at the granularity actually compared.

### 9.4 Per-run verdict and per-batch classification (C1 — rewritten, one priority order)

**Per run** (`MANIFEST_<arm>_<gate>_r<k>.json`, written at run end):

| verdict | condition |
|---|---|
| `INVALID_RUN` | any of F01–F05, F08, F10, F11, F12 fired |
| `VALID_RUN` | none fired |

**Per gate, after that gate's 8 runs — integrity gate first, then classification.** The two stages
are strictly ordered and never overlap.

**Stage I — integrity.** A batch may be classified only if **all** of:

- I1. all 8 required runs exist, each with a manifest, a complete §6 identity record and a verdict;
- I2. no run is `INVALID_RUN`.

If I1 or I2 fails, the batch state is **`INCOMPLETE`**. **No class from Stage II is issued**,
because a batch missing or invalidating a required run cannot support a reproducibility or
equivalence finding.

`INCOMPLETE` is a **state, not a class**. Its handling:

- it is recorded permanently for that `qualification_id` and is never converted into a class;
- the cause is registered (`missing` / `invalid`, with the F number);
- a replacement batch under the same preregistration may be started **only if** the cause is
  identified and involves no change of qualification conditions; otherwise §10 (new preregistration)
  applies;
- the failed batch's runs remain available and are never reused as repetitions in the replacement.

**Stage II — classification**, reached only when I1 and I2 both hold, evaluated in this order and
stopping at the first match:

| order | condition | batch class |
|---|---|---|
| B1 | within any arm, the two repetitions' canonical payloads differ (F09) | `NON_REPRODUCIBLE` |
| B2 | A0 vs A1 differ (F06), or A1 vs A2 differ, or A0 vs A2 differ (F07) | `HARNESS_QUALIFICATION_FAILED` |
| B3 | all qualification conditions hold and A2 vs B agree at the recorded granularity | `VALID_MATCH_OBSERVED` |
| B4 | all qualification conditions hold and a valid difference is observed | `VALID_DIFFERENCE_OBSERVED` |

`NON_REPRODUCIBLE` therefore means exactly one thing — *every required run was valid, and one arm's
two repetitions disagree*. It can never be produced by a missing or invalid run; that is
`INCOMPLETE`. Every triggered F number is stored alongside the class; the class may not hide a
second failure.

**GATE153 and GATE82 qualify separately.** One passing does not carry the other.

---

## 10. `NON_REPRODUCIBLE` handling

Per §0 (ruling §5.5). No third run to pick a pair; no majority vote; no best-of; no post-hoc
tolerance; no overwriting with a later run. Diagnostic runs need separate ids, `DIAGNOSTIC_ONLY`,
citation of the original batch and F09, and a purpose and stopping rule registered before they run.
Changed conditions need a new preregistration and a linked batch with `qualification_id`,
`parent_qualification_id`, `parent_result`, `trigger`, `diagnosis`, `changed_conditions`,
`preregistration_sha256`, `evidence_location`. Unchanged conditions may re-apply for a new batch
but are not automatically granted one.

---

## 11. Artefacts

```text
docs/plans/wave15_20261215/
  PREREG_WAVE15A_v3_1.md
  CHANGES_v3_to_v3_1.md
  FROZEN_INPUTS.json
  qualifications/<qualification_id>/
    MANIFEST_<arm>_<gate>_r<k>.json
    batch_<gate>_CLASSIFICATION.json          or batch_<gate>_INCOMPLETE.json
  dist/gates/*.a1.py  *.a2.py                  copies + diff vs originals
  dist/observer/                               observer, extractor, canonicaliser (hashed)
  out/<qualification_id>/<arm>_<gate>_r<k>/    raw output, canonical payload, identity, stderr
  REPORT_WAVE15A.md
```

**Report permissions.** Internal qualification evidence and audit reports **may** contain scores,
per-item verdicts and differences — without them F06/F07 cannot be reviewed. They may not become a
formal baseline, a business conclusion, an external paper result or a public chart.

---

## 12. Reuse rule

Qualification output is **not** promoted to the formal repository-side baseline. A separate baseline
run under the approved instrument is required.

---

## 13. Out of scope

No change to any core, scoring logic or gate in place. No Wave 2. No claim that the repository
matches or does not match serving behaviour. No score outside the internal record of §11.

---

## 14. Open items

1. **`kb/` difference** — reported as observation, causality refused (§3).
2. **`ON_P` only** — approved; §4.3 voids evidence outside it.
3. **Non-unique identity key** — freeze stops, returns to review, new version. No index is invented.
4. **`top3`** — carried as emitted, one level named supporting evidence.
5. **Observation mechanism** — P1/P2 as specified. A `sys.meta_path` import recorder was proposed in
   v3 and **not adopted**; under ruling C3 it may only run as a separately-identified diagnostic and
   may not change the 16 qualifying runs' classification.
6. **annex A fallback default is untested** — no arm exercises it; no backward-compatibility claim.