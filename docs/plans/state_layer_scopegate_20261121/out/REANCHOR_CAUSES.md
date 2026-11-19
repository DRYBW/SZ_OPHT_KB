# Why the retrieval and pipeline anchors moved (2026-11-21)

## The reading

`tests/run_gates.sh` reported G3 (41-query retrieval anchor) at 21/41 and G4
(three byte anchors) at 2/3, with only `annotation_evidence_report.md__normalized`
moving. Both had been red for a while; neither had a recorded cause.

## What was ruled out, in the order the contract prescribes

| Layer | Check | Result |
|---|---|---|
| G2 corpus | `sha256sum literature_db/v2.4.2_2026-09_slim/chunks.parquet` | `207115be…c90c` — **identical to the published manifest** |
| G1 dependencies | contract interpreter present, model loads, `retrieval_mode=dense_bge` on all 41 cases | dense, not degraded |
| Model | `bge-large-en-v1.5` on disk, 1,024 hidden / 24 layers | as expected |
| Engine | same script the anchors name (dual-format branch) | — |

So the corpus, the model and the engine were all in the state the anchors
describe. The drift had to come from the *configuration* they were run under.

## The cause

The developmental-axis scope gate became **default-ON** after both anchors were
frozen. It excludes `fetal_only` and `developing_only` papers from the adult
retrieval face. Cases whose older top5 contained fetal/developing work therefore
return a different top5 now — not because retrieval worsened, but because those
papers are no longer eligible.

The control arm proves it. `tests/scopegate_control_arm.py` runs the same 41
queries twice and writes both arms:

| Arm | `EYEKB_SCOPE_EXCLUDE` | cases matching the OLD anchors |
|---|---|---|
| shipped default | unset → `(fetal_only, developing_only)` | 21 / 41 |
| gate off | `""` | **41 / 41** |

Gate off reproduces the old anchors case for case. No corpus, model or engine
change is needed to explain the difference. See `SCOPE_GATE_CONTROL.json` and
`ANCHOR_DELTA.tsv` (per case: old anchor, gate-on result, gate-off result).

G4 moved for the same reason and only on the one anchor that quotes retrieval
results: `.md` cites PMIDs chosen by the retrieval layer. The two byte anchors
(`processed.h5ad`, `decisions_template.csv`) never moved, which is itself the
proof that the pipeline code did not change.

## The decision

The shipped default (gate on) is the intended adult-face behaviour, so the
anchors were stale, not the code. They are re-taken on the current default:

* `tests/REPRO_EXPECTED.json` — re-anchored, previous file kept as `tests/REPRO_EXPECTED_PRE-SCOPEGATE.json`
* `tests/G4_EXPECTED.json` — md anchor re-taken, previous file kept as `tests/G4_EXPECTED_PRE-SCOPEGATE.json`

Both anchor files now **record the scope state they were taken under**. The
verifiers compare that recorded state with the live one and, on a mismatch,
report `INCONCLUSIVE` / `NOT JUDGEABLE` with the two settings printed, instead of
a bare failure. That is the part that stops the next default flip from being
misread as "retrieval drifted" for weeks.

## The trap worth naming

`EYEKB_SCOPE_EXCLUDE` takes **scope names** (`fetal_only`, `developing_only`, or
`""` to switch the gate off). It does *not* take the developmental-axis
vocabulary. Passing `fetal_developing` — the obvious guess, and the name the
stage argument uses — matches no scope at all and therefore behaves exactly like
the empty value: **the gate silently turns off and the numbers look better.**
Measured: gate unset 21/41, `fetal_developing` 41/41, `""` 41/41. Both verifiers
now spell this out when the state does not match the anchors.

## Not claimed

No accuracy, coverage or ranking improvement is claimed here. The retrieval
answers for the adult face are the same ones the shipped default already gave;
what changed is which configuration the anchors are pinned to, and that a
configuration mismatch is now visible instead of silently scored as drift.
