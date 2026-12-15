# Changes v2 → v3 (Wave 2-A pre-registration)

Scope: closes `FREEZE-02` and `FREEZE-03`, corrects one pair of unsupported numbers, and adds a
behavioural separation of the mechanism partition. Design, arms, matrix, acceptance rule and claim
boundaries are unchanged.

## 1. Two numbers withdrawn: `P_15C`

| | v2 | v3 |
|---|---|---|
| `P_15C` GATE153 | 5 | **4** |
| `P_15C` GATE82 | 29 | **4** |

`P_15C` is defined in §6.4 as *`pred` changed while `ok` did not*. Under that definition the frozen
`raw.json` pairs give 4 and 4. v2 printed 5 and 29; neither number is supported by any computation on
disk, and no alternative definition tried (pred changed at all; changed on `ok` same side only; top-3
set changed; one side empty) reproduces them.

The likely origin of `29` is the GATE82 `D` count, which happens to be 29 — i.e. a set that means
something else. That is a guess about provenance, not an explanation, and it is not offered as one.

Both are withdrawn. The sets are now emitted with digests, so the numbers can be checked instead of
argued about: `frozen/rowsets_wave2a/*.txt`, `frozen/ROWSETS_WAVE2A.json`, produced by
`tools/alias_replay.py`.

## 2. `FREEZE-03` — row sets emitted

New artifacts:

* `tools/alias_replay.py` — reconstructs every set in §6.4 from the frozen paired `raw.json`; parses the
  alias map out of the serving core by AST rather than transcribing it; asserts composite-key
  uniqueness and that both sides describe the same row set; asserts the two repetitions per cell are
  row-identical; recomputes the correct counts from the rows.
* `frozen/rowsets_wave2a/<gate>.<set>.txt` — one composite key per line, sorted, LF-terminated.
* `frozen/ROWSETS_WAVE2A.json` — counts, digests, per-set serialisation rule, input hashes, and the
  tissue breakdown of `D`.

Reproduced counts (GATE153 / GATE82): `D` 130/29, `E` 12/12, `D ∩ E` 10/7, `E \ D` 2/5, `H00` 11/23,
`H01` 12/12, `H10` 0/0, `H11` 130/47, `D_code_only` 88/0, `D_data_only` 40/29, `D_code_and_data` 2/0.

Two facts the emitted files make checkable rather than asserted:

* `E` and `H01` have identical digests on both gates — the same statement as `H10 = 0`.
* `D_code_only + D_data_only + D_code_and_data = D` exactly (88+40+2=130, 0+29+0=29).

Composite key differs by gate because the two `raw.json` schemas differ: `study|ct` for GATE153,
`probe|cluster` for GATE82. v2 said "composite key" without saying which.

Tooling hazard found and fixed: `diff`/`patch` emit localised text on this machine, so tool output is
parsed with `LC_ALL=C` pinned. Without it, a tree comparison silently returned zero changed files.

## 3. `FREEZE-02` — targets assembled and identified

New artifacts: `tools/build_wave2a_targets.py`, `prep_wave2a/patches/0001-tissue-alias-code.patch`
(`97816d30…`), `prep_wave2a/patches/0002-crosswalk-provenance-aliases.patch` (`b30f6aab…`),
`prep_wave2a/IDENTITIES_WAVE2A.json`, `prep_wave2a/VERIFY_WAVE2A.json`.

| object | identity |
|---|---|
| source snapshot (232 files) | `d8a2f22d…` |
| `R0` | `d8a2f22d…` — asserted equal to the snapshot |
| `R1` | `195c95a3…` |
| core before → after | `f6e19925…` → `41f404da…` |
| crosswalk before → after | `8e0702c9…` → `d0f2aeaf…` |

Three properties are asserted in code, not described:

1. `R0` and `R1` differ in exactly two files (`diff -rq` against an expected list).
2. Both patches applied by `patch(1)` into a scratch tree reproduce `R1` byte-for-byte — `R1`'s
   identity does not rest on the string surgery that produced it.
3. The four provenance-alias records equal their alias target in every content field, and are verified
   against the serving record field by field. The two provenance *values* are read from the serving
   record, so they are unverifiable by construction and are registered as such rather than claimed.

Two defects in the first build, both caught by assertions rather than by review:

* Inserting the symbol block before rewriting the call sites made the block's own
  `key = str(tissue or "").strip()…` body match the replacement pattern, turning `_tissue_key` into
  infinite recursion. Order reversed; the count assertion now guards it.
* The snapshot was originally `mcp_server/` + `kb/`, which cannot import its own core —
  `eyekb_core.py:51` needs `clients/ocularkb/rag/scripts/stage3_retrieve.py`. The roots are now
  `mcp_server/`, `kb/`, `clients/`, and they are the roots the core actually resolves from
  `EYEKB_ROOT = Path(__file__).resolve().parents[1]`. `docs/`, `build/`, `.git/` are excluded on that
  argument, which is stated in the identities file.

## 4. The partition is now measured, not only classified

`tools/verify_wave2a_targets.py` imports each target's core in its own subprocess and exercises only the
lookup. Nothing is scored; no gate is launched.

| | GATE153 | GATE82 |
|---|---:|---:|
| `D` rows resolved under `R0` | 0 / 130 | 0 / 29 |
| `D` rows resolved under `R1` | 130 / 130 | 29 / 29 |
| rows resolved with `EYEKB_TISSUE_ALIAS=0` | 40 | 29 |
| that set **equals** frozen `D_data_only` | yes | yes |
| `D_code_only` ∩ switch-off resolved | empty | (set empty) |
| `D_code_and_data` ∩ switch-off resolved | empty | (set empty) |

So `88 / 40 / 2` is not only a static classification: disabling the code component leaves exactly the
data-only rows resolvable, and neither the code-only nor the both-increment rows. That is the strongest
available evidence for the partition short of a scoring run, which remains unreleased.

## 5. §10 corrected

v2 §10 said "no target tree assembled". That is no longer true and is corrected in place. Everything
that produces a score is still not done, and the production tree is still untouched.

## 6. Still open

`FREEZE-05` (C1–C5 closed with actual evidence) and `FREEZE-06` (new batch manifest with its stated
relation to the frozen Wave 1.5 artefacts). The eight scoring runs remain unreleased.