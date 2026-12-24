#!/usr/bin/env python3
"""01_precondition_probe.py — P-3 precondition: for the 105 entries in all ∪ retina_dev,
report per entry whether it has a registry row in repo v1, a wiki page (same matcher as
build_link_registry), a working mcp route (query_marker answers), and a skill trigger.

Read-only. Writes evidence/PRECONDITION_105.tsv + summary.
"""
import json
import re
import sys
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
sys.path.insert(0, str(REPO / "mcp_server"))
sys.path.insert(0, str(REPO / "kb" / "link_registry" / "scripts"))
import eyekb_core as core            # noqa: E402
import build_link_registry as blr    # noqa: E402

OUT = Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX")

rows = [json.loads(l) for l in (REPO / "kb/link_registry/LINK_REGISTRY_v1.jsonl").read_text().splitlines() if l.strip()]
have = {r["entry_id"] for r in rows if r.get("source_kind") == "marker_library"}

libs = core._load_marker_dbs("all")
have_libs = {n for n, _, _ in libs}
for extra in blr.REGISTRY_EXTRA_LIBS:
    if extra not in have_libs:
        libs = libs + core._load_marker_dbs(extra)
dev_libs = core._load_marker_dbs("retina_dev")
libs = libs + dev_libs

wiki, wiki_spans = blr.wiki_index()

recs = []
for name, lib_path, data in libs:
    mk = data.get("markers") or {}
    for cls, genes in mk.items():
        if not isinstance(genes, list):
            continue
        genes = [g for g in genes if isinstance(g, str)]
        eid = f"{name}::{cls}"
        # same matcher as build_link_registry
        phrase = cls.replace("_", " ").lower()
        label_norm = blr._norm(cls)
        strict_re = re.compile(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])")
        loose_res = [re.compile(r"(?<![a-z0-9])" + re.escape(w.lower()) + r"(?![a-z0-9])")
                     for w in re.split(r"[_\s]+", cls) if len(w) >= 5]
        hits, loose_only, variant_only = [], [], []
        for rel, txt in wiki.items():
            if strict_re.search(txt):
                hits.append(str(rel))
            elif len(label_norm) > 3 and label_norm in wiki_spans.get(rel, ()):
                variant_only.append(str(rel))
            elif any(rx.search(txt) for rx in loose_res):
                loose_only.append(str(rel))
        kind = "strict" if hits else ("variant" if variant_only else ("loose" if loose_only else "absent"))
        n_wiki = len(hits) + len(variant_only) + len(loose_only)
        # route
        try:
            r = core.query_marker(cell_type=cls, library=name)
            route_found = bool(r.get("found"))
            route_n_markers = len(r.get("markers") or {})
        except Exception as exc:
            route_found, route_n_markers = False, f"ERR {exc}"
        recs.append(dict(entry_id=eid, library=name, cell_type=cls, n_genes=len(genes),
                         in_v1=int(eid in have), wiki_kind=kind, n_wiki_pages=n_wiki,
                         route_found=int(route_found), route_markers=route_n_markers))

hdr = ["entry_id", "library", "cell_type", "n_genes", "in_v1", "wiki_kind", "n_wiki_pages",
       "route_found", "route_markers"]
with (OUT / "evidence/PRECONDITION_105.tsv").open("w", encoding="utf-8") as fh:
    fh.write("\t".join(hdr) + "\n")
    for r in recs:
        fh.write("\t".join(str(r[h]) for h in hdr) + "\n")

missing = [r for r in recs if not r["in_v1"]]
print(f"entries enumerated: {len(recs)} (all∪retina_dev∪extras)  in_v1: {sum(r['in_v1'] for r in recs)}")
print(f"missing from v1: {len(missing)}")
for r in missing:
    print("  ", r["entry_id"], "wiki=", r["wiki_kind"], r["n_wiki_pages"], "route=", r["route_found"], r["route_markers"])
print("missing with zero wiki pages:", [r["entry_id"] for r in missing if r["n_wiki_pages"] == 0])
print("missing with route_found=0:", [r["entry_id"] for r in missing if not r["route_found"]])
print("existing entries with zero wiki pages:", [r["entry_id"] for r in recs if r["in_v1"] and r["n_wiki_pages"] == 0])
print("libraries in scope:", sorted({r["library"] for r in recs}))
