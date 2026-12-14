# The production core is an untracked fork of the repository core (2026-12-14)

Caliber: the common bioinformatics standard used by comparable published studies; no stricter
threshold is imposed here. The strict tier is reported alongside for reference only and is never
used to carry a conclusion or to call a result negative.

Status: **finding, not a fix.** No file was merged, copied into `mcp_server/`, or activated.

## 1. The fact

| statement | evidence |
|---|---|
| the core that serves production is **not recoverable from this repository** | `git hash-object` on the runtime file gives blob oid `e5c432ac…`; `git cat-file -e e5c432ac…` → **not present in this repository's object database**, so no checkout of it can produce this file. (This rules out recovery from this repository; it does not by itself exclude a copy in some other clone or an already-pruned unreachable object.) |
| this repository's core has not been touched since **2026-10-29** | `git log -1 -- mcp_server/eyekb_core.py` → `84db94e 2026-10-29 Report near-miss candidates when a marker query abstains` |
| the runtime core forked from this repository around **2026-10-20/21** | closest committed version by line similarity is `dd382db` (2026-10-20, 1,590 lines) at **0.864**; every later commit is further away |
| the runtime core has been patched in place since then | 62 functions vs 60, only 46 in common |

So neither tree is "one generation behind" the other. They diverged **in both directions**, and the
production side diverged outside version control. The runtime file has a `bak-20261206-treewire`
copy next to it and `mtime` 12-03 on the mirror; that is the entire history production has.

## 2. What each side has that the other does not

Regenerate with `diff_fork.py` (every number below is its output; `out/fork_functions.json` holds it).

**Only in the runtime core (16 functions, 8 capability waves the repository cannot see):**

| capability | repo hits | runtime hits | functions |
|---|---|---|---|
| specificity-ranked split (`specrank`) | 0 | 10 | `_specrank_enabled`, `_specrank_split` |
| tissue alias resolution | 0 | 5 | `_tissue_alias_enabled`, `_tissue_key` |
| ORG housekeeping-gene demotion | 0 | 6 | `_org_demote_enabled` |
| single shared tissue-scope predicate | 0 | 9 | `_declared_scope`, `_scoped_inc_registry`, `_inc_scope_excludes`, `_inc_scope_map`, `_scopes_of`, `_inc_of` |
| gene-evidence scope alignment | 0 | 6 | `_gene_evidence_scope_enabled` |
| optic-nerve increment v12 | 0 | 4 | `_optic_v12_act_enabled` |
| choroid increment v16 | 0 | 8 | `_choroid_v16_act_enabled` |
| same-study pre-print dedup | 0 | 4 | (inline) |

**Only in the repository core (14 functions, 4 walls the runtime never received):**

| capability | repo hits | runtime hits | functions |
|---|---|---|---|
| onfibro_v13 activation | 17 | 0 | `_onfibro_act_enabled` |
| CL56 adoption | 18 | 0 | `_cl56_act_enabled`, `_cl_label_lookup` |
| subtype_v14 second-marker increment | 5 | 0 | `_subtype_act_enabled` |
| fallback widening | 13 | 0 | `_fallback_widen_enabled`, `_fallback_widen_floor` |
| abstention reason (machine-readable) | 11 | 1 | `_abstain_reason_enabled` |
| citation view, composition view | 19 / 22 | 8 / 18 | `_citation_view`, `_composition_answer_view` |
| incumbent-margin fix, production-library whitelist | — | — | `_is_incumbent`, `_production_lib_basenames` |

## 3. Why this matters more than the individual library questions

1. **The reproducibility claim does not hold for the engine.** The project's standing contract is
   that a clone reproduces the shipped behaviour. For the marker-ranking engine it cannot: a clone
   gets the repository's 2026-10-29 engine, which has four capabilities production never received
   and lacks eight that production depends on. It reproduces neither side. Any third-party
   reproduction of the 143/153 baseline is therefore impossible from a checkout — that number was
   produced by the runtime core, and the harness itself
   (`plans/panel_ops_20261203/GATE153.py`) has `/mnt/D/EyeKB/mcp_server` hard-coded in its `sys.path`.
2. **One PI-signed activation has never run.** `onfibro_v13` is on the default `all` route in the
   repository (`ONFIBRO_DEFAULT_LIBS = ("onfibro_v13",)`, PI-signed 2026-10-22) and the runtime core
   contains no occurrence of the name — which establishes that the runtime has no explicit
   registration path for it, not that no other loading path could ever have reached that file. This is already logged elsewhere as "activated in the source
   repository, never in effect at runtime"; the fork inventory shows it is not an accident of one
   wave but a structural property — production has not received any repository commit since
   2026-10-29. The other three repository-only registrations (`cl56`, `subtype_v14`,
   `fallback_widen`, plus the abstention-reason diagnostic) carry **empty whitelists or default OFF
   by design**, so their absence costs nothing today; it becomes a silent gap the moment one of them
   is flipped.
3. **Eight waves of production behaviour have no reviewable history.** The scope guard that decides
   which increment library may answer which tissue, the gene-evidence alignment, the ORG demotion
   and the specificity-ranked split all exist only as a 2,000-line file on a data disk. A defect in
   any of them can be introduced or lost with nothing to diff against.
4. **Every number measured today inherits the ambiguity.** The optic-nerve v12 A/B (+4, reproduced
   today) is a property of the runtime core. The repository-side GATE153 would give different
   numbers if it were ever run against repository code.

## 4. What I did not do

- I did not copy the runtime core into `mcp_server/`. The two files differ in 928 lines across 31
  hunks in both directions; a blind overwrite in either direction silently deletes 4 or 8 waves.
- I did not open a branch or a pull request. Which tree is canonical is a PI decision.
- I did not touch the runtime file, its backups, or any activation state.

What I did add: `FORK_INVENTORY.md`, `diff_fork.py`, and `out/fork_functions.json`, which regenerate
every table above from the live file and the repository's git history. The runtime file itself is
**not** copied in here.

It was copied in first and then removed, for a reason worth stating: 41 of its 2,000 lines carry
Chinese comments (the repository's text is English-only), and translating those 41 lines breaks the
byte identity that makes a snapshot worth having. Publishing the runtime core therefore needs an
English migration wave performed **on the file that is destined for `mcp_server/`**, not on a copy —
which is one more argument for closing the fork rather than mirroring it. The authoritative bytes are
identified by two independent digests in `out/fork_functions.json`: `runtime_core_sha256 = 1ac69fdb…`
(SHA-256 of the bytes) and `runtime_core_git_blob_oid = e5c432ac…` (git's SHA-1 blob id, which is what
`cat-file` answers to). The repository core carries the same pair as `repo_core_sha256` /
`repo_core_git_blob_oid`.

## 5. Options

| option | cost / risk | what it buys |
|---|---|---|
| **1. Inventory only (done today)** | none | the fork is documented and regenerable; it stops being invisible |
| **2. Declare runtime canonical, then re-land the repository-only waves one at a time** | 4 re-lands as a **floor** — 46 shared function names do not prove equal implementations, so the real work order is set by the semantic diff; only `onfibro_v13` changes behaviour today, the other three are default-off | one engine instead of two; production gains the optic-nerve fibroblast carrier; the repository becomes the source of truth again |
| **3. Declare repository canonical, push it to production** | immediate regression: loses specrank, tissue-alias, ORG demotion, the scope guard, v12 and v16 | nothing — this is strictly worse than today |
| **4. Commit the runtime file to the repository every week and never reconcile** | near zero | stops the gap from growing, leaves two engines |

Recommendation: **2, with 4 as the immediate habit** (start committing the runtime file weekly so the
next reconciliation is a week's diff, not two months'). Option 2 needs one decision from the PI —
which tree is canonical — and that decision is what this document is asking for. Option 3 must not be
taken by anyone acting on 2026-10-29 repository state.

An interim measure that costs nothing and removes the worst failure mode: nothing in the repository
should be described as "the shipped engine" until the fork is closed. The paper's reproducibility
sentence should say which artifacts are covered by the clone contract (knowledge data, crosswalks,
tree engine, evaluation harness) and which are not (the marker-ranking core), or the contract should
be closed first.

## 6. Provenance

| claim | how checked |
|---|---|
| runtime core never committed | `git hash-object /mnt/D/EyeKB/mcp_server/eyekb_core.py` → `e5c432ac…`; `git cat-file -e` → absent |
| repository core last touched 2026-10-29 | `git log -1 --format='%h %ad %s' --date=short -- mcp_server/eyekb_core.py` |
| fork point ≈ 2026-10-20 | `diff_fork.py`: difflib ratio of the runtime file against all 37 committed versions; max 0.864 at `dd382db` |
| 16 runtime-only / 14 repo-only functions | `diff_fork.py` regex over both files; lists printed in `out/fork_functions.json` |
| capability keyword counts | same script, case-insensitive regex counts, table quoted verbatim |
| runtime file identity | `sha256sum` → `1ac69fdb…` (`runtime_core_sha256`); `git hash-object` → `e5c432ac…` (`runtime_core_git_blob_oid`). The two digest families are recorded in separate fields |
| CJK count in the runtime file | `grep -cP '[\x{4e00}-\x{9fff}]'` → 41 lines of 2,000 |

## 7. Corrections from an independent review (2026-12-14, `gpt-6.3-astra`)

An external reviewer read this note together with the optic-nerve A/B report. Five of its objections
were checkable and are recorded here; the ones it got right have been applied rather than argued.

| objection | verdict | what changed |
|---|---|---|
| the provenance row confuses two digest families — the JSON field named `runtime_core_sha1` holds git's SHA-1 blob id `e5c432ac…`, while the text called it `sha256` | **correct, real defect in this note** | split into `runtime_core_git_blob_oid` / `runtime_core_sha256` / `repo_core_git_blob_oid` / `repo_core_sha256` in both the JSON and §1/§4/§6 |
| "never been in git" is stronger than `git cat-file -e` can support | **correct** | retitled to "not recoverable from this repository", with the residual possibilities (another clone, a pruned unreachable object) written into the row |
| keyword counts cannot prove a capability never took effect through another path | **correct** | the `onfibro_v13` sentence now says "no explicit registration path", not "never ran" |
| migrating to English is not a reason to delay freezing the bytes | **correct, and this note took the wrong side of that trade** | the archive now lives outside the repository, in `plans/core_fork_inventory_20261214/FROZEN_ARCHIVE/` on the mirror, with a SHA-256 manifest committed instead of the bytes |
| treating "four re-lands" as the whole reconciliation cost is unsupported — 46 shared function names do not prove equal implementations | **correct** | the cost estimate in §5 is explicitly marked as a floor, pending the semantic diff in the reviewer's step 3 |

Two further objections concern the A/B report rather than this note: that the paired bootstrap adds
nothing beyond the four known flips (verified numerically: `1-(149/153)^153 = 0.98263` against the
measured 0.98195), and that the phrase "the scoring path resolves ties by dictionary order" is an
untested hypothesis. Both are accepted; the mechanism is now an open question with a named experiment,
not a conclusion.

The reviewer's terminal rulings, quoted in its own words:

- the runtime implementation may serve as the **behavioural baseline** for a migration, but the
  repository must become the **single authoritative source**; neither side may overwrite the other;
- optic-nerve v12 **stays on** — the evidence supports the product decision, not a generalisation claim;
- the JSON-order sensitivity is a **P1 correctness defect**: freeze first, then an independent A/B, and
  no direct edit to the runtime;
- if only one thing is done: **freeze a production baseline that a third party can replay in a clean
  environment**, because every other item depends on it.
