# Optic-nerve v12 activation A/B, reproduced from disk (2026-12-14)

Caliber: the common bioinformatics standard used by comparable published studies; no stricter
threshold is imposed here. The strict tier is reported alongside for reference only and is never
used to carry a conclusion or to call a result negative.

This closes option A of `docs/plans/mem_tree_20261211/OPTIC_V12_ACTIVATION_AUDIT_20261214.md`.
That note recorded the activation claim as **unverified** because no result artefact and no
pre-registration were on disk. They still are not — but the *measurement* turned out to be
re-runnable, and the claim reproduces.

## 1. Why option A looked blocked, and why it was not

The audit searched for `stats_full.npz` and found nothing. That filename belongs to the standalone
`plans/refmap_plan_20261201/stats_eval.py` path. The harness that the 2026-12-03 acceptance round
actually used is a different, complete entry point that was on disk the whole time:

| piece | path | state |
|---|---|---|
| runner (both gates, both arms) | `plans/panel_ops_20261203/gate_run.py` | present |
| 153-group gate | `plans/panel_ops_20261203/GATE153.py` | present |
| 82 four-probe-cluster gate | `plans/panel_ops_20261203/GATE82.py` | present |
| gate input (feeds the parts directory, not an npz) | `plans/refmap_plan_20261201/parts/part_0..3.npz` | present, 46 MB, 4 files |
| recorded baseline to reproduce against | `plans/panel_ops_20261203/REGRESSION_BASELINE_153.json` | 143/153, acc 0.934641 |

`gate_run.py` passes `parts/` to `GATE153.py`; it never reads `stats_full.npz`. So no coverage source
re-download was needed: **HRCA / HRA000728_tm_cb / HRA006282_optic_nerve / D002_ocularsurface had
already been reduced to the four npz parts.**

Control that this is the same harness as 2026-12-03: run it with the switch in its shipping state
(`EYEKB_ACT_OPTIC` unset) → arm P **143/153**, arm A **142/153**, 82-gate **59/82**
(cn 20/23, tm 10/17, as 10/18, ret 19/24). That is element-for-element the recorded baseline and the
2026-12-03 coordinator acceptance table. **No drift since 2026-12-03.**

## 2. The A/B, both gates, both arms

Single variable: `EYEKB_ACT_OPTIC` unset (ON, shipping state) vs `=0` (OFF). Everything else — core,
marker files, crosswalk, inputs, interpreter — byte-identical between arms.

| arm | 153 OFF | 153 ON | delta | 82 OFF | 82 ON | delta |
|---|---|---|---|---|---|---|
| P (production default, state guard ON) | 139/153 | **143/153** | **+4** | 59/82 | 59/82 | +0 |
| A (`EYEKB_STATE_GUARD=0`) | 138/153 | **142/153** | **+4** | 59/82 | 59/82 | +0 |

Per source (arm P): `HRA006282_optic_nerve` 26 → **30** /34; `D002_ocularsurface` 48 → 48;
`HRA000728_tm_cb` 17 → 17; `HRCA` 48 → 48.

Per 82 probeset (arm P), identical in both arms: cn 20/23, tm 10/17, as 10/18, ret 19/24.

`gate_run.py --prev` **DROPS: none** — no study, no source, no probe-set decreases in either arm.

## 3. Where the +4 comes from, exactly

Comparing the failure lists group by group (`out/FAILED_OFF.txt` 14 groups vs `out/FAILED_ON.txt`
10 groups), four groups flip and **none flips the other way**:

| study | truth | OFF | ON |
|---|---|---|---|
| Chen | Microglia (44,027 cells) | pred = AC | **correct** |
| Chen | Oligodendrocyte (233,022 cells) | pred = HC | **correct** |
| Sanes | Microglia (4,035 cells) | pred = APC_MHCII_high | **correct** |
| Sanes | Oligodendrocyte (45,018 cells) | pred = HC | **correct** |

Two honest qualifications:

- The gain is carried by the two **re-registered** panels (oligodendrocyte, microglial cell).
- The library's genuinely **new** class, `oligodendrocyte precursor cell`, buys **nothing** on this
  gate: both OPC groups (Chen 16,695 cells, Sanes 2,237 cells) still predict BC in both arms. The
  OPC panel's four genes (TNR, PTPRZ1, VCAN, PDGFRA) do surface in the evidence list, but not enough
  to overtake BC. This is a stated limitation of the increment, not a defect of the switch.

## 4. Paired bootstrap: the quoted interval reproduces

The live core comment also quotes `paired bootstrap CI95 [1,8], P(delta>0)=0.985`, which the audit
found nowhere else on disk. Recomputed here from the two per-group outcome vectors
(`paired_bootstrap.py`, 20,000 resamples over the 153 groups, resampling unit = group, seed
20261214):

| quantity | claim in the core comment | recomputed 2026-12-14 |
|---|---|---|
| point delta | +4 | **+4** |
| CI95 | [1, 8] | **[1, 8]** |
| P(delta > 0) | 0.985 | **0.98195** |

Direction, point estimate and interval agree; the probability differs only by Monte-Carlo noise on a
fixed seed. The one thing that does **not** agree is the absolute baseline in the same comment
(`130/153 -> 134/153`): today's floor is 139 → 143. Other libraries changed the floor between
2026-12-02 and now; the delta did not move. **The delta is the claim; the absolute counts in that
comment are stale.**

## 5. Negative controls I ran and could not support

Two suspects were tested and ruled out, so that they are not re-opened later:

1. **The 2026-12-03 gene-evidence scope change.** That card replaced the ranking guard's filter with
   a shared fail-closed predicate, which changes the no-tissue case from "no guard" to "excluded".
   Hypothesis: retina oligodendrocyte groups lost the increment. Test: a shadow tree with the
   2026-12-03 core (`sha256 7589fa18…`, backed up as `eyekb_core.py.bak-pre-geneevidence`) against
   today's marker files → **OFF 139 / ON 143, identical to the live core in both arms.** The change
   is decision-neutral on both gates. Hypothesis rejected.
2. **The 2026-12-11 membrane-panel commit.** Test: shadow variants with `scoring_exclude` removed and
   with APOD removed from the Fibroblast panel → 138 and 138, i.e. one group *below* the shipping
   file, in the same direction as the shipping file. Neither variant restores anything. Hypothesis
   rejected. (No module in `mcp_server/` reads `scoring_exclude`; `grep` returns zero hits.)

## 6. New finding: the 153 gate is sensitive to marker-JSON key order

While running control 2, one number moved for a reason that had nothing to do with the edit: taking
`markers_membrane_v1.json`, moving the single top-level key `scoring_exclude` from the first position
to the last, and changing nothing else, drops the gate from **143 to 142** (D002 48 → 47).

So a pure re-serialisation of a marker library — no gene added, removed or reweighted — moves a
standing gate by one group. The scoring path still resolves ties by dictionary/insertion order; the
2026-12-11 commit made ties *reported*, not order-independent.

Consequence for anyone re-running this A/B or any future library A/B: **compare arms on
byte-identical files**, and never re-save a marker JSON between arms. `run_gate.py` in this directory
switches only the environment variable and leaves every file untouched for that reason.

## 7. Verdict and status

| item | outcome |
|---|---|
| activation claim (+4, no source decreasing) | **reproduced**, both arms, both gates |
| paired bootstrap CI95 [1,8] / P(delta>0) | **reproduced** ([1,8], 0.982) |
| absolute 130→134 in the code comment | **stale**; today 139→143 |
| 2026-12-03 baseline 143/153 | **still current**, no drift |
| pre-registration document | still absent; this is a post-hoc reproduction, not a pre-registration, and must not be cited as one |
| activation state | **untouched** — flipping or keeping a library on the default route is a PI gate |

One operational note for whoever reads the baseline file next: the recorded 143/153 **includes**
optic-nerve v12. Running the gate with `EYEKB_ACT_OPTIC=0` reads 139/153 and will look like a
4-group regression when it is in fact the switch doing what it says.

## Provenance

| statement | how it was checked |
|---|---|
| baseline reproduced, no drift | `gate_run.py RECHECK` and `gate_run.py AB_ON`, arm P 143/153 59/82, matching `REGRESSION_BASELINE_153.json` and `ACCEPTANCE_COORDINATOR_20261203.md` §1 |
| +4 / +0, no drops | `out/GATES_AB_OFF.json` vs `out/GATES_AB_ON.json`, produced together by `gate_run.py --prev` |
| the four flipped groups | `out/FAILED_OFF.txt` vs `out/FAILED_ON.txt`, per-group `ok` in the GATE153 `--json` dumps |
| bootstrap interval | `out/PAIRED_BOOTSTRAP.json`, `paired_bootstrap.py`, seed 20261214, 20,000 resamples |
| 2026-12-03 core is decision-neutral | `run_gate.py` with `SHADOW_DIR=/tmp/shadow_oc` (core `eyekb_core.py.bak-pre-geneevidence`, sha `7589fa18…`) |
| key order moves the gate | `run_gate.py ORDER reorder`, file identical except the position of one top-level key |
| nothing in the core reads `scoring_exclude` | `grep -rn scoring_exclude mcp_server/*.py` → no hits |

## Correction to the earlier audit note

Two statements in `OPTIC_V12_ACTIVATION_AUDIT_20261214.md` are superseded by this run and are left
unmodified there per the append-only rule:

1. "harness input `stats_full.npz` … not found → option A needs the four coverage sources": wrong
   entry point. `gate_run.py` + `parts/*.npz` were present; option A never needed a re-download.
2. "the A/B is unverified": it is now verified to the extent a post-hoc run can verify it. The gap
   that remains is the missing pre-registration, not the measurement.
## 8. Independent review, and what it changed here (2026-12-14)

The report and the core-fork inventory were sent to an external reviewer (`gpt-6.3-astra`) for a
terminal ruling. Its verdict on the activation: **keep v12 on**, and that verdict is about the
product decision only — not about generalisation. Four of its objections apply to this document and
are accepted; they are recorded here rather than argued.

1. **The bootstrap was carrying too much weight.** With four discordant pairs all one way and 149
   unchanged, an ordinary per-group bootstrap gives a positive-resample probability of
   `1-(149/153)^153 = 0.9826`, which is what the measured 0.98195 is. So the interval is a restatement
   of the four flips, not independent evidence, and it must not be read as "98.2% probability the
   library works". The exact McNemar test on those four discordant pairs is p=0.0625 one-sided
   (p=0.125 two-sided), and even that assumes group independence, which the clustering below
   contradicts.
2. **The four gains are clustered.** All four come from one coverage source, two studies, two cell
   types. Resampling groups cannot manufacture cross-study generalisation. "No source decreasing" is
   a statement about the reported strata; it is not "no query regressed".
3. **"Other libraries changed the floor" is unproven.** It is a plausible explanation for 130→134
   versus 139→143, but no reconstruction of the 2026-12-02 configuration was performed. Write
   "the absolute counts are not comparable across the two dates; the delta is", not "the floor moved
   because of other libraries".
4. **"differs only by Monte-Carlo noise" overstates.** The difference is compatible with Monte-Carlo
   noise, but the original seed and resample count were never on disk, so it cannot be confirmed.

Two additions to the harness, both in this directory:

- `run_gate_guarded.py` — pins the evaluation object. It probes, in a child process with the arm's
  exact environment, which core file was imported, its SHA-256 and which marker libraries were
  actually loaded; refuses to run on an identity mismatch; records every `EYEKB_*` variable in
  effect; and re-checks the core digest after the run. This exists because both mistakes made today
  — a leaked `EYEKB_ACT_OPTIC=0` and a wrong entry point — are invisible to the gates themselves.
  Verified both ways: correct digest → runs (`RUNRECORD_G_ON.json`, arm P 143/153, 82 59/82);
  wrong digest → refused with exit code 2.
- `FREEZE_MANIFEST_20261214.json` (in `../core_fork_inventory_20261214/out/`) — byte-level freeze of
  53 files: the runtime core and its five backups, 33 marker libraries in their original key order,
  the crosswalk, the two gates and the baseline, the four npz inputs, and both arms' outputs. The
  archive itself sits outside the repository because the runtime core carries Chinese comments and
  translating it would destroy the byte identity that makes a freeze useful.

What this document still may not be used to say: that the original activation experiment was
reproduced (its absolute counts and configuration were not recovered); that v12 was pre-registered;
that v12 generalises across studies; that the new OPC class improved OPC identification; or that no
query regressed.
