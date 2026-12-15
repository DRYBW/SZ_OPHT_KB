# Wave 1.5-C — formal repository-side reference baseline, batch `WAVE15C`

Date of execution: **2026-12-15T21:00:14.238 → 21:00:37.817 +08:00** (from the launch/exit event records)
Registration: `BASELINE_DELTA_v1_1.md`, SHA-256 `792e950729ef3f04675388dacea9a9c36256302d9bbab557dc80c61e749bd686`
Adjudication: `astra_baseline_v1_review.md`, SHA-256 recorded in `BASELINE_MANIFEST_WAVE15C.json`
Governing qualification document: `PREREG_WAVE15A_v3_13.md`, `45494672…` (byte-unchanged)

## 1. Result

Eight fresh processes ran; all eight are `VALID_RUN`; both repetitions of every (side, gate) cell produced
identical canonical payloads. **The formal repository-side reference baseline is now established.**

| side | gate | score | canonical payload SHA-256 | repetitions |
|---|---|---|---|---|
| repository | GATE153 | **130/153 = 0.849673** | `d7a129c6473e8413d5df9509a0b49f134245a0049e7cc88f60b58f597f8538fd` | identical |
| repository | GATE82 | **47/82 = 0.573171** | `55c6e0b4da3f57afeffcacb9bc0ff70203450ae05b68d203c61c5a7c3349022f` | identical |
| serving (comparator) | GATE153 | 142/153 = 0.928105 | `06eec2484d08fecbb1f4758a7f2a683811d1f3566b02ccc7b34a410e3574e388` | identical |
| serving (comparator) | GATE82 | 59/82 = 0.719512 | `348aac30cbdf2473d97def1ca025a6785eee27e8459d910ad35787c06437b85d` | identical |

The registered sentence, per §5 of the delta, with its conditions filled in:

> Under the registered Wave 1.5-C conditions, during 2026-12-15T21:00:14.238+08:00 →
> 2026-12-15T21:00:37.817+08:00, using interpreter `/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3`
> (Python 3.14.4), gate `dist/gates/GATE153.a2.py` (`3916d8ba9427…`) and `dist/gates/GATE82.a2.py`
> (`8d103ce3…`), core root `/home/ubuntu/EYEKB_REPO/mcp_server`, scoring inputs as recorded in each
> manifest, and invocation `ON_P` with `--twin` omitted, the repository-side target produced **130/153**
> on GATE153 and **47/82** on GATE82. Both valid repetitions produced the canonical payload SHA-256 given
> above.

The serving side may use the same sentence, labelled as this batch's comparator only.

## 2. Batch acceptance — and what was deliberately not issued

Acceptance was applied under `BASELINE_DELTA_v1_1.md` §6 only: all eight runs present, all valid, and per-cell
repeatability under the inherited equality rule.

**No §9.4 class was issued and none may be quoted for this batch.** Stage I of §9.4 requires all eight runs
of a four-arm matrix (A0/A1/A2/B) per gate; this matrix has two target sides, so that condition cannot be
satisfied here. The batch is a baseline, not a qualification outcome, and no missing arm was inferred,
substituted or populated from prior output.

`WAVE15A_R3`'s verdicts remain the governing qualification evidence and are not re-asserted as observations
of this batch.

## 3. Object identities this result is bound to

| object | identity |
|---|---|
| registration | `BASELINE_DELTA_v1_1.md` `792e9507…` |
| frozen inputs | `FROZEN_INPUTS.json` `cb5e180b…` |
| observer / canonicaliser / decision procedure | `86e59796…` / `55e08bfc…` / `991e1b9a…` |
| gate file (both sides) | `GATE153.a2.py` `3916d8ba…`, `GATE82.a2.py` `8d103ce3…` |
| gate originals, both pairs | `387c1e04…` / `70b33125…` (serving pair and archived generator pair identical) |
| protected inventory | 21 files, 37/37 verified objects MATCH immediately before the batch |
| core roots | `/home/ubuntu/EYEKB_REPO/mcp_server`, `/mnt/D/EyeKB/mcp_server` |
| scoring inputs | `part_0..3.npz` `9c9f97f2…`, `5f7669fe…`, `65f3147b…`, `1e340df0…`; `probe_cache/{as,cn,ret,tm}.tsv` `684fd27a…`, `5b7519bf…`, `33de6fa2…`, `8745e405…` |
| data named by the configuration | `markers_v4.1_clean.json` `3047082f…` (identical on both sides), crosswalk `8e0702c9…` (repository) vs `dc51795f…` (serving), pointer `4efd958c…` vs `d904099c…` |
| environment | `PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`, no `PYTHONPATH`/`PYTHONHOME`, all other `EYEKB_*` cleared, `EYEKB_GATE_CORE_ROOT` = the side's root |
| cwd | `docs/plans/wave15_20261215/`, containing none of the four S3 sources |

Every run's manifest records these per run, including the pre/post input-integrity hashes; no protected
object changed during the batch.

## 4. The two sides differ in this batch — recorded, not interpreted

| gate | repository | serving | difference |
|---|---|---|---|
| GATE153 | 130/153 | 142/153 | 12 items |
| GATE82 | 47/82 | 59/82 | 12 items |

Per §5 of the delta this may be reported as an observed difference in this batch, and nothing further:
not a cause, not the knowledge base, not one file, not equivalence and not non-equivalence outside the
registered conditions. The core source and the data named by the configuration vary together between the
sides and no arm of this batch separates them.

## 5. The baseline reproduced the qualification's canonical payloads

All four canonical hashes are byte-identical to the corresponding `WAVE15A_R3` values, produced by eight
new processes an hour later.

This is reported as a **result, not a check**. No qualification value was an acceptance condition for this
batch, and had the numbers differed the batch would still have been published, provided §6 held (§6 of the
delta says so explicitly). What it does support is narrow: under the registered conditions the
measurement is repeatable across batches, not only across repetitions within a batch.

It does not retroactively make the qualification output a baseline: the baseline is the eight runs above,
with their own manifests, event log and seals.

## 6. What this batch may not be used to say

* that the two sides are functionally equivalent, or that either is accurate outside the registered
  conditions;
* that the difference between them is caused by the knowledge base, by any single file, or by any single
  module;
* that the serving-side comparator reproduces or supersedes either the §5.7 historical artefact
  (`twin: true`, 139/153) or the separately cited historical regression baseline (143/153);
* that any `§9.4` class applies to this batch;
* that Wave 2 is released. That is a separate decision and this report does not make it.

## 7. Artefacts

| artefact | location |
|---|---|
| 8 sealed manifests | `MANIFEST_WAVE15C_<A2\|B>_<gate>_r<k>.json` |
| run directories, raw output, canonical payload, observer records (pre/P1/P2/S1) | `out/WAVE15C/<run_id>/` |
| launch/exit event log | `out/WAVE15C/EVENTS.jsonl` |
| seal log | `out/WAVE15C/SEALS.jsonl` |
| acceptance record | `out/WAVE15C/BASELINE_ACCEPTANCE.json` |
| frozen registration | `BASELINE_MANIFEST_WAVE15C.json` (written before the first launch, 0 runs executed at freeze) |