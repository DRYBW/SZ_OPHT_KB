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

---

# APPENDIX A — Errata and measurements added after the independent review

The body above (§1–§7, sha256 `a0d6867da69f886dbed5e4f7425af7919f38476a8464d5ca0a5732be57d15cec`,
20,488 bytes) is kept byte-for-byte as first written. This appendix supersedes it wherever the two
disagree. Three claims made in the body were wrong, one was self-contradictory, and four were
overstated; each is listed with the corrected statement. The appendix also records four
measurements that did not exist when the body was written.

## A.1 Claims in the body that are withdrawn

| # | Body said | Corrected |
|---|---|---|
| A1 | "Twenty-four calls span all eight public functions." | The module has **seven** public functions on both sides: `search_literature`, `list_kb_pages`, `get_kb_page`, `query_marker`, `get_tissue_composition`, `get_disease_prior`, `explain_annotation`. The corpus executes **six** of them. `get_disease_prior` is not called at all. Entry-point coverage is **6/7 = 85.7%**, not 8/8. |
| A2 | §5.1 item 5: "the repository build's public surface is a strict superset of the serving build's." | False, and §5.2 of the same document already contained the counter-example: the repository build raises `ValueError` for `library="optic_nerve_v12"` and `"choroid_v16"`, which the serving build accepts. The repository adds optional *parameters* to three entry points; neither build has been shown backward compatible across accepted argument **values**, **response schemas** or **observable behaviour**. |
| A3 | §4.2: citation schema divergence listed as one of the five substantive differences; §5.1 item 2 "six of eight literals get the disclosure block"; §4 item 4: "for eight literals the two builds return the same rows, and the repository build adds the disclosure block in six of them." | The citation divergences (`i=16` `RPE`, `i=18` `Fibroblast`) are classified **additive_only**, not substantive. The five substantive calls are `i = 11, 12, 13, 19, 20`. The stage probe used **nine** literals, and **four** of them (`postnatal`, `organoid`, `organoid_Day30`, `retina?x`) produced a disclosure block; five did not. The corpus of 24 contains only three such calls. |
| A4 | §4.4 and §4.5: "at rank 3" | The differing path is `$.celltype_ranking[3]`, the **fourth** element. No `rank` field exists in the response. Written as a position from here on, because Top-3 and Top-4 are different evaluation boundaries. |
| A5 | §4.3: "the serving build still reports the mast cell as evidence for a **retinal** query." | The call has **no** `tissue` parameter (`{"genes": [...], "library": "all"}`). What is demonstrated is that on the default route with no tissue specified, the evidence layer relocates a library-scoped hit. Whether the serving build is correct for an **explicit** retinal request is untested. |
| A6 | §4 closing lines: "Four of the five are the serving build carrying a wave the repository does not have, and one is the repository build carrying a capability the serving build does not have" and "None of the five is a case where one build is right about a value the other gets wrong." | Both withdrawn. The first mis-maps the calls: `i=20` is not a carried wave, it is a wrong label (see A.3). The second is false for the same reason — the serving build returns `goblet cell` for a query of `T cell`. |
| A7 | §6 and §3, "byte-identical", "semantically identical modulo whitespace" | Responses are compared after sandbox-root path normalisation, leaf by leaf. Equal verdicts mean "no difference under the declared comparison after normalisation", not byte equality. `body_hash` is the AST hash of the function **body** (docstring statements included) and excludes signature, decorators and defaults — those are covered separately by `sig_hash`. It does not establish semantic equivalence, because an identical body can read a different module constant (`module_level_identical = False`). The name is therefore **`function_body_ast_hash`**. |
| A8 | §3 "identity ratio 0.493" | 35/(35+11+13+12) = 35/71 = 0.493 — a ratio over the **union of function names**, not over same-named functions. Same-named: 35/46 = 0.761 AST-identical; 10/46 = 0.217 with differing code lines. None of the three may be read as behavioural similarity, reuse rate, merge effort or risk. |
| A9 | §2: `search_literature` "the mechanism lives in the retrieval layer, and a core-level merge cannot deliver it or break it." | Only the first clause is supported: inside this function the diff is 6 docstring lines and 0 code lines. It does **not** follow that de-duplication is implemented, enabled, or unaffected by a core merge, nor that an integration test through a public entry point can never observe it. Two equal `search_literature` responses show those two responses compared equal. |

## A.2 Claims that were overstated rather than wrong

- §4 "each traced to a named code difference" → **consistent with**, not traced to. With data held
  constant only one *file* varies, and that file contains several simultaneous changes; `i=12`
  alone could be affected by the default library set, the re-ranking, the demotion, the evidence
  scope and the guard. Single-factor attribution has not been done except for A.4 below.
- §5.1 item 1 (incumbent defect) was presented as a defect fix that must be preserved. See A.4:
  on the current route it is **not observable at all**. It remains a latent correctness item.
- §5.2 ("evidence-scope alignment ... single scope decision shared by ranking guard and evidence
  layer") was presented as full two-layer consistency on the serving side. See A.5: the two layers
  share the *predicate* but not the *participation set*, and that difference is visible in a
  response.
- §5.1 item 2's forward reference ("obtain ... an executed call that passed an unrecognised
  literal") was written as if it would convert the code observation into a measurement. `i=6` and
  `i=7` already are such calls, and they do not, because the only baseline on disk has no adult
  tier. Distinguishing "the router chose adult" from "the returned data came from adult" needs a
  baseline where the two tiers differ observably, not another call of the same kind.

## A.3 Verified root cause of the `T cell` divergence (new)

The serving build answers a query for `T cell` with `goblet cell` and `mast cell`
(`n_matches = 2`, `entry_id = antseg_v10::goblet cell`); the repository build answers `T`
(`n_matches = 1`, `matched_by = "cell ontology label"`).

Mechanism, verified rather than hypothesised. Both builds normalise a label with
`re.sub(r"[^a-z0-9]", "", s.lower())`, so `T cell` → `tcell`. The serving build has no Cell
Ontology lookup, so it falls through to its substring branch `want in _link_norm(label)`:

```
goblet cell  -> gobletcell   contains 'tcell'  -> True
mast cell    -> mastcell     contains 'tcell'  -> True
T cell       -> tcell        contains 'tcell'  -> True
T lymphocyte -> tlymphocyte  contains 'tcell'  -> False
```

That reproduces exactly the two entries and the count the serving build returns. The repository
build never reaches the substring branch for this query because `_cl_label_lookup()` resolves the
CL label first. So this is a **wrong answer**, not a difference of style: a query for a T cell
returns a goblet cell. It is the strongest single finding in Wave 0 and it was missing from the
body.

Consequence for the merge: the Cell Ontology resolution step is not a convenience feature. Without
it, any query whose label is a suffix of other labels can return a wrong entry, and the failure is
silent — `found: true` with a plausible-looking answer.

## A.4 The incumbent-whitelist question, measured on the current object (new)

The body quoted a 2026-10-28 narrative from a docstring: adding `lensiris_v11` raised the antseg
admission bar from 2 to 3 shared genes. Two things needed settling, and both are now settled by
measurement rather than by reading.

**The arithmetic in the narrative is self-consistent.** The floor is not `max(n_shared)`; it is

```
floor = max(ANTSEG_MIN_SHARED, best_incumbent_n_shared + ANTSEG_MARGIN)
        = max(2, best_incumbent_n_shared + 2)          # both constants are 2 on both builds
```

so `best_incumbent_n_shared` moving from 0 to 1 moves the floor from 2 to 3. A library whose best
entry has one shared gene is enough. The objection that adding `n_shared = 1` entries cannot raise
a maximum is right about a bare maximum and wrong about this formula.

**The defect does not reproduce on the current route.** Three builds were compared with the data
layer held constant (`incumbent_probe.py`, 64 calls = 8 gene panels × 8 tissue values):

| comparison | differing admission floors |
|---|---:|
| serving build vs repository build | **12 / 64** |
| serving build vs serving build with the repository's incumbent rule substituted (one line changed, `C`) | **0 / 64** |

The middle row is the one that matters. When only the incumbent-set definition is swapped, the
floor is identical on all 64 calls, including the 12 where the full builds differ. Those 12 are
caused by the repository **not having** the `choroid_v16` and `optic_nerve_v12` libraries, so it has
no candidates from them to reach the maximum — not by the different definition of an incumbent.

The reason is structural and checkable: the defect needs a *staging* (registered default-OFF)
library's entries in the candidate pool, and the serving route currently loads only shipped
libraries (`antseg_v10`, `optic_nerve_v12`, `choroid_v16`). Under either definition, "everything
not owned by the antseg increment" and "everything in the shipped whitelist" describe the same set.

So: the repository's `_production_lib_basenames()` fix is real and worth keeping, but it is a
**latent** correctness item on today's route, and the body's §5.1 item 1 must not be read as a live
defect. It becomes live again the moment a default-OFF library is loaded alongside an active one —
which is exactly what `_load_marker_dbs` would do if `onfibro_v13` were activated in a build that
also has a staging increment on the same route.

## A.5 Four library sets that are not equal, and one response that shows it (new)

The body treated "the increment libraries" as one set. There are at least four, and on the serving
build two of them differ:

| set | members on the serving build | source |
|---|---|---|
| libraries the default `all` route loads | `antseg_v10`, `optic_nerve_v12`, `choroid_v16` (+ three base libraries) | `_load_marker_dbs` |
| libraries the ranking guard polices | `markers_v10_antseg_increment.json`, `markers_v16_choroid_increment.json` | `SCOPED_INC_LIBS` |
| libraries counted as incumbents | every loaded candidate not owned by a policed increment | `_antseg_guard_split` |
| libraries the evidence layer polices | every loaded library that declares `scope_tissues` — includes `optic_nerve_v12` | `_scoped_inc_registry` |

The serving build's own docstring states that the two layers "can never disagree about WHAT
out-of-scope means — only about which libraries they police, which is each layer's own registration
decision." The consequence is visible in one response. In call `i=13`
(`CD68,C1QA,C1QB,MSR1,TMEM119,P2RY12,CD14,LYZ`, no tissue), the serving build returns

- `celltype_ranking[3]` = `microglial cell` owned by `markers_v12_optic_nerve_increment.json`, and
- `gene_evidence_out_of_scope["MSR1"]` = `microglial cell` owned by
  `markers_v12_optic_nerve_increment.json`.

The same candidate, from the same library, is simultaneously a ranking result and out-of-scope
evidence. This is not a defect in either layer's predicate; it is the participation-set difference.
It does mean the body's §5.2 claim that the serving build has aligned its two layers is wrong as
stated, and it answers the question of whether the four sets may be treated as equal: they may not.

## A.6 The comparison is now reproducible from a named object (new)

The body's §4 staging pointed both sandboxes at `/mnt/D/EyeKB/{kb,clients}` by symlink. That fixes
*which* data was read at the time but does not preserve it, so the experiment could not be
re-established later.

`stage_snapshot.py` now copies the data into an immutable, read-only snapshot with a per-file
sha256 manifest and one tree hash. `build_sandbox.py` assembles a sandbox around a given core and
points it at a snapshot instead of at the live tree.

```
snapshot     /tmp/w0_snap_20261215
files        375
bytes        68,930,517
tree_sha256  42c00e0f513eb34b5aae98022e68c1fd3ba945a3f92b868aa960dcaafbbcf70f
```

Re-running the 24-call comparison against this snapshot reproduces the earlier result exactly:

| run | identical | additive_only | substantive |
|---|---:|---:|---:|
| body's run (symlink to live tree) | 14 | 5 | 5 |
| snapshot run (`out/REFEREE_code_only_snapshot.json`) | 14 | 5 | 5 |

Per-call verdicts identical for all 24 calls (`by_function` dicts equal). The substantive calls are
`i = 11, 12, 13, 19, 20` in both runs.

## A.7 The classifier is now falsified independently of either build (new)

The three self-tests in §6 mutate the core. They cannot show that the classifier *judges*
correctly, only that a mutation propagates. `classifier_test.py` adds 14 hand-built response pairs
whose verdict is known by construction and which never touch `eyekb_core.py`:

| case | constructed change | expected | result |
|---|---|---|---|
| C01 | two deep nested responses identical | no difference | pass |
| C02 | one optional field added on B | additive, direction B | pass |
| C03 | one optional field removed from B | additive, direction A | pass |
| C04 | required field removed from B | key reported missing | pass |
| C05 | prose field reworded | text difference only | pass |
| C05b | identity field differs under a non-prose key | substantive | pass |
| C06 | score changes, order does not | substantive | pass |
| C07 | same scores, order swapped | substantive | pass |
| C08 | top candidate identity changes | substantive | pass |
| C09 | addition + text + numeric at once | all three flags true | pass |
| C10 | one side raises, other returns | execution-level difference | recorded, handled before classification |
| C11 | `False` vs `0` | type difference | pass |
| C12 | `True` vs `1` | type difference | pass |
| C13 | list grows | length difference reported | pass |
| C14 | A and B swapped | direction reverses | pass |

14/14. One case failed on first run (C05) and the failure was real: the constructed "reworded note"
pair had `note` present on only one side, so the classifier correctly called it an addition. The
test case was wrong, not the classifier, and it is recorded here because a test suite that has never
failed has not been shown to be able to fail.

### Flag naming changed

The classifier reported a single `text_only` flag, which produced calls where `text_only` and
`substantive` were both true — a combination a reader cannot act on. It now reports independent
existence flags `has_additions`, `has_removals`, `has_text_diff`, `has_substantive_diff`, and derives
`text_only` only when nothing else is present. Outputs in `out/` were regenerated with the new
names; the 14/5/5 result is unchanged.

### The two fixed acceptance mutations are now fatal

`selftest.py` previously recorded the antseg-floor mutation with a note saying that not catching it
could be legitimate. For a pre-declared acceptance mutation that is wrong, and the note is removed.
Both mutations now record their before/after values and any of the three checks failing makes the
script exit non-zero:

| check | mutation | caught in |
|---|---|---|
| T1 identity | none | 24/24 identical |
| T2 | `cites[:int(top_k)]` → `cites[:int(top_k) + 1]` | `explain_annotation` only |
| T3 | `ANTSEG_MIN_SHARED` 2 → 4 | `query_marker` only |

One wording error is worth recording because it appeared in the submission that produced this
review: the prose said the floor was *lowered* by 2 while the code raises it by 2. The code and §6
agree with each other; the submission text was wrong.

## A.8 Module-level differences, which the function inventory could not see (new)

`module_diff.py` compares top-level bindings. 70 names in the union; 51 identical; 19 changed or
one-sided.

| only in the repository (12) | only in the serving build (6) |
|---|---|
| `ONFIBRO_DEFAULT_LIBS`, `SUBTYPE_DEFAULT_LIBS`, `CL56_DEFAULT_LIBS` | `OPTIC_V12_DEFAULT_LIBS`, `CHOROID_V16_DEFAULT_LIBS`, `CHOROID_LIB_BASENAME` |
| `CL_ALIGNMENT`, `GENE_PAPER_INDEX`, `_cl_label_cache`, `_gene_index_cache` | `ORG_GENE_DEMOTE`, `SCOPED_INC_LIBS`, `_TISSUE_ALIAS` |
| `STAGE_FOLD`, `STAGE_FOLD_RULE`, `STAGE_TIERS`, `STAGE_ACCEPTED_LITERALS`, `STAGE_UNRECOGNISED_RULE` | |

And one changed value, the registry itself:

```
repository MARKER_LIBS (15): retina, membrane, retina_interneuron, retina_v6, face_v6, lacrimal_v6,
                             k9_ocs, retina_v7, retina_dev, antseg_v10, lensiris_v11, holefill_v12,
                             onfibro_v13, subtype_v14, cl56_v15
serving    MARKER_LIBS (12): retina, membrane, retina_interneuron, retina_v6, face_v6, lacrimal_v6,
                             k9_ocs, retina_v7, retina_dev, antseg_v10, optic_nerve_v12, choroid_v16
```

Only in the repository: `lensiris_v11`, `holefill_v12`, `onfibro_v13`, `subtype_v14`, `cl56_v15`.
Only in the serving build: `optic_nerve_v12`, `choroid_v16`. This is the mechanism behind A.4's
"the repository has no choroid candidates": the library is not merely unregistered, it is absent
from the registry, so `_load_marker_dbs` raises for it.

`MARKER_LIBS` is referenced by no public function directly (it is read inside `_load_marker_dbs`),
which is why the function-level inventory showed nothing about it.

## A.9 What the appendix changes about §7

§7 item 2 ("the repository build is the superset on the public surface") is withdrawn per A2.
§7 item 3 changes: one of the two "defect fixes only in the repository" is latent, not live (A4);
the other (stage-literal disclosure) is smaller than stated (A3). §7 item 4 stands unchanged and is
strengthened by A5: the guard needs one decision over four sets that are currently four different
sets, and the merge must say which one wins.

The status of the remaining work is unchanged. This appendix closes items 1–4 of the review's
list (function inventory, classifier falsification, reproducible staging, module-level differences);
it does not close coverage (§2 of the review), the score-layer behaviour (§1.4), or the
reference-output provenance chain.

## A.10 Files added in this appendix

| file | role |
|---|---|
| `incumbent_probe.py` → `out/INCUMBENT_PROBE.json`, `out/INCUMBENT_A_vs_C.json` | single-factor measurement of the incumbent definition over 64 calls |
| `classifier_test.py` → `out/CLASSIFIER_TEST.json` | 14 constructed pairs, no core involved |
| `stage_snapshot.py`, `build_sandbox.py` | immutable snapshot + sandbox assembly |
| `referee.py` → `out/REFEREE_code_only_snapshot.json` | the same 24 calls run against the snapshot |
| `module_diff.py` → `out/MODULE_DIFF.json` | module-level bindings, whitelists and registry |

Reproduce from the snapshot:

```
python3 stage_snapshot.py /mnt/D/EyeKB /tmp/snap --tag "<date>"
python3 build_sandbox.py /mnt/D/EyeKB/mcp_server/eyekb_core.py /tmp/A /tmp/snap
python3 build_sandbox.py mcp_server/eyekb_core.py /tmp/B /tmp/snap
python3 referee.py /tmp/A/mcp_server/eyekb_core.py /tmp/B/mcp_server/eyekb_core.py \
        out/REFEREE_code_only_snapshot.json
python3 classifier_test.py
python3 module_diff.py out/MODULE_DIFF.json
python3 selftest.py
```


## A.11 Experiment objects preserved (new)

`preserve_objects.py` writes an immutable, read-only archive outside the repository:

```
path      /home/ubuntu/eyekb_wave0_archive_20261215
objects   19 (0 missing)
cores     eyekb_core.serving.py     1ac69fdbfff16af53f713425c8190b7f92d9f5033a3c2128f3f3e448815fb1e9
          eyekb_core.repository.py  f6e199257e068be5c3c65ad1ed959cf6592196aee6e8c754fb8c2d8ece48f3ce
data      w0_snap_20261215, 375 files, tree_sha256 42c00e0f513eb34b5aae98022e68c1fd3ba945a3f92b868aa960dcaafbbcf70f
```

The serving core was the priority object; it is now preserved by content, not by reference to a
mutable directory. `LEDGER.json` records source path, archived path, sha256 and byte count per
object, and re-hashing all 19 archived objects reproduces every recorded digest, with the snapshot
verified by recomputing its tree hash from its own per-file manifest (375/375 files).

Archiving is not attribution. Every row in `SOURCE_TABLE.json` is `REPRODUCED_ONLY`: today's
computation gives the recorded value, but the archive cannot show that the serving core as it stands
is the build that produced any earlier published number. `VERIFIED` would require a time record,
run log or output metadata tying a specific build to a specific number, and no such record exists
for these objects. The table also carries an explicit `UNRESOLVED` entry for every pre-Wave-0 figure
(143/153, 142/153, 139/153, 138/153, 59/82 and the anchor-layer results), so their absence from the
table is recorded rather than left to be discovered later.

One defect was found while verifying the archive and is recorded rather than quietly fixed: the
first build wrote the serving core as `cores/eyekb_core.py` and let the repository core overwrite it
at the same path, so the ledger row disagreed with the file on disk. The archive was rebuilt with
side-qualified names only, and the verification step now re-hashes every object and compares against
the ledger instead of trusting the copy. The lesson generalises: an archive that is not re-hashed
against its own manifest is not evidence.

---

## Addendum 5 (2026-12-15): the pre-Wave-0 numbers now have a source chain

The `UNRESOLVED` entry above (`PRE_WAVE0_RESULTS`) is discharged by
`REPORT_PROVENANCE_20261215.md` in this directory. Nineteen delivered numbers now have one
row each: the artefact holding the value and the field it is read from, the generator by
content hash, the inputs by content hash, and a rerun performed today.

Outcome: 15 VERIFIED, 3 REPRODUCED_ONLY, 1 UNRESOLVED, 0 value/artefact mismatches.
The single UNRESOLVED row is the key-order claim, whose artefact survives but whose generating
script does not, and which therefore must not be quoted until a script exists.

Two items in the original table are unchanged for the same reason:
`W0.FUNCTION_INVENTORY` and `W0.REFEREE_14_5_5` stay `REPRODUCED_ONLY` — a byte-identical
rerun is not a time record.

`MIGRATION_BASELINE_v1/` in this directory is the migration starting line the review asked for:
13 reference artefacts with a manifest and a `reproduce.py` that re-runs both chains and compares
all 13 by hash (13/13 byte-for-byte today, 30 s). The old baseline
`REGRESSION_BASELINE_153.json` (sha256 `c0ac6a2b9d5b…`) keeps its own identity and is not touched.

---

## Addendum 6 (2026-12-15): corrections after the provenance review

The reviewer accepted the substance and refused four statements. The full errata are in
`REPORT_PROVENANCE_20261215.md` §7; the net effect on this directory is:

| item | before | after |
|---|---|---|
| row grading | 15 VERIFIED / 3 REPRODUCED_ONLY / 1 UNRESOLVED | **15 / 0 / 4** — the three rows had no rerun and were graded down |
| comparison coverage | "0 mismatches" | 16 rows compared, **3 not compared**, 0 disagreements among those executed |
| 33 residual cells | "cells the engine cannot separate" | **withdrawn**; 33 = 33/41 of the layer's newly-broken cells, concentrated in three transitions |
| 426 T cells | a one-way flow | a **net**; 438 left the NK leaf, 12 entered it |
| evidence dimension | `status` alone | `status` + `historical_execution` (15 INFERRED, 4 UNKNOWN, 0 RECORDED) |
| `reproduce.py` | restoring a copy could mask a failure | fresh directory, artefacts moved aside, failure copied to `failures/` and the verdict stands; `--selftest` covers missing/differing/identical output |
| input storage | "self-contained" | outputs travel with the baseline; nine fold maps now have frozen copies; `ref_MEM-v1_counts.h5ad` has **no** frozen duplicate and is recorded as a limitation |

The gate replay was also run in a deliberately polluted parent shell
(`EYEKB_ACT_OPTIC=0 EYEKB_ANCHOR_LAYER=1 EYEKB_STATE_GUARD=0`): the ON arm still gives 143/153
with all eight artefacts byte-identical, because `reproduce.py` strips every inherited
`EYEKB_*` before applying an arm's switches.

Nothing in the thirteen reference artefacts changed: 13/13 still reproduce byte-for-byte.
