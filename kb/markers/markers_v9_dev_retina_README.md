---
title: Human fetal/developing retina dev panel (library retina_dev) — entry guide
created: 2026-12-23
updated: 2026-12-23
type: guide
tags: [markers, retina_dev, fetal_developing, dev_panel]
source_library: kb/markers/markers_v9_dev_retina.json
library_id: eyekb.markers.dev_retina
version: v9.1-dev-panel-20261002
card: t_05e9bfb0
---

# Human fetal/developing retina dev panel (`library=retina_dev`)

`retina_dev` is the human fetal/developing retina precursor panel
(`kb/markers/markers_v9_dev_retina.json`, version `v9.1-dev-panel-20261002`, 14 entries,
development stage 9–24 weeks post-fertilisation). It is reachable **by explicit library routing only**
(`query_marker(cell_type=..., library="retina_dev")`) and is never merged into the default `all`
route in any state: these are development-specific classes with no adult counterpart, and mapping
them into the adult 10-class vocabulary is prohibited (see `kb/baselines/retina__fetal_developing.md`).

The panel is an identity panel for a fetal/developing sample. A class name here is a
**development-specific** class, not an adult label, and an entry that is present in this panel does
not by itself establish that a query belongs to the fetal stage.

## Entries (14)

| entry | key markers (first 8 of the panel) | note |
|---|---|---|
| `RPC_early` | FOXP2, CRB1, RORB, PTPRZ1, COL4A2, TCF4, HES6, EZH2 | early retinal progenitor |
| `RPC_late` | GLI3, FOXP2, LGR4, CRB1, EZH2, RORB, TCF4, FOXN4 | late retinal progenitor |
| `NRPC_early` | TCF4, HES6, RORB, CHD7, CKB, MIB1, WDR72, MAGI1 | early neural (non-photoreceptor) progenitor |
| `NRPC_late` | VIM, ZEB1, HES6, RORB, OTX2, PROX1, SMAD2, CRB1 | late neural progenitor |
| `TAC_proliferating` | SOX2, PCNA | transit-amplifying proliferating |
| `Rod_precursor` | RCVRN, AIPL1, NRL, NR2E3, RP1, EYS, NTM, ADGRV1 | rod lineage precursor |
| `Cone_precursor` | OTX2, DCT, PRDM1, EYS, ROBO2, ADGRV1, CERKL, GPC6 | cone lineage precursor |
| `BC_precursor` | (no panel recorded) | registered gap, stated with its reason |
| `AC_precursor` | TCF4, HIF1A, NRP1, ST18, … | amacrine lineage precursor |
| `HC_precursor` | PROX1, ONECUT1, ONECUT2, NTRK2, … | horizontal lineage precursor |
| `RGC_precursor` | GAP43, ELAV4, ISL1, TUBB3, … | retinal ganglion lineage precursor |
| `glia_precursor` | (no panel recorded) | registered gap, stated with its reason |
| `RPE_fetal` | (no panel recorded) | registered gap, stated with its reason |
| `Retinal_Proliferating` | PCNA, MKI67, TOP2A, UBE2C, … | proliferating retinal cells |

`RPC_late` and `NRPC_late` are the two late progenitor entries of this panel; the three entries
without a recorded panel (`BC_precursor`, `glia_precursor`, `RPE_fetal`) are gaps in the source
library, not missing documentation.

## Consumption

- Route: `query_marker(cell_type="<entry>", library="retina_dev")`.
- Evidence trail: `explain_annotation(cell_type="<entry>")` (the link registry carries one row per
  entry, with the five links: page, citations, route, skill, and the textbook layer where present).
- Discipline: disclosure only — an entry here must not be fed into any score, weighting, ranking or
  confidence measure (service-level red line, `mcp_server/server.py`).
