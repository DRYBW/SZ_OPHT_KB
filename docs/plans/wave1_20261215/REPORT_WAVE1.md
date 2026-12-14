# Wave 1: entry points and dependencies (2026-12-15)

Read-only investigation. Nothing was modified, no implementation was unified, no import path was
redirected and no ordering behaviour was repaired — the three things the review forbade under the
name of investigation.

Method: `entry_inventory.py` parses the files with `ast` and a line scan. Nothing it inspects is
imported or executed, so a `sys.path` insertion or an environment read is reported where it is
written. Every row in `ENTRY_DEPENDENCY_INVENTORY.json` carries `read_at` (file:line).

The short version: **the reference outputs protect one function of the serving core and nothing
else.** Details below.

## 1. What an external request actually goes through

| | serving build | repository build |
|---|---|---|
| transport entry | `mcp_server/server.py` | `mcp_server/server.py` |
| core loaded | `eyekb_core.py`, resolved from the server's own directory (`server.py:36`) | same mechanism (`server.py:48`) |
| sibling modules | `eyekb_states`, `eyekb_tree_matrix` | `eyekb_states` **only** |

Each server inserts `Path(__file__).parent` at `sys.path[0]`, so the build that is started
decides the core. Two builds started from two directories load two different cores, by design of
the path resolution, with no environment variable involved. That is the load-bearing fact for
everything below.

**Finding 1 — the repository cannot start the serving dependency graph.** `server.py:44` in the
serving build is `import eyekb_tree_matrix as treematrix`, unguarded: no `try/except`, no feature
flag around the import. The repository has no `mcp_server/eyekb_tree_matrix.py` and its
`server.py` does not import it. A deployment made from the repository today would therefore
either silently lack the second-judge channel or fail at import, depending on which file is used —
and the repository has no file that reproduces the serving behaviour. The rollback note in the
serving source (`server.py:40-43`) names four things to remove together, which is a fair
description of how load-bearing this is.

## 2. Core identity, as measured

| object | sha256 (first 16) | bytes |
|---|---|---|
| serving `eyekb_core.py` | `1ac69fdbfff16af5` | 111,037 |
| repository `eyekb_core.py` | `f6e199257e068be5` | 125,570 |

Same for `eyekb_states.py` and the three supporting modules: byte-identical on both sides (Wave 0
ledger). The fork is entirely inside the core, which is consistent with the Wave 0 function
inventory: 35 identical units, 11 changed, 13 repository-only, 12 serving-only.

## 3. Does the replay pass through the object that is to be migrated?

**No. This is the most consequential finding of Wave 1.**

```
GATE153.py:13   sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
GATE153.py:14   import eyekb_core as kb
GATE82.py:20    sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")
GATE82.py:21    os.environ.pop("EYEKB_SPECIFICITY_RANK", None)
GATE82.py:22    import eyekb_core as kb
```

Both gates hardcode the **serving** directory. The reference outputs 143/153 and 59/82 therefore
certify the serving core and only the serving core. The repository core has **no reference-output
coverage at all**: no gate, no scored number, nothing that would move if it changed.

This also explains, mechanically, why Wave 0's isolation worked: the shadow could be bind-mounted
over `/mnt/D/EyeKB` precisely because the gate keeps that literal path rather than resolving the
module relative to itself.

Two further properties of the harness that a migration argument must not ignore:

* `GATE153.py:169-170` monkey-patches `kb._load_marker_dbs` on the imported module, so the harness
  is not a pure consumer: it mutates the module it is measuring.
* `GATE82.py:21` removes a switch from the environment at import time, so the gate's own
  configuration is partly implicit.

## 4. What the gates actually exercise

| function | calls in the two gates |
|---|---|
| `query_marker` | 3 |
| `_load_marker_dbs` (private) | 2 |
| `_crosswalk_path` (private) | 1 |

The serving core has **58 top-level functions, 7 of them public**. The reference outputs exercise
**one** public function. `search_literature`, `list_kb_pages`, `get_kb_page`,
`get_tissue_composition`, `get_disease_prior` and `explain_annotation` have no scored reference
output. Wave 0's 24-call referee touches them behaviourally, which is a description of current
behaviour, not a regression test.

## 5. Configuration surface: two different switch sets

Nine switches are read by both builds. The rest diverge:

| serving only | repository only |
|---|---|
| `EYEKB_ACT_OPTIC` | `EYEKB_ACT_ONFIBRO` |
| `EYEKB_ACT_CHOROID` | `EYEKB_ACT_SUBTYPE` |
| `EYEKB_GENE_EVIDENCE_SCOPE` | `EYEKB_ACT_CL56` |
| `EYEKB_SPECIFICITY_RANK` | `EYEKB_ABSTAIN_REASON` |
| `EYEKB_TISSUE_ALIAS` | `EYEKB_FALLBACK_WIDEN` |
| `EYEKB_ORG_GENE_DEMOTE` | `EYEKB_FALLBACK_WIDEN_DENY_TISSUES` |
| | `EYEKB_FALLBACK_WIDEN_MIN_SHARED` |

This is the switch-level form of the "8 waves vs 4 waves" statement, and it carries a hard
consequence: **`EYEKB_ACT_OPTIC` — the switch the entire v12 A/B is about — does not exist in the
repository core.** The 143 vs 139 measurement cannot be reproduced against the repository at all,
because the repository has no such switch to set. Any future claim that "the repository passes the
same gate" has to clear this first.

Full list with defaults and line numbers: `ENTRY_DEPENDENCY_INVENTORY.json → switch_inventory`.

## 6. Data and configuration dependencies at import time

* The core resolves `EYEKB_ROOT = Path(__file__).parents[1]` and everything else from it
  (`eyekb_core.py:21-23`). The build that is loaded therefore reads **its own** `kb/`: the
  repository core reads the repository knowledge base, the serving core reads the serving one.
  This is why Wave 0 had to distinguish a native-data run from a data-held-constant run, and it is
  why "the repo core gives a different answer" is not automatically a code difference. Both files
  even carry the same trailing comment, `# /mnt/D/EyeKB`, which is correct only for the serving
  copy — the repository copy is a fork of it, comment included.
* `EYEKB_DB_DIR` (`eyekb_core.py:61`) is the one escape hatch that can point either build at
  another database directory. It exists in both builds.
* Both gates and the serving server therefore depend on mutable directories (`/mnt/D/EyeKB/kb`,
  `/mnt/D/EyeKB/clients`) that are not under version control. Wave 0's baseline frozen copies
  cover the nine fold maps; the knowledge base itself is preserved only by hash, not by content.

## 7. What the anchor chain runs, and what it only consumes

| step | executed? |
|---|---|
| nine fold maps | consumed as stored JSON, engine not re-run |
| `anchor_layer.classify` | executed, from `pipeline/choroid_tree_engine/anchor_layer.py` (repository) |
| reference count matrix | consumed, 287 MB, single mutable copy, no frozen duplicate |

So the anchor numbers certify a post-process. They say nothing about the engine that produced the
maps, and they exercise a module that exists only in the repository — i.e. the anchor chain is the
one measurement that touches repository code, and it touches the newest, least-shared part of it.

## 8. Coverage gaps a migration must close first

| behaviour | protected today | gap |
|---|---|---|
| `query_marker` on the serving core | 153 + 82 gates | only the serving build |
| `query_marker` on the repository core | nothing | a change here moves no reference number |
| 6 other public functions | Wave 0 referee (behavioural) | no scored reference |
| tree-matrix channel (`annotate_matrix`) | nothing | and the module is absent from the repository |
| 7 repository-only switches | nothing | the repository's own behaviour has zero protection |
| 6 serving-only behaviours | indirectly, through 153/82 | not separable per switch |

## 9. What this does not establish

It does not establish that the two cores are equivalent, that they should be merged in a
particular order, or that the repository would serve correctly if deployed. It establishes what is
loaded from where, what is exercised, and — the part that matters for planning — that the
reference outputs sit entirely on the serving side of the fork.

## 10. Recommended next action

Not released by this document: Wave 2 (interface compatibility) and Wave 3 (moving `core`) remain
blocked pending review. The finding that changes the plan is Finding 1 and §3: before any
equivalence claim can be made, the gate harness needs a way to run against a *chosen* core
directory rather than a hardcoded one. That is a two-line change in the harness, it does not touch
either core, and it is the prerequisite for measuring the repository at all.

That change should not be made under the name of investigation, so it is proposed here rather than
done.
---

## 11. Errata after review (2026-12-15)

Wave 1 was accepted conditionally, with three documentation defects and one narrowing. Corrections
below; the text above stands as what was claimed.

**E14 — the headline was stated too absolutely.** "The reference outputs protect one function of
the serving core and nothing else" is to be replaced by:

> In both reference gates examined, the default import configuration points at the serving core.
> There is no evidence that the repository core has ever been scored by the same reference gates
> under a confirmed identity of its own.

The call-site count (query_marker 3, `_load_marker_dbs` 2, `_crosswalk_path` 1 of 58 top-level
functions) is a statement about the harness's **direct** call sites. `query_marker` reaches other
functions internally; the count does not claim otherwise.

**E15 — the consequence is what is new, not the fact.** The gates binding to an absolute serving
path was probably already relied on by Wave 0's bind mount. What Wave 1 adds is the decision-level
statement: **if only the repository core is changed, both reference scores can stay exactly where
they are.** 143/153 and 59/82 are therefore not evidence that a migration of the repository core
succeeded. A test apparatus that cannot see the object it is meant to regress cannot carry that
object's acceptance.

**E16 — a hard error in one answer.** The machine inventory said "cwd is irrelevant to the gates
and decisive for the servers". The second half is wrong: each server prioritises the directory
containing its own `server.py` (`Path(__file__).parent`), so the *started file* decides, not the
working directory. Corrected in the JSON, with `verification: static; cwd sensitivity was not
tested at runtime`.

**E17 — evidence types must be distinguished.** Not every conclusion can be pinned to a source
line: an identity claim is pinned to a hash, a count to a scan, a coverage gap to a derivation.
`nine_questions` now carries `evidence_type` (`source_location` / `artifact_hash` /
`inventory_reference` / `derived_finding`) with per-item `evidence_refs` and a `verification`
field. A `scope_declaration` also records the five categories this round did **not** investigate
— filesystem writes, network egress, concurrency, cache/state lifecycle, runtime dynamic import —
because not investigated is not the same as absent.

### What the review released and what it refused

| item | verdict |
|---|---|
| Wave 1 investigation | PASS |
| machine-readable inventory | CONDITIONAL PASS (the three defects above) |
| gate parameterisation (let the gate choose the core directory) | preregistration approved, **implementation not approved** |
| repository-side reference baseline | option (a) chosen: score the repository core with the same 153/82 gates and record it as a fourth baseline, explicitly not as an equivalence proof |
| Wave 2 (interface compatibility) | NO-GO until the repository-side baseline exists |
| Wave 3 (moving core) | NO-GO |
