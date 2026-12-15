# Freeze preparation — Wave 1.5-A (identity reconciliation)

**This is a preparation record, not a freeze.** No registered value has been changed:
`FROZEN_INPUTS.json` is byte-identical to the version that was in place before this record was produced
(`c1ff942f01d25efef535c7c3c7ffcbca734b544db44319c49c50e5dfab0b897b`), and no gate was copied, executed, scored or invoked.

## The candidate text

| item | value |
|---|---|
| file | `PREREG_WAVE15A_v3_13.md` |
| SHA-256 now | `4549467242e17d205c4f91e62e51d6b1acf40ef10444dee3b84ad47e50cebc9d` |
| status | freeze candidate; **not registered** |
| review state | `astra_prereg_v312_review.md` — C311-1 CLOSED, no new blocking condition |

## Reconciliation 1 — every identity the manifest registers

Produced by `tools/reconcile_identities.py` → `FREEZE_RECON_20261215.json`.

| count | value |
|---|---|
| objects examined | 30 |
| compared | **29** |
| not compared (unread) | **0** |
| mismatches | **1** |

The single mismatch is the one already disclosed as C39-6:

| object | registered | measured now |
|---|---|---|
| `tools.decide` | `e0285eb04d5b50ca…` | `991e1b9a4a700a3c…` |

Everything else — the registered preregistration, the observer, the canonicaliser, the extractor, the
extractor validation record, the two expected identity multisets, and all
21 protected source files — matches its registered
SHA-256. Every object was read, so every verdict above is a comparison rather than an inference.

## Reconciliation 2 — the extractor evidence chain

Produced by `tools/reconcile_extractor_chain.py` → `EXTRACTOR_CHAIN_RECHECK_20261215.json`.

| count | value |
|---|---|
| files named by the validation record, re-hashed | 15 |
| compared / not compared / mismatch | **15 / 0 / 0** |
| 153 re-derived twice, matches frozen content | **True** |
| 82 re-derived twice, matches frozen content | **True** |

The comparison is on the derived content with the self-referential `provenance` block removed. Each
extractor output records its own `argv` and `--out` path, so re-deriving into a temporary file cannot be
byte-identical to the frozen file **by construction**; claiming byte identity would be a false statement
about what was compared.

This recheck does **not** upgrade the record's own bound: `historical_provenance` remains
*NOT established*. Reproducing the multiset today does not show that the 2026-12-03 artefact was produced
by this program.

## What the freeze act itself would change

Exactly two manifest fields, and nothing else:

| field | current | would become |
|---|---|---|
| `preregistration.path` | `PREREG_WAVE15A_v3_8.md` | `PREREG_WAVE15A_v3_13.md` |
| `preregistration.sha256` | `a0778dc3…` | `45494672…` |
| `tools.decide.sha256` | `e0285eb0…` | `991e1b9a…` |

That edit **is** the freeze, so it is not performed here. It also creates the frozen identity that fact 1
and fact 2a are evaluated against, which is why it must be one deliberate act on an approved text rather
than a side effect of routine work.

## Still not authorised, and still not done

| action | state |
|---|---|
| registering the candidate SHA / writing `FROZEN_INPUTS.json` | **not done** |
| copying a gate | **not done** |
| launching a gate | **not done** |
| calling `query_marker` | **not done** |
| scoring | **not done** |
| qualification runs | **0 of 16** |
