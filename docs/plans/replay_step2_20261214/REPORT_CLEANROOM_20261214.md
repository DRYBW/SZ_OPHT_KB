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

The core digest equals the frozen production core. The 19 files not installed are exactly the
reference outputs (13) and the pre-change backups (6); none of them is read by a gate.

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