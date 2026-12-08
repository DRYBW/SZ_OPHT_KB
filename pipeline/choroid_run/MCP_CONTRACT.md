# MCP contract for the choroid reference run

The pipeline does not read the knowledge base directly. It calls three MCP tools, supplied by
`mcp_server/` in this repository, and every call is logged so a run can be audited without
re-running it.

## Where the log lives

`run1/mcp_calls.jsonl` — one JSON object per call, written by the pipeline:

```json
{"tool": "query_marker", "args": {"genes": "['Rpe65', ...]", "tissue": "choroid"}, "secs": 0.13, "ok": true}
```

Recorded fields: `tool`, `args`, `secs`, `ok`. Nothing about the response body is stored; the
consumed part lands in the per-cluster evidence JSON.

## The three tools

| Tool | Parameters the run uses | Purpose |
|---|---|---|
| `get_tissue_composition` | `species`, `tissue` | expected cell-type composition for the tissue, used to build the composition check |
| `query_marker` | `genes` (a list, passed as a string), `tissue` | marker evidence for a candidate cell type |
| `search_literature` | `cell_type`, `species`, `tissue`, `query`, `top_k` | literature passages supporting a candidate |

Signatures are defined in `mcp_server/server.py` (`search_literature` line 202, `query_marker`
line 461, `get_tissue_composition` line 506) over `mcp_server/eyekb_core.py`.

## What the reference run actually called

From `run1/mcp_calls.jsonl` of the 2026-12-08 run:

| Tool | Calls | Failures |
|---|---:|---:|
| `search_literature` | 40 | 0 |
| `query_marker` | 23 | 0 |
| `get_tissue_composition` | 1 | 0 |
| **total** | **64** | **0** |

## Behaviour the report depends on

1. **Cross-species input clears the named ranking.** A mouse query returns
   `no_named_ranking_for = mouse_input` rather than a ranked human cell-type list. The pipeline
   therefore does not read a mouse call as a label; it carries the abstention into the evidence
   and uses the ortholog panel path instead. Any replacement server must either reproduce this
   abstention or state a different contract explicitly — silently returning a human list for
   mouse input would change every downstream call.

2. **Composition may be absent.** `get_tissue_composition` for this species/tissue returns no
   rows (the KB holds no mouse-choroid composition baseline). The report records
   "Not available" per cluster rather than inferring a baseline. A composition record measured
   from the same dataset is written separately as an archive and is explicitly barred from being
   used as the check for that dataset.

3. **Literature may be empty.** A candidate with no retrieved passage is normal; the panel says
   so. Absence is not treated as negative evidence.

4. **Calls are per cluster, not batched.** The count scales with cluster count (23 clusters gave
   64 calls). Budget for that if the server is remote.

## Replacing the server

Point the pipeline at another MCP endpoint and keep the three tool names and parameter shapes.
The run does not hard-code URLs; it uses the client configured for the session. If the
replacement changes any of the four behaviours above, record it in the run record — the
knowledge-base channel's calls are part of what the comparison letters mean.

## Version anchor

- server entry: `mcp_server/server.py`
- core: `mcp_server/eyekb_core.py`
- tool names are stable across this repository's history; the `args` shapes above are what the
  reference run sent and are logged verbatim in `mcp_calls.jsonl`