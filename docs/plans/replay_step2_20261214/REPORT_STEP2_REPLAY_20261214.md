# Step 2 — Replaying the 2026-12-14 gate numbers off the live mirror

Date: 2026-12-14
Scope: reviewer's plan step 2 ("replay the four configurations in a clean environment, compare group
by group and cluster by cluster"). Nothing in the live mirror, the production router, the MCP server
or the 30 registered trees was modified.

## 1. What this proves and what it does not

Proven: the four numbers recorded on 2026-12-14 (P/A arms x optic-nerve v12 on/off) are reproducible
from a frozen input set alone, with the live `/mnt/D/EyeKB` tree physically absent, on a byte-identical
harness, at row level rather than aggregate level.

Not proven: that the gate itself is a good instrument, that the marker libraries are correct, or that
the result transfers to another machine image (glibc, numpy build). What is now true is narrower and
still new: *the numbers belong to a named artefact set, not to this machine's current state.*

## 2. Method

The replay runs the **unmodified** harness. Instead of rewriting the hardcoded `/mnt/D/EyeKB` literals
inside `gate_run.py`, `GATE153.py` and `GATE82.py`, a private mount namespace bind-mounts a shadow tree
over `/mnt/D/EyeKB` read-only:

```
sudo unshare -m bash ns_run.sh <shadow> <tag> <outdir>
    mount --bind "$SHADOW" /mnt/D/EyeKB
    mount -o remount,ro,bind /mnt/D/EyeKB
```

Because the mount is private to the process, the live tree is untouched and unreachable at that path.
No path literal was edited, so the harness bytes that ran are the frozen bytes.

Three variables are pinned because each one silently changes the answer:

| Variable | Pinned value | Why |
|---|---|---|
| interpreter | `/home/ubuntu/.conda/envs/pipeline_env/bin/python`, 3.10.20 | recorded in `FREEZE_MANIFEST_20261214.json -> environment.executable`; the interactive shell today is 3.14.4 |
| numpy | 2.2.6 | same record |
| switch state | `EYEKB_ACT_OPTIC` unset (ON) or `0` (OFF), every other `EYEKB_*` cleared | a leaked switch invalidated two arms on 2026-12-14 |

## 3. Isolation proof (captured from inside the namespace)

```
PROOF core_sha=1ac69fdbfff16af53f713425c8190b7f92d9f5033a3c2128f3f3e448815fb1e9
PROOF core_modules=eyekb_core.py kbgov_vocab.json.gz rewrite_cn.py softflags.py species_route.py
PROOF live_only_dir=ABSENT          # plans/optic_v12_ab_20261214 exists only in the live tree
PROOF literature_db=ABSENT          # kb/literature_db exists only in the live tree
PROOF markers=33
PROOF python=Python 3.10.20 exe=/home/ubuntu/.conda/envs/pipeline_env/bin/python
PROOF numpy=2.2.6
PROOF switches=                     # and EYEKB_ACT_OPTIC=0 for the OFF configuration
```

The core digest equals the frozen one, and two directories that exist only in the live mirror are
absent — the bind mount replaced the tree rather than shadowing part of it.

## 4. Result: four configurations, row-level identity

| config | 153 gate | 82 gate | 153 rows identical | 82 rows identical |
|---|---|---|---|---|
| ON / P | 143/153 | 59/82 | 153/153 | 82/82 |
| ON / A | 142/153 | 59/82 | 153/153 | 82/82 |
| OFF / P | 139/153 | 59/82 | 153/153 | 82/82 |
| OFF / A | 138/153 | 59/82 | 153/153 | 82/82 |

Comparison is per row, not per total: 153 groups keyed by (study, cell type, want, n) and 82 clusters
keyed by (probe set, cluster), comparing prediction, pass/fail flag and the top-3 ranking. Zero verdict
differences and zero ranking differences across all four configurations (940 rows).

The v12 delta reappears exactly where it was claimed: `HRA006282_optic_nerve` 26 -> 30 groups, no other
source moving (`D002_ocularsurface 48/47`, `HRA000728_tm_cb 17`, `HRCA 48` unchanged).

Determinism: the ON configuration was run twice; `g153_REPLAY_ON_P.json` and `g82_REPLAY_ON_P.json` were
byte-identical across runs (`d8f57fbafca49ffe`, `42eae6e2de122180`).

## 5. Negative control: the mount is doing the work

If the replay had silently read the live tree, the equality above would prove nothing. So the same
procedure was run with one file swapped: the repository's core (2026-10-29, git blob `f6e199257e068be5`)
in place of the frozen production core.

```
PROOF core_sha=f6e199257e068be5c3c65ad1ed959cf6592196aee6e8c754fb8c2d8ece48f3ce
  arm P 153 138/153   optic_nerve:25
  arm A 153 137/153   optic_nerve:25
```

The numbers move, which proves the harness reads the mounted tree. It also measures the fork on this
instrument: the repository core is **5 groups behind** the production core on the 153 gate (138 vs 143,
optic-nerve 25 vs 30) and **level** on the 82 gate (59/82).

## 6. Two gaps in the step-0 freeze, found by doing step 2

The freeze recorded on 2026-12-14 held 53 files and would **not** have replayed anything. Two
dependencies were missing and both are unconditional:

1. `mcp_server/{rewrite_cn,softflags,species_route}.py` and `mcp_server/kbgov_vocab.json.gz` — imported
   by `eyekb_core` at module level; without them the import fails.
2. `clients/ocularkb/rag/scripts/stage3_retrieve.py` — `eyekb_core` inserts that directory on
   `sys.path` and imports the kernel at line 51, before any function is defined. 28 KB, and it was
   nowhere in the archive.
3. `plans/refmap_plan_20261201/probe_cache/{cn,tm,as,ret}.tsv` — `GATE82`'s only input, read from a
   hardcoded path.
4. The four configurations' per-row outputs — needed as the comparison reference.

These were added by `freeze_replay_deps.py`; the combined manifest is
`out/FREEZE_MANIFEST_REPLAY_v2.json` (71 files, 0 missing, the earlier buckets re-verified rather than
re-copied). Lesson for the freeze discipline: a frozen set is only as good as a rehearsal of the thing
it is supposed to make possible. Hash-completeness of a hand-written file list is not completeness.

## 7. Reproduction

```
python3 freeze_replay_deps.py          # extend the archive, re-verify, write manifest v2
python3 build_shadow.py                # materialise + sha-verify the shadow (53 files, 56.7 MB)
sudo -n env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/home/ubuntu PYTHONHASHSEED=0 \
     unshare -m bash ns_run.sh /home/ubuntu/replay_20261214/shadow REPLAY_ON  /tmp/replay_step2/ON
sudo -n env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/home/ubuntu PYTHONHASHSEED=0 EYEKB_ACT_OPTIC=0 \
     unshare -m bash ns_run.sh /home/ubuntu/replay_20261214/shadow REPLAY_OFF /tmp/replay_step2/OFF
python3 compare_replay.py              # row-level comparison -> out/REPLAY_COMPARISON.json
```

## 8. Limitations

- Single machine image; interpreter and numpy are pinned from the record, glibc and CPU are not.
- `kb/literature_db` is deliberately absent from the shadow. No gate path reads it, and its absence
  inside the namespace is part of the proof; if a future gate needs it, the replay fails loudly rather
  than falling back.
- The archive lives outside the repository (the runtime core carries Chinese comments and translating
  it would destroy byte identity). The repository holds the scripts and manifests, not the bytes.
- Row-level identity is a statement about reproducibility, not about correctness. The 82-gate being
  identical in all four configurations is consistent with what was reported earlier: v12 does not move
  that gate.

## 9. Next step (not started)

Step 3 of the reviewer's plan: equivalent migration, one wave at a time, with these two gates as
referee. The negative control gives the first data point for that work — the repository core and the
production core differ by 5 groups on the 153 gate, so a bulk copy in either direction is not
equivalent and must be done wave by wave.
---

# ERRATA — appended 2026-12-14 after independent review

The body above is left byte-intact (sha256 `5f46f5f1b1b460fe…`, 7,541 bytes) and is corrected here
instead. Items E1–E7 are errors the reviewer found; E8–E10 record evidence obtained while checking
them, which changes two conclusions in the body. Where a claim below contradicts the body, the errata
governs.

## E1 (high) — "the live tree physically absent" is wrong

The live tree still exists on the underlying filesystem. A bind mount shadows it at the canonical path
inside a private namespace; two directories that exist only in the live tree are not visible there,
which is the correct evidence for path masking, not for physical absence. Corrected statement: *the
live project tree was masked at its canonical path inside a private mount namespace.*

The body's §8 claim that a future run needing `kb/literature_db` "fails loudly" is also unproven:
missing files can be caught, defaulted, skipped or silently fallen back. Not measured.

## E2 (high) — "from a frozen input set alone" is overstated

The replay used the frozen project files **plus an original Conda interpreter** and an unlisted set of
transitive packages, and ran with `HOME=/home/ubuntu`. Nothing in this run establishes that no other
read occurred. Corrected statement: *in the recorded single-machine environment, with the production
project path replaced by a read-only shadow built from frozen files, the four configurations reproduce
the reference outputs on every compared field.*

## E3 (high) — the same digest-confusion error, repeated

§5 called `f6e199257e068be5` a git blob. It is the **file sha256** prefix of the repository core. The
git blob SHA-1 of that file is `4d5b091855f34e38a15bbe986687a871a8309825` — a different digest over a
different object. This is the identical class of error the reviewer flagged in the previous round
(sha256 vs git blob) and it recurred in a report that criticises exactly that confusion. No number in
the negative control changes; the label was wrong.

## E4 (high) — "940 individual rows" overstates the sample

153 groups and 82 clusters are re-evaluated in 4 configurations, giving 940 *configuration-level
entries* over 235 unique business keys. It is not 940 independent observations and must not appear as a
sample size.

## E5 (high) — "the 82 gate identical in all four configurations" is false

Measured after the review (E8). Pass/fail is identical (0 verdict differences), but the ranking layer
is **not**: direct ON-vs-OFF comparison shows **1 ranking difference** in the 82 gate, in both arms.
The body's §8 sentence is withdrawn. Same correction for the 153 gate: "no other source moving" was a
statement about pass counts only — ON vs OFF changes **20 rankings** besides the 4 verdict flips.

## E6 (medium) — repeat-run byte determinism now covers all four configurations

The body reported two files. Measured afterwards: **all 8 output files** from the replay are
byte-identical to the eight reference files, not merely row-equal:

| config | 153 gate | 82 gate |
|---|---|---|
| ON / P | `d8f57fbafca4` | `42eae6e2de12` |
| ON / A | `ebc15c26d9ec` | `6e39403594c5` |
| OFF / P | `4013bff0b980` | `231e6500a6bf` |
| OFF / A | `670f9496eb2c` | `711e4ff823fb` |

(sha256 prefixes; replay file == reference file in every case, 8/8.) This is stronger than the row-level
claim and supersedes it, but it also means byte identity is a property of *this* input set — it says
nothing about inputs the gates do not cover.

## E7 (medium) — provenance of the 8 reference files is established, with a limit

The body did not show where `baseline_detail` came from, and the reviewer correctly noted they were
added in manifest v2 rather than the original 53. Measured: each archived copy is byte-identical to the
live file in `plans/optic_v12_ab_20261214/out/`, whose mtimes are `22:15:10`–`22:15:52`, i.e. before the
freeze (`22:35`) and before the guarded rerun (`22:36:43`). They are the outputs of the original A/B
runs, not files regenerated for this report. Limit: mtime plus byte identity is strong but not
tamper-proof; a notarised digest taken at measurement time is what would close it fully.

## E8 (document error) — "two gaps" lists four items, and the counts are wrong

§6 is retitled by this errata: **18 files were added in three classes**, not two gaps:

| class | files | role |
|---|---|---|
| runtime support modules and resources | 5 | imported at module level (`rewrite_cn`, `softflags`, `species_route`, `kbgov_vocab.json.gz`, `stage3_retrieve.py`) |
| probe cache | 5 | 4 TSV inputs read by GATE82 plus `rankings.json`, whose role is not established and which is **not** shown to be an execution input |
| per-row reference outputs | 8 | comparison reference only, read by no gate |

The body's phrase "both are unconditional" also over-reaches: only the module-level imports are
unconditional; the probe cache is unconditional for GATE82 but not for GATE153, and `rankings.json` is
unproven.

## E9 (medium) — "71 files, 0 missing" means what it says and no more

"0 missing" is relative to the file list that was written by hand. The first freeze in this same task was
53 files with full hashes and zero missing entries and could not replay anything. Completeness of a list
is not completeness of a dependency set.

## E10 (medium) — pinning is a control, not a demonstrated cause

The body says three variables are pinned "because each one silently changes the answer". Only the
switch leak is documented. No experiment shows that changing the Python or NumPy version changes these
numbers. Corrected statement: *runtime versions and switch state were controlled to match the recorded
execution conditions and to remove environment-dependent variation.* Whether the answer depends on them
is untested.

Related, and unresolved in the body: the archive is kept outside the repository because the runtime core
carries Chinese comments. That explains why the bytes must not be re-serialised; it does **not** follow
that the archive cannot live in the repository. The repository's language rule and its handling of
frozen binary artefacts are two governance questions and only the first one is covered by a written rule.

## What the errata changes about the conclusion

Nothing in the four numbers moves: 143/142/139/138 on the 153 gate, 59/82 on the 82 gate, all reproduced.
What moves is the strength of the claim: this is a **same-machine controlled replay (reviewer's L2)**, not
an independent clean-environment reproduction (L3/L4). The delivery-bundle acceptance — a fixed package
replayed by another executor with no access to this machine's tree, HOME or Conda environment — is the
next experiment, not a formality.
