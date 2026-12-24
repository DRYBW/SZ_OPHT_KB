# Linkage spine — how a knowledge entry stays connected

A knowledge entry is only useful if a reader can follow the trail from a cell-type name to the
papers behind it. This directory holds the link registry that makes that trail explicit, plus the
rule that keeps it from rotting.

## The five links

Every entry carries five fields. A field that is empty is a **dead end**: a reader arrives and
cannot go further.

| field | question it answers | source |
|---|---|---|
| `entry_id` / `library` | which knowledge base does this entry belong to | the marker library the entry lives in |
| `genes_top` / `n_genes` | what identifies this cell type here | the curated marker panel |
| `wiki_pages` | where is this written up for humans | pages under `kb/` |
| `pmids` / `citations` | which papers back it | the literature corpus shipped with this knowledge base |
| `mcp_route` | how does a client fetch it programmatically | `query_marker(...)` / `explain_annotation(...)` |

`book_anchors` is a sixth, optional field: the textbook edition and page the definition comes
from, when the definition is anatomical rather than transcriptional.

## Checking a citation, not just reading it

A citation is only worth something if a reader can open the paper and see the evidence. Each
citation therefore carries `genes_in_text` — the marker genes of that entry which occur in the
cited paper's **own full text** — plus `evidence_locator`, the chunk and section where the first of
them was found, and `evidence_source`, which says whether the paper came from the corpus search or
was found through the gene index.

`chunk` is the text itself: the first 200 characters of the chunk the locator names. Every citation
carries one — the gene-index route used to leave it empty, which returned a PMID and a locator with
no words to read (2,429 of 3,993 records in registry v1). `chunk` is corpus text with runs of
whitespace collapsed to one space and nothing else changed, so the sentence a reader sees is the
paper's own sentence.

`evidence_locator` is a legacy string (`"<chunk_type>:<k> @ <section>"`). Its `:k` is the chunk's
ordinal in the paper's own chunk sequence — **not** a paragraph number: reading it as "the k-th
paragraph" resolved 236 of 617 records (38.2%). The machine-readable form is three fields:
`evidence_chunk_type`, `evidence_chunk_ordinal` (that ordinal) and `evidence_section` (the section
of the chunk the locator names — the section in the legacy string is the alphabetically first
section among the gene's chunks in that paper, kept only for compatibility).

Every row also carries `built_against_corpus`: `{db, chunks, chunk_file_sha256, retrieval_flags}` —
the corpus the locators were drawn from, plus the retrieval switches in force during the build. The
linkage gate re-resolves every locator against the corpus it is given (see below).

The index behind this is `out/GENE_PAPER_INDEX_v1.tsv`, built by `scripts/build_gene_paper_index.py`.
It scans every chunk of the shipped corpus and records, per (gene, paper), how often and where the
symbol occurs. The match rule is deliberately narrow: a standalone uppercase token bounded by
non-alphanumerics, dashed and undashed spellings both accepted, no case folding and no substring
matching. A false "this paper mentions our marker" would be worse than a miss, so `AC` is not
allowed to match `RAC1`.

The index is built against the same library the retrieval service resolves as its default
(`EYEKB_DB_DIR`, then the pointer's `role: default` entry), so a citation marked verified is one
`search_literature` can also resolve.

## How many papers back an entry

An entry's citation list is built in three passes, and each citation records which pass admitted it
in `evidence_tier`:

| tier | how the paper got here |
|---|---|
| `corpus search` | the label query or a gene-anchored query returned it |
| `top_ranked` | the gene index found it, and it is among the eight strongest candidates for the entry |
| `panel_genes_2_plus` | the gene index found it below that cut, but the paper's **body** text states at least two of the entry's panel genes and its own tissue label matches the entry's tissue |

Before the third pass existed, a paper could state three of an entry's marker genes in its own body
text and still not be citable, purely because eight other papers ranked higher. The bar for the
third pass is deliberate rather than a rank cut-off: two panel genes from the same entry, in body
text rather than an abstract, in the same tissue. A single shared symbol is common enough to be a
coincidence, and the index records abstract-only mentions, which are weaker evidence. If the corpus
metadata that carries tissue labels is missing, the third pass is skipped entirely rather than run
unchecked.

Widening the list this way moved the shipped registry from 2,106 citation rows over 497 papers to
3,735 rows over 803 papers. The two older passes are untouched: their rows and their counts are
identical before and after.

The reader-facing appendix prints only an entry's three strongest citations. The full list per entry
is in `LINK_REGISTRY_v1.jsonl`, which is what `explain_annotation` serves.

## The rule

`validate_linkage.py` fails whenever any entry has an empty citation list, no page, no route or no
skill entry point, and prints each dead end by name. It also fails when a citation is marked
gene-verified but the shipped index has no row for it — otherwise the flag could be asserted by
hand and nothing would notice. The gate exists because an unwritten page is invisible in review:
the entry still answers queries, so nothing looks broken until a reader tries to check it.

```bash
python3 validate_linkage.py      # exit 0 = every check below passed
python3 validate_linkage.py --registry <copy>            # same gate on another registry file
python3 validate_linkage.py --corpus <dir>               # re-resolve locators on a named corpus
```

The gate reads `LINK_REGISTRY_v2.jsonl` (the file `explain_annotation` serves; v1 stays on disk for
comparison). Every failure prints a check code:

| code | what it means |
|---|---|
| `L01 NO_EVIDENCE_LINK` … `L04 NO_SKILL_TRIGGER` | the five-link rule: no citation/source page, no wiki page, no MCP route, no skill entry point |
| `L05 WIKI_PAGE_MISSING_FILE` | a page path a row lists does not exist under `kb/` |
| `L06 ROUTE_NOT_ANSWERING` | the row's own `mcp_route` does not answer when re-issued |
| `L07 UNSUPPORTED_VERIFIED_CITATION` | a citation is flagged gene-verified but the shipped index has no such row |
| `C01 MISSING_ENTRY` | an entry of the scope (`all` ∪ `retina_dev`) has no registry row |
| `C02 ORPHAN_ROW` | a row names an entry that is neither in scope nor a declared extra |
| `C03 DUPLICATE_KEY` | the same `entry_id` appears more than once |
| `C04 SCOPE_UNENUMERABLE` | the loader could not be run (fail-closed, not a pass) |
| `P01 LOCATOR_UNRESOLVED` | a citation locator does not re-resolve on the corpus under test |
| `P02 CORPUS_UNPROVENANCED` | rows carry no `built_against_corpus` |
| `P03 CORPUS_ABSENT` | no corpus was resolvable, so the locator check could not run |

`C01` is what closes the blind spot the gate had before: it walked only the rows that already
existed, so 161/161 read as PASS while 25 entries of the scope had no row at all. Removing one row
that should be there must now fail the gate (`C01`), which is exercised as a reverse test.

Two further readings ship alongside the gate, because a single number hides the difference between
a written page and a generated one:

- `scripts/audit_link_circularity.py` — how many entries are reachable at all, versus how many are
  reachable **excluding the registry's own rendered appendix**. The appendix lists every label, so
  counting it as an entry's page is circular; the second number is the honest one.
- `scripts/measure_citation_verification.py` — the verified share of citations, before and after the
  gene index is wired in, scored by the same rule on both sides.

## Looking an entry up by its standard name

The registry is keyed by each library's own short name (`MG`, `Rod`, `BC`). A reader who instead
uses the **Cell Ontology** label for the same cell (`Mueller cell`, `retinal rod cell`, `amacrine
cell`) should land on the same record rather than being told the cell type is unknown. The service
resolves that through the alignment pinned in `kb/markers/markers_cl_alignment_v2_unified.json`, and
reports which route matched in `matched_by` (`library name` / `cell ontology label` / `partial
name`). This is a lookup widening only — it does not add, rename or merge any entry.

## Which libraries the registry covers

The registry's coverage scope is **`all` ∪ `retina_dev`** (105 entries): every library the default
answer route loads, plus `retina_dev`, the human fetal/developing retina panel, which is reachable
only by explicit routing (`library="retina_dev"`). The scope is enumerated from the service's own
loader (`eyekb_core._load_marker_dbs`), not from a list kept here.

In addition to the scope, the libraries named in `REGISTRY_EXTRA_LIBS` at the top of
`build_link_registry.py` are wired in — currently `cl56_v15`, a library registered **default-off**
(empty whitelist, reachable only by naming it) whose entries would otherwise be a dead end: a name
that exists in the knowledge base with no page, no route and no citation. Those out-of-scope
libraries are declared, with a reason, in `REGISTRY_SCOPE_EXCEPTIONS.json`; the gate fails on any
row that is neither in scope nor a declared exception. Wiring a default-off library into the
registry changes no answer, because the route is derived from the service's own whitelist and not
from this list.

## Rebuilding

```bash
python3 scripts/build_gene_paper_index.py    # gene -> paper index over the shipped corpus
python3 scripts/build_link_registry.py       # rebuild every row, using that index
python3 scripts/build_citation_appendix.py   # render the reader-facing appendix
python3 validate_linkage.py                  # the gate above
```

Run the index first: the registry consumes it. Citations come only from the local corpus — no
network access, so a rebuild reproduces the same PMIDs on any machine that ships the same library.

`build_link_registry.py` writes `LINK_REGISTRY_v2.jsonl`; `LINK_REGISTRY_v1.jsonl` is the frozen
previous generation and is not rewritten, so a rebuild can be compared row by row against it.

**Retrieval switches.** Two defaults of the retrieval service moved after v1 was built
(2026-10-27: the developmental-axis scope gate on the default adult face, and the same-study
preprint collapse). A rebuild with today's defaults therefore returns different papers for the same
query. The v1 field set is frozen by the regression gate, so the rebuild runs with both switches set
back to the v1-era behaviour:

```bash
EYEKB_SCOPE_EXCLUDE="" EYEKB_PREPRINT_DEDUP=0 python3 scripts/build_link_registry.py
```

and records the values it ran with in `built_against_corpus.retrieval_flags`, so no row pretends the
answer face never moved.

**The three builders consume each other, so rebuild to a fixed point.** The index's gene list is the
union of the registry's panels, and the registry's page matcher reads every page under `kb/`
including this registry's own rendered appendix. A single pass therefore lands on one of two states
depending on which side changed last. Run the pair in the order above and stop when
`build_link_registry.py` stops changing the registry (measured 2026-10-25: two passes, then stable;
the second pass moves nothing but the rows whose library was just added). `validate_linkage.py` and
`audit_link_circularity.py` are the two readings that say the fixed point is a good one: every entry
reachable end to end, and no entry reachable only through the appendix this registry generates.

## Evidence discipline

The registry is a **disclosure** surface. It reports where an annotation's support comes from; it
must not be used as an input to any score, weighting, ranking or confidence measure. The same
red line that applies to the retrieval service applies here.