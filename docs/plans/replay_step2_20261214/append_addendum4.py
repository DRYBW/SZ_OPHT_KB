#!/usr/bin/env python3
"""Append addendum 4: the reviewer's priorities 2 and 3, implemented and tested."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "REPORT_CLEANROOM_20261214.md")
PRE_SHA = "a756e3482f8f7bc57b4e1b711c36792caf4e5c978722a32e3ce15656a9cac36e"
PRE_LEN = None

TEXT = """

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
"""

with open(P, "rb") as f:
    pre = f.read()
sha = hashlib.sha256(pre).hexdigest()
assert sha == PRE_SHA, f"report changed: {sha}"
PRE_LEN = len(pre)
with open(P, "ab") as f:
    f.write(TEXT.encode())
with open(P, "rb") as f:
    post = f.read()
assert hashlib.sha256(post[:PRE_LEN]).hexdigest() == PRE_SHA, "prefix no longer byte-identical"
print("prefix sha256 unchanged:", PRE_SHA, "len", PRE_LEN)
print("appended bytes:", len(post) - PRE_LEN)
print("new sha256:", hashlib.sha256(post).hexdigest())