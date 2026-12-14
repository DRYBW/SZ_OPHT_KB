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
