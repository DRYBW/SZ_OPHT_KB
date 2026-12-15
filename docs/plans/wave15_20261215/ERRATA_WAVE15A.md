# Erratum — Wave 1.5-A frozen text

The frozen preregistration `PREREG_WAVE15A_v3_13.md` (`45494672…`) is not modified by anything here. This
file records factual corrections found after the freeze act, in the append-only form used for delivered
text: the frozen text stays byte-identical, and the correction is stated with its evidence and its scope.

| id | where | as frozen | as measured | scope of the correction |
|---|---|---|---|---|
| E-FREEZE-1 | §4.1, sentence "`os` is already imported on both sides (`GATE153.py:12`, `GATE82.py:17`)" | `GATE153.py:12` | **`GATE153.py:11`** — `import sys, os, json, collections` is line 11; line 12 is `import numpy as np`; line 13 is the `sys.path.insert` that annex A replaces | citation only. The normative claim — that `os` is imported before the replaced line, so annex A needs no new import — is true and is independently checked by `tools/build_gate_copies.py`, which refuses to build if the `os` import is not above the replaced line |

Found while building the arm copies: the builder checks the `os`-import position because annex A depends on
it, and its own check failed against the frozen citation. The check was right; the line number was wrong.

`GATE82.py:17` is correct as frozen.

No fact, failure code, arm, threshold, observation point or run count is affected.

## Errata raised by the first executed batches (`WAVE15A`, `WAVE15A_R2`, `WAVE15A_R3`)

| id | where | as registered | as measured | scope of the correction |
|---|---|---|---|---|
| E-RUN-1 | §4.2 / §4.3 — the gate invocation | `ON_P` fixes the `EYEKB_*` switches and §4.2 fixes input/output arguments; neither states whether `--twin` is passed to `GATE153` | the shipped no-switch form was used (`twin: false`), consistent with §5.6's `twin_applied = false`; under it GATE153 scores **142/153 = 0.928105** and GATE82 **59/82 = 0.719512** | the ambiguity is real and is recorded, not resolved by this batch. The §5.7 historical artefact was produced with `twin: true` (`correct = 139`), so its `pred`/`ok`/`top3` and its score are **not** comparable to these runs; the five rows that differ between the two are `pred`-only. The A-vs-B comparison is unaffected: all four arms share one argv |
| E-RUN-2 | implementation of fact 13 in `dist/observer/observer.py` | "a same-side protected module appeared or disappeared **between P1 and P2**" | `classify()` compared `PRE→P1` and `PRE→P2`, so a gate importing its own core was reported as `SAME_SIDE_SET_CHANGED` and **every conforming run** would have been `INVALID_RUN` | implementation defect, now conformant (`abe1e4d9…` → `86e59796…`). Four synthetic cases added; details in `CHANGES_v3_13_fact13.md`. No fact, code or condition changed |
| E-RUN-3 | `tools/controller.py` | §5.2 assigns the launch/exit/manifest duties to a process outside the measured one; the controller did not exist at freeze time | its first version appended `--core-root` after the `--` separator, so the observer parsed no core root and refused the eight A2/B runs | controller defect, now fixed (`76b560bc…` → `1ea62a16…`); a pre-launch assertion now refuses an argv whose core root is not an option. Recorded in `FROZEN_INPUTS.json` as `batch_controller`, a record-only identity |
