# Wave 0 — Reference referee and function-level inventory of the two `eyekb_core.py` builds

Date: 2026-12-15
Scope: read-only. Neither build under comparison was modified. Nothing in the serving path
(`/mnt/D/EyeKB`), the production router, the MCP server or the 30 cell trees was touched.

This report answers one question: **if the repository becomes the single source of truth, what
exactly changes in observable behaviour, and in which direction does information get lost?**

It exists because an earlier inventory recorded that the two builds forked around 2026-10-20/21
and that neither could be reproduced from the other. That claim was made from whole-file hashes.
Wave 0 replaces it with a per-function comparison and a callable referee.

---

## 1. The two objects

| | repository build | serving build |
|---|---|---|
| path | `mcp_server/eyekb_core.py` | `/mnt/D/EyeKB/mcp_server/eyekb_core.py` |
| sha256 | `f6e199257e068be5c3c65ad1ed959cf6592196aee6e8c754fb8c2d8ece48f3ce` | `1ac69fdbfff16af53f713425c8190b7f92d9f5033a3c2128f3f3e448815fb1e9` |
| bytes | 125,570 | 111,037 |
| lines | 2,218 | 2,000 |
| last modified | 2026-10-29 13:39 | 2026-12-03 14:36 |
| in git object store | yes | **no** — `git cat-file -e` fails for its content |

The four sibling modules the core imports (`softflags.py`, `species_route.py`, `rewrite_cn.py`,
`kbgov_vocab.json.gz`) are **byte-identical on both sides**, and so is the retrieval kernel
(`clients/ocularkb/rag/scripts/stage3_retrieve.py`, sha256 `2360d54db4e4…`). The fork is confined
to the single file named above; every comparison below therefore has exactly one variable.

Note the direction: the repository file is **older by date but larger**. Neither build is a
superset of the other.

---

## 2. Definitions used (each defined once, applied everywhere)

- **unit** — one top-level `FunctionDef`/`AsyncFunctionDef` in the module body. The module has no
  classes, so units and top-level functions coincide.
- **body_hash** — sha256 of `ast.dump(unit, include_attributes=False)`. Line numbers, comments and
  formatting are excluded; two units with the same `body_hash` are semantically identical modulo
  whitespace.
- **module_level_hash** — sha256 over all non-function module statements (imports, constants).
- **changed unit** — present in both builds with different `body_hash`.
- **code line** — a differing line that is not blank, not a `#` comment, and not inside a
  docstring. A unit is *code-different* iff it has at least one.

The document string and comment state machines are in `code_delta.py`; the AST split is in
`diff_units.py`. Both are re-runnable and neither writes to either build.

---

## 3. Function inventory

```
repo 59 units / live 58 units
identical body      : 35
changed body        : 11
only in repo        : 13
only in live        : 12
signature changed   : 5
module-level same   : False
identity ratio      : 0.493     (35 / 71 distinct unit names)
```

Half the surface is untouched. The other half splits almost evenly into "only here" and "only
there", which is the structural reason neither build can be obtained from the other by a merge in
one direction.

### 3.1 Present only in the serving build (12)

| unit | wave it belongs to |
|---|---|
| `_specrank_enabled`, `_specrank_split` | specificity-weighted re-ranking (2026-12-02) |
| `_tissue_alias_enabled`, `_tissue_key` | tissue alias normalisation |
| `_org_demote_enabled` | housekeeping-gene demotion per panel family (2026-12-03) |
| `_gene_evidence_scope_enabled` | evidence-layer / ranking-layer scope alignment (2026-12-03) |
| `_declared_scope`, `_inc_scope_excludes`, `_inc_scope_map`, `_scoped_inc_registry` | one shared tissue-scope decision, used by both layers |
| `_optic_v12_act_enabled` | optic-nerve v12 increment |
| `_choroid_v16_act_enabled` | choroid v16 increment |

These are the eight online waves named in the earlier inventory, minus the preprint de-duplication,
which is **not in this file** (see §4).

### 3.2 Present only in the repository build (13)

| unit | wave it belongs to |
|---|---|
| `_onfibro_act_enabled`, `_production_lib_basenames` | onfibro_v13 activation + the incumbent-whitelist defect fix |
| `_subtype_act_enabled` | subtype_v14 (empty whitelist: appends nothing) |
| `_cl56_act_enabled`, `_cl_label_lookup` | cl56 activation + Cell Ontology label alignment |
| `_fallback_widen_enabled`, `_fallback_widen_floor` | fallback widening |
| `_abstain_reason_enabled` | abstention-cause diagnosis (2026-10-21) |
| `_stage_literal_note` | developmental-stage literal disclosure |
| `_citation_view`, `_composition_answer_view`, `_first_heading`, `_gene_index` | response-shaping helpers |

`_abstain_reason_enabled` and `_stage_literal_note` are only reachable through changed entry
points; the four remaining helpers are pure extractions used by those entry points.

### 3.3 Changed in both, split by what actually differs

| unit | differing code lines | differing comment lines | differing docstring lines | verdict |
|---|---:|---:|---:|---|
| `query_marker` | 110 | 42 | 0 | code differs |
| `_antseg_guard_split` | 52 | 8 | 1 | code differs |
| `get_tissue_composition` | 35 | 5 | 8 | code differs |
| `explain_annotation` | 18 | 2 | 9 | code differs |
| `get_kb_page` | 16 | 0 | 6 | code differs |
| `_load_marker_dbs` | 14 | 3 | 0 | code differs |
| `_antseg_is_increment` | 4 | 0 | 2 | code differs |
| `_antseg_scope_tissues` | 4 | 0 | 0 | code differs |
| `_tissue_inventory` | 2 | 0 | 0 | code differs |
| `_tissue_scope_split` | 2 | 0 | 0 | code differs |
| `search_literature` | 0 | 0 | 6 | **no code change** |

Ten of eleven differ in code. The single exception is important: `search_literature` differs only
by a docstring describing same-study de-duplication, so **the eighth online wave is documentation
only inside this file** — the mechanism lives in the retrieval layer, and a core-level merge
cannot deliver it or break it.

`_tissue_inventory` and `_tissue_scope_split` differ only because the serving build replaced an
inlined `str(tissue).strip().casefold().replace(" ", "_")` with `_tissue_key(tissue)`. That looks
like a pure refactor and is one — **except** that `_tissue_key` additionally applies
`_TISSUE_ALIAS` when the alias switch is on. So the same-named function behaves differently
whenever the alias wave is active. A merge that simply takes the repository file would silently
disable alias resolution on those two paths; a merge that takes the serving file would keep it.
This is the first of three places where "same function" hides a behaviour change.

---

## 4. Where the two builds genuinely disagree

Code reading alone cannot settle this once data enters the picture, so the comparison was repeated
with the data layer held constant: both builds were staged in separate directories whose `kb/` and
`clients/` are symlinks to the serving copies, and both were given the same four sibling modules
(the siblings are byte-identical anyway). Only `eyekb_core.py` varies. Twenty-four calls span all
eight public functions.

Result:

```
identical        14 / 24
additive_only     5 / 24
substantive_diff  5 / 24
```

Five substantive disagreements, each traced to a named code difference:

**4.1 `explain_annotation("Macrophage")` — the serving build answers "not found".**
The repository build resolves the Cell Ontology label to the library's short name through
`_cl_label_lookup()` before giving up; the serving build has no such lookup. Asked for
`Macrophage` — the standard CL label, and the label a caller is most likely to use — the serving
build returns `{"found": false, "available": [...]}` while the repository build returns the entry.
The same `_cl_label_lookup` also drives `matched_by`, which the serving build does not emit.

**4.2 `explain_annotation` citation contract — different shape.**
The repository build returns each citation through `_citation_view`, which adds `gene_match`,
`genes_in_text` and `evidence_locator`, and reports `citations_verified`. The serving build returns
the raw citation record. So the same call yields a different response schema, not merely different
values. Any downstream consumer written against one shape breaks on the other.

**4.3 `query_marker` with retinal genes — the serving build moves out-of-scope evidence aside.**
For `PTPRC`, the serving build relocates `mast cell` (owned by the antseg increment, declared scope
= cornea / conjunctiva / ocular surface / lens / iris) into `gene_evidence_out_of_scope` and leaves
`gene_to_celltypes.PTPRC` empty; the repository build still reports the mast cell as evidence for a
retinal query. This is the documented "the same query says two contradictory things" defect that
the evidence-scope wave was built to remove — the repository build reintroduces it if it is adopted
unchanged.

**4.4 `query_marker` with glial genes — default library set differs.**
The serving build ranks 8 candidates, the repository build 6. At rank 3 the serving build returns
`optic_nerve_v12::oligodendrocyte`; the repository build returns `MG`. Cause: the serving build
loads `optic_nerve_v12` and `choroid_v16` on the default `all` route, the repository build does not
have those libraries registered at all.

The same call also shows the guard's own audit field differing —
`antseg_guard.library` reads `markers_v10_antseg_increment.json,markers_v16_choroid_increment.json`
on the serving build and a single library on the repository build — which is the multi-increment
support of §5.2 showing up in the response.

**4.5 `query_marker` with myeloid genes — same cause, different label.**
Serving rank 3 is `microglial cell` from `markers_v12_optic_nerve_increment.json`; repository rank
3 is `Micro` from `markers_v4.1_clean.json`. Seven candidates versus six.

### Boundary: what these five do *not* establish

The referee shows that the builds disagree; it does not rank them. Four of the five are the
serving build carrying a wave the repository does not have, and one (4.1) is the repository build
carrying a capability the serving build does not have. None of the five is a case where one build
is right about a value the other gets wrong.

---

## 5. Losses in both directions

### 5.1 Present in the repository build, absent from the serving build

These are not optional features; three of them are defect fixes with a dated record.

1. **`_production_lib_basenames()` — the incumbent-whitelist fix (2026-10-28).**
   The serving build computes the antseg admission bar as
   `max(n_shared for candidates not owned by the increment library)`, which counts **every other
   increment library's entries as incumbents**. The repository build's own docstring records the
   measured consequence: adding `lensiris_v11` (entries with `n_shared = 1`) to `all` raised the
   bar from 2 to 3 shared genes and demoted legitimately eligible cornea candidates. The fix
   derives the incumbent set from the activation whitelists, so a staging increment cannot raise
   the bar.
   On the serving build the default route now carries three increments (`antseg_v10`,
   `optic_nerve_v12`, `choroid_v16`), i.e. **two more than when the defect was measured**. Whether
   the bar is actually raised for a given query depends on `n_shared` values in those libraries and
   has **not been measured yet** — that measurement belongs to Wave 3, and until it exists this is
   a code-level finding, not a quantified one.

2. **Developmental-stage literal disclosure (`_stage_literal_note`).**
   The repository build folds `postnatal → developing` and routes any unrecognised literal
   (`organoid`, `organoid_Day30`, a misspelling) to the `unknown` tier, appending a `stage_literal`
   block that names the literal and the tier it reached. The serving build performs only the
   `postnatal → developing` fold and returns no disclosure. Measured on the only composition
   baseline on disk: for eight literals the two builds return the same rows, and the repository
   build adds the disclosure block in six of them.
   **What is not demonstrated:** code inspection shows the serving build falls through to the
   adult baseline for an unrecognised literal, and that this would violate the stated rule that no
   stage is ever silently assigned to adult. It cannot be demonstrated on today's data because the
   only baseline on disk has no adult tier — every literal lands on `unknown` regardless. The
   fall-through is therefore reported as an **unexercised code path**, not as an observed failure.

3. **Cell Ontology label resolution in `explain_annotation`** — quantified in §4.1.

4. **Citation verification views and `citations_verified`** — quantified in §4.2.

5. **Additive response options absent from the serving build:** `get_kb_page(summary=True)`,
   `get_tissue_composition(detail=…)`, `query_marker(fallback_genes=…, _widen_depth=…)`,
   `abstain_reason`. Because these are keyword arguments, the repository build accepts every call
   the serving build accepts, and not the reverse: **the repository build's public surface is a
   strict superset of the serving build's.**

6. **The bilingual layer, in data rather than code.** `kb/baselines/RPE.json` is Chinese on the
   serving side (sha256 `4732953b48132a0b…`) and English in the repository (sha256
   `9a90ca7e0d50bcde…`), with the same 36 top-level keys. This is a data difference and is not
   attributable to either code build; it is recorded here so a later comparison does not
   misattribute it to a code change.

### 5.2 Present in the serving build, absent from the repository build

Seven waves, each of which would be lost by adopting the repository file unchanged:

| wave | what it does | where it shows |
|---|---|---|
| specificity re-ranking | hit ≥ 2 first, then `n_shared / panel_size`; consolidates same-base duplicates | `_specrank_split`, called from `query_marker` |
| tissue alias | `_tissue_key` applies `_TISSUE_ALIAS` to every tissue key | `_tissue_scope_split`, `_tissue_inventory`, `get_tissue_composition` |
| housekeeping-gene demotion | removes a housekeeping gene from scoring for specified panel families per owning library | `query_marker` score loop |
| evidence-scope alignment | moves out-of-scope hits to `gene_evidence_out_of_scope` instead of reporting them as evidence | §4.3 |
| single scope decision | `_inc_scope_excludes` shared by ranking guard and evidence layer, with per-library scope and an `in_scope_partial` status | `_antseg_guard_split` |
| optic-nerve v12 | default-on increment on the `all` route | §4.4 |
| choroid v16 | default-on increment on the `all` route | §4.4 |

Two further facts about this side:

- The serving build's `_load_marker_dbs` raises `ValueError` for `library="onfibro_v13"`,
  `"subtype_v14"`, `"cl56_v15"`, `"lensiris_v11"`, `"holefill_v12"` — those names are not in its
  accepted list. The repository build raises for `"optic_nerve_v12"` and `"choroid_v16"`. A caller
  naming a library gets a different error on each side.
- **The serving build contains Chinese comments in code** (the `[ORGDEMOTE 2026-12-03]` and
  `[GENEEVIDSCOPE 2026-12-03]` blocks). Merging those waves into the repository requires
  translation, and the repository's language rule applies to the merged result.

### 5.3 The two fixes cannot simply be combined

`_production_lib_basenames()` (repository) and the per-library scope machinery (serving) answer
different questions about the same set of candidates:

- the repository version asks *"was this library admitted to the shipped route?"* and derives the
  answer from the activation whitelists;
- the serving version asks *"is this candidate owned by one of the increment libraries present on
  this route?"* and answers per library via `scope_map`.

A merged implementation needs both — the whitelist as the incumbent definition, the per-library
scope map as the filter — and there is currently no version of `_antseg_guard_split` that has both.
This is a Wave 3 design decision, not a copy operation, and it is the single highest-risk item in
the migration.

---

## 6. The referee and its self-test

`referee.py` stages two builds, runs a fixed 24-call corpus against each in a separate process,
normalises sandbox paths, and classifies every differing leaf. Its classifier reports three
independent flags (`additive`, `text_only`, `substantive`) rather than one verdict, because an
earlier version of the same file hid additions behind text differences.

Field names are split into prose and identity sets: a string difference under `title`, `note`,
`rule` and similar is reported as text; a string difference under `cell_type`, `library` or
`entry_id` is reported as substantive, because two labels are two answers, not two translations.
That distinction is a declared judgement, not a fact, and it is written into the file.

`selftest.py` pins both ends:

| check | meaning | result |
|---|---|---|
| T1 identity | the same file on both sides must differ nowhere | 24/24 identical |
| T2 mutation | widening `explain_annotation`'s citation slice by one must be caught, and only there | caught; differences confined to `explain_annotation` (4 calls) |
| T3 mutation | raising the antseg admission floor by 2 must be caught | caught; differences confined to `query_marker` (2 calls) |

A referee that never fires and a referee that always fires are both useless; these three checks
show it does one and not the other.

---

## 7. What this changes about the migration plan

1. **The fork is not cosmetic.** Fourteen of twenty-four calls are byte-identical and five are
   pure additions, but five are substantive, and one of those (`explain_annotation`) changes the
   response schema. A cutover therefore needs a compatibility decision per entry point, not a file
   swap.
2. **The repository build is the superset on the public surface**, which fixes the direction of
   the interface contract: the serving build's callers will keep working against the repository
   build; not the reverse.
3. **Two defect fixes exist only in the repository** (incumbent whitelist, stage-literal
   disclosure) and **seven waves exist only in the serving build**. Neither side may be adopted
   unchanged, which is what the earlier inventory said — now it is stated per function instead of
   per file.
4. **`_antseg_guard_split` needs a new implementation**, not a choice between two. It is the only
   unit where both sides' additions are load-bearing and mutually incompatible.
5. **The preprint de-duplication wave is not in this file.** Any acceptance test built on
   `eyekb_core.py` alone cannot see it.

Open items carried into Wave 3:

- measure whether the serving build's incumbent definition actually raises the antseg bar on the
  current default route (the defect was measured in October against two increments; the route now
  carries three);
- obtain a composition baseline with an adult tier, or an executed call that passed an
  unrecognised literal, to turn §5.1 item 2 from a code-level observation into a measurement;
- decide the merged `_antseg_guard_split` design and pre-register its acceptance before coding.

---

## Files

| file | role |
|---|---|
| `diff_units.py` → `out/FUNCTION_DIFF.json` | AST split, body hashes, per-unit inventory |
| `code_delta.py` → `out/CODE_DELTA.json` | code / comment / docstring split of every changed unit |
| `referee.py` → `out/REFEREE_live_vs_repo.json` | 24-call comparison, native data on both sides |
| `referee.py` → `out/REFEREE_code_only_livedata.json` | 24-call comparison, data held constant |
| `selftest.py` → `out/SELFTEST.json` | identity check and two mutation checks |
| `stage_probe.py` → `out/STAGE_PROBE_{live,repo}.json` | developmental-stage literal behaviour, eight literals |

Reproduce:

```
python3 diff_units.py out/FUNCTION_DIFF.json
python3 code_delta.py
python3 selftest.py
python3 referee.py /mnt/D/EyeKB/mcp_server/eyekb_core.py mcp_server/eyekb_core.py \
        out/REFEREE_live_vs_repo.json --tag=live=repo
```

The sandboxed (data-held-constant) run needs the staged directories described in §4; `selftest.py`
creates its own and reuses `/mnt/D/EyeKB/{kb,clients}` read-only.

`out/REFEREE_live_vs_repo.json` records the serving build's responses verbatim, which means it
contains the serving build's Chinese strings. That is captured output, not prose in this
repository; the report itself contains no Chinese.