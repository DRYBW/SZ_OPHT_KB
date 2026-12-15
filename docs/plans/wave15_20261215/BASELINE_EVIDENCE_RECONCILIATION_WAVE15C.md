# Wave 1.5-C — baseline evidence reconciliation (read-only)

**Governing adjudication:** `astra_attribution_v1_review.md`, §1 and A01.
**Nature of this document:** read-only reconciliation. No gate was launched, no score was computed, no
sealed artifact was regenerated or edited. Every number below is re-read off disk from artifacts that were
already sealed.

**Objects under reconciliation**

| object | identity |
|---|---|
| `out/WAVE15C/BASELINE_ACCEPTANCE.json` | `9199fd0d9d21…` |
| `out/WAVE15C/WAVE15C_B_g153_r1/raw.json` | `7b808a4d9118…` |
| `out/WAVE15C/WAVE15C_A2_g153_r1/raw.json` | `4fd7ee392aa1…` |
| `out/WAVE15C/WAVE15C_B_g82_r1/raw.json` | `177982afc731…` |
| `out/WAVE15C/WAVE15C_A2_g82_r1/raw.json` | `42eae6e2de12…` |
| `out/WAVE15C/WAVE15C_B_g153_r1/canonical.json` | `d7a129c6473e…` |
| `out/WAVE15C/WAVE15C_A2_g153_r1/canonical.json` | `06eec2484d08…` |
| `out/WAVE15C/WAVE15C_B_g82_r1/canonical.json` | `55c6e0b4da3f…` |
| `out/WAVE15C/WAVE15C_A2_g82_r1/canonical.json` | `348aac30cbdf…` |

---

## 0. The two claims that were raised

A01 requires reconciling two things: (a) an aggregation-count inconsistency in the acceptance file
(`by_src.ok` summing to 143 against `correct` 142; `by_study.groups` summing to 148 against `total` 153),
and (b) an interpreter-identity discrepancy (`/usr/bin/python3.14` in acceptance versus the virtualenv
entry point in the baseline report).

**Outcome: (a) does not reproduce on disk. (b) is a symlink-resolution difference and is resolved below.
A genuine schema inconsistency does exist in the same area, but it is a different one and it does not
affect any score. All three findings are recorded; the baseline record is retained unchanged.**

---

## 1. Aggregation counts — three independent readings agree

Each gate cell was read three ways: from the canonical payload (the authority under the registered
comparison rules), from `raw.json`'s own aggregate, and from the acceptance file.

| cell | canonical `ok` count | `raw` aggregate, interpreted as correct / scored | `acceptance.agg` | agree |
|---|---|---|---|---|
| repository / GATE153 | 130 / 153 | 130 / 153 | `correct`=130, `total`=153 | yes |
| serving / GATE153 | 142 / 153 | 142 / 153 | `correct`=142, `total`=153 | yes |
| repository / GATE82 | 47 / 82 | 47 / 82 | (see §3) | yes |
| serving / GATE82 | 59 / 82 | 59 / 82 | (see §3) | yes |

Group-level decomposition of the two GATE153 cells:

| cell | `by_src` entries | Σ`groups` | Σ`ok` | `by_study` entries | Σ`groups` | Σ`ok` |
|---|---|---|---|---|---|---|
| repository / GATE153 | 4 | 153 | **130** | 19 | 153 | **130** |
| serving / GATE153 | 4 | 153 | **142** | 19 | 153 | **142** |

`by_src` per source, serving side, exactly as stored:

| source | `groups` | `ok` |
|---|---|---|
| `HRCA` | 52 | 48 |
| `HRA000728_tm_cb` | 18 | **17** |
| `HRA006282_optic_nerve` | 34 | 30 |
| `D002_ocularsurface` | 49 | 47 |
| Σ | 153 | **142** |

`grep -oE '\b(143|148|129|140)\b'` over `BASELINE_ACCEPTANCE.json` returns **zero matches** — see below for the
weight this carries. The four numbers named in the adjudication do not occur anywhere in the file, in any
field.

**Evidence status of the `grep`.** *Supplementary only.* A number's absence as a literal does not prove
that no grouping of stored fields can produce it; an aggregate is computed by the reader. The decisive
evidence in this section is the field-level details and their re-addition, the canonical row counts, and the
cross-check between `raw` and `acceptance` aggregates. The `grep` line is retained because it is cheap, not
because it carries the argument.

**Reconstruction of the 143.** `48 + 18 + 30 + 47 = 143`. Those are the serving-side `ok` values except
that `HRA000728_tm_cb.ok` is read as `18` — which is its `groups` value, not its `ok` value. Substituting
the stored `ok` (`17`) gives `142`, which is the stored `correct`. `DERIVED`: the discrepancy is explained
by one field read off the wrong column; the file is internally consistent.

Similarly, `by_study` in both GATE153 cells holds 19 entries summing to `groups`=153 and `ok`=130/142.
There is no stored decomposition summing to 148, 129 or 140.

**Conclusion for (a):** no inconsistency exists in the aggregation it names. No correction to the baseline
record is required on this count.

---

## 2. Interpreter identity — same interpreter, two names

| evidence | value |
|---|---|
| `MANIFEST_WAVE15C_B_g153_r1.json` → `plan.argv[0]` (invoked path, `LINE`) | `/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3` |
| `ls -l` on that path (`LINE`) | symlink → `/usr/bin/python3` |
| `realpath -f` (`DERIVED`) | `/usr/bin/python3.14` |
| `realpath /usr/bin/python3` | `/usr/bin/python3.14` |
| `sha256(/usr/bin/python3.14)` (`HASH`) | `52e0a13e60a9…` |
| `sys.executable` inside that venv (`DERIVED`) | `/home/ubuntu/桌面/Hermes离线安装包/venv/bin/python3` |
| `sys.version` (`DERIVED`) | `3.14.4` |
| `BASELINE_ACCEPTANCE.json` → every cell's `interpreter` | `/usr/bin/python3.14` |

The venv entry point is a symlink chain into the system interpreter; `sys.executable` keeps the venv
name while the resolved binary is the same file. The acceptance file recorded the **resolved** path, the
report recorded the **invoked** path. They name the same interpreter, and the binary is one object with one
hash.

**Conclusion for (b):** resolved, not a discrepancy. Recommendation, registered here and for future
batches: record three fields rather than one — *invoked path*, *resolved path*, *binary SHA-256* — so that
this question cannot be re-opened from evidence.

---

## 3. A real inconsistency does exist here — and it is not the one that was named

While reconciling (§1) I had to compare the two gates' aggregate blocks, and they do not share a schema.

| gate | source line | stored key | meaning |
|---|---|---|---|
| GATE153 | `GATE153.py:340` (`LINE`) | `"total": tot, "correct": cor` | `total` = **number of scored rows**; `correct` = number correct |
| GATE82 | `GATE82.py:135-136` (`LINE`) | `payload = {"total": tot_c, "n": tot_n, …}` | `total` = **number correct**; `n` = number of scored rows |

So the same key name, `total`, carries opposite meanings in the two gates. Consequence, as stored:

| cell | `agg.total` | `agg.n` | `agg.correct` |
|---|---|---|---|
| repository / GATE153 | 153 (rows) | absent | 130 |
| serving / GATE153 | 153 (rows) | absent | 142 |
| repository / GATE82 | 47 (correct) | 82 (rows) | absent |
| serving / GATE82 | 59 (correct) | 82 (rows) | absent |

**No score is affected.** Each gate computes `acc` from its own correctly paired variables
(`cor/max(tot,1)` and `tot_c/max(tot_n,1)` respectively), and the reported accuracies reproduce from the
canonical payloads (§1). What is affected is **readability and machine-checkability of the sealed
acceptance record**: any consumer that sums `total` across the two gates, or that compares `total` to a
row count, will produce a wrong number — which is exactly the class of error that produced §1's
reconstruction.

**Registered as:** `E-ACC-1` — cross-gate aggregate key collision (`total`). Reporting-schema defect.
Disposition: not fixed in the frozen gates (gates are byte-frozen for this wave and are not the object
under measurement); recorded here, and to be normalised in any future gate revision under its own
registration. It does not amend the baseline and does not change `VALID_BATCH`.

---

## 4. Effect on the existing baseline record

| item | disposition |
|---|---|
| `BASELINE_ACCEPTANCE.json` `9199fd0d…` | **unchanged**, not regenerated, not overwritten |
| `state = VALID_BATCH`, `baseline_published = true` | **retained**; no acceptance condition is added retroactively |
| the eight `WAVE15C` run manifests, event log, seals | **unchanged** |
| the numbers 130/153, 47/82, 142/153, 59/82 | **retained**; independently reproduced a third way in §1 |
| `FROZEN_INPUTS.json`, `PREREG_WAVE15A_v3_13.md` (`45494672…`), `v3.13` | **unchanged** |

Nothing in this reconciliation licenses a change to what the baseline claims. It removes one alleged
defect, resolves one naming question, and adds one real defect of a third kind.

---

## 5. Not checked here

`NOT CHECKED`: whether other sealed batches in this project carry the same `total` key collision (not
surveyed); runtime behaviour of either gate beyond what the stored artifacts show; whether any downstream
report already summed `total` across gates (no such report was produced by this wave).