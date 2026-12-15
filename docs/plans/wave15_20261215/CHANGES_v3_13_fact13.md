# CHANGES — registered tool conformance fix before the first qualifying batch

Date: 2026-12-15
Governing document: `PREREG_WAVE15A_v3_13.md` (unchanged; SHA-256 `45494672…`)

## 1. What happened

The first qualifying run ever executed (`WAVE15A_A0_g82_r1`, arm A0 / GATE82 / repetition 1) returned
**`INVALID_RUN`, primary `F04`, fact `SAME_SIDE_SET_CHANGED`**, naming four modules: `eyekb_core`,
`rewrite_cn`, `softflags`, `species_route`.

Those four modules are the gate's own core imports, loaded on the **correct** side. They were flagged
because `observer.classify()` computed the same-side set difference against the **pre-run baseline**:

```python
base = set(pre.get("modules") or {})
for label, snap in (("P1", p1), ("P2", p2)):
    now = set(snap.get("modules") or {})
    for name in sorted(now - base):        # <-- PRE -> P1 and PRE -> P2
```

The pre-run baseline is taken **before `runpy.run_path`**, so it cannot contain the modules the gate is
about to import. Under this implementation a gate that imports its own core — i.e. every conforming run
of every arm — is reported as a same-side set change. **All 16 runs would have been `INVALID_RUN` by
construction**, and the batch would have been `INCOMPLETE` for a reason having nothing to do with core
loading.

## 2. What the registered text says

Fact 13, `PREREG_WAVE15A_v3_13.md` line 1380, verbatim:

> | 13. a same-side protected module appeared or disappeared **between P1 and P2** | observer | **P1↔P2** | present | **F04** | — | `SAME_SIDE_SET_CHANGED` | `INVALID_RUN` | the same-side set changed between the two points; **not** written as mixed loading. |

The fact is defined over `P1↔P2`, and its own "where" column says so. §6.4.2 lists the runtime-identity
family as "S2/S3, entry identity, **the P1↔P2 comparison**". The implementation was therefore **not
conformant to the registered fact**; the registered text is unchanged by this fix and is what the fix
implements.

## 3. The fix

`dist/observer/observer.py`, `classify()`, one comparison:

* before: `P1 − PRE` and `P2 − PRE`
* after: `P1 △ P2` (symmetric difference), emitted only when **both** points have a record

A point whose record is absent does not produce a set change: its absence is fact 18/19 and §6.4.2
boundary 1. The class name, the `F04` code and the verdict it forces are unchanged; only the pair of
snapshots being compared changed.

No arm, frozen input, failure condition, canonicalisation rule or acceptance rule was touched.

## 4. Why the suite did not catch it

`test_observer_synthetic.py` classified a state with `pre = {"modules": {}}` and `p1 == p2`, containing
no module on the **target** side. `now - base` and `p1 △ p2` agree on that fixture, so the divergent
path was never exercised. Four cases are now registered in that suite:

| case | expected |
|---|---|
| module appears at P1, absent from the baseline, present at P2 | **no** `SAME_SIDE_SET_CHANGED` |
| module present at P1, absent at P2 | `SAME_SIDE_SET_CHANGED` |
| module absent at P1, present at P2 | `SAME_SIDE_SET_CHANGED` |
| P1 record absent | no set change (fact 18/19 instead) |

Result after the fix: observer suite all PASS (including the four new cases), canonicalise 33/33,
decision-procedure suite all PASS (T36/T37, T38, T39, T310, T311).

## 5. Registered identity change

`FROZEN_INPUTS.json` → `tools.observer.sha256`:

* `abe1e4d96165e574c14ec403547e82c377c643c7cf5789f122da873dcc76cbe0` (as frozen)
* `86e59796d1ce304bd559d20dff37f24fae7af18b49a8c382dc0a956c12bdac2c` (conformant)

Recorded as revision `R-2026-12-15-1`. `tools.canoniciser`, `tools.decide`, the three gate originals,
the four registered copies, the two expected identity multisets and all 21 S1 files are unchanged and
re-verified as MATCH (37/37 objects).

## 6. The batch this affects

`WAVE15A_A0_g82_r1` is sealed and is **not** repaired, re-edged or reused. Its manifest, event log and
run directory are preserved and relocated to `out/WAVE15A_batch1_invalid/`, with a relocation record
naming the sealed SHA-256, so that the replacement batch cannot overwrite them.

The batch is recorded as **`INCOMPLETE`** for qualification `WAVE15A`, cause `invalid` / `F04`, itself
caused by the harness defect above.

A **replacement batch** is started under the same preregistration with batch id `WAVE15A_R2`. §9.4
permits this only when the cause is identified and no qualification condition changes — both hold:
the cause is named in §1–§3, and §3 shows that nothing the document registers was altered. Per §9.4
the replacement does not reuse any run of the failed batch as a repetition.

Naming: the batch id is prefixed to the replacement manifests
(`MANIFEST_WAVE15A_R2_<arm>_<gate>_r<k>.json`) so the §5.2 stem is preserved while the two batches stay
distinguishable on disk.

## 7. Boundary of this record

This note claims only that the observer now implements fact 13 as written. It does **not** claim the
harness is otherwise correct: an implementation defect in an unexercised path is what this was, and by
that argument it cannot bound how many others exist. The batch is the evidence, not this note.