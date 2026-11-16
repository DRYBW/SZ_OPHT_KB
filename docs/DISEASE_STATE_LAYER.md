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