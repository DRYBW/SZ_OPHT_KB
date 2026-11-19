# Acceptance criteria — state layer two-channel port + G3/G4 scope-gate re-anchor

Written 2026-11-21 while the change was being made. It is **not** a pre-registration in the
strong sense (the criteria were not hashed before the first edit); it is written down here
with its own sha so the acceptance line is auditable and cannot be moved afterwards. Where a
comparison was executed before an irreversible step, that order is stated and the artefact
that proves it is named.

## C1 — the state surface's two inputs are independent
`python3 tests/gate_state_layer_two_channels.py` -> 22 assertions, `VERDICT: PASS`, rc=0.
With `state_genes` omitted the response reports `input_channels.mode=shared` and the identity
call is byte-identical to the call with a separate list (`mode=separate`).

## C2 — human input is not touched by the ortholog bridge
A human, rat, or unspecified `species` response carries **no** `ortholog_bridge` key at all.
Absence of the key is the machine-readable form of "unchanged". Asserted in C1's gate.

## C3 — the collision fix is real
`mouse Gbp4 -> GBP6` and never `GBP4`; `mouse Gbp3 -> {GBP4, GBP7}`. Asserted in C1's gate.

## C4 — the retrieval drift is isolated to the scope gate
`tests/scopegate_control_arm.py` must report `exact_with_gate_off == 41/41` and
`exact_with_gate_on == 21/41`. This comparison was executed **before** the anchors were
re-taken; `SCOPE_GATE_CONTROL.json` is its output.
Failure exit condition: if the gate-off arm does not reproduce the old anchors case for case,
the drift is not isolated and **the re-anchor is abandoned** — not the criterion.

## C5 — G4 moved only where it quotes retrieval
`stage_a/processed.h5ad` and `decisions_template.csv` must be byte-identical to their previous
anchors. Asserted by the re-anchor script (`json` anchors before/after), recorded in
`REGISTRY_SYNC.json` and `verdict` printed by `tests/verify_pipeline.py`.

## C6 — the chain
`bash tests/run_gates.sh` must end `gates=<N> failed=0` with G3 and G4 green.

## What is explicitly NOT claimed
No accuracy, coverage or ranking gain. The adult-face retrieval answers are the same ones the
shipped default already produced; the change pins the anchors to that configuration and makes
a configuration mismatch visible instead of being scored as drift.
