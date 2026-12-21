#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pre-flight safety check for the stable library identity wave (Q2 LIBID, card t_fa9e461c).

Run this BEFORE any fail-loud release: every marker library that can be loaded must have
  (1) a resolvable stable identity  — an in-file `library_id` (or a compat-map entry while the
      deprecation window is open), and
  (2) a concept-kind sidecar v2 block keyed by that library_id,
  (3) its declared `scope_tissues` readable under that identity (field semantics unchanged).
The default `all` route must have zero missing blocks, otherwise making the sidecar fail-loud
would turn `library=all` queries into hard failures (Q2_DESIGN.md §4).

Usage:
  python3 scripts/preflight_lib_check.py [shadow_root] [out_tsv]
    shadow_root  directory that holds mcp_server/ + kb/markers/ (default: this repository root)
    out_tsv      optional; when given the per-library table is written there (stdout always
                 receives the summary JSON line)

Exit codes: 0 = 17/17 identity + 17/17 v2 block + default-all missing 0; 2 = otherwise.
(W5e-1 card t_706d8f99: 12 -> 17 registered libraries: lensiris_v11 / holefill_v12 / onfibro_v13 /
subtype_v14 / cl56_v15 joined MARKER_LIBS; their whitelists stay empty.)
Stdlib only, read-only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(HERE)
LIB_MARKERS = 17


def default_all_names(kb):
    """Which libraries the default `all` route loads right now (mirror of _load_marker_dbs)."""
    names = ["retina", "membrane", "retina_interneuron"]
    for fn_attr, extra_attr in (("_v6_act_enabled", "V6_DEFAULT_LIBS"),
                                ("_k9_act_enabled", "K9_DEFAULT_LIBS"),
                                ("_antseg_act_enabled", "ANTSEG_DEFAULT_LIBS"),
                                ("_optic_v12_act_enabled", "OPTIC_V12_DEFAULT_LIBS"),
                                ("_choroid_v16_act_enabled", "CHOROID_V16_DEFAULT_LIBS"),
                                ("_onfibro_act_enabled", "ONFIBRO_DEFAULT_LIBS"),
                                ("_subtype_act_enabled", "SUBTYPE_DEFAULT_LIBS"),
                                ("_cl56_act_enabled", "CL56_DEFAULT_LIBS")):
        fn = getattr(kb, fn_attr, None)
        extra = getattr(kb, extra_attr, ())
        if fn is not None and fn():
            names = names + list(extra)
    return names


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    shadow = args[0] if len(args) > 0 else DEFAULT_ROOT
    out_tsv = args[1] if len(args) > 1 else ""

    sys.path.insert(0, os.path.join(shadow, "mcp_server"))
    import eyekb_core as kb  # noqa: E402

    allnames = default_all_names(kb)
    mk = str(kb.MARKER_DIR) if hasattr(kb, "MARKER_DIR") else os.path.join(shadow, "kb", "markers")
    sc1_path = os.path.join(mk, "_concept_kind_sidecar_v1.json")
    sc2_path = os.path.join(mk, "_concept_kind_sidecar_v2.json")
    cmap_path = os.path.join(mk, "_library_id_compat_map_v1.json")
    sc1 = json.load(open(sc1_path, encoding="utf-8")).get("libs", {}) if os.path.exists(sc1_path) else {}
    sc2 = json.load(open(sc2_path, encoding="utf-8")).get("libs", {}) if os.path.exists(sc2_path) else {}
    cmap = json.load(open(cmap_path, encoding="utf-8")).get("basename_to_id", {}) if os.path.exists(cmap_path) else {}

    rows = []
    for name, path in kb.MARKER_LIBS.items():
        p = str(path)
        base = os.path.basename(p)
        d = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
        lid = d.get("library_id") if isinstance(d.get("library_id"), str) else ""
        rows.append({
            "config_key": name,
            "file_basename": base,
            "in_file_library_id": lid or "",
            "in_compat_map": base in cmap,
            "identity_resolvable": bool(lid) or base in cmap,
            "in_default_all": name in allnames,
            "scope_tissues_declared": ",".join(d.get("scope_tissues") or []),
            "sidecar_v1_block_by_basename": base in sc1,
            "sidecar_v2_block_by_id": (lid in sc2) if lid else False,
            "n_markers": len(d.get("markers") or {}),
        })

    cols = list(rows[0].keys())
    table = "\t".join(cols) + "\n" + "".join("\t".join(str(r[c]) for c in cols) + "\n" for r in rows)
    if out_tsv:
        with open(out_tsv, "w", encoding="utf-8") as f:
            f.write(table)

    default_rows = [r for r in rows if r["in_default_all"]]
    summary = {
        "shadow_root": shadow,
        "registered": len(rows),
        "default_all_loaded": [r["config_key"] for r in default_rows],
        "n_default_loaded": len(default_rows),
        "with_in_file_library_id": sum(1 for r in rows if r["in_file_library_id"]),
        "identity_resolvable": sum(1 for r in rows if r["identity_resolvable"]),
        "v2_block_present": sum(1 for r in rows if r["sidecar_v2_block_by_id"]),
        "v1_block_by_basename": sum(1 for r in rows if r["sidecar_v1_block_by_basename"]),
        "default_loaded_missing_identity": [r["config_key"] for r in default_rows
                                            if not r["identity_resolvable"]],
        "default_loaded_missing_v1_sidecar": [r["config_key"] for r in default_rows
                                              if not r["sidecar_v1_block_by_basename"]],
        "default_loaded_missing_v2_sidecar": [r["config_key"] for r in default_rows
                                              if not r["sidecar_v2_block_by_id"]],
        "orphan_sidecar_v1_keys": sorted(set(sc1) - {r["file_basename"] for r in rows}),
    }
    ok = (summary["identity_resolvable"] == len(rows)
          and summary["v2_block_present"] == len(rows)
          and not summary["default_loaded_missing_identity"]
          and not summary["default_loaded_missing_v2_sidecar"])
    summary["verdict"] = "PASS" if ok else "FAIL"
    print(json.dumps(summary, ensure_ascii=False))
    if not out_tsv:
        print(table, end="")
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
