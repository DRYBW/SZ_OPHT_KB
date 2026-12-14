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