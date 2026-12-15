# Independent verification of a991cd4 (Wave 1 errata)

Date: 2026-12-15
Verifier: default4 coordinator (not the author of a991cd4)
Commit under review: `a991cd4` (on `origin/main`, working tree clean)
Scope: read-only. No file in this commit was modified by this verification.

---

## 1. Hard facts re-derived from disk

Each row below was recomputed here, not accepted from the author's report.

| Claim | How it was checked | Result |
|---|---|---|
| `a991cd4` is on the remote | `git log --oneline -1 origin/main`, `git status --porcelain` | present, tree clean |
| `GATE153.py:13` hardcodes the serving directory | `sed -n '10,16p'` | `sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")` — exact |
| `GATE82.py:20` hardcodes the serving directory | `grep -n` over all copies | exact, and all four copies agree |
| Repository has no `eyekb_tree_matrix.py` | `ls mcp_server/*.py` on both sides | serving has `eyekb_tree_matrix.py` + `tree_matrix_helper.py`; repository has neither |
| The 2026-12-03 chain reproduces | `sha256sum` on the 12-03 artefacts and the 12-15 replays | see §2 — holds, and is stronger than reported |
| Deliverables exist | `ls -la` on the wave directories | `REPORT.md`, `REPORT_PROVENANCE_20261215.md`, both astra review files, all scripts, `provenance_selftest.py` present |

## 2. The 2026-12-03 chain is harder than the report states

Reported: "the artefact is byte-identical to the 10:39 artefact of 12-03".

Re-derived, with corrected timestamps:

| File | mtime | sha256 |
|---|---|---|
| `panel_ops_20261203/out/g153_B_apply_P.json` | 12-03 **10:29** | `d8f57fba…b014` |
| `panel_ops_20261203/out/g153_B_on_P.json` | 12-03 **10:33** | `d8f57fba…b014` |
| `replay_step2_20261214/.../g153_AB_ON_P.json` | 12-15 00:08 | `d8f57fba…b014` |
| `replay_step2_20261214/phases_out_final/run/ON/g153_REPLAY_ON_P.json` | 12-14 23:56 | `d8f57fba…b014` |
| `optic_v12_ab_20261214/out/g153_G_ON_P.json` | 12-15 02:04 | `d8f57fba…b014` |

And the gate result at 10:39 — `panel_ops_20261203/out/GATES_FINAL.json` — reads
`"total": 153, "correct": 143, "acc": 0.934641`.

So the provenance is two-file rather than one-file: the artefact hash carries 10:29 and 10:33,
the gate output carries 10:39. The report's phrase "the 10:39 artefact" names a timestamp that
belongs to the gate output, not to the artefact. Correction is cosmetic; the chain itself holds,
and it holds twice on 12-03 from two different generating paths.

## 3. New evidence not in `REPORT_WAVE1.md`

The Wave 1 report establishes that both *serving* gates hardcode the serving directory. It does
**not** state that the repository's own baseline generators do the same:

- `docs/plans/wave0_20261215/MIGRATION_BASELINE_v1/generators/GATE153.py:13` →
  `sys.path.insert(0, "/mnt/D/EyeKB/mcp_server")`
- `docs/plans/wave0_20261215/MIGRATION_BASELINE_v1/generators/GATE82.py:20` → same line

Consequence: the baselines recorded inside `MIGRATION_BASELINE_v1` were produced by a generator
that is itself bound to the serving directory. The recorder is not neutral; the identity of the
measured object is decided by that one line. This is a stronger statement than "the gates default
to the serving core" and it was missing from the report. Submitted to review as item two.

## 4. Three retractions made by this verifier

These were raised during verification against the *summary* of the work, not against the files,
and all three are withdrawn. Recorded here so that no later round inherits them as findings.

1. **Switch counts.** I failed to reproduce "15 serving / 16 repository / 9 shared" and reported
   30/30/21 from a directory-wide grep. `ENTRY_DEPENDENCY_INVENTORY.json → switch_inventory`
   contains exactly **22** entries = 9 shared + 6 serving-only + 7 repository-only, which is
   exactly consistent with 15/16/9. My grep counted every string occurrence of `EYEKB_[A-Z0-9_]+`,
   including rollback notes in comments and path variables such as `EYEKB_DB_DIR`. The report is
   correct; my instrument was.
2. **Spelling.** I flagged `eyekbtreematrix` and `EYEKBACTOPTIC` as defects. `REPORT_WAVE1.md:28`
   reads `import eyekb_tree_matrix as treematrix`; `EYEKB_ACT_OPTIC` appears four times, all
   correct; neither malformed form occurs anywhere in the directory. The misspellings were
   introduced by shorthand in the verbal summary.
3. **"Unguarded import" phrasing.** I flagged that the sentence would be misread as "the
   repository cannot start". The report attributes the unguarded import to the **serving** build
   and says nothing about the repository starting. The phrasing was already accurate.

## 5. The one finding that survives

`REPORT_WAVE1.md` and the review verdict are internally in tension on ordering:

- The verdict table lists *Gate parameterisation — preregistration approved, implementation
  pending* and *repository-side baseline — option (a), to be established before Wave 2* as
  parallel lines.
- The same verdict's not-approved block lists **"actually running a new repository-side scoring
  experiment"** (`astra_wave1_review.md:276`) and **"replacing the Gate import path"**
  (`:275`).
- The repository-side baseline *is* that experiment, and its only implementation path is that
  replacement.

Reviewed as a conflict inside the verdict, not as an inference of the author's. Option (b) of
the review was therefore posed directly: either the ordering is corrected, or the phrase
"scoring experiment" is scoped so that a single baseline run falls outside it.

## 6. Status

Conditional on the review above (`astra_step1conflict_review.md`). Until it returns:

- No baseline run against the repository core.
- No edit to any generator or gate, including inside temporary copies.
- Step 1 and Wave 1.5 remain unordered pending the ruling.

Proposed self-check for whenever the run is authorised: if the repository-core artefacts hash to
`d8f57fba…b014`, the gate did not consume the substituted path and the run is void regardless of
its scores.
---

## 7. Review returned — `astra_step1conflict_review.md` (2026-12-15)

### 7.1 Ordering — ruled (c), verdict amended

Verbatim replacement, now in force:

> 仓侧参考基线：选择 (a)，在 Wave 1.5 实施完成并通过资格验收后、Wave 2 启动前建立。

And explicitly: **establishing the repository baseline is a new repository-side scoring
experiment — even run once, even with no formal file modified.** So the previous round's
deadline was stated without its prerequisite. The tension was real; the fix is the review's own.

Sequence now: Wave 1 (static) → **Wave 1.5-A** (preregistration) → **Wave 1.5-B** (implement
and qualify) → repository baseline → Wave 2. Qualification trial runs are **not** automatically
promoted to the formal baseline unless the preregistration fixed the reuse condition in advance.

### 7.2 Temporary-copy plan — candidate implementation, not approved to run

Ruled: single-line rewrite in a temporary copy **is** implementation of the object-selection
mechanism. Not modifying the originals does not make it static auditing. Permitted now:

| permitted | blocked |
|---|---|
| read the four gates, compute their SHA-256, static diff them | build a rewritten executable copy |
| write the proposed one-line diff as a preregistration annex | run the switched copy |
| write the identity-verification design | modify a formal gate / modify core |

### 7.3 My self-check criterion was refused, and correctly

I had proposed: *the repository artefact hash must differ from `d8f57fba…`, else the gate never
consumed the substituted path.* **Withdrawn from the design.** Product hash and measured-object
identity have no fixed relation: correct loading with identical behaviour yields the same hash;
still-serving with a timestamp field yields a different one. Requiring difference would
systematically exclude the valid "loaded correctly and behaved identically" outcome — i.e. it
writes the hoped-for difference into the validity condition. Selection bias.

Replacement, adopted: record **module identity** — `__file__`, `__spec__.origin`, resolved real
path, file SHA-256 for the target entry and for key transitive dependencies — plus environment
(interpreter, cwd, effective search path). Identity capture may use an independent observer, and
the observer must be shown not to alter scoring semantics.

Additional point accepted: **copying the gate to a temporary directory itself changes the
execution environment** (script-directory `sys.path` entry, relative-path resolution,
`__file__`-derived paths, sibling helper loading, output location). "One line differs in source"
is therefore not "only the measured core differs at runtime". This is why an original-behaviour
control arm (A0: unmodified gate on the serving target; A1: copied gate, unmodified line, same
target) is mandatory before any target switch.

### 7.4 `MIGRATION_BASELINE_v1` — conditional acceptance kept, restriction upgraded

Not revoked, not regenerated, not voided. But the two archived generators binding the serving
directory means the fourth and fifth baselines may **not** be used as independent proof of which
module was loaded historically, nor as a repository scoring baseline, nor as evidence of
migration completion. Explicit restriction declaration is now mandatory.

### 7.5 Disposition of this verifier's items

| item | disposition |
|---|---|
| three retractions (§4 above) | accepted in full, closed, not reopened |
| new evidence in §3 (archived generators also bind serving) | adopted; it changes the evidence-capability boundary |
| "only implementation path" | narrowed — evidence shows the four gates as-is cannot select the repository path; it does not show no other implementation exists |

### 7.6 Conclusion boundary

Permitted consequence: record a bounded behavioural difference between a repository run and a
serving run. **Refused:** inferring "migration incomplete" from a score gap, or "migration
complete" from identical scores. Both directions require preregistered acceptance criteria.

The review's own wording of what may be stated externally is at `astra_step1conflict_review.md`
§7 and should be used verbatim rather than paraphrased.
