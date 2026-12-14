# Clean-room acceptance — replaying from a delivery bundle in a container with no access to this machine

Date: 2026-12-14
Follows: `REPORT_STEP2_REPLAY_20261214.md` (same-machine controlled replay, reviewer's L2) and the
review `astra_step2_review.md`, whose first-priority item was: *turn the frozen archive into a fixed
package that another executor can verify without this machine's tree, home directory or Conda
environment.*

Nothing on the live mirror, the production router, the MCP server or the 30 registered trees was
modified. The 49.8 MB bundle is the only artefact that leaves this machine's context.

## 1. What was built

| item | value |
|---|---|
| bundle | `EYEKB_REPLAY_BUNDLE_v1.tar.gz` |
| bundle sha256 | `302c932c00321fb17718c9d62ee949341ebfaf57dc008e659032492c042389db` |
| size / files | 49.8 MB / 71 files (52 `execution`, 19 `reference` or `historical`) |
| runtime image | `eyekb-replay:1`, id `6f9a3b651f1e`, from `python:3.10-slim` |
| packages | `numpy==2.2.6`, `pandas==2.3.3`, installed by pip at image build |
| network during the run | **none** (`docker run --network none`) |
| mounts | bundle (read-only), output directory (read-write), runner script (read-only). Nothing else |

The bundle carries a per-file `MANIFEST.json` with sha256 and a role, `SHA256SUMS` over every file, an
`ENVIRONMENT_SPEC.json` that separates *the environment that produced the numbers* from *the
environment that replays them*, and two tools: `install_shadow.py` (lays out the tree from the archive
and re-verifies every digest) and `verify.py` (structure, equality, comparator self-test).

Roles are load-bearing: `install_shadow.py` installs only `role=execution`. A bundle missing an
execution dependency therefore fails at install time instead of quietly reading something else.

## 2. The environment is not this machine

Captured inside the container before the tree was installed:

```
PROOF python=Python 3.10.22
PROOF versions python=3.10.22 numpy=2.2.6 pandas=2.3.3
PROOF conda=ABSENT
PROOF home_dirs=                 # /home exists and is empty
PROOF mnt_dirs=                  # /mnt exists and is empty
PROOF ubuntu_home=ABSENT
PROOF switches=                  # no EYEKB_* variables; OFF is set explicitly for that configuration
```

The interpreter patch level differs from the recorded producer environment (`3.10.22` here vs `3.10.20`
in `FREEZE_MANIFEST_20261214.json`), numpy and pandas are the pinned versions, and there is no Conda,
no user home, no host mount and no network. The tree is then installed from the bundle alone:

```
{"placed": 52, "skipped_non_execution": 19, "errors": [], "target": "/mnt/D/EyeKB"}
PROOF core_sha=1ac69fdbfff16af53f713425c8190b7f92d9f5033a3c2128f3f3e448815fb1e9
PROOF markers=33
```

The core digest equals the frozen production core. The 19 files not installed are, by role,
14 `reference` (8 per-row reference outputs, 5 earlier result files, 1 regression baseline) and
5 `historical` (pre-change core backups); none of them is read by a gate.

## 3. Result

```
config    structure   byte  153 diffs  82 diffs  pass
ON_P           True   True          0         0  True
ON_A           True   True          0         0  True
OFF_P          True   True          0         0  True
OFF_A          True   True          0         0  True
verdict: PASS
```

| config | GATE153 | GATE82 |
|---|---|---|
| ON / P | 143/153 | 59/82 |
| ON / A | 142/153 | 59/82 |
| OFF / P | 139/153 | 59/82 |
| OFF / A | 138/153 | 59/82 |

`byte` means the replay file is byte-identical to the bundled reference file. `structure` means, for
every one of the eight files: row count equals the declared total, no duplicate business keys, and the
declared total is recomputable from the rows (`sum(ok)`). That last check is the chain the project
discipline asks for — the headline number is recomputed from rows, not copied from a summary.

## 4. The comparator was tested against itself

A comparator that reports "no differences" is worthless until it has been shown to notice differences.
Seven deliberate corruptions of a copy of the replay, each of which must be caught:

```
drop_one_row=PASS  extra_row=PASS  duplicate_key=PASS  change_prediction=PASS
flip_verdict=PASS  swap_top3=PASS  two_way_flip_equal_total=PASS
```

The last one is the case that ordinary total-level checks miss: two rows swap verdicts in opposite
directions, the total is unchanged, and the comparator must still report two differences.

## 5. Cross-configuration comparison, which the reviewer correctly said was missing

Comparing each configuration against its own reference is not the same claim as comparing the
configurations to each other. Measured directly, ON vs OFF:

| comparison | verdict differences | ranking differences |
|---|---|---|
| GATE153, P arm | 4 | 20 |
| GATE153, A arm | 4 | 20 |
| GATE82, P arm | 0 | 1 |
| GATE82, A arm | 0 | 1 |

The four verdict changes are the two studies x {Microglia, Oligodendrocyte} that the v12 increment
flips. The 82 gate has **no** verdict change but **one** ranking change, which is why the earlier
sentence "the 82 gate is identical in all four configurations" was withdrawn in the step-2 errata.

## 6. What this establishes, and what it does not

Establishes: an executor with this bundle, a container runtime and no access to this machine can
reproduce all four readings, byte for byte, and can check its own comparison tool. The numbers are no
longer tied to this machine's tree, home directory or Conda environment.

Does not establish:

- **Independent executor.** The bundle was built and run by the same author on the same host kernel.
  The reviewer's L4 (a different person following the instructions) is still open; so is L5 (a
  different platform).
- **Completeness for other product paths.** The bundle covers the two gates and nothing else. The
  anchor layer, the MCP surface and the other registered trees are outside its scope.
- **Correctness.** Byte-identical output says the instrument is stable, not that it is right.
- **That the container's glibc is irrelevant.** It differs from the host's, and the outputs did not
  move — that is an observation, not a proof for every input.

## 7. Reproduce

```
python3 make_bundle.py            # build dist/EYEKB_REPLAY_BUNDLE_v1.tar.gz (+ SHA256SUMS, MANIFEST)
bash cleanroom_run.sh             # docker build + docker run --network none + verify
```

`cleanroom_run.sh` writes `cleanroom_out/RUN_LOG.txt` and `cleanroom_out/VERIFY.json`. A third party
can also consume the tarball alone: `RUN.md` inside it has the four commands and the expected numbers.

## 8. Next

With the bundle accepted, the reviewer's ordering allows the migration work to start: Wave 0
(function-level difference inventory between the repository core and the production core) and the wave
plan behind these gates as referee. What must not happen is the thing the reviewer vetoed twice — either
side overwriting the other.
---

# ERRATA — appended 2026-12-14 after the second independent review

The body above is left intact and is corrected here. Items F1–F7 are errors or overstatements the
reviewer found; F8–F10 are fixes made in response; F11 is a measurement the reviewer predicted and
that turned out heavier than predicted. Where this errata contradicts the body, the errata governs.

## F1 (hard error) — there were three mounts, not two

The body's opening says "bundle (read-only) and output directory", then §1 correctly lists a third:
`runner script (read-only)`. Both cannot stand. More importantly the runner was a **host file outside
the package**, which is an undeclared execution dependency and undermines the self-sufficiency claim.
Fixed, see F8.

## F2 (hard error) — "no host mount" is false

Same cause. Correct statement: *the declared mounts are the read-only package, a writable output
directory and (in the first run) a read-only runner script; the production working tree and the user
home directory are not mounted.* A complete record of the container's mounts is the right evidence; a
slogan is not.

## F3 (overstatement) — "no /home and no host tree" needs its scope stated

The probe output is real (`home_dirs=` empty, `mnt_dirs=` empty, `ubuntu_home=ABSENT`, `conda=ABSENT`)
but it only shows what that probe saw before installation. It does not exclude copies elsewhere in the
image, a `/root`, or an undeclared `sys.path` entry. Correct statement: *before the run, no production
working tree was found at the probed locations; the execution tree was then installed from the frozen
package into the container's own `/mnt/D/EyeKB`.*

## F4 (technical wording) — `sum(ok)` does not produce the total

The body says the declared total is "recomputable from the rows (`sum(ok)`)". Two different formulas:
`declared_total == len(rows)` and `declared_ok == sum(row["ok"])`. In the ON/P case `sum(ok)` is 143 and
`len(rows)` is 153. The report must state both checks separately.

## F5 (scope) — "71 files" is the archived count, not the file count of the tarball

71 is the number of frozen business files. The tarball additionally carries `MANIFEST.json`, `RUN.md`,
`SHA256SUMS`, `ENVIRONMENT_SPEC.json`, `ROLE_COUNTS.json` and three tools — **79 files in total**. The
body's "71 files" should always be read as "71 archived items". Role counts are now machine-generated
into `ROLE_COUNTS.json` at bundle time rather than maintained in prose:

```
execution 52   reference 14   historical 5
```

## F6 (scope) — role names describe the delivery, not observed access

`execution` means "installed into the replay tree". It does not mean "proven to be read by a gate", and
it certainly does not mean "proven to be a minimal dependency". Likewise, "not installed" is not the
same as "not readable": the whole package was mounted, so the reference files were visible to the same
container. Nothing here shows the gates did not read them; that needs phase separation (see F10).

Also withdrawn: the sentence claiming that a missing execution dependency "fails at install time". The
installer checks the files the manifest lists; a dependency that was never listed cannot be reported
missing by that check. Correct statement: *the installer installs the manifest's execution files and
verifies their digests; sufficiency of that set for this target is established by the replay result,
not by the installer.*

## F7 (determinism) — "8/8 byte identical" is a submitted record, not a verified fact

The reviewer did not receive the eight file pairs and did not run the comparison. What can be written
outside is: *the comparison tool reported that all eight replay outputs were byte-identical to the
bundled reference outputs.* The eight pairs with their full sha256 belong in the delivery record.

## F8 (fixed) — the runner now lives inside the package

`tools/run_inside.sh` is built into the bundle and is what the container executes; the third mount is
gone. The container now sees exactly two: the read-only package and the writable output directory.
Bundle sha256 changed to `4c73bafa08c0208ae9ecf91d976ada2f75ea1887f57acfe678bf0142610bbad8`.

## F9 (fixed) — the runtime is now a fixed artefact, not a mutable tag

The reviewer's point stands: `python:3.10-slim` is a moving tag and a short image id cannot be fetched by
anyone else. The built image is now exported:

| item | value |
|---|---|
| file | `dist/EYEKB_REPLAY_RUNTIME_v1.tar.gz` |
| size | 82 MB (gzip of `docker save`) |
| sha256 | `ff268711939887f244563844…` |
| image identity | `sha256:6f9a3b651f1e999a8276add89b617d819cbf5af5f9cb047743253d3749ce99fd` |

With this file a replay needs no network at image-build time either. What remains unproven is the
stronger claim: rebuilding the image from the base image offline, which would require vendoring the base
image and all transitive packages. The reviewer explicitly said that is not worth doing now.

## F10 (accepted, not yet done) — phase separation and fault injection

Two acceptance items the reviewer raised and that are **not** implemented yet, recorded here so they are
not lost:

- **Phase separation**: run the gates in a container that cannot see `reference` or `historical` at all,
  then verify in a second phase. Today the package is a single mount, so "not installed" is not
  "not readable".
- **Harness fault injection** (his H1–H7): missing execution file, tampered file with a stale digest,
  non-zero gate exit with stale successful output, OFF wired to the ON path, replay path pointed at the
  reference, missing configuration or output, comparator failure that the runner swallows. Plus **H8**,
  the phase separation above.

These are preconditions for using this harness to approve behaviour-changing migrations, not for
starting read-only analysis.

## F11 (new measurement) — the P/A axis is not behaviourally identical, and totals hide it

The reviewer inferred from the group counts (cn +1, ret −1 at equal 59/82) that at least two row-level
verdicts differ between the P and A arms. Measured on the replayed outputs, it is heavier:

| comparison | verdict changes | ranking-only | changed keys |
|---|---|---|---|
| GATE153, ON, P vs A | 2 | 36 | 37 |
| GATE153, OFF, P vs A | 2 | 39 | 40 |
| GATE82, ON, P vs A | **5** | 24 | 26 |
| GATE82, OFF, P vs A | **5** | 24 | 26 |
| GATE153, P, ON vs OFF | 4 | 16 | 20 |
| GATE153, A, ON vs OFF | 4 | 16 | 20 |
| GATE82, P, ON vs OFF | 0 | 1 | 1 |
| GATE82, A, ON vs OFF | 0 | 1 | 1 |

Two of the five GATE82 verdict flips cancel exactly — `cn/17` fails under P and passes under A,
`ret/5` passes under P and fails under A — which is precisely the offsetting pair the reviewer predicted
from the group counts. All five flips put **`Mac_DAM_LAM` at rank 1**, so the state-guard arm is not a
harmless variant: it systematically promotes one label. Any migration that changes this path must be
judged on the P/A axis too, not just on ON/OFF.

Full per-key differences: `out/CROSS_CONFIG_DIFFS.json` (8 comparisons, every key, both predictions and
both rankings).

## What still stands

The four readings reproduce byte-for-byte in a container with no access to this machine's tree, home or
Conda, and the comparator detects seven kinds of corruption. What the reviewer downgraded is the
**strength of the delivery claim** — L3 is partial, not complete, and the environment-build phase was
online. The numbers did not move; the packaging claim did.


---

# ADDENDUM 2 — appended 2026-12-14, closing the three conditions of the L3-partial verdict

The body and the first errata are left byte-for-byte intact. This addendum reports the work done in
response to the reviewer's three named gaps: **(i)** the build stage was online, **(ii)** the runner
was an external host file, **(iii)** the phase separation he asked for as H8 did not exist yet.
Where anything above disagrees with this section, this section governs.

## G1 (closed) — the runtime is built with no network

A first version of the runtime came from `RUN pip install ...` inside `docker build`, which needs the
network at build time. The reviewer's objection is correct and is now removed rather than argued with.

| item | value |
|---|---|
| wheel set | 6 wheels: `numpy 2.2.6`, `pandas 2.3.3`, `python-dateutil 3.0.0`, `pytz 2026.6`, `six 1.17.0`, `tzdata 2026.6` |
| wheel digests | `WHEELS_SHA256.txt`, one line per wheel |
| base image | `python:3.10-slim@sha256:6ff506466f8b1e98…` — pinned by digest, not by tag |
| build command | `docker build --no-cache --network none -f Dockerfile.offline -t eyekb-replay:1-offline .` |
| installed by | `pip install --no-index --no-cache-dir --find-links=/wheels numpy==2.2.6 pandas==2.3.3` |
| resulting image | `sha256:ffa610c60bc0ac2a7d712e3e8d0fd4f8fa0bd881b998a4e7e7fb153ee0b85ced` |
| interpreter in it | `3.10.22`, `numpy 2.2.6`, `pandas 2.3.3` |
| image tarball | `dist/EYEKB_REPLAY_RUNTIME_offline_v1.tar.gz`, sha256 `236689a36ddac80c76a1b6bd392763e4b0b39dec640a2c99ad8efcefe5917bd6`, 116 MB |

`--no-cache` matters: with a warm layer cache a successful offline build proves nothing about the
recipe. Both build phases ran with `--network none`, so the only files pip could see were the six
wheels in the build context.

What this does and does not settle. It settles that **the recipe is offline-complete**: give an
executor the wheel set and a local copy of the base image, and the runtime builds with the network
interface removed. It does not settle that the wheels are the *only* wheels that would have worked,
and it does not settle provenance: the wheel set was captured once with network access, and its
integrity is pinned by digest rather than by any claim about where it came from. The image tarball is
self-sufficient on its own terms, because `docker save` carries every layer including the base.

## G2 (closed) — the gates never share a filesystem with the answers (H8)

The delivery is now two packages built from one freeze:

| package | contains | used by |
|---|---|---|
| `EYEKB_REPLAY_EXEC_v1` | 52 `execution` files | phase 1 — the container that runs the gates |
| `EYEKB_REPLAY_BUNDLE_v1` | all 71 archived files | phase 2 — a fresh container that runs no gate |

The exec package withholds 19 items (`runtime_core` 5, `results` 5, `baseline_detail` 8,
`evaluation_harness` 1) and records both the counts and the sha256 of the full bundle's manifest, so
the two packages are provably two views of one freeze rather than two independent freezes.

Phase 1 runs `--network none` with only the exec package mounted read-only and the output directory
writable. Inside that container, before and after the tree is laid down:

```
PROOF reference_files_before=0
PROOF reference_files_after=0        # find / -xdev -name 'g153_AB_*' -o -name 'g82_AB_*'
PROOF conda=ABSENT
PROOF ubuntu_home=ABSENT
PROOF install={placed: 52, skipped_non_execution: 0, errors: []}
PROOF core_sha=1ac69fdbfff16af53f713425c8190b7f92d9f5033a3c2128f3f3e448815fb1e9
```

So a gate that tried to read its own answer file would find nothing to read — not "an uninstalled
file that is nonetheless present", which was exactly the hole the reviewer named.

Phase 2 runs in a **separate** container, also `--network none`, executes no gate, sees the exec
package's output read-only, and writes only its verdict.

Result of the two-phase run with the offline-built image and the final packages:

```
config    structure   byte  153 diffs  82 diffs  pass
ON_P           True   True          0         0  True
ON_A           True   True          0         0  True
OFF_P          True   True          0         0  True
OFF_A          True   True          0         0  True
verdict: PASS
```

## G3 (partly closed) — fault injection, H1 to H7

`fault_injection.py` injects one fault per case and asserts on the **exit status of the entry point a
supervisor would call**. A harness that is only ever tested on the happy path is not evidence.

| case | fault | caught by | exit |
|---|---|---|---|
| H1 | an execution file removed from the package | `install_shadow.py` digest/lookup | 1 |
| H2 | a file modified, stale digest left in `MANIFEST.json` | `install_shadow.py` digest compare | 1 |
| H3 | gate exits non-zero but a stale successful output is already present | phase-1 runner (`set -euo pipefail`) | 1 |
| H4 | OFF arm silently ran the ON path | `verify.py` byte + row compare on OFF | 1 |
| H5 | a gate tries to read a reference file | file absent from the exec package | 5 |
| H6 | one configuration output missing | `verify.py` file lookup | 1 |
| H7 | comparator finds a difference | real `run_phase2.sh` propagates and prints `verdict: FAIL` | 1 |

H3 is worth stating precisely, because it is the case a naive supervisor misses: the stale outputs
**were** present before the gate ran, so a check that only asks "did output files appear?" would have
passed. Only the exit status saves it.

H7 was first written wrong. The first version drove a hand-written wrapper without `set -e` and
therefore reported MISSED — the artificial wrapper swallowed the failure, which says nothing about
the shipped runner. It was rebuilt to drive `tools/run_phase2.sh`, the entry point a supervisor
actually calls, and now passes. Recorded because testing a stand-in instead of the shipped thing is
the same class of error this project has already been corrected for.

Not covered by H1–H7, and not claimed: host clock, locale, filesystem ordering, out-of-disk, a gate
that writes outside its `--outdir`, and concurrency between two runs sharing one output directory.

## G4 — the offline-built image produces the same bytes as the network-built one

Ten output files from the two-phase run were compared with the files produced earlier by the
network-built image: `diff -r` reports no differences, and all ten sha256 values are equal. The
image build path is therefore not a hidden input to the readings — which is the claim that matters,
because the reviewer's objection was that the build stage could have smuggled something in.

## G5 — digests superseded by this addendum

The body and errata 1 quote earlier artefacts. The delivery as it now stands:

| artefact | sha256 |
|---|---|
| `EYEKB_REPLAY_BUNDLE_v1.tar.gz` | `46ad6d6a986bf8f58755a1a2f89f2988dab0f5050072bf4733e742dbf1ed0dbb` |
| `EYEKB_REPLAY_EXEC_v1.tar.gz` | `99b192d5aeda2b11c9cae467028c13d88380ab7b3338d9b11a8eb8543c48a5c3` |
| `EYEKB_REPLAY_RUNTIME_offline_v1.tar.gz` | `236689a36ddac80c76a1b6bd392763e4b0b39dec640a2c99ad8efcefe5917bd6` |
| runtime image id | `sha256:ffa610c60bc0ac2a7d712e3e8d0fd4f8fa0bd881b998a4e7e7fb153ee0b85ced` |

Superseded: bundle `302c932c…`, bundle `4c73bafa…`, runtime `ff268711939887f2…`, image
`6f9a3b651f1e…`. Those numbers are historical, not current.

## What this addendum does not change

- **L4 is still open.** The bundle is built and executed by the same author on the same host kernel.
- **Scope is still two gates.** The anchor layer, the MCP surface and the 30 registered trees are
  outside it.
- **Correctness is still not established.** Byte-identical output says the instrument is stable.
- **The P/A axis still moves behaviour** (errata F11): 5 verdict flips and 24 ranking changes on
  GATE82 between the P and A arms, with `Mac_DAM_LAM` promoted to rank 1 in all five. Nothing in this
  addendum touches that, and any migration judge must still read both axes.

## Reproduce this addendum

```sh
python3 make_bundle.py            # full package (phase 2)
python3 make_exec_bundle.py       # execution-only package (phase 1)
docker build --no-cache --network none -f Dockerfile.offline -t eyekb-replay:1-offline .
bash phase_separation_run.sh --out "$PWD/phases_out_v3"
python3 fault_injection.py        # H1..H7, exit 0 only if all are caught
```


---

# ADDENDUM 3 — appended 2026-12-14, correcting a mathematical error in errata F11 and three over-claims

Everything above stays byte-for-byte intact. This section is the correction. **Where F11 and this
section disagree, this section governs, and F11's P/A numbers must not be quoted.**

## H1 (hard error, supersedes F11) — the P/A table was counting prediction changes as verdict flips

The reviewer's objection is arithmetic, not taste: with equal totals (59/82) and identical key sets,
let `x` be fail→pass and `y` be pass→fail. Then `x − y = 0`, so `x = y` and the number of flips is
`x + y = 2x`, which is even. **An odd number of binary verdict flips cannot coexist with equal
totals.** F11 reported five. Five is odd. F11 was wrong.

The cause: `cross_config_diffs.py` classified any prediction difference as a "verdict" event, so keys
whose label changed while the pass/fail flag did not were counted as flips. Recomputed from the raw
row files by `recount_axes.py`, with each column defined once and made disjoint:

| comparison | ok a→b | net | verdict flips (fail→pass / pass→fail) | keys with a label change | keys with a ranking change | keys changed at all |
|---|---|---|---:|---|---:|---:|---:|
| GATE153 ON/P vs OFF/P | 143→139 | −4 | **4** (0 / 4) | 4 | 20 | 20 |
| GATE153 ON/A vs OFF/A | 142→138 | −4 | **4** (0 / 4) | 4 | 20 | 20 |
| GATE153 P: ON vs OFF | — | — | same as row 1 | | | |
| GATE82 ON/P vs OFF/P | 59→59 | 0 | **0** | 0 | 1 | 1 |
| GATE82 ON/A vs OFF/A | 59→59 | 0 | **0** | 0 | 1 | 1 |
| GATE153 ON/P vs ON/A | 143→142 | −1 | **1** (0 / 1) | 2 | 37 | 37 |
| GATE153 OFF/P vs OFF/A | 139→138 | −1 | **1** (0 / 1) | 2 | 40 | 40 |
| GATE82 ON/P vs ON/A | 59→59 | 0 | **2** (1 / 1) | 5 | 26 | 26 |
| GATE82 OFF/P vs OFF/A | 59→59 | 0 | **2** (1 / 1) | 5 | 26 | 26 |

The parity identity `(flips − |net|) mod 2 == 0` is now asserted inside the script and holds on all
eight axes: 4−4, 4−4, 0−0, 0−0, 1−1, 1−1, 2−0, 2−0.

What survives from F11, restated correctly:

- On **GATE82 P vs A**, five business keys change label, and **all five end with `Mac_DAM_LAM` as
  top-1** in the A arm. Only **two** of the five are verdict flips, and they are exactly the
  offsetting pair the reviewer predicted: `cn/17` Microglia→Mac_DAM_LAM fails under P and passes
  under A; `ret/5` MG→Mac_DAM_LAM passes under P and fails under A. The other three
  (`cn/8` APC_MHCII_high, `cn/19` Mac_Tissue, `cn/24` Fibroblast) change label without changing their
  flag.
- On **GATE153 P vs A**, two keys change label, both to `Mac_DAM_LAM`: `chen_sclera/Immune Cells`
  (APC_MHCII_high, flag unchanged) and `shi_GSE157474/Fibroblasts` (Fibroblast, pass→fail). One flip,
  net −1.
- The conclusion that the state-guard arm is not a harmless variant holds and is if anything sharper:
  every single label change on both gates moves toward one label.

Withdrawn by this section: the words "5 verdict changes" for GATE82, "2 verdict changes" for GATE153,
the `ranking-only` column (it counted all ranking events, including keys already counted as flips),
and the derived claim "changed keys = flips + ranking-only", which was true of no row.

## H2 (hard error) — `find / -xdev` is not a whole-filesystem count

Addendum 2 G2 says the search for answer files covered the filesystem. `-xdev` stops at filesystem
boundaries by design, so the correct statement is narrower:

> Inside the phase-1 container, no file named `g153_AB_*` or `g82_AB_*` was found **on the root
> filesystem**, before or after the tree was laid down. Other mounted filesystems were excluded by
> `-xdev` and were not searched.

The bound is worth keeping rather than removing, because a search that descends into `/proc` and
`/sys` is neither fast nor meaningful; but the sentence around it has to say what was searched.
Unsearched by construction: any volume mounted inside the container, and anything the image carries
under a path outside the root filesystem's view.

## H3 (over-claim) — `--network none` constrains `RUN`, not the whole build system

Addendum 2 G1 says the runtime "is built with no network". What the evidence supports is:

> The pip installation step of the image build ran with the `RUN` network disabled and with
> `--no-index`, so no package could be fetched during that step.

Not supported: that the whole build system made no external request. Resolving `FROM`, fetching a
missing base layer, or a Dockerfile frontend would all happen outside the `RUN` network namespace.
The base image was already present locally, but "already present" is a local-state observation, not a
network guarantee.

## H4 (over-claim) — a saved image does not re-create the `FROM` reference

Addendum 2 G1 says the image tarball is "self-sufficient on its own terms, because `docker save`
carries every layer including the base". Loading that tarball does give a runnable image, but it does
not necessarily create a *base image object* that `FROM python:3.10-slim@sha256:…` can resolve on the
loading machine. Correct:

> The saved image tarball can be loaded and run without network. Rebuilding the image from
> `Dockerfile.offline` additionally requires a local copy of the pinned base image.

The reviewer does not require base-image vendoring for L3, and this report does not claim it.

## H5 — what the reviewer's other findings change in the delivery

Recorded here so they are not lost; none of them is closed by this addendum:

- **H1–H7 are not uniformly driven through the shipped entry point.** H1, H2, H3 and H5 in
  `fault_injection.py` drive `install_shadow.py` or a purpose-written script rather than
  `run_phase1.sh`. A fault that the real runner would swallow but my stand-in would not (or the
  reverse) is therefore untested. Rebuild: every case must enter through `run_phase1.sh` or
  `run_phase2.sh`.
- **The original H5 was replaced, not answered.** The reviewer's H5 is "the replay path is pointed at
  the reference". What was tested is "the reference is absent from the execution package". Those are
  different claims: the first is a fault that must fail, the second is a property of the package.
  Both are worth having; only the second has evidence.
- **The final verifier does not compare P against A.** `verify.py` computes ON-vs-OFF only, so the
  axis on which this report's most interesting finding lives is absent from the machine-checked
  verdict. That is why the F11 error survived to a third review.
- **Totals are recomputed inside `verify.py`, but not by an independent program.** The chain
  "declared total = rows = sum(ok)" is executed by the same code that judges the replay. An
  independent recomputation has not been submitted.

## Reproduce this correction

```sh
python3 recount_axes.py     # all eight axes, disjoint event counts, parity assertion
```


---

# ADDENDUM 4 — appended 2026-12-14, priorities 2 and 3 of the third review

Priorities 1 (recount F11) and 2–3 (restore the original H5, close the two fake-PASS accidents, fix
the delivery boundary) are implemented below. The reference-provenance chain, priority 4, is **not**
closed and is not claimed.

## I1 — a run cannot inherit a previous run's success (M2)

The reviewer named two accidents that manufacture a perfect fake PASS:

1. comparing a reference with itself;
2. reusing an old successful result when this run produced none.

Accident 2 was real in this harness: `run_phase1.sh` wrote into `/out` without clearing it, so a gate
that exited 0 having written nothing would leave the previous run's files in place and the verifier
would pass them. Fixed in the runner, not in the verifier:

- `/out/ON` and `/out/OFF` are removed before the gates run;
- a start stamp is taken;
- after the run, `stale` counts output files older than the stamp and must be 0;
- the per-configuration file count must be exactly 5.

Phase-1 log of the accepted run:

```
PROOF phase1_outputs_on=5 off=5 stale=0
PROOF phase1_result=ran_without_reading_any_reference_file_and_all_outputs_are_new
```

Both halves are tested: `M2_gate_exits_0_wrote_nothing` (runner exits 2 on the count check) and
`M2b_stale_not_cleared` (the clearing step is disabled too; the runner exits 7 on
`stale_output_survived_this_run`). The second case is the one that matters — with the clearing step
removed, only the freshness check stands between a silent no-op and a PASS.

## I2 — every fault now enters through the shipped runner

Version 1 of the fault harness drove `install_shadow.py` or purpose-written scripts for H1, H2, H3
and H5, so a fault that the real runner would swallow could go untested — the reviewer's objection.
Version 2 enters through `tools/run_phase1.sh` or `tools/run_phase2.sh` in every case. Where a fault
cannot be expressed from outside, the case runs a **copy of the shipped runner with exactly one
injected line**, and the injected line is recorded in the result file next to the case that used it.

| case | fault | entry point | exit |
|---|---|---|---|
| H1 | execution file removed | shipped `run_phase1.sh` | 1 |
| H2 | file modified, stale digest kept | shipped `run_phase1.sh` | 1 |
| M2 | gate exits 0 having written nothing | shipped runner, gate line replaced by `true` | 2 |
| M2b | same, and outputs not cleared | shipped runner, two injected lines | 7 |
| H3 | gate fails after install, stale success on disk | shipped runner + one injected corruption | 1 |
| H4 | OFF arm wired to the ON path | shipped runner (env var dropped) then `run_phase2.sh` | 1 at phase 2 |
| H5 | replay path pointed at the reference | shipped runner, gate line replaced by `cp` of the answer | 1 |
| H5b | reference written in place | read-only mount | 1 |
| H6 | one configuration output missing | shipped `run_phase2.sh` | 1 |
| H7 | verifier finds a difference | shipped `run_phase2.sh` | 1, `verdict: FAIL` printed |

**The original H5 is now answered rather than replaced.** H5 as the reviewer defined it — the replay
path is pointed at the reference — is the case that replaces the gate invocation with a copy of the
answer file. It fails, because the answer file is not in the execution package. H5b adds the
complement: even with the full package mounted, the reference directory is read-only, so a gate
cannot rewrite its own answer. What version 1 actually tested (the reference is absent from the
package) is a property of the package, not a fault; it is still printed by the runner as
`PROOF reference_files_before=0` / `reference_files_after_install=0`.

## I3 — the P/A axis is now machine-checked, so the F11 error cannot repeat silently

`verify.py` used to compare ON against OFF only. The axis on which the report's worst error lived was
therefore never checked by the program that prints PASS. It now computes all eight axes — both arms
for ON-vs-OFF, both optic states for P-vs-A — with disjoint event counts and an arithmetic assertion:

```
g153_P_ON_vs_OFF   ok 143->139 net -4 flips  4 (0/4) label  4 rank 20 parity=True
g153_A_ON_vs_OFF   ok 142->138 net -4 flips  4 (0/4) label  4 rank 20 parity=True
g153_ON_P_vs_A     ok 143->142 net -1 flips  1 (0/1) label  2 rank 37 parity=True
g153_OFF_P_vs_A    ok 139->138 net -1 flips  1 (0/1) label  2 rank 40 parity=True
g82_P_ON_vs_OFF    ok  59-> 59 net +0 flips  0 (0/0) label  0 rank  1 parity=True
g82_A_ON_vs_OFF    ok  59-> 59 net +0 flips  0 (0/0) label  0 rank  1 parity=True
g82_ON_P_vs_A      ok  59-> 59 net +0 flips  2 (1/1) label  5 rank 26 parity=True
g82_OFF_P_vs_A     ok  59-> 59 net +0 flips  2 (1/1) label  5 rank 26 parity=True
```

`parity=True` is `(flips − |net|) mod 2 == 0`. A table like F11's — five flips at net 0 — now fails
the verifier instead of passing into a report.

## I4 — the headline totals are recomputed by a second program

`tools/recount_totals.py` is a separate file that imports nothing from `verify.py`; it reads the
sixteen row files (four configurations × two gates × reference and replay), counts rows, counts `ok`,
checks key uniqueness, and compares against the declared totals. Phase 2 runs it **before** the
verifier and fails the phase if it fails:

```
PROOF phase2_recount=files checked 16  failures none
```

This is independence of *code*, not of *author*: both programs are mine. It removes the failure mode
where the number and its judge are the same computation, and it does not remove the need for a third
party (L4).

## I5 — the `find` probe now states its own scope

The runner prints `PROOF reference_scope=root_filesystem_only_xdev_excludes_other_mounts` next to the
counts, so the bound travels with the number instead of living only in prose that can drift.

## I6 — digests of the accepted delivery

| artefact | sha256 |
|---|---|
| `EYEKB_REPLAY_BUNDLE_v1.tar.gz` | `805bcf168ac3e8ae4cc3f0654a45c25d649b4544bc72437f7a6a4476185d6c3f` |
| `EYEKB_REPLAY_EXEC_v1.tar.gz` | `3a42157a9c922611c0c77d1a1d4965632647deee07f76e8ce5b4aa9638142eca` |
| `EYEKB_REPLAY_RUNTIME_offline_v1.tar.gz` | `236689a36ddac80c76a1b6bd392763e4b0b39dec640a2c99ad8efcefe5917bd6` |
| runtime image id | `sha256:ffa610c60bc0ac2a7d712e3e8d0fd4f8fa0bd881b998a4e7e7fb153ee0b85ced` |
| runtime image id (builder output, unchanged by packaging) | as above |

## I7 — still open after this addendum

- **Reference provenance chain** (priority 4): the eight reference files still have no execution-side
  provenance beyond their digests and their mtimes relative to the freeze. Not closed.
- **L4 independent executor**, **L5 cross-platform**: unchanged.
- **Fault coverage** is H1–H7 plus M2/M2b/H5b. Not covered: host clock, locale, filesystem ordering,
  disk full, a gate writing outside `--outdir`, two concurrent runs sharing one output directory.
- **The runner copies used in M2, M2b, H3, H4 and H5 are edited runners.** They prove the *check*
  works; they do not prove the unedited runner is immune to the same faults, because the unedited
  runner is what those injections modify.
- **Wave 3 remains not permitted.** The reviewer's remaining precondition is a controlled-change
  criterion, not more packaging.

## Reproduce

```sh
python3 make_bundle.py && python3 make_exec_bundle.py
bash phase_separation_run.sh --out "$PWD/phases_out_v5"
python3 fault_injection.py        # 10 cases, exit 0 only if all are caught
python3 recount_axes.py           # independent recount of all eight axes
```
