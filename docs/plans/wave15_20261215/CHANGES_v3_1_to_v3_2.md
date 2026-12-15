# Changes: preregistration v3.1 → v3.2

Against `astra_prereg_v3_review.md` R07–R11. **No arm, repetition or run changed: 16 still.**

astra reviewed **v3**, and the same five blocks were independently found by the second reviewer
against v3 as C1, C3, C2, (—), C6. Two channels converging on the same defect list is why these are
treated as real rather than stylistic. Coverage:

| astra | same as | state in v3.2 |
|---|---|---|
| R07 batch classification | C1 | **already fixed in v3.1** §9.4 (two stages; `INCOMPLETE` is a state that issues no class) |
| R08 P1/P2 semantics | C3 | **already fixed in v3.1** §6 (boundary wording, pre-run baseline, atexit order, termination table) |
| R09 canonical payload closure | C2 | **fixed in v3.1**; **one addition in v3.2** — excluded/unknown precedence |
| R10 protected scope + detector mapping | — | **new in v3.2** |
| R11 textual/storage consistency | C6 | **already fixed in v3.1** |

## R10.1 — protected scope is a finite inventory, not "whatever gets imported"

v3.1 said the protected set was "every module that resolves under either `mcp_server` directory" and
that the freeze records expected path prefixes. astra's objection is correct: without running the
gate, freeze cannot know which modules a run will import, so the statement smuggled a post-run fact
into a pre-run freeze.

v3.2 replaces it with the finite inventory of **every Python file that exists** under both
directories at freeze time — 10 serving, 11 repository, 21 total, SHA-256 each, with the three
sides enumerated in the text. Freeze does not need to know which will be imported; it freezes all
files that *could* be. Runtime rules for whatever actually appears are tabulated: frozen+match →
normal; frozen+mismatch → F01; under `mcp_server` but absent from the inventory → F01; identity
unobtainable → F05; outside both directories but carrying a protected name → F04 (shadowing).

## R10.2 — F01 can now catch an in-place edit of a sibling

v3.1's detector was "pre/post SHA-256 of the four originals and both cores; scan vs allowlist". That
cannot see a same-side sibling whose path and name are unchanged and whose content changed — the
allowlist is a directory-prefix rule.

v3.2 hashes **every inventory file again at P1 and P2** and compares against the frozen hash. An
in-place edit is caught by the hash. An un-frozen file appearing under either directory is also F01.

## R10.3 — F03 requires the named entry, not just the right directory

v3.1 checked `realpath(kb.__file__)` against the arm's declared root, which would admit any other
file in the same directory. v3.2 requires `realpath` to **equal the frozen absolute path of that
side's `eyekb_core.py`** and its SHA-256 to equal the frozen hash.

## R09 addition — excluded beats unknown

v3.1 stated both that excluded keys (`topn`, `twin`) are dropped and that any key outside the schema
is F10, without fixing which wins. The canonicaliser implementation made the ambiguity visible.
v3.2 states the precedence explicitly: a named-excluded key is dropped; a key in neither set is F10;
"excluded" and "unknown" are different sets.

## Also settled by astra

- **§14.5: P1/P2 retained, `sys.meta_path` recorder not adopted** — same conclusion as the second
  reviewer. The recorder may only run as a separately identified diagnostic and may not change the
  16 qualifying runs' classification.
- **§14.3: read-only verification of scoring input remains permitted** — keys, types, uniqueness,
  multiplicities; no gate call, no scoring call, no prediction.

## Nothing else moved

Four arms, annex A text, `ON_P` scope, conservative result classes, 16 runs, the two-stage
classification, the canonical schemas, and the artefact layout are unchanged from v3.1.