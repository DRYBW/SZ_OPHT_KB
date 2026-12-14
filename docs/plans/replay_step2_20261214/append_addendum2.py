#!/usr/bin/env python3
"""Append the second addendum to the clean-room report without touching any existing byte."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "REPORT_CLEANROOM_20261214.md")
PRE_SHA = "6c5bf08fc62471362b486e7a5ea32c3be4afa0efa3e94fff38021b96546efe94"
PRE_LEN = 14446

TEXT = """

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
"""

with open(P, "rb") as f:
    pre = f.read()
assert hashlib.sha256(pre).hexdigest() == PRE_SHA, "report changed since the pre-append digest"
assert len(pre) == PRE_LEN, "unexpected pre-append length"
with open(P, "ab") as f:
    f.write(TEXT.encode())
with open(P, "rb") as f:
    post = f.read()
assert hashlib.sha256(post[:PRE_LEN]).hexdigest() == PRE_SHA, "prefix no longer byte-identical"
print("prefix sha256 unchanged:", PRE_SHA)
print("appended bytes:", len(post) - PRE_LEN)
print("new sha256:", hashlib.sha256(post).hexdigest())