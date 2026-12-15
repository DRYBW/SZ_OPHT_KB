# Changes: preregistration v1 → v2

Against the ten conditions in `astra_prereg_review.md` §七. v1 was conditionally approved; the
four design decisions were approved and are not reopened. Every row below is a change to proof
capability, not to design.

| # | what v1 did | what v2 does | where |
|---|---|---|---|
| C01 | arms named, but no per-arm file identity | §4 table names the exact file each arm executes (A0 originals in place, A1 byte-identical copy, A2/B the rewritten copy) and states which file each shares | §4 |
| C02 | `kb/` difference promised to be "reported separately" with no limit on what it could be said to mean | §3 states the limit explicitly: a B/A2 difference may be reported as an observed difference in object composition and in data read, with resolved paths and hashes; it may not be attributed to the knowledge base, because core and data vary together and nothing here separates them | §3 |
| C03 | asserted that an unset variable "reproduces the original behaviour exactly" | assertion deleted. A1 measures it. Added the per-arm environment matrix and the `ON_P` domain boundary with the statement that evidence is void outside it | §4.1, §4.2 |
| C04 | one `MANIFEST.json` carrying both the pre-run freeze and the post-run actuals | split into `FROZEN_INPUTS.json` (hashed before the first run, never rewritten) and `MANIFEST.json` (per run, appended at run end). Protected-code scope defined as the gates, both cores, and every module resolving under either `mcp_server` | §5.1, §5.2 |
| C05 | one final `sys.modules` snapshot; observer influence asserted to be nil | **three snapshots** — after gate import, after scoring, at exit — with disagreement between them itself being F04; observer source hashed and stored; A0→A1 is the measurement of observer/copy influence, not an assumption | §6, §7 F04 |
| C06 | said "compare hashes" without defining what is hashed | §9.1 defines the canonical payload: per-gate unique identity, field list and order, numeric representation, serialisation, excluded metadata, no tolerance. Identity uniqueness is verified at freeze; if non-unique, the identity becomes `(key, occurrence_index)` so `(A,A,B)` and `(A,B,B)` cannot compare equal | §9.1 |
| C07 | "compare item by item" with no evidence the gates could produce items | **closed by static read.** Both gates emit `rows`: GATE153 `(study, ct, want, n, pred, ok, tissue, top3)` at `GATE153.py:339-349`; GATE82 `(probe, cluster, n, purity, truth, tg, tissue, pred, ok, top3, genes)` at `GATE82.py:135-138`. Frozen expected item lists become the completeness reference, so "missing item" is judged against a list fixed before the run | §5.3, §7 F10 |
| C08 | no run identity scheme; tool versions unversioned | per-run `run_id` and `qualification_id`, per-run output directories, manifest written at run end (F11), observer and canonicaliser stored and hashed (F12 compares this document's hash before every run) | §5.1, §7 F11/F12, §11 |
| C09 | §8's "not a failure" list applied with no comparison pair named; five result classes with no ordering | §8 table names the compared pair for every row, and states that a missing B-side item is a completeness problem, not an admissible single-item difference. §9.4 gives the deterministic five-step order; `partial` is a descriptive label only, never a sixth class; the two gates qualify separately | §8, §9.4 |
| C10 | "NON_REPRODUCIBLE — not accepted" with no rules | full handling: final for the batch, no retry-selection; `DIAGNOSTIC_ONLY` runs under separate ids with a registered stopping rule; changed conditions need a new preregistration and a linked batch (field list given); unchanged conditions may re-apply but not pass automatically; the ruling's own English rule quoted verbatim in §0 | §0, §10 |

## Two textual contradictions in v1, now removed

| contradiction | fix |
|---|---|
| §11 required `REPORT_WAVE15A.md` while §13 forbade a score "inside a report" | §11 now states both sides separately: internal qualification evidence and audit reports **may** carry scores and per-item verdicts, otherwise F06/F07 cannot be reviewed; they may not become a baseline, a business conclusion, a paper result or a public chart |
| one `MANIFEST.json` was both the freeze and the record | split per C04 |

## Things v1 got wrong beyond the ten conditions

1. **`eyekb_core.py:21-23`** → the line is **`:20`**, and the repository copy's comment
   `# /mnt/D/EyeKB` is wrong for that copy. Recorded in §3 that comments cannot be evidence.
2. **"one implementation path"** (carried over from the earlier round) → narrowed: the four gates
   as shipped cannot select a repository path; that is not proof no other mechanism exists.
3. **`top3` is not one quantity.** GATE153 emits `[[class, rank_position]]`, GATE82 emits
   `[[label, value]]`. Both are kept exactly as emitted, so a comparison cannot silently become a
   comparison of two different quantities (§5.3, §14.4).
4. **Four archived configurations, not one.** `build_migration_baseline.py:44-51` defines `ON_P`,
   `ON_A`, `OFF_P`, `OFF_A`; the `P`/`A` suffix is the state guard, the `ON`/`OFF` prefix is the
   optic switch. Two of them set a switch the repository does not implement.

## Nothing added beyond scope

No fifth arm, no `ON_A` arm, no `OFF_*` simulation on the repository side, no cross-factor
code × data design, no third repetition, no separate knowledge base, no change to any core, gate or
scoring logic. Qualifying runs remain 16: 2 gates × 4 arms × 2 processes.