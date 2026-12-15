# Changes: preregistration v3 → v3.1

Against `qwen38flash_prereg_v3_review.md` C1–C6. **No arm, repetition or run changed: 16 still.**

## C1 — batch classification rewritten; `INCOMPLETE` is a state, not a class

v3 said both "any arm lacking two valid runs → `NON_REPRODUCIBLE`" and "`INVALID_RUN` → batch
`INCOMPLETE`". Those cannot both hold; the first would report a harness-integrity or evidence
failure as non-reproducibility.

v3.1 §9.4 splits into two strictly ordered stages:

- **Stage I, integrity**: all 8 required runs present with complete records, and no `INVALID_RUN`.
  Failing either gives the **state** `INCOMPLETE`. No class is issued. `INCOMPLETE` is permanent,
  its cause is registered, a replacement batch under the same preregistration is allowed only if
  the cause is identified and no condition changed, and the failed batch's runs are never reused as
  repetitions.
- **Stage II, classification** (only when I1 and I2 hold), first match wins: B1 F09 within an arm →
  `NON_REPRODUCIBLE`; B2 F06/F07 → `HARNESS_QUALIFICATION_FAILED`; B3 A2≈B →
  `VALID_MATCH_OBSERVED`; B4 A2≠B → `VALID_DIFFERENCE_OBSERVED`.

`NON_REPRODUCIBLE` now has exactly one meaning: every required run was valid and one arm's two
repetitions disagree. It can no longer be produced by a missing or invalid run.

## C2 — canonical payload closed

| open point | v3.1 |
|---|---|
| top-level fields | full schema given for both gates, with schema strings `g153.v1` / `g82.v1` |
| aggregates | all of them: 153 `total/correct/acc/by_src/by_study`; 82 `total/n/acc/sets`, plus `mode` and `collapse` |
| excluded | arm, run id, qualification id, timestamps, roots, module paths, hashes, output dir, `topn`, `twin` |
| unexpected field | **F10** — never silently dropped |
| missing field | F10 |
| nested ordering | object keys sorted; `rows` sorted by `"|".join(identity)` on Unicode code point; `top3`/`genes` keep emitted order |
| tie-break | **none** — duplicate identity stops the freeze (§14.3) |
| `occurrence_index` | **removed everywhere**, including the `where applicable` remnant in §9.1 |
| `NaN` / `±inf` | F10 |
| numpy scalar | `.item()` then the normal rules |
| `Decimal` | F10 |

## C3 — observation boundary corrected and controls added

- §6.1 no longer claims "every module imported earlier is present at P1". It now says: **P1 sees
  the modules in `sys.modules` at P1, and nothing more**; a module imported and then removed or
  replaced before P1 is not distinguishable by identity at P1.
- **Pre-run baseline** added (§6.2): full `sys.modules` key list, `sys.path`, environ,
  `PYTHONPATH`, `PYTHONHOME`, `PYTHONHASHSEED`, cwd — and **required that no protected module is
  present before the run**, otherwise F05, plus an assertion that the observation tooling never
  imports a protected module.
- **atexit ordering defined**: the observer registers P2 **before** `runpy.run_path`, so under
  LIFO the gate's own handlers run first and P2 observes post-cleanup state.
- **Termination table** added: `SystemExit(0)` → P1 missing, F05; `SystemExit(non-zero)` → F10;
  uncaught exception → F10; `os._exit()` → both points missing, F05; SIGKILL → F05.

## C4 — copy fidelity proven path-insensitive, statically

`grep` over both gates for `__file__`, `os.path.dirname`, `abspath`, `chdir`, `os.getcwd`,
`subprocess`, `multiprocessing`, `Path(` → **zero hits in either file**. Data locations:

- GATE153: `NPZ = ARGS[0]` then `glob(os.path.join(NPZ, "part_*.npz"))`; output via `--json`.
- GATE82: `CACHE = "/mnt/D/EyeKB/plans/refmap_plan_20261201/probe_cache"` at `:24`; output via
  `--json`.

No path is derived from the file's own location and no subprocess is spawned, so relocating the
copy cannot change what is read or written. A0 vs A1 is therefore a copy-fidelity test with no path
confound, and §4.2 records this static evidence as what makes it one — with the stipulation that if
a later reading contradicts it, F06's interpretation is void and the batch stops.

## C5 — environment tightened

Added to the §4.3 matrix: `PYTHONPATH` and `PYTHONHOME` cleared with prior values recorded;
`PYTHONHASHSEED=0`; `PYTHONSTARTUP` cleared; `PYTHONNOUSERSITE=1`; `sitecustomize`/`usercustomize`
resolved paths recorded and required to sit outside both `mcp_server` directories (with the note
that `-S` is **not** used, so `site` is active); `sys.path` captured before and after the annex A
insert; cwd fixed and **verified to contain none of** `eyekb_core.py`, `eyekb_states.py`,
`eyekb_tree_matrix.py`, `tree_matrix_helper.py`.

**`EYEKB_GATE_CORE_ROOT` empty-string rule made explicit**: unset → literal default; **empty string
→ F08 before the run starts**, because `os.environ.get(k, d)` returns `""` for a set-to-empty
variable and `sys.path.insert(0, "")` puts the **current working directory** first in the search
path — exactly the mixed loading this qualification exists to exclude.

**Input write protection**: pre/post SHA-256 on every `part_*.npz`, every `probe_cache/*.tsv`,
`markers_v4.1_clean.json`, the crosswalk and the literature-db pointer; SQLite `-wal`/`-shm`
sidecars recorded where applicable. Any change → F08.

## C6 — textual residue

"three snapshots" no longer appears in the operative text; §6.3 quotes the ruling with P1/P2
substituted. `occurrence_index` removed from §9.1. §3 no longer carries a `genes` cross-reference
(the `genes` field is described in §5.3 where the row schema is).