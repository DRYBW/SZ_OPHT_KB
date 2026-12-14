#!/usr/bin/env python3
"""Append addendum 3: the F11 arithmetic error and three over-claims, found by the third review."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "REPORT_CLEANROOM_20261214.md")
PRE_SHA = "93a0a340c420b02f6a254e976ffd63dd0ce6fd620b63d31dc317f51413a80819"
PRE_LEN = 22796

TEXT = """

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