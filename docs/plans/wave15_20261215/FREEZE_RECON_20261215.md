# Freeze-time identity reconciliation — Wave 1.5-A

Candidate text: `PREREG_WAVE15A_v3_13.md` = `4549467242e17d205c4f91e62e51d6b1acf40ef10444dee3b84ad47e50cebc9d`  
Manifest: `FROZEN_INPUTS.json` = `c1ff942f01d25efef535c7c3c7ffcbca734b544db44319c49c50e5dfab0b897b`  
Objects: **30** — compared **29**, not compared **0**, mismatch **1**

| object | registered | measured now | verdict |
|---|---|---|---|
| `preregistration` | `a0778dc31ac8c625…` | `a0778dc31ac8c625…` | **match** |
| `preregistration_candidate` | `—` | `4549467242e17d20…` | **not_registered** |
| `tools.observer` | `abe1e4d96165e574…` | `abe1e4d96165e574…` | **match** |
| `tools.canonicaliser` | `55e08bfc2a2c73f3…` | `55e08bfc2a2c73f3…` | **match** |
| `tools.decide` | `e0285eb04d5b50ca…` | `991e1b9a4a700a3c…` | **mismatch** |
| `extractor` | `41035227f08579c9…` | `41035227f08579c9…` | **match** |
| `extractor_validation` | `7414817e6ab6be39…` | `7414817e6ab6be39…` | **match** |
| `expected_identity.g153` | `d185635209b40311…` | `d185635209b40311…` | **match** |
| `expected_identity.g82` | `d1a7885c5fbb1a92…` | `d1a7885c5fbb1a92…` | **match** |
| `s1.serving/calllog.py` | `182de99d626af086…` | `182de99d626af086…` | **match** |
| `s1.serving/eyekb_core.py` | `1ac69fdbfff16af5…` | `1ac69fdbfff16af5…` | **match** |
| `s1.serving/eyekb_states.py` | `431074a4dcbcfef8…` | `431074a4dcbcfef8…` | **match** |
| `s1.serving/eyekb_tree_matrix.py` | `e03b51fae52002ca…` | `e03b51fae52002ca…` | **match** |
| `s1.serving/rewrite_cn.py` | `a582e705edab87f0…` | `a582e705edab87f0…` | **match** |
| `s1.serving/server.py` | `6a12f7aceb95b5bd…` | `6a12f7aceb95b5bd…` | **match** |
| `s1.serving/softflags.py` | `a2c6aebdfa454c1d…` | `a2c6aebdfa454c1d…` | **match** |
| `s1.serving/species_route.py` | `c3610c19701430cc…` | `c3610c19701430cc…` | **match** |
| `s1.serving/tree_matrix_helper.py` | `bc761d3ba6d73933…` | `bc761d3ba6d73933…` | **match** |
| `s1.serving/verify_db_path_guard.py` | `751b4badd5977729…` | `751b4badd5977729…` | **match** |
| `s1.repository/__init__.py` | `26bcce0f2b2da8ea…` | `26bcce0f2b2da8ea…` | **match** |
| `s1.repository/__main__.py` | `33b86d851ad85ba2…` | `33b86d851ad85ba2…` | **match** |
| `s1.repository/calllog.py` | `182de99d626af086…` | `182de99d626af086…` | **match** |
| `s1.repository/corpus_stats.py` | `5de5e966d9ac0a8f…` | `5de5e966d9ac0a8f…` | **match** |
| `s1.repository/eyekb_core.py` | `f6e199257e068be5…` | `f6e199257e068be5…` | **match** |
| `s1.repository/eyekb_states.py` | `b4c35eaa3518ca5d…` | `b4c35eaa3518ca5d…` | **match** |
| `s1.repository/ontology_layer.py` | `bc9dc1460120bd04…` | `bc9dc1460120bd04…` | **match** |
| `s1.repository/rewrite_cn.py` | `a582e705edab87f0…` | `a582e705edab87f0…` | **match** |
| `s1.repository/server.py` | `d6fe0edd778c9e20…` | `d6fe0edd778c9e20…` | **match** |
| `s1.repository/softflags.py` | `a2c6aebdfa454c1d…` | `a2c6aebdfa454c1d…` | **match** |
| `s1.repository/species_route.py` | `c3610c19701430cc…` | `c3610c19701430cc…` | **match** |

## Scope notes

- The four gate originals and both protected cores are not registered in this manifest; their identities are registered by §5.1 and are checked by facts 6 / 32 at run time, not here.
- A matching SHA-256 establishes that the two byte strings are currently identical. It does not establish that the historical artefacts were produced by this program (the extractor record's `historical_provenance` bound).
- `not_compared` objects were not read; no verdict is inferred for them.
