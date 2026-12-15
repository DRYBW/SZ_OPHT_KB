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
