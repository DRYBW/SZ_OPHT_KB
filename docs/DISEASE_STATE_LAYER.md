# The disease-state layer

Two different questions get asked of a single-cell cluster, and most reference atlases answer only
the first:

1. **What cell is this?** — identity. Answered by the marker libraries and by `query_marker`.
2. **What state is this cell in?** — disease or pathological program. Answered by this layer and by
   `query_cell_state` / `query_disease_state`.

CellTypist and scType build their references from healthy tissue, so their label sets contain no
disease-conditional categories: the identity survives, the state is invisible. This layer is a
literature-curated answer to the second question. It is deliberately kept separate from the identity
libraries — a state annotates an identity and never replaces one, and nothing here enters any
identity score, ranking or label decision.

## Files

| File | What it is |
|---|---|
| `kb/markers/markers_states_v1_disease.json` | seven state programs with their claim records and four contamination flags |
| `kb/markers/markers_states_v2.5_disease.json` | 34 disease × state entries over 9 diseases and 13 state programs, 243 genes |
| `kb/markers/markers_states_v2.5_disease.json.sha256` | the authoritative digest of the shipped library |
| `kb/markers/markers_states_v2.5_disease.json.provenance.sha256` | what it was built from: upstream digest, per-gene test source, assembly script digest |
| `mcp_server/eyekb_states.py` | the query surface; reads only these files, never `MARKER_LIBS` |

Earlier versions (v2, v2.1–v2.4) ship beside the current one so that every revision recorded inside
the library can be checked against a file. The library is append-only: a new version never rewrites
an old one, and each version's digest is recorded in a sidecar rather than inside itself, because a
digest field written into a file cannot cover the file that contains it.

## How each entry was built

For every (disease, state, parent identity) triple, the corpus was scanned for text passages in which
all three occur, restricted to passages that state a marker relationship (a gene named as expressed,
as a marker, as stained, or as mRNA) rather than merely listed in a mutation table. A gene enters an
entry when at least **2 papers** support it; it is **tier A** at **3 or more papers**.

Specificity is assigned from how many entries use a gene, not from how convincing a panel looks:

- `state_restricted` — used by at most 2 entries
- `state_shared` — used by 3 or more
- `pan_disease_generic` — used across most entries (`TNF`, `C3`, `NLRP3` …); these cannot be used to
  claim specificity for any one disease

## The enrichment test, and why every entry is graded twice

Being mentioned in three papers is not the same as being concentrated in that disease-state. Each
gene therefore also gets a binomial upper-tail test: of `n` eligible papers, `k` mention the gene in
this disease-state, against `p0`, the gene's own rate across the whole corpus. `q` is Benjamini-
Hochberg within the entry, over exactly the entry's own gene list.

The eligible pool `n` is where a defect was found and fixed, and it is reported both ways:

- **faithful pool** (`core_status`) — every paper that names the disease, the state and the parent
  identity counts, whether or not it names any gene. This is the definition the method states.
- **gene-gated pool** (`core_status_gene_gated`) — the older definition, which additionally required
  the paper to name at least one vocabulary gene.

Removing the gate raises `n` by 3 to 96 papers per entry (median +21) and drops 48 genes that the
older pool called enriched. A gene that passes only under the older pool is labelled `gated_only` in
its own record and is excluded from `core_genes_enriched`: a claim that moves when the denominator
is corrected is not one to lean on. Both gradings are returned by every query, so the sensitivity is
never hidden.

Grading legend: `enriched` (at least one tier-A gene passes), `enriched_cautioned` (the only passing
gene is a symbol the library marks as ambiguous), `enriched_needs_review` (the only passing gene is a
mutation-listing gene such as `PRPF31`, whose mentions are mutation tables), `tier_a_only` (tier-A
genes exist but none passes), `none` (no tier-A gene at all).

## What this layer cannot do

- **It is not a classifier.** `evidence_type` is `literature_curated_not_independently_validated`.
  No panel here has been shown to discriminate a disease state in an independent cohort. The
  project's own three-cohort attempt failed outright: one cohort had no usable pairs, one was
  age-confounded, one reversed sign on its own control gene.
- **Ten of the 34 entries have no core gene** after grading. This is a property of how the
  literature is written, not of a threshold, and it was measured rather than assumed: across those
  ten entries, 58 of the 73 genes sitting at exactly two supporting papers appear in additional
  eligible papers — papers that do discuss the disease, the state and the parent cell type — but
  never in a passage that states a marker relationship. Co-location in one passage is the standard
  this layer holds to, so a gene mentioned elsewhere in the same paper is not promoted. Treat those
  entries as topic pointers, not as evidence of a state.
- **Shared inflammatory genes carry no specificity.** `TNF` supports 32 of the 34 entries and `C3`
  18; they are flagged `pan_disease_generic` precisely so that they are not used as evidence for a
  particular disease.
- **Gene symbols collide with English words and protein families.** Mining filters a 102k English
  word list, a collision list of protein families and cell abbreviations, and an identity-anchor set,
  and requires marker context. `SRY` was removed for this reason: 61 of its 71 mentions are the
  spelled-out form of the SOX family, not the Y-chromosome gene.

## Verifying what you have

```bash
# every shipped library verifies against its own sidecar
cd kb/markers && for f in markers_states_v*.json; do sha256sum -c "$f.sha256"; done

# the query surface answers, and the two gradings both appear
python -c "
import sys; sys.path.insert(0, 'mcp_server')
import eyekb_states as s
r = s.query_disease_state(disease='glaucoma', state='microglia')
e = r['entries'][0]
print(r['library'], e['core_status'], e['core_status_gene_gated'], e['n_eligible_papers'])
"
```

The library records, per gene, the papers that support it (`pmids`), its tier, its specificity class,
its pool verdict, and the test statistics; per entry, the corpus version and its verified digest, the
mining thresholds, and an append-only revision history including the alternatives that were tried and
rejected.
## The judged evidence layer, and why single-paper claims are marked (v2.7)

Four construction rounds kept failing the same bar: a gene had to be reported as measured
expression **in that parent identity** by **at least two independent primary papers**.
Across 568 adjudicated sentences (30 + 20 + 13 packages) exactly **one** gene cleared it
inside a single candidate: `C3`, optic neuritis x astrocyte reactivity x astrocyte
(PMID 31292459 and 34487221 - two papers, direction supported by one of them).

v2.7 therefore does not widen the bar. It opens a **separate, labelled layer** for the
evidence that exists below it.

| key | content | counted in published coverage |
|---|---|---|
| `disease_states` | the same 34 entries, byte-identical to v2.6 | yes |
| `judged_candidates` | 18 candidates, 42 gene claims, each carrying its tier | **no** |
| `judged_evidence` | the adjudication standard, tier definitions, counts, source digests | no |

The separation is deliberate. Merging the new candidates into `disease_states` would have
moved 34 to 52 and silently invalidated every published count on this layer, with no way
to attribute the change. The gate `check_judged_evidence_layer.py` enforces the isolation:
`disease_states` and `gene_index` must hash-match v2.6 exactly, and each entry is re-hashed
individually so a failure names the entry that moved.

### Two tiers, and what each one may be used for

| tier | definition | candidates | genes |
|---|---|---:|---:|
| `dual_paper_judged` | >= 2 independent primary papers | 1 | 1 |
| `single_paper_unreplicated` | exactly 1 paper, **not replicated** | 18 | 41 |

30 of the 42 claims carry a direction (up/down). **12 carry none**: those papers proved the
transcript was detected in that cell, not that it changed. Writing "upregulated" for those
rows is a factual error, not a wording preference.

None of the 18 candidates is one of the 34 registered entries
(`candidates_already_registered_in_disease_states = 0`). Nothing here upgrades a published
entry; the layer is additive.

### What counts as evidence, and what does not

A claim counts only when all three hold: the adjudicator classified the sentence as
`expression_observation`; the source was an independent primary study; and the paper is
distinct from every other paper counting toward the same candidate and gene.

Never counted: `review_only`, `duplicate_of:<pmid>`, a preprint counting on its own, any
sentence whose section is References or undeterminable. Retry fragments (`REPLY_batch*.partial-*.md`)
are excluded - the 30-package round produced 22 duplicated rows in a retry fragment, which
would otherwise have inflated paper counts.

### Marking grammar (mandatory wherever these genes are used)

```
<TIER> | <N> independent paper(s): <PMIDS> | direction: <DIRECTION_STATUS_TEXT>
```

`DIRECTION_STATUS_TEXT` is either `reported UP|DOWN (from the counting papers)` or
`not reported (detection only, no change claimed)`.

A single-paper row must not contain `shown to be`, `consistent across studies`, `validated`,
`replicated`, `two papers`, or `multiple studies`. It should read as
"one paper reports ..." or "single source, not replicated".
`check_annotation_marking.py` recomputes every marking from the library (so a hand-edited
count or pmid fails) and scans the remaining fields for replicated-sounding wording.

### Machine cautions are flags, not re-adjudication

Nine rows carry `machine_cautions`; the tier does not change:

- `identity_anchor_like` - CD68, TMEM119, MERTK, BEST1, TJP1, VIM, MYH9: better at saying
  *what the cell is* than *what state it is in*
- `symbol_alias` - CD103 is an alias; canonical symbol is ITGAE
- `non_coding` - OIP5-AS1 is a lncRNA

### Verifying

```bash
cd kb/markers && sha256sum -c markers_states_v2.7_disease.json.sha256
python -c "
import sys; sys.path.insert(0, 'mcp_server')
import eyekb_states as s
r = s.query_disease_state(disease='optic neuritis', state='astrocyte_reactivity')
j = r['judged_evidence']
print(r['library'], j['n_candidates'], j['candidates'][0]['evidence_tier'])
print([(g['symbol'], g['n_independent_papers'], g['pmids']) for g in j['candidates'][0]['genes']])
"
```

`query_disease_state` returns this layer under `judged_evidence`, always with
`layer_role = literature_pointer_only`, `not_part_of_published_denominator = true`, and
`not_usable_for_identity_assignment = true`. A disease that exists only in this layer
(optic neuritis, RP, myopia, dry eye, keratitis, graft, corneal neovascularisation) resolves
instead of returning "unknown disease", and the answer carries `resolved_note` saying so.

## v2.8: judged candidates registered as entries

The judged layer used to be a pointer only. As of `markers_states_v2.8_disease.json` the 18
judged candidates are registered as 17 appended entries (34 -> 51). The published 34 entries
are byte-identical to v2.7; the appended ones are not.

What the appended entries are, and are not:

- every one carries `evidence_tier = single_paper_unreplicated` (or `mixed_dual_and_single`
  for the one entry that has a dual-paper gene), a `validation_status` line, the pmids behind
  each gene, and the direction as reported or not reported;
- none of them has been through the corpus enrichment test, so `core_status` is
  `single_paper_only` and `enrichment_test` says it was not run;
- coverage is reported in two separate blocks, `coverage` (34 enrichment-tested entries) and
  `coverage_merged` (17 appended), because adding them into one number would imply all 51
  passed the enrichment test.

The core-evidence ratio therefore reads 18/51 = 35.3% instead of 18/34 = 52.9%. That is not a
drop in quality; it is the denominator finally counting the entries that rest on one paper.

The identity scorer still never reads this library. `check_registered_single_paper_entries.py`
enforces all of the above, and its negative tests reject nine kinds of tampering.

Querying is unchanged in shape:

```bash
python3 - <<'PY'
import sys; sys.path.insert(0, 'mcp_server')
import eyekb_states as s
for q in ('dry eye', 'myopia', 'optic neuritis'):
    r = s.query_disease_state(q)
    print(q, r['library'], r['n_results'],
          [e.get('evidence_tier') for e in r['entries']])
PY
```
