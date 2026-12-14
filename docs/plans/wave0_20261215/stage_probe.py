#!/usr/bin/env python3
"""Probe: does an unrecognised development_stage literal reach the ADULT baseline?

Runs one core module in isolation and prints the response for a set of stage literals.
Read-only: get_tissue_composition only loads JSON baselines and returns a dict.

Usage: stage_probe.py <path-to-eyekb_core.py>
"""
import importlib.util
import json
import os
import sys

CORE = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(CORE)))  # siblings: softflags, species_route, rewrite_cn
spec = importlib.util.spec_from_file_location("core_probe", CORE)
mod = importlib.util.module_from_spec(spec)
sys.modules["core_probe"] = mod
spec.loader.exec_module(mod)

LITERALS = ["", "adult", "fetal", "developing", "postnatal", "organoid", "organoid_Day30", "Adult ", "retina?x"]
TISSUE = os.environ.get("PROBE_TISSUE", "RPE")
SPECIES = os.environ.get("PROBE_SPECIES", "human")
out = {"core": CORE, "module_file": mod.__file__, "tissue": TISSUE, "cases": {}}
for lit in LITERALS:
    try:
        r = mod.get_tissue_composition(SPECIES, TISSUE, "", lit)
    except Exception as e:  # noqa: BLE001 - a raise is itself a finding
        out["cases"][lit] = {"raised": f"{type(e).__name__}: {e}"}
        continue
    # Which tier actually answered? Reduce to the discriminating fields only.
    modes = sorted({str(x.get("mode") or x.get("organism_stage") or "?") for x in
                    (r.get("composition") or r.get("entries") or [])} ) if isinstance(r, dict) else []
    out["cases"][lit] = {
        "keys": sorted(r.keys()) if isinstance(r, dict) else None,
        "mode": r.get("mode") if isinstance(r, dict) else None,
        "request_stage": r.get("request_stage") if isinstance(r, dict) else None,
        "error": r.get("error") if isinstance(r, dict) else None,
        "stage_literal_present": bool(isinstance(r, dict) and "stage_literal" in r),
        "stage_literal": (r.get("stage_literal") if isinstance(r, dict) else None),
        "n_rows": len(r.get("composition") or r.get("entries") or []) if isinstance(r, dict) else None,
        "organisms": modes,
    }
print(json.dumps(out, ensure_ascii=False, indent=1))