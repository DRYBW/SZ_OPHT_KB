# Provenance chain for the numbers delivered before Wave 0 (2026-12-15)

The review of 2026-12-14 closed two of its three open items and left one: the reference
outputs had no traced source chain. Its instruction was explicit — either produce the
execution evidence, or declare the gap as a limitation and build a new migration-start
baseline that carries complete records, leaving the old baseline with its own identity.

This note reports the outcome of tracing. **Fifteen of nineteen delivered numbers now
resolve to a generating object identified by content hash, and reproduce byte-for-byte
today. Three resolve to an artefact but not to a generator. One does not resolve at all,
and that one is the measurement I had already flagged as P1.**

Nothing here is a corrected value. Every row either points at the artefact the number was
read from, or says which link is missing.

## 1. The question each row has to answer

A number is traceable when four questions have answers, and each answer is a hash or a
path rather than a recollection:

1. which output artefact holds the value, and at which field;
2. which script produced that artefact;
3. which inputs that script read;
4. whether a rerun today, from those bytes, gives the same value again.

`provenance_legacy.py` generates `out/SOURCE_TABLE_LEGACY.json`. No figure in the table is
typed by hand: the value is extracted from the artefact by a machine-applied rule, and the
comparison against the delivered value is done by the generator, not by me.

## 2. Outcome

| status | rows | meaning |
|---|---:|---|
| VERIFIED | 15 | generator identified by content, independent rerun matches |
| REPRODUCED_ONLY | 3 | value recomputes, but the historical generator is not pinned |
| UNRESOLVED | 1 | a generator is missing |
| artefact-vs-claim mismatch | 0 | every extracted value equals the delivered one |

Nineteen rows cover the 153-gate four configurations, the 82-gate, the per-source optic
count, the key-order claim, the six anchor-layer metrics, the move arithmetic, the two
residual-cell counts, and the two cross-cohort numbers.

The table is at `out/SOURCE_TABLE_LEGACY.json`, sha256 `41b8b9d90148…`, built at repo head
`9c12b64` with `Python 3.10.20`.

### 2.1 The table was made to fail before it was believed

A verification table that has never reported a failure is not evidence. `provenance_selftest.py`
runs the builder four times: once clean, then three times with one row deliberately corrupted
— a value the artefact does not support, a row pointed at the wrong artefact, and a row reading
a field that does not exist.

**The first version of the table failed that test.** For the rows computed by a bespoke rule
(the move arithmetic and the two residual-cell counts), the declared extraction rule was never
consulted: the branch that implemented the rule overwrote both the extraction error and the
verdict. Corrupting the declaration therefore produced a clean PASS. The fix is a sentinel —
a bespoke row must declare the name of the rule it actually implements, and a declaration that
does not match is an `EXTRACT_ERROR` rather than a pass.

Current result: clean run 0 mismatches, all three corruptions caught.

| run | mismatches | verdict |
|---|---:|---|
| clean | 0 | expected |
| value corrupted | 1 | caught |
| artefact swapped | 1 | caught |
| extraction rule corrupted | 1 | caught |

## 3. Four findings

### 3.1 The gate reference output reaches back to 2026-12-03, not to the replay

`g153_AB_ON_P.json` (12-14 22:15) is **byte-identical** to `panel_ops_20261203/out/g153_FINAL_P.json`
(12-03 10:39), sha256 `d8f57fbafca4…`. The same holds for the other three ON-arm artefacts.
The scripts that produced the 12-03 file have mtimes of 10:16–10:19, i.e. before the file;
their bytes are preserved in the frozen archive and hash-equal to the live copies.

So the delivered 143/153 is not a number that appeared during the replay. It is a number
produced on 12-03, re-verified on 12-03 at 14:20 and 21:27, and reproduced twice since
(12-14 22:15 and 12-15 under the identity gate).

### 3.2 The anchor-layer chain was ambiguous by timestamp, and git resolved it

The five anchor artefacts carry mtime 12-14 **20:47:31**. The script that produced them has
mtime **21:03** and the module it now imports (`pipeline/choroid_tree_engine/anchor_layer.py`)
**21:02**. Read only from the filesystem, the generator postdates its own output, and the
honest verdict would be REPRODUCED_ONLY at best.

Git settles it. `fc00a3f` (committed 20:48:08, thirty-seven seconds after the artefacts) is
the commit that delivered those measurements, and at that revision `s13_anchor_ab.py` is
self-contained: the anchor table lived inside the script and was only extracted into
`anchor_layer.py` at `4e6eece` (21:03). Running the `fc00a3f` blob reproduces all five
artefacts byte-for-byte.

This is why the row is VERIFIED and not REPRODUCED_ONLY — but the residual risk is recorded
in the row: a commit timestamp proves the file was *available* at 20:48, not that it was the
one executed at 20:47.

### 3.3 The key-order claim does not resolve, and must not be quoted

`out/VARIANTS_ORDER.json` exists and says what the earlier report said: reordering the
top-level keys moves the 153 gate from 143 to 142 and D002 from 48 to 47. **No script on
disk writes that file.** It was produced by something ad hoc and not saved.

Status UNRESOLVED. The claim may well be true, but nobody can now show which reordering was
applied, so the P1 defect stands without a reproducible demonstration. Until a script exists,
the number must not appear in any delivered text — including my own earlier report, which
quoted it.

### 3.4 Two residual-cell counts are now derivations, not recollections

* **21** myeloid cells still misjudged = flows with truth `myeloid (mixed)`, engine
  `macrophage`, and the layer moving them to T (13) or NK (8).
* **33** cells the engine cannot separate = the three conspecific confusable flows among the
  41 newly-broken cells: macrophage→myeloid mixed (15), T→NK (12), NK→T (6).

Both are computed from the move table, not read from prose. The move arithmetic itself
re-derives exactly: 647 moved, 570 fixed, 41 broken, 36 swapped, 570+41+36 = 647, net +529.

## 4. Limitations, stated rather than smoothed

1. **No signed run log exists for 2026-12-03.** The link from the artefact to its generator
   rests on filesystem mtime ordering plus byte-identical reproduction. A party who could
   rewrite mtimes could break that argument. This is weaker than a log written at run time,
   and it is the strongest link available twelve days later.
2. **The Wave 0 archive could not be extended.** It is read-only by construction
   (`dr-xr-x---`; 19 ledger objects, 397 files including the 375-file data snapshot). New
   evidence therefore lives in
   `/home/ubuntu/eyekb_prov_20261215/` with its own manifest and pre-image copies. The
   immutability is a feature, not an obstacle, but it means provenance is now split across
   two archives and both must be cited together.
3. **Three rows are not rerun in this round.** GSE165784 (83.1% / 78.13%), the pericyte gap
   (2.38% → 3.07%), and the `--prev` "DROPS: none" annotation. The first two have script and
   artefact on disk and are labelled REPRODUCED_ONLY; the third is a stdout annotation with
   no file, so it is reproducible only by rerunning with `--prev`.
4. **The 83.1% and 78.13% numbers are routinely confused in prose.** 83.1% is all-cells and
   includes a control membrane; 78.13% is the PDR-only myeloid fraction. The row records
   both, with the source file, so the confusion can be caught mechanically next time.

## 5. MIGRATION_BASELINE_v1

The second half of the instruction was to build a migration-start baseline with complete
records. It is in `MIGRATION_BASELINE_v1/`:

| part | contents |
|---|---|
| `MANIFEST.json` | 8 gate artefacts + 5 anchor artefacts + 18 inputs + 4 generators, each by sha256; interpreter, version, serving core hash, repo head; every `EYEKB_*` switch per configuration |
| `artefacts/` | the 13 reference artefacts themselves (512 KB), so the baseline is self-contained |
| `generators/` | `gate_run.py`, `GATE153.py`, `GATE82.py`, `run_gate_guarded.py`, and `s13_anchor_ab_at_fc00a3f.py` |
| `reproduce.py` | re-runs both chains and compares all 13 artefacts by hash; restores the archived copy if a rerun differs |

Measured today: **13/13 artefacts reproduced byte-for-byte**, 30 s wall clock.

The old baseline is untouched and keeps its identity: `REGRESSION_BASELINE_153.json`,
sha256 `c0ac6a2b9d5b…`, is recorded in the manifest as such. It is not superseded by this
baseline and this baseline does not correct it.

What `reproduce.py` does not do: it does not re-derive the evaluation inputs, and it does not
re-run the tree engine. Both chains are post-processes over stored artefacts. Reproducing
them shows the recorded numbers are stable against the recorded code and data. It says
nothing about whether the labels are correct, and nothing about accuracy.

## 6. What this closes and what it does not

Closed: the reference outputs now have a source chain — artefact, field, generator, inputs,
interpreter, switches — and a script that proves it on demand.

Still open, unchanged by this note: Wave 3 (moving `core`) is not released; the key-order
defect has no reproducibility script; the 2026-12-03 run has no contemporaneous log.

The next step is the one the review named: Wave 1, entry points and dependencies.
---

## 7. Errata after review (2026-12-15)

The review accepted the substance and refused four statements. Each correction is listed
with what it replaces, so the original text above stays readable as what was claimed.

**E1 — three rows were graded too high.** `LEGACY.G153.DROPS`, `LEGACY.GSE165784.MACRO` and
`LEGACY.PERICYTE_GAP` were `REPRODUCED_ONLY`. None of the three was rerun in this round, so
none had a reproduced value to stand on: a script that exists and could be run is not a rerun.
All three are now `UNRESOLVED` with the missing step named. Corrected tally:
**15 VERIFIED / 0 REPRODUCED_ONLY / 4 UNRESOLVED / 0 MISMATCH**.

**E2 — "0 mismatches" overstated the work.** Of 19 rows, 16 carry an executed comparison and
**3 carry none** (`artifact_matches_claim = null`). The accurate sentence is: *of the 16 rows
where a comparison was executed, none disagreed with the delivered value; 3 rows were not
compared at all.* The row for the key-order claim also extracted only the reordered total;
it now extracts all four numbers (`143, 142, 48, 47`) from two artefacts.

**E3 — the 21-cell row named the wrong source in prose.** The text said both residual counts
were "computed from the move table" while the row pointed at `ANCHOR_AB_G3_ATTRIBUTION.json`.
The count is now taken from `ANCHOR_AB_MOVES.tsv` (truth `myeloid (mixed)`, engine
`macrophage`, layer T or NK) **and cross-checked against the attribution JSON**; the row is
VERIFIED only if both agree, which is a two-level chain rather than one file's word.

**E4 — "33 cells the engine cannot separate" is withdrawn.** By construction those cells are
the ones the engine called *correctly* and the layer moved out, so the evidence contradicts
the sentence. The supportable statement is: **33 of the 41 newly-broken cells concentrate in
three transitions — macrophage→myeloid mixed 15, T→NK 12, NK→T 6 — i.e. 33/41 of the layer's
new errors.** Whether those classes are biologically inseparable needs different evidence.

**E5 — 426 is a net, not a flow.** Counted from the move table: 438 true-T cells left the NK
leaf (426 to T, 10 to lymphoid_unresolved, 2 to macrophage) and 12 true-T cells entered it
from T, so 210 + 12 = 222 and the net (648−222=426) equals the T-directed flow only by
arithmetic coincidence. Quoting 426 as a one-way flow without the 12 is withdrawn.

**E6 — a commit timestamp is not proof of existence.** "A commit timestamp proves the file was
available at 20:48" is wrong as stated: a commit object records content and a submitter-set
time. Within a review that sees no sign of timestamp tampering it is corroboration, not proof.

**E7 — the wrong residual risk was recorded for `fc00a3f`.** "A pre-commit copy could in
principle have been run" is not a risk: a pre-commit copy identical to the blob is the same
generating object. The risk that remains is that **a different working-tree version, which also
produces these five artefacts, was the one executed**.

**E8 — §6 was unqualified.** "Closed: the reference outputs now have a source chain" is
contradicted by this table. The scoped statement is: *the reference outputs have a chain that
identifies a generating object by content and reproduces the artefacts from it; the historical
execution attribution is inferred, not recorded.* What remains open is listed in §6 anyway.

**E9 — five generators, not four.** The manifest lists four gate-related scripts and one anchor
script; `reproduce.py` is a sixth file and now has its own hash in
`MIGRATION_BASELINE_v1/MANIFEST_ADDENDUM_1.json`.

**E10 — an empty switch list needed a definition.** It means *no EYEKB_\* variable is set at
all*, not *inherit the caller's*. `reproduce.py` now strips every inherited `EYEKB_*` before
applying an arm's switches, and the behaviour was tested in a deliberately polluted parent
shell (`EYEKB_ACT_OPTIC=0 EYEKB_ANCHOR_LAYER=1 EYEKB_STATE_GUARD=0`): the ON arm still gives
143/153 and all eight gate artefacts stay byte-identical.

**E11 — "self-contained" was overstated.** The **reference outputs** travel with the baseline.
The inputs do not: they are identified by path and full hash and recovered from the frozen
archive. An addendum also freezes the nine fold maps (13 MB) into
`/home/ubuntu/eyekb_prov_20261215/baseline_inputs/`. One input, `ref_MEM-v1_counts.h5ad`
(287 MB, sha256 `eee47d79…`), has **no frozen duplicate** — only a rebuild recipe (`s3_build_ref.py`
from GSE245561 and GSE294329) that is not guaranteed byte-identical. That gap is recorded as a
limitation rather than papered over.

**E12 — the replay checker could be made to pass by restoring a file.** Fixed: the gate chain
now runs into a fresh temporary directory and requires every output to be newer than the run
start; the anchor chain moves the five artefacts aside so the run has to create them; a
mismatch is copied to `failures/<utc>/` before the archived copy is restored, and the failure
verdict stands after the restore. `reproduce.py --selftest` exercises missing / differing /
identical output and passes all three.

**E13 — two evidence dimensions, not one.** `status` now answers only "does a rerun from the
recorded bytes reproduce the value" (`verification_scope = BYTE_IDENTICAL_REPLAY`).
`historical_execution` answers separately whether that run is known to be the one that produced
it: 15 rows `INFERRED`, 4 `UNKNOWN`, 0 `RECORDED`. The 2026-12-15 run record covers the
2026-12-15 run; it cannot be back-dated to the 2026-12-14 or 2026-12-03 executions.
