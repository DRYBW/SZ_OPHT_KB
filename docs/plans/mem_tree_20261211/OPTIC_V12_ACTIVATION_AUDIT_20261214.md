# Optic-nerve v12: on by default in the live service, A/B evidence not on disk (2026-12-14)

Caliber: the common bioinformatics standard used by comparable published studies; no
stricter threshold is imposed here. The strict tier is reported alongside for reference
only and is never used to carry a conclusion or to call a result negative.

The outstanding item this was supposed to close: "run the A/B for the v12 optic-nerve
marker library; `EYEKB_ACT_OPTIC` is still off; only turn it on if no source decreases."

Running it turned up something else first, and that is the substance of this note.

## What is actually true about the activation

| where | state |
|---|---|
| live core `/mnt/D/EyeKB/mcp_server/eyekb_core.py` | `"optic_nerve_v12"` registered in `MARKER_LIBS`; `OPTIC_V12_DEFAULT_LIBS = ("optic_nerve_v12",)`; `_optic_v12_act_enabled()` = **ON unless env is 0/false/off/no** |
| repository core `mcp_server/eyekb_core.py` | **no registration at all** — no `optic_nerve_v12` key, no `OPTIC_V12_DEFAULT_LIBS` |
| marker json, both trees | `status: REGISTERED_DEFAULT_OFF`, activation note "EYEKB_ACT_OPTIC defaults to OFF; flip to ON only after an A/B shows no regression" |

Probe (in-process, both arms, 2026-12-14):

```
EYEKB_ACT_OPTIC unset  -> _load_marker_dbs("all") -> ['antseg_v10', 'optic_nerve_v12', 'choroid_v16']
EYEKB_ACT_OPTIC=0      -> _load_marker_dbs("all") -> ['antseg_v10', 'choroid_v16']
```

So the library **is on the default route today**, the marker files still say it is off,
and a clone of the repository cannot reproduce the live behaviour at all. This is the
same two-tree divergence class as the earlier `lensiris_v11` / `onfibro_v13` cases; it is
registered here, not fixed, because copying a registration between two cores that differ
by ~200 lines is exactly the operation that has produced duplicate forks before.

## The A/B number quoted in the live code

Comment in the live core, above the registration:

> A/B on the 5,805,655-cell coverage set: 130/153 -> 134/153 (+4, paired bootstrap CI95
> [1,8], P(delta>0)=0.985), no source decreasing.

What exists on disk to support it:

| artefact | status |
|---|---|
| `plans/optic_nerve_fill_20261202/out/patch_A..G_*.json` | present, but these are **arm definitions** (panel variants), no scores |
| `plans/optic_nerve_fill_20261202/bytes_{before,off,on}.json` | present; gene-panel sha256 per query. Supports "switch off = pre-change bytes". Says nothing about 153 groups |
| `pipeline` pre-registration `plans/optic_nerve_fill_20261202/RUN_RECORD_V12.md` | **cited twice** (in `patch_crosswalk_optic.py` and in the live `_tissue_class_crosswalk_v1.json` block) and **does not exist** |
| harness input `stats_full.npz` (`GATE153.py` reads it) | **not found** anywhere under `/mnt/D` or `/home/ubuntu` |
| bootstrap CI95 [1,8] / P=0.985 | appears **only** in that one code comment; no other file in the project contains those strings |

Verdict: **unverified, not discredited.** The claim may well be right — but it cannot be
recomputed from what is on disk, and the number currently underwrites a production
default. Per the standing rule that no number enters a deliverable without script + file
+ column, this one fails that test today.

## A defect introduced today, and fixed

The repository copy of `kb/markers/markers_v12_optic_nerve_increment.json` was first added
to the repository on 2026-12-14 and carried the **pre-STEP_A** payload: oligodendrocyte had
18 markers **including HMGB1**. `plans/panel_ops_20261203` STEP_A deleted HMGB1 from that
panel on 2026-12-03 (sha `f0fa3d7d…` → `0421b6fe…`, 11,839 → 11,814 B, deletion-only diff
asserted) as part of the housekeeping-gene sweep.

Aligned the repository copy to the live payload: oligodendrocyte now 17 markers, HMGB1
removed from both the top-level `markers` block and `entries[0]`, `n_markers` 17. Verified
by comparing, against the live file: `markers`, every `entries[].markers`,
`entries[].n_markers`, and every `entries[].per_gene` → **identical**.

Recorded next to the registration-time status, without rewriting it:

- `status_current: ACTIVE_ON_DEFAULT_ROUTE`
- `status_current_evidence`: the probe above, plus a pointer to this note
- `payload_note`: why the payload changed today

Note for whoever reads the live file: it keeps an 18-row `per_gene` diagnostic for
oligodendrocyte while carrying 17 markers. That is the live state; it was mirrored, not
"corrected", because changing it would be a second silent divergence.

## What was not touched

- the activation itself (activating or deactivating a library is a PI gate);
- the live core, the live marker file, the live crosswalk;
- the repository core (the missing registration is registered as debt, above).

## Options

| option | what it costs | what it buys |
|---|---|---|
| **A. Re-derive the A/B** | needs the four coverage sources (HRCA, HRA000728_tm_cb, HRA006282_optic_nerve, D002_ocularsurface) — not at a path findable today — then rebuild the stats input and run `GATE153.py` both arms | the only path that produces a number |
| **B. Keep it on, relabel the comment as unverified** | a documentation edit | removes the false impression that the gate was measured |
| **C. `EYEKB_ACT_OPTIC=0` until A is done** | one environment variable; the off route is verified byte-identical to pre-change (`bytes_off.json` == `bytes_before.json`) | a production default stops resting on an uncorroborated claim |

Recommendation: **A if the coverage sources can be located; otherwise C.** B alone leaves
the situation where the project's own rule — an activation rests on a measured gate —
cannot be checked by anyone reading the repository.

## Provenance

| statement | how it was checked |
|---|---|
| live default ON | in-process `_load_marker_dbs("all")` with the env unset and with `=0`, output quoted above |
| repository has no registration | `grep -n "optic" mcp_server/eyekb_core.py` in `/home/ubuntu/EYEKB_REPO` → only onfibro comments |
| cited pre-registration absent | `ls plans/optic_nerve_fill_20261202/` (12 files, no `RUN_RECORD_V12.md`) |
| harness input absent | `find /mnt/D /home/ubuntu -name "stats_full*.npz"` → nothing |
| payload now equals live | element-wise comparison of `markers`, `entries[].markers`, `n_markers`, `per_gene` |
| STEP_A deleted HMGB1 | `plans/panel_ops_20261203/STEP_A_RESULT.md` §4, sha pair quoted |
---

## Addendum, same day: option A was executed and the claim reproduces

The search for `stats_full.npz` above used the wrong entry point. The harness the 2026-12-03
acceptance round actually used — `plans/panel_ops_20261203/gate_run.py` with
`plans/refmap_plan_20261201/parts/part_0..3.npz` as its input — was on disk the whole time, so the
A/B never needed the four coverage sources re-fetched. Control run with the switch in its shipping
state reproduces the recorded baseline exactly (arm P 143/153, arm A 142/153, 82-gate 59/82), so
there is no drift since 2026-12-03.

Fresh single-variable A/B, `EYEKB_ACT_OPTIC` unset vs `=0`:

| arm | 153 OFF | 153 ON | delta | 82 OFF | 82 ON | delta |
|---|---|---|---|---|---|---|
| P | 139/153 | 143/153 | +4 | 59/82 | 59/82 | +0 |
| A | 138/153 | 142/153 | +4 | 59/82 | 59/82 | +0 |

`--prev` reports **DROPS: none**. The four flipped groups are Chen×{Microglia, Oligodendrocyte} and
Sanes×{Microglia, Oligodendrocyte}; the library's new OPC class changes nothing on this gate (both OPC
groups still predict BC in both arms). The paired bootstrap quoted in the code comment also
reproduces: CI95 [1, 8], P(delta>0)=0.982 against the quoted 0.985. The only part of the comment that
does not hold is its absolute baseline — 130→134 is stale, today's floor is 139→143; the delta is
unchanged.

Two suspects were tested and rejected: the 2026-12-03 gene-evidence scope change (2026-12-03 core and
live core give identical results in both arms) and the 2026-12-11 membrane-panel commit (no module in
`mcp_server/` reads `scoring_exclude`).

New finding while running those controls: the 153 gate is sensitive to marker-JSON **key order**. Moving
one top-level key from first to last position in `markers_membrane_v1.json`, changing nothing else,
moves the gate from 143 to 142. Any future library A/B must compare arms on byte-identical files.

Superseded by this addendum, left unmodified above: (1) "harness input `stats_full.npz` not found →
option A needs the coverage sources"; (2) "the A/B is unverified". The gap that remains is the missing
**pre-registration**, not the measurement — this is a post-hoc reproduction and must not be cited as a
pre-registration.

Full run, scripts, gate dumps and bootstrap:
`docs/plans/optic_v12_ab_20261214/`.
