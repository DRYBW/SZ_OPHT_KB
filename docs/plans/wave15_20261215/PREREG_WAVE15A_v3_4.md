# Wave 1.5-A — Evaluation Harness Qualification: Preregistration v3.4

Date: 2026-12-15
Supersedes: `PREREG_WAVE15A_v3_3.md`
Status: **DRAFT — awaiting review. Nothing executed, no gate copied, edited or run.**
Governing rulings: `astra_step1conflict_review.md`, `astra_prereg_review.md`,
`astra_prereg_v2_review.md`, `astra_prereg_v3_review.md`, `astra_prereg_v32_review.md`,
`astra_prereg_v33_review.md`, `qwen38flash_prereg_v3_review.md` (C1–C6)

Change table: `CHANGES_v3_3_to_v3_4.md`.

**Closes:** R09b, and the parts of R07b, R10c, R11b, R12a and R12b that are conditions rather than
new detectors. **Preserved without re-discussion:** the four arms, annex A, `ON_P`, P1/P2, the
conservative result classes, 16 runs, and the R07a/R10a/R13 decisions astra already closed.

**What v3.3 got wrong that this version fixes, each in the section that made the claim.**
(a) §5.4 carried a second hand-written definition of the canonical construction that disagreed
with §9.1 in four places, two of which change which runs are classified as reproducible (§5.4);
(b) the canonicaliser stored the identity as the joined sort string, collapsing two registered
checks into one and misreporting separator collisions as duplicate identities (§5.4.1, §9.1);
(c) `top3[1]` was declared non-integer on both gates and routed through `repr(float)`; it is `int`
on both, and the rule would have encoded `10` as `"10.0"` (§9.1);
(d) the freeze-stage identity checks I1/I2/I3 were registered in prose but absent from the
extractor, so they were satisfied by luck rather than by construction (§5.6).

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
| derive the expected identity multiset independently from those inputs (R12) | permitted — preparation only |
| cross-validate that inventory against **approved fields** of an existing artefact (R12) | permitted, bounded (§5.3) |
| test the preparation tools on synthetic records | permitted |
| write this preregistration | permitted |
| write identity-extraction, observation and comparison tools | permitted — preparation only |
| build a rewritten executable copy of a gate | requires approval |
| run a rewritten copy | requires approval |
| modify a formal gate in place | not requested, not approved |
| modify any core or scoring logic | not requested, not approved |
| treat a qualification run as the formal repository baseline | forbidden (§12) |

**Authority of the frozen inventory (R12).** The preregistered text:

> The expected identity multiset must be derivable independently from the registered scoring inputs
> and the preregistered identity definition, without executing either gate, invoking scoring, or
> using prediction outcomes to determine membership.
>
> Existing historical artefacts may provide supplementary verification evidence for fields whose
> independence from scoring has been established. Their provenance, hashes, applicable versions and
> comparison scope must be recorded.
>
> Historical artefacts must not supply missing identities, resolve identity ambiguity, determine
> inclusion, or override the independently derived inventory.
>
> An unexplained discrepancy suspends freezing pending investigation. Agreement establishes
> consistency with the historical reference within the verified scope and does not independently
> establish correctness.
>
> Extractor source identity, input identity, deterministic generation evidence and validation
> results form part of the frozen evidence chain.

Consequence, stated plainly because it is easy to violate in practice: **the artefact is never the
answer key.** A discrepancy is filed as *provenance or replication consistency UNRESOLVED*, and
freezing stops. The five candidate causes to investigate are, at minimum: input version, gate
version, artefact completeness, my static reading of field semantics, and the extractor's
implementation. The extractor is not to be edited until it agrees.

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

### 3.1 Runtime mutation boundary (R13)

A gate is not a passive reader of the core. `GATE82.py:90-91` rebinds a core-module attribute at
import time:

```python
_orig = kb._load_marker_dbs
kb._load_marker_dbs = lambda library="all": (PATCHED if (library or "all").lower() == "all" else _orig(library))
```

`GATE153.py:121` and `:170` do the same kind of thing through `load_dbs()` and a second rebinding.
On disk nothing changes, so every file hash in §5.1 still matches — and that is exactly the reason
the following boundary has to be written down rather than assumed:

> **Runtime mutation boundary.** GATE82 contains a gate-defined runtime assignment to a core-module
> attribute (`GATE82.py:90-91`). The registered file-integrity and module-identity checks do not
> establish runtime immutability of module objects, attributes, callables or in-memory state.
> Qualification findings apply to the gate as shipped, including its registered runtime behaviour.
> No claim of unmodified runtime core behaviour is permitted.

Boundary in two directions:

- **File identity is preserved and is checked.** The 21 inventory files keep their paths and hashes;
  F01 and F03 verify exactly that and nothing more.
- **In-memory identity is neither checked nor claimed.** Python keeps module object identity
  independent of file identity, and a rebound attribute leaves no disk trace. This preregistration
  registers **no detector** for runtime attribute writes (R13: not required, and adding one would
  open an unregistered qualification question about what writes are permitted, when, and to what).

Forbidden sentences in the report, in any language:

- `core was unmodified during execution`
- `the original core behaviour was preserved`
- `no runtime modification occurred`
- `the gate exercised the unpatched core`

Reversal condition: if a later question requires proving that a specific original function was the
one called, or that an attribute was not replaced during the run, then P1/P2 plus file hashes are
insufficient evidence and a new preregistration is required. The existing scope cannot be stretched
to cover it.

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
| canonicalisation | §9.1, including the schema strings `g153.v2` and `g82.v2` |
| repetitions | 2 per arm, separate processes |
| protection list | §6 |
| shared dependency allowlist | stdlib, `numpy`, `pandas`, `yaml` |
| output root | `docs/plans/wave15_20261215/out/<qualification_id>/` |
| tool identities | SHA-256 of observer, extractor, canonicaliser sources |

**Protected scope — three separate sets, defined separately (R10a).**

The protected set is **not** "whatever a run happens to import"; that cannot be frozen in advance.
But it is also **not one set**. v3.2 conflated three different things under one heading, and the
conflation produced a failure mode that would have rejected every run before it started: the
repository inventory contains `__init__.py` and `__main__.py`, so treating inventory basenames as
globally forbidden module names would flag `sys.modules["__main__"]` — which every Python process
has, and which `runpy.run_path(..., run_name="__main__")` then *replaces with the gate itself*.
The pre-run baseline would refuse, and all 16 runs would be F05 for a reason having nothing to do
with core loading. The three sets are therefore registered as three sets:

| set | definition | used by |
|---|---|---|
| **S1 — on-disk protected inventory** | every Python source file present within the two registered `mcp_server` directory scopes at freeze time, with relative path, resolved path, SHA-256 and side | F01 (disk integrity) |
| **S2 — runtime path protection scope** | a module whose resolved path lies under either `mcp_server` directory, whatever its name | source and identity observation (§6) |
| **S3 — name-shadowing check set** | a short, explicitly enumerated list of names with target-import semantics, registered below | F04, pre-run baseline (§6.2) |

S1 is the full 21 files:

| side | files |
|---|---|
| serving (10) | `calllog`, `eyekb_core`, `eyekb_states`, `eyekb_tree_matrix`, `rewrite_cn`, `server`, `softflags`, `species_route`, `tree_matrix_helper`, `verify_db_path_guard` |
| repository (11) | `__init__`, `__main__`, `calllog`, `corpus_stats`, `eyekb_core`, `eyekb_states`, `ontology_layer`, `rewrite_cn`, `server`, `softflags`, `species_route` |

Seven names exist on both sides, three are serving-only, four repository-only. **Every file's
SHA-256 is frozen.** Freeze does not need to know which of them will be imported:

> It freezes every Python source file present within the registered directory scope at freeze time,
> independently of whether that file will be imported.

(That is the whole claim. It does **not** claim that all code Python could execute comes from these
21 files — `.pyc` caches, site-packages, extension modules and anything outside the two directory
scopes are outside its reach, and F01 says nothing about them.)

S3 is registered by name, and it is deliberately short — four names, not 21 and not 11:

```
eyekb_core, eyekb_states, eyekb_tree_matrix, tree_matrix_helper
```

`__init__` and `__main__` are **excluded from S3 by construction**: they are file-organisation
conventions, not globally unique import identities. They remain in S1 and are covered by disk
integrity and by S2 path checks like any other file. `server`, `calllog`, `softflags`,
`species_route`, `rewrite_cn` are also excluded from S3 — they are common enough to collide with
unrelated dependencies, and no arm of this qualification depends on their import identity. This
asymmetry is the point: S1 and S2 protect the files, S3 protects only the names whose import
identity actually matters here.

Runtime rules over S1/S2/S3:

| case | handling |
|---|---|
| resolves to a frozen S1 file, hash matches, **and** lies on the arm's permitted side, **and** no other identity rule is violated | normal |
| resolves to a frozen S1 file, hash differs | **F01** — modified on disk |
| a file within either registered directory scope is absent from S1, discovered by directory-member comparison (§5.5) | **F01** — un-frozen protected source appeared |
| file identity cannot be obtained | **F05** |
| resolves to the wrong side while both are frozen and both hashes match | **F04** — `OTHER_SIDE_OBSERVED`. Matching a hash is not sufficient for `normal`; the side check is separate |
| resolves outside both S2 scopes but the name is in S3 | **F04** — `NAME_SHADOWING` |

The first row is the one v3.2 got wrong: *resolves to a frozen file with a matching hash* is
necessary but not sufficient. A B-arm run that loaded a legitimate serving-side file would have
satisfied v3.2's wording while being exactly the mixed loading this qualification exists to detect.
Conjunction of all four conditions is now required before `normal` may be written.

Runtime-actual identity is stored separately and never merges back into the freeze.

**Identity multiplicity.** Multisets, not sets: a set would let `(A,A,B)` and `(A,B,B)` compare
equal.

### 5.2 `MANIFEST_<arm>_<gate>_r<k>.json` — one per run, written when that run ends

References `FROZEN_INPUTS.json` by SHA-256, then records `qualification_id`, `run_id`, arm, gate,
repetition index, the §6 identity record, output hashes, the pre/post input hashes of §4.3, and the
**per-run verdict** (§9.4). No manifest may be created covering all runs after the fact.

**A dead process cannot be its own auditor (R11a).** v3.2 said the manifest is "written when that
run ends" and separately registered `os._exit()`, crash and SIGKILL as termination modes. Those two
statements are incompatible: in all three modes the measured process may never reach its own write.
The writing responsibility therefore moves to the controller, which runs outside the measured
process:

| responsibility | holder |
|---|---|
| record that run *r* **started**, with its `run_id`, arm, gate, repetition and start time | controller, **before** launching the measured process |
| write the measured process's exit status and termination mode | controller, **after** the process ends, in every termination mode including SIGKILL |
| write the observation record, canonical payload and output hashes | the observer inside the run, when it can |
| decide whether a missing observation record existed | controller, by comparing its own start/exit record against the artefacts present on disk |

Rules that follow, and that bind the controller:

1. A run with a start record and no exit record is registered as `TERMINATION_UNKNOWN`, not as a
   completed run. It is `INVALID_RUN` under §9.4 I2, and the batch is `INCOMPLETE`.
2. A run with a start record and no observation record is registered as
   `OBSERVATION_MISSING`, naming which registered point is missing (P1, P2 or both).
3. **`OBSERVATION_MISSING` is F11** — it is a data-availability failure, not an inference about
   core loading, and it must never be written as evidence of anything about which core was loaded.
4. A missing observation record **may not be reconstructed**. Writing a manifest that asserts an
   observation point was reached, when no artefact from that point exists, is fabrication. The
   correct record is absence plus its cause.
5. Manifests are append-only per `run_id`. The controller may not edit a manifest after its run's
   exit record is written. Corrections are new records referencing the original.

### 5.3 Per-item output is available; per-item score is not (C07 scope)

| gate | payload fields | per-item fields in `rows` |
|---|---|---|
| `GATE153.py:339-349` | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| `GATE82.py:135-138` | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

Per-item *output* exists, so item-level comparison is implementable and a frozen multiset can serve
as F10's completeness reference. Per-item *output* is **not** per-item *score*: the two gates'
`top3` second elements are not the same kind of quantity. The comparison level is therefore named
**per-item supporting evidence** (§9.3 level 4). No cross-gate normalisation is introduced.

#### 5.4 Raw schema is closed at the raw level; canonical is a construction (R09a)

v3.2 wrote "a key that appears in neither the schema nor the excluded list is F10" without saying
*which* object's schema. Raw JSON and canonical payload are not the same schema — raw rows carry
`study` and `ct`, canonical rows carry `identity`; raw top level carries `total`/`correct`/`acc`,
canonical carries `agg`; and `schema` exists only in canonical, because the canonicaliser writes it.
Checking raw against the canonical schema would flag legitimate fields; checking only after
construction would miss raw fields the construction silently dropped.

F10 is therefore defined on the **raw** object, against the closed raw whitelist below.

**This subsection defines the raw whitelist and nothing else. The raw-to-canonical construction
is defined in exactly one place, §9.1, and is not restated here.** A second hand-written table of
the same construction is not a convenience: it is a second definition, and two definitions drift.
R09b was opened because v3.3 §5.4 carried one, and it disagreed with §9.1 in four places that
change the canonical bytes:

| v3.3 §5.4 said | §9.1 and the artefacts say | effect if a run followed §5.4 |
|---|---|---|
| `agg` for 153 = `{total, correct, acc, topn, twin}` | `topn`/`twin` are excluded; `by_src`/`by_study` are inside `agg` | changing only `by_study` would not move the hash → **astra FC1 violated**; changing `topn` would move it → **FC2 violated** |
| `agg` for 82 = `{mode, collapse, sets, total, n, acc}` with `mode`/`collapse` nowhere else | identical membership, but §9.1 v3.3 placed `mode`/`collapse` at the top level of the payload | two legal layouts for one input → **FC3 violated** |
| per-row `identity` + `evidence` as **named** dicts | rows are **positional** arrays, identity first | same input, two byte sequences → **FC3 violated** |
| `top3[1]` through `repr(float)` | `top3[1]` is **`int` on both gates** (measured: 396/396 and 242/242 occurrences) | int `10` would encode as `"10.0"` → **FC5 violated** |

The table is withdrawn in full and is not replaced by a corrected copy. The raw whitelist is kept
because it is genuinely raw-level information that §9.1 does not contain:

| gate | level | raw whitelist (closed) |
|---|---|---|
| 153 | top | `total`, `correct`, `acc`, `topn`, `twin`, `by_src`, `by_study`, `rows` |
| 153 | row | `study`, `ct`, `want`, `n`, `pred`, `ok`, `tissue`, `top3` |
| 82 | top | `mode`, `collapse`, `sets`, `total`, `n`, `acc`, `rows` |
| 82 | row | `probe`, `cluster`, `n`, `purity`, `truth`, `tg`, `tissue`, `pred`, `ok`, `top3`, `genes` |

Rules, all checkable on the raw file before canonicalisation:

1. A raw top-level or row-level key **not** in its whitelist is **F10**. This is a raw-level check
   and does not consult the canonical schema.
2. A whitelisted key that is **missing** from the raw object is **F10**.
3. `schema` is never read from raw and never compared across gates.
4. If the construction produces a canonical field that §9.1 does not list, that is a construction
   defect and the run is **F11**, not F10. No canonical-level field is checked in this subsection.
5. It must not be possible for an unregistered raw field to disappear through the excluded list.
   This is not left to prose: the canonicaliser asserts at import time that
   `aggregates ∪ {rows} ∪ excluded == whitelist`, with `excluded ⊆ whitelist` and
   `aggregates ∩ excluded = ∅`. If those identities fail, the tool refuses to load rather than
   run with a gap. A field outside the whitelist is therefore always F10 and can never be
   silently dropped — astra FC4.

#### 5.4.1 Identity multiplicity, sort-key uniqueness, element types, and run-time multiset (R09b)

Four checks were previously written as three, and the first of them was wrongly described as
"the multiset check of §5.1, restated at the item level". **That sentence is withdrawn. Multiset
equality does not imply uniqueness of identity:**

```text
expected = {A: 2, B: 1}
observed = {A: 2, B: 1}
```

The multisets are equal and no identity is unique. The four checks are registered separately, with
the stage each one runs at:

| # | check | stage | failure |
|---|---|---|---|
| I1 | every expected identity has multiplicity exactly 1 | freeze | stop the freeze (§14 item 3) |
| I2 | derived sort key is unique across distinct identities | freeze | stop the freeze |
| I3 | identity element types are in the registered set, with no coercion | freeze | stop the freeze |
| I4 | the observed identity multiset equals the frozen expected multiset | per run | F10 |

**I3 — the registered type rule, which v3.3 referred to but never gave.** An identity element must
already be a JSON string in the raw object. `str()` is **not** applied to identity values. This is
the rule that stops `None` from becoming the string `"None"` and passing as a plausible identity:
`None`, numbers, booleans, lists and empty strings are each **F10**, not coerced. The measured raw
data contains 153/153 and 82/82 string identity elements and no empty ones, so the rule is
satisfied by construction on the current inputs and is a guard, not a repair.

**I1 and I2 are different checks and the implementation keeps them different.** The sort key is
`"|".join(identity)` and it is **derived, not stored**: the payload stores the identity as a list.
Storing the joined string would make I1 and I2 the same set lookup, and it would also make a
legitimate identity that contains `|` indistinguishable from a genuine duplicate:

| identity | sort key |
|---|---|
| `("A|B", "C")` | `A\|B\|C` |
| `("A", "B|C")` | `A\|B\|C` |

Under the v3.3 code these two distinct rows were reported as `duplicate identity 'A|B|C'` — a
wrong diagnosis, since the fix for a duplicate is to look for a repeated item, while the fix for a
collision is to change the separator or the sort-key construction. The v3.4 implementation runs I1
first and only then I2, so a collision is reported as a **sort-key collision** naming both
identities, and a duplicate is reported as a **duplicate identity**. Reversing that order would
relabel every genuine duplicate as a collision.

The sort algorithm is not changed. Collision is a stop condition, not something to break by
inventing an index — that is the `occurrence_index` error, and it is not being reintroduced in
another form. The current raw data has no `|` inside any identity, so the collision path is latent
on these inputs; it is tested on synthetic input because a latent path that is never exercised is
not a control.

---

### 5.5 Directory-member comparison, and which file types it covers (R10b)

F01 has two kinds of work and v3.2 registered only one of them. Re-hashing the 21 inventory files
proves the state of those 21; it says nothing about a 22nd file that appeared after freeze.

| mechanism | what it detects | covers |
|---|---|---|
| re-hash each S1 entry at P1 and P2 vs its frozen hash | in-place edit of a registered file, including a same-side sibling whose path and name are unchanged | 21 registered files |
| compare the **directory member set** of each registered scope at P1 and P2 against the frozen member set | a file added after freeze, a registered file deleted, a file renamed | every file of the registered type in both scopes |
| resolve each observed protected module and compare against S2/S1 | a module imported from an unexpected place | whatever actually gets imported |

The member comparison is over **Python source files only**, matching S1's type scope: `*.py` directly
inside each registered directory. The following are **not** F01, and must not be reported as
inventory modification:

- `__pycache__/` and `*.pyc` — normal interpreter output, and their appearance is expected
- editor and OS artefacts: `*.swp`, `*~`, `.DS_Store`, lock files
- files of other types: `*.json`, `*.md`, `*.txt`, `*.so`, data files

A module that actually gets imported but cannot be assigned a frozen S1 identity is a different
case and keeps the conservative rule: F05 if identity cannot be obtained, F01 if it resolves inside
a registered scope but is not in S1 (that is the member-set case above), F04 `NAME_SHADOWING` if its
name is in S3 and it resolves outside both scopes.

**How a member-set difference must be reported.** This is the one failure whose cause is
deliberately *not* narrowed by this design:

> A protected source inventory integrity failure was observed.

is permitted. This is not:

> The changed file affected scoring.

The second sentence needs causal evidence the design does not collect. A change to a file no run
ever imported still invalidates the run, by explicit choice, and the report must say so rather than
imply the change mattered.

### 5.6 The extractor, and three claims withdrawn (R12)

The expected identity multiset is produced by `tools/extract.py`, whose source SHA-256 is frozen in
`FROZEN_INPUTS.json` and whose validation record is `frozen/EXTRACTOR_VALIDATION.json`, referenced
by hash from `FROZEN_INPUTS.json`. It never imports a core and never calls `query_marker`; it exits
non-zero if a protected module is already in `sys.modules`. Its truth-mapping literals are taken by
`exec`-ing `GATE153.py:34-117` in a namespace with no `open`, after asserting that range contains no
`query_marker`, no `_load_marker_dbs` and no `open(` — transcription drift is a real failure mode
and a hash over the source is a better contract than retyping 80 lines.

**The freeze-stage identity checks are in the tool, not only in this document (R09b).**
`guard_identity_unique()` runs on the expected set immediately before the frozen file is written,
and enforces I1 (multiplicity 1), I2 (sort-key uniqueness) and I3 (non-empty JSON string identity
elements, no coercion). It exits non-zero and writes nothing on failure, so a defect cannot reach a
frozen file and be discovered later. v3.3 registered these checks in prose while the extractor
contained none of them: the current frozen files happen to be unique (153/153 and 82/82), which is
the absence of the defect, not evidence of the check. It now holds by construction.

Three statements I made in the v3.2 submission were wrong. All three are withdrawn here, and the
withdrawal is part of the record rather than an edit into the text above:

**Withdrawn 1 — "every inclusion decision precedes the single `query_marker` call".** It does not.
GATE153 calls `query_marker` at `:283` and tests `ct in T2G` at `:292-294`, so the later test
follows the call. My table of line numbers refuted my own sentence. What survives is narrower and
has to be argued rather than asserted: the `T2G` test reads only `ct` (from the key) and `T2G`
(source literals), never `rank` or `pred`, so it is **data-independent** of the score. Source order
does not establish that, and the claim is withdrawn.

**Withdrawn 2 — `src` as a row-level field of GATE153.** There is no `src` in the emitted rows.
The gate's internal record carries `src` (`:296`); its `rows` construction (`:345-347`) does not.
Cross-validation therefore compares `study, ct, n, want, tissue` for GATE153 — five fields, not six.
I found this by reading the artefact's actual keys, which is the right way round: the artefact was
authoritative about field presence and my prose was not.

**Withdrawn 3 — "a mismatch means the extractor has a bug".** A mismatch means *provenance or
replication consistency is unresolved*, and it suspends freezing. The artefact is not an answer key
and the extractor is not tuned until it agrees. Candidate causes to investigate, at minimum: input
version drift, gate version drift, artefact incompleteness, a wrong static reading of field
semantics, and the extractor's own implementation. Agreement, conversely, is consistency within the
compared scope and is not correctness — a stable repetition of the same error hashes identically.

One control dependency survives all of this and is registered rather than papered over: **if a
`query_marker` call raises, that item never reaches the `ct in T2G` test and never appears in the
gate's rows.** The emitted set would then be smaller than the eligible set, and F10 would fire. That
would be an infrastructure failure misread as an integrity violation. §9.4 therefore routes
"F10 fires **and** the run's stderr shows an exception from the scoring call" to
`INVALID_RUN` (I2) with reason `SCORING_EXCEPTION`, not to a completeness verdict. F10 firing
without such an exception stands as a completeness failure.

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
run first and the observer's P2 runs after gate cleanup — P2 observes the state after the gate's
later-registered `atexit` handlers have run, when those handlers run normally. The reverse-order rule
is sound; what it cannot establish is that *all* forms of cleanup have completed, so P2 is not
described as observing a "cleaned-up" process.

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

1. the full `sys.modules` key list — and **required: it contains no module whose name is in S3**
   (§5.1). If the observer itself or the environment has preloaded one, that is F05, because the
   run's identity record would no longer be attributable.
2. the full `sys.path`, `os.environ`, `PYTHONPATH`, `PYTHONHOME`, `PYTHONHASHSEED`, cwd.
3. the researcher's own observation tooling **does not import any module in S3**; this is checked by
   the same assertion as (1).

**What the baseline must not check (R10a).** It must not compare against S1's file inventory or
against the 21 inventory basenames. `sys.modules["__main__"]` exists in every Python process, and
`runpy.run_path(..., run_name="__main__")` replaces it with the gate under test. A baseline keyed on
inventory names would refuse every run for a reason unrelated to core loading — and after
`run_path`, it would be flagging the gate itself. The baseline uses S3 and only S3. Modules whose
resolved path lies under either `mcp_server` directory are handled by S2 at P1/P2 (§6.3), not by the
pre-run baseline.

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
| `NAME_SHADOWING` | a module whose name is in S3 resolving outside both protected scopes |
| `IDENTITY_REPLACED` | a protected module's identity differing between P1 and P2 |
| `SAME_SIDE_SET_CHANGED` | a same-side protected module appearing or disappearing between P1 and P2 — fails under the conservative rule, never written as mixed loading |
| `EVIDENCE_MISSING` | a registered point produced no record |

`NAME_SHADOWING` is listed here and in §7 F04 because §5.1 assigns name shadowing to F04 while
v3.2's F04 enumerated only the other three classes. That gap is now closed in both places.

Every class in this table is a statement about **module identity at P1/P2**. None of them is a
statement about module contents, attributes or in-memory state — see the runtime mutation boundary,
§3.1.

### 6.4 Recorded per run — evidence source and verification method

| recorded | source | verification |
|---|---|---|
| gate file executed | captured **before** `run_path` (§6.4.1) | vs §5.1 expected copy identity |
| target entry module | `kb.__file__`, `kb.__spec__.origin`, `realpath`, SHA-256 | equals the frozen absolute path and SHA-256 of that side's `eyekb_core.py` (§7 F03) — **not** a directory-prefix test |
| protected modules in `sys.modules` | scan at P1 and P2 | vs S2/S1 and vs each other; `normal` requires the full conjunction of §5.1 |
| configured knowledge base | resolved `EYEKB_ROOT` + SHA-256 of named dbs | configuration-derived evidence only (§3) |
| environment | pre-run baseline (§6.2) | vs §4.3 |
| input integrity | pre/post SHA-256 (§4.3) | equality required |
| output | `raw_output_sha256`, `canonical_payload_sha256` | recorded |

#### 6.4.1 When the executed-file identity is taken, and why it cannot be taken later (R11a)

v3.2 wrote "observer reads `sys.argv[0]`, hashes it". `runpy.run_path` restores `sys.argv[0]` when
it returns, so an observer reading it at P1 could hash **its own** path and record the observer as
the gate. The identity is therefore captured at three distinct moments, each named for the moment it
was taken:

| evidence | taken | what it can support |
|---|---|---|
| `gate_path_declared` | before launching, by the controller, from the arm's registered configuration | what the run was *told* to execute |
| `gate_path_passed` | immediately before `run_path` returns control, inside the wrapper that calls it | what was actually passed to `runpy` |
| `gate_sha256` | computed from `gate_path_passed` **before** the call | the file's content at launch time |

P1 and P2 may not be used as sources for `gate_path_*`. A run whose `gate_path_passed` is absent is
`OBSERVATION_MISSING` and F11 — it is not reconstructed from `argv[0]` at P1.

The same discipline applies to `sys.path`: §4.3 requires the insertion trajectory, and a single
post-hoc listing cannot supply it. The controller records `sys.path` before launch; the observer
records it immediately before `run_path` and again at P1 and P2, each labelled with its moment. A
claim of the form "`sys.path` contained X during scoring" is not supported by any of these and is not
made.

---

## 7. Hard failures

| # | condition | detector | stage |
|---|---|---|---|
| F01 | unauthorised **on-disk** modification of a gate, a core, or **any file in S1**, or an un-frozen protected source file inside a registered scope | pre/post SHA-256 of the four gate originals and both cores; **plus every S1 file re-hashed at P1 and P2 against its frozen hash** (catches a same-side sibling edited in place, which a directory-prefix rule cannot); **plus a directory-member comparison of `*.py` only** against the frozen member set (§5.5) — re-hashing 21 files cannot detect a 22nd | I |
| F02 | a copy differs from annex A beyond the one line | byte diff vs §5.1 expected copy identity | I |
| F03 | loaded target entry is not the intended object | `realpath(kb.__file__)` **equals the frozen absolute path of that side's `eyekb_core.py`**, and its SHA-256 equals the frozen hash — not "resolves under the right directory", which would admit any other file in the same directory | I |
| F04 | `OTHER_SIDE_OBSERVED`, **`NAME_SHADOWING`**, `IDENTITY_REPLACED`, or `SAME_SIDE_SET_CHANGED` under the conservative rule | §6.3 classes | I |
| F05 | identity record unobtainable — a registered point produced no record for a module that was needed, or the pre-run baseline contained a module whose name is in S3 | §6.1 termination table; §6.2 assertion 1 | I |
| F06 | A0 vs A1 differ | §9.3 | **II** |
| F07 | A1 vs A2 differ, or A0 vs A2 differ | §9.3 | **II** |
| F08 | frozen input, config or environment changed without approval — including `EYEKB_GATE_CORE_ROOT` set to empty, cwd shadowing a module name in S3, or any pre/post input hash mismatch | §4.3 checks | I |
| F09 | one arm's two repetitions differ on the canonical payload | §9.2 | **II** |
| F10 | gate aborts, item missing or extra, unexpected payload field, non-finite or non-convertible number, output incomplete, parse failure | §5.4 raw whitelist; §9.1 rules; §6.1 table | I |
| F11 | output overwritten, run record or observation record missing (`OBSERVATION_MISSING`), evidence chain broken, manifest missing | controller start/exit records (§5.2), `run_id` uniqueness | I |
| F12 | scoring rule, tolerance, canonicalisation altered to explain a result | this document's SHA-256 before every run | I |

**Which failures stop execution, and which wait for the batch (R07a).** The stage column is not
decoration. v3.2 registered F09 as a hard failure and separately wrote "a stop halts the affected
qualification", and together those two sentences destroyed the classification they were meant to
protect: the first discrepancy between two repetitions would halt the batch after two runs, so I1
(§9.4) would never be satisfiable and the batch could only be `INCOMPLETE` — `NON_REPRODUCIBLE`
would be unreachable by construction. The rule is therefore:

- **Stage I failures (F01–F05, F08, F10–F12)** are per-run integrity failures. They invalidate *that
  run*. The affected comparison may not proceed, and a run that failed Stage I is `INVALID_RUN`.
- **Stage II conditions (F06, F07, F09)** are batch-comparison outcomes. They are evaluated **only
  after all eight runs of a batch have been registered**. Discovering a comparison difference early
  does **not** change the registered eight-run plan, does not reduce the run count, and does not
  authorise skipping the remaining runs.
- "Stopping at the first match" in Stage II governs only which **final class** is issued under the
  §9.4 priority order. It never suppresses the recording of other conditions that were actually met:
  if a batch satisfies F09 *and* F07, both are recorded and the priority order picks the issued
  class.
- A batch that later becomes `INCOMPLETE` for an unrelated reason **keeps** the observed repetition
  discrepancy in its record. Evidence already observed does not disappear because the batch failed
  for another reason.

A Stage I stop halts the affected run and its comparison. Logs are kept, the cause may be
investigated without changing conditions, and a stopped run may not be deleted or retried
selectively. A Stage II finding halts nothing until the batch is complete.

**F04 versus F03 versus the member-set case.** These three are distinguished deliberately: loading
the *right-named* file from the *wrong* directory is F03 when the file is that arm's entry module,
F04 `OTHER_SIDE_OBSERVED` when it is another protected module, and F01 only when the file is not in
S1 at all. "It has the right hash" is never sufficient on its own (§5.1 first row).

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

### 9.1 The canonical payload, closed (C2 / R09b)

**This is the only normative definition of the construction.** §5.4 defines the raw whitelist and
explicitly does not restate this. The implementation is `dist/observer/canonicalise.py`, whose
source SHA-256 is frozen in `FROZEN_INPUTS.json`; where this section and the implementation differ,
that is a defect in one of them and neither is quietly preferred — it stops the freeze.

**Envelope. Exactly three top-level keys, both gates. No gate-specific top level.**

```text
{
  "schema": "<gate>.v2",
  "rows":   [ [identity, <evidence in the declared order>], ... ],
  "agg":    { <every whitelisted non-row, non-excluded field> }
}
```

`agg` is the reduced top level, not a curated list of "aggregates". For GATE153 it holds
`total, correct, acc, by_src, by_study`; for GATE82 it holds `mode, collapse, total, n, acc, sets`.
This is a deliberate change from v3.3, which placed `mode` and `collapse` at the payload's top level
for GATE82 only. One envelope and one structural rule cannot drift the way two can; `mode` and
`collapse` affect the score and must be inside the hashed bytes either way. Recorded as a change,
not as a silent fix.

**Sorted-key enumeration, so neither gate's row layout is implied:**

| gate | `schema` | identity (position 0) | evidence, in order |
|---|---|---|---|
| 153 | `g153.v2` | `[study, ct]` | `want, n, pred, ok, top3, tissue` |
| 82 | `g82.v2` | `[probe, cluster]` | `truth, tg, n, purity, pred, ok, top3, genes, tissue` |

**Identity.** A **list** of exactly the declared keys, in the declared order, each element a JSON
string. The sort key `"|".join(identity)` is **derived and not stored**. Multiplicity (I1), sort-key
uniqueness (I2), element types (I3) and the per-run multiset check (I4) are the four separate checks
of §5.4.1. No `str()` coercion is applied to identity values; `None`, numbers, booleans, lists and
empty strings are F10.

**Excluded by name, both gates:** `topn`, `twin` (GATE153 only, the only gate that has them). They
are dropped from the payload, and **changing only them must leave `canonical_payload_sha256`
unchanged** — astra FC2. No other field is excludable. Combined with §5.4 rule 5, an unregistered
field can never take this route out.

**Numbers are rendered type-directed from the JSON lexical form.** `1` in the raw text loads as
`int` and renders as `1`; `1.0` loads as `float` and renders as `"1.0"`; `true`/`false` render as
`true`/`false`. This is what closes astra FC5: the input text fixes the type before canonicalisation
begins, so two compliant implementations cannot encode one value two ways. Floats go through
`repr` (shortest round-trip, lossless, no rounding rule) and are carried as JSON **strings**.
`numpy` scalars take `.item()` first, then the same rule. `Decimal` is F10.

**Non-finite values are F10, at any depth**, including inside `top3`. `NaN` and `±inf` are refused
rather than normalised, and the serialiser runs with `allow_nan=False` so a value that somehow
escaped validation raises instead of writing a payload that cannot be re-parsed.

**Field types, measured on the artefacts rather than assumed.** 153 rows: `study`/`ct`/`want`/
`pred`/`tissue` string, `n` int, `ok` **bool**, `top3` list of `[string, int]`. 82 rows: `probe`/
`cluster`/`truth`/`tg`/`pred`/`tissue` string, `n` int, `purity` float, `ok` **int 0/1**, `top3`
list of `[string, int]`, `genes` list of string.

Two consequences are registered rather than smoothed over:

1. **`ok` differs in type between gates** — `bool` on 153, `int` on 82. Both are carried as-is. `ok`
   is never compared across gates (§9.3 level 3 compares within a gate), so the difference cannot
   manufacture a false equality.
2. **v3.3's per-field exception for `top3[1]` is withdrawn.** It claimed the value is non-integer on
   both gates and must pass through `repr(float)`. It is `int` on both gates — 396/396 occurrences
   on 153, 242/242 on 82. Under the old rule the integer `10` would have been encoded `"10.0"` while
   §9.1's "int as-is" produced `10`: two compliant readings of one input, which is exactly FC5.
   There is now no per-field numeric exception at all; the type-directed rule covers every field.

**Shape is validated, not coerced.** `top3` must be a list of 2-element lists `[string, number]`,
carried in **emitted order and never re-sorted**; `genes` must be a list of strings, order kept.
`mode` must be a string and `collapse` must be a boolean — v3.3's `str(v)` / `bool(v)` coercion is
withdrawn, because `bool(1)` would have accepted an int where the gate emits a JSON boolean and
hidden a drift. A rendering rule that does not exist for a field is F11 (construction defect), not
a guess.

**Ordering.** `rows` sorted ascending by the derived sort key, compared by Unicode code point (not
locale). All object keys emitted sorted via `json.dumps(sort_keys=True)`. No tie-break exists: a
duplicate stops the freeze (I1) and a collision stops the freeze (I2).

**Serialisation.** UTF-8,
`json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False)`.

**Tolerance.** None. Values compare exactly on this representation.

**Version and the v1 supersession.** The payload schema string moved `g153.v1`/`g82.v1` →
`g153.v2`/`g82.v2` because the identity representation changed and therefore the bytes changed; a
schema version that does not move when the bytes move is worthless. No qualification run has ever
been executed, so no baseline, manifest or artefact references a `.v1` hash. The two `.v1` hashes
produced by the earlier self-test are superseded and must not be quoted as results:

| gate | `.v1` (superseded, do not use) | `.v2` (current) | rows |
|---|---|---|---|
| 153 | `dd5f26db03351d05828526daf824f21ba2cc4f0079e634dbcd0eb35285933e51` | `f75d18512854f900d6323bcde5463e1580ab6f490f438905c5afb4a10ec7aa64` | 153 |
| 82 | `9bc8990a137055f84edd75be5be3699ffbfef9516e28097d7211e7dbe31458fd` | `36981c26ce9950d5ff46c55b574189969bfa0a2ef591e306a16898fd38b124cb` | 82 |

**The v1→v2 change is confined to what it claims.** Diffing the two payloads on the same raw input:
for all 153 and all 82 rows the evidence bytes (`row[1:]`) are identical, `agg` is identical, and
the old `row[0]` equals `"|".join(new_row[0])`. Only the identity representation and the `schema`
string changed. `agg` still reports `correct=139, total=153, acc=0.908497` and `total=59, n=82,
acc=0.719512`, matching the Wave 1 numbers. This is a representation fix, not a data change.

**Determinism is not correctness.** Two runs over the same raw file give the same hash (§9.2); that
establishes a pure function, not a correct one. Correctness of the construction rests on the
declared rules above being the ones a reader would implement, which is what the synthetic suite
tests, and on the reviewer accepting that reading.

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

`INVALID_RUN` is recorded with an explicit reason code, and two of them are separated because they
would otherwise be confused for each other:

| reason | meaning |
|---|---|
| `SCORING_EXCEPTION` | F10 fired **and** the run's stderr shows an exception raised from the scoring call. The eligible set is by construction larger than the emitted set (§5.6), so a shortfall here is an infrastructure failure, not an integrity finding. It invalidates the run; it may not be reported as a missing or extra item |
| `ITEM_SET_MISMATCH` | F10 fired with no scoring exception on stderr. This is a genuine completeness finding and is reported as such |

The distinction exists because a single raised `query_marker` call would otherwise turn an
infrastructure failure into an accusation of tampering, in the one place where this design cannot
prove independence from source order. It does not weaken F10: a shortfall with no exception is still
a hard failure.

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
  PREREG_WAVE15A_v3_3.md                       this document; its SHA-256 is the frozen version
  CHANGES_v3_2_to_v3_3.md
  FROZEN_INPUTS.json                           references EXTRACTOR_VALIDATION.json by SHA-256
  frozen/EXTRACTOR_VALIDATION.json             extractor source, inputs, determinism, cross-check
  frozen/frozen153.json  frozen/frozen82.json  the expected identity multisets
  tools/extract.py  tools/canonicalise.py  tools/observer.py     (hashed in FROZEN_INPUTS)
  qualifications/<qualification_id>/
    MANIFEST_<arm>_<gate>_r<k>.json
    CONTROLLER_<qualification_id>.jsonl        start/exit record per run (§5.2)
    batch_<gate>_CLASSIFICATION.json          or batch_<gate>_INCOMPLETE.json
  dist/gates/*.a1.py  *.a2.py                  copies + diff vs originals
  dist/observer/                               observer, extractor, canonicaliser (hashed)
  out/<qualification_id>/<arm>_<gate>_r<k>/    raw output, canonical payload, identity, stderr
  REPORT_WAVE15A.md
```

**Frozen inputs are never overwritten (R11a).** A later `qualification_id` that needs new frozen
inputs writes `FROZEN_INPUTS_<qualification_id>.json` alongside, never over the existing file, and
each manifest references the hash of the file its own batch used. The frozen inputs of a completed
batch stay readable forever, because a manifest whose reference cannot be resolved is a broken
evidence chain (§7 F11) and an unreviewable audit trail.

**Version references resolve to real files.** v3.2's §11 still listed `PREREG_WAVE15A_v3_1.md` and
`CHANGES_v3_to_v3_1.md` while §0 required the hash of "this document", so an auditor following the
tree would land on the wrong governing text. Both references are corrected above, and the header's
governing-rulings list now names every ruling this version implements.

**Report permissions.** Internal qualification evidence and audit reports **may** contain scores,
per-item verdicts and differences — without them F06/F07 cannot be reviewed. They may not become a
formal baseline, a business conclusion, an external paper result or a public chart.

**Report prohibitions carried in from §3.1.** No report of this qualification may state or imply
that the core was unmodified during execution, that original core behaviour was preserved, that no
runtime modification occurred, or that the gate exercised an unpatched core. The registered
evidence covers on-disk file identity only.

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
   This now covers three **freeze-stage** checks, not one: I1 identity multiplicity, I2 derived
   sort-key uniqueness, and I3 identity element types (§5.4.1). The fourth check, I4, is the
   per-run identity-multiset comparison and is not a freeze condition. A joined-key collision
   stops the freeze exactly like a repeated identity does, and it is reported as a collision
   rather than as a duplicate, because a non-injective sort key would otherwise let the gate's
   emission order back into the canonical payload.
4. **`top3`** — carried as emitted, one level named supporting evidence.
5. **Observation mechanism** — P1/P2 as specified. A `sys.meta_path` import recorder was proposed in
   v3 and **not adopted**; under ruling C3 it may only run as a separately-identified diagnostic and
   may not change the 16 qualifying runs' classification.
6. **annex A fallback default is untested** — no arm exercises it; no backward-compatibility claim.
7. **Runtime attribute mutation is outside the evidence scope (R13)** — GATE82 rebinds
   `kb._load_marker_dbs` at import time. File hashes cannot see it, no detector is registered, and no
   claim of runtime immutability is made (§3.1). If a later question needs proof that a specific
   original function was called, this scope cannot supply it and a new preregistration is required.
8. **The expected identity inventory is independently derived, and historical artefacts are
   corroboration only (R12)** — authority sits with `tools/extract.py` over the registered inputs;
   historical artefacts may cross-check the fields whose independence from scoring has been
   established, may never add, remove, disambiguate or override a member, and an unexplained
   discrepancy suspends the freeze rather than being diagnosed as a tool bug (§5.6).
9. **One control dependency is registered and not removed** — if a `query_marker` call raises, that
   item never reaches the `ct in T2G` test and never reaches the gate's rows, so the emitted set can
   be smaller than the eligible set. §9.4 separates `SCORING_EXCEPTION` from `ITEM_SET_MISMATCH` for
   exactly this case. It is disclosed rather than designed away, because designing it away would
   require instrumenting the scoring path, which is not authorised.