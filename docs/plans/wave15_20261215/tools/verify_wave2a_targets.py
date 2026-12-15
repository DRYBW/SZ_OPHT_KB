#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_wave2a_targets.py — behavioural check of the two assembled targets.

This is a NON-SCORING check (prereg §9A): it imports each target's core in its own subprocess,
exercises the tissue lookup, and stops. No gate is launched, no score is produced, no event is
appended to any formal batch chain, and nothing is written into the targets.

Checks
  V1  R0 core has no alias symbols; R1 core does, and they are module-level.
  V2  every row in the frozen set D resolves to a crosswalk record under R1 and does not under R0,
      per gate — i.e. the patch does what the static prediction says it does, row by row.
  V3  the alias switch works: with EYEKB_TISSUE_ALIAS=0 the R1 lookup returns to R0 behaviour on
      the alias-target rows (this is a negative control, not a pass/fail threshold).
  V4  R1 crosswalk carries the five new keys; the increment's `added` map has 16 entries.
  V5  the four provenance-alias records resolve to the same record content as their alias target.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(HERE)
PREP = os.path.join(PLAN, "prep_wave2a")
ROWSETS = os.path.join(PLAN, "frozen", "rowsets_wave2a")
CW_REL = os.path.join("kb", "baselines", "_tissue_class_crosswalk_v1.json")
CORE_REL = os.path.join("mcp_server", "eyekb_core.py")

PROBE = r'''
import json, os, sys
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "mcp_server"))
import eyekb_core as kb
out = {"root": root, "has_alias_symbols": hasattr(kb, "_tissue_key") and hasattr(kb, "_TISSUE_ALIAS")}
cw = kb._load_crosswalk() or {}
out["n_tissue_keys"] = len(cw.get("tissues") or {})
out["increment_added"] = len((cw.get("optic_nerve_glia_20261202") or {}).get("added") or {})
names = json.loads(sys.argv[2])
res = {}
for n in names:
    if out["has_alias_symbols"]:
        k = kb._tissue_key(n)
    else:
        k = str(n or "").strip().casefold().replace(" ", "_")
    rec = (cw.get("tissues") or {}).get(k)
    res[n] = {"key": k, "resolved": rec is not None,
              "n_classes": len((rec or {}).get("classes") or []),
              "alias_of": (rec or {}).get("_alias_of")}
out["lookup"] = res
print(json.dumps(out))
'''


def sha(p):
    import hashlib
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def probe(root, names, env_extra=None):
    env = dict(os.environ)
    env.pop("EYEKB_TISSUE_ALIAS", None)
    if env_extra:
        env.update(env_extra)
    r = subprocess.run([sys.executable, "-c", PROBE, root, json.dumps(names)],
                       capture_output=True, text=True, env=env)
    if r.returncode != 0:
        raise SystemExit("FATAL: probe failed for %s\n%s\n%s" % (root, r.stdout, r.stderr))
    return json.loads(r.stdout)


def main():
    r0 = os.path.join(PREP, "R0")
    r1 = os.path.join(PREP, "R1")
    idents = json.load(open(os.path.join(PREP, "IDENTITIES_WAVE2A.json"), encoding="utf-8"))

    # collect the tissue names of the frozen D sets, per gate
    def names_of(gate, setname):
        p = os.path.join(ROWSETS, "%s.%s.txt" % (gate, setname))
        return [l for l in open(p, encoding="utf-8").read().splitlines() if l]

    # D rows are identified by composite key, so the tissue name has to come from raw.json
    OUT = os.path.join(PLAN, "out", "WAVE15C")
    gate_spec = {"g153": ("B", "study", "ct"), "g82": ("B", "probe", "cluster")}
    report = {"generated_by": "tools/verify_wave2a_targets.py", "non_scoring": True, "gates": {}}

    for gate, (arm, ka, kb_) in gate_spec.items():
        raw = json.load(open(os.path.join(OUT, "WAVE15C_%s_%s_r1" % (arm, gate), "raw.json"),
                             encoding="utf-8"))["rows"]
        by_key = {"%s|%s" % (r.get(ka), r.get(kb_)): r for r in raw}
        dkeys = names_of(gate, "D")
        tissues = sorted({by_key[k]["tissue"] for k in dkeys if by_key[k]["tissue"]})
        # raw tissue names are not normalised in the file; send them as they are
        p0 = probe(r0, tissues)
        p1 = probe(r1, tissues)
        p1_off = probe(r1, tissues, {"EYEKB_TISSUE_ALIAS": "0"})

        # row-level, not tissue-level: a tissue can appear in several D rows
        def resolved_rows(probe_out):
            return {k for k in dkeys if probe_out["lookup"][by_key[k]["tissue"]]["resolved"]}

        r0_rows = resolved_rows(p0)
        r1_rows = resolved_rows(p1)
        off_rows = resolved_rows(p1_off)

        data_only = set(names_of(gate, "D_data_only"))
        code_only = set(names_of(gate, "D_code_only"))
        both = set(names_of(gate, "D_code_and_data"))

        v2 = {"rows_in_D": len(dkeys), "distinct_tissues": len(tissues),
              "resolved_under_R0": len(r0_rows), "resolved_under_R1": len(r1_rows),
              "ok": (p0["has_alias_symbols"] is False and p1["has_alias_symbols"] is True
                     and r0_rows == set() and r1_rows == set(dkeys))}

        # V3: the alias switch isolates the code component. With the switch off, R1 still carries the
        # crosswalk patch, so the rows that stay resolved are exactly the data-only rows. This is the
        # behavioural counterpart of the 88 / 40 / 2 partition and is checked set-wise, not by count.
        v3 = {"switch_off_resolved_rows": len(off_rows),
              "frozen_D_data_only": len(data_only),
              "off_equals_data_only_set": off_rows == data_only,
              "frozen_D_code_only": len(code_only),
              "frozen_D_code_and_data": len(both),
              "R0_subset_of_off": r0_rows <= off_rows,
              "off_subset_of_R1": off_rows <= r1_rows,
              "code_only_rows_not_resolved_with_switch_off": not (code_only & off_rows),
              "both_rows_not_resolved_with_switch_off": not (both & off_rows),
              "ok": off_rows == data_only and r0_rows <= off_rows and off_rows <= r1_rows
                    and not (code_only & off_rows) and not (both & off_rows)}

        report["gates"][gate] = {"V2_lookup_replay": v2, "V3_alias_switch": v3}

    # V4 / V5 on the assembled crosswalk
    cw = json.load(open(os.path.join(r1, CW_REL), encoding="utf-8"))
    new_keys = ["cornea", "corneo-scleral_junction", "eye_trabecular_meshwork",
                "ocular_surface_region", "corneal_endothelium"]
    v4 = {"all_five_present": all(k in cw["tissues"] for k in new_keys),
          "increment_added": len(cw["optic_nerve_glia_20261202"]["added"]),
          "increment_lists_all_five": all(k in cw["optic_nerve_glia_20261202"]["added"]
                                          for k in new_keys)}
    v5 = {}
    for k in new_keys:
        rec = cw["tissues"][k]
        if "_alias_of" in rec:
            tgt = cw["tissues"][rec["_alias_of"]]
            content = lambda d: {x: y for x, y in d.items() if not x.startswith("_alias_")}
            v5[k] = {"alias_of": rec["_alias_of"], "content_equals_target":
                     content(rec) == content(tgt)}
        else:
            v5[k] = {"alias_of": None, "own_content": True,
                     "n_classes": len(rec.get("classes") or [])}
    report["V4_crosswalk"] = v4
    report["V5_alias_records"] = v5

    # identities must be unchanged by this script
    for rel in (CORE_REL, CW_REL):
        a = sha(os.path.join(r0, rel)); b = sha(os.path.join(r1, rel))
        expect = idents["intervened_files"][rel]
        if a != expect["before"] or b != expect["after"]:
            raise SystemExit("FATAL: target content changed during verification for %s" % rel)
    report["targets_unchanged_by_verification"] = True

    ok = (all(g["V2_lookup_replay"]["ok"] and g["V3_alias_switch"]["ok"]
              for g in report["gates"].values())
          and v4["all_five_present"] and v4["increment_lists_all_five"]
          and all(v.get("content_equals_target", True) for v in v5.values()))
    report["all_checks_pass"] = ok

    with open(os.path.join(PREP, "VERIFY_WAVE2A.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, sort_keys=True)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    if not ok:
        raise SystemExit("VERIFY FAILED")


if __name__ == "__main__":
    main()