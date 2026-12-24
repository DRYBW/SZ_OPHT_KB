#!/usr/bin/env python3
"""update_summary_v2.py — re-take the knowledge-entry-level tail of
kb/link_registry/out/ANNOTATION_EVIDENCE_SUMMARY_v1.md against registry v2 (card t_05e9bfb0, P-3).

The cluster-level block at the top is copied byte-for-byte: it comes from a run panel that is not
shipped, so it cannot be re-generated and nothing in this card moves it. Everything from
"## How checkable is a citation" onward is re-computed by the same rule the shipped table quotes:

  a citation counts as checkable when the cited paper's own full text states at least one of the
  entry's top-8 panel genes (the shipped full-text symbol index, word-boundary match);
  "found by the index rather than the label search" = evidence_source == "gene index (full text)".
"""
import json
import subprocess
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
REG = REPO / "kb/link_registry/LINK_REGISTRY_v2.jsonl"
GENE_INDEX = REPO / "kb/link_registry/out/GENE_PAPER_INDEX_v1.tsv"
SUMMARY = REPO / "kb/link_registry/out/ANNOTATION_EVIDENCE_SUMMARY_v1.md"
MARK = "## How checkable is a citation (knowledge-entry level)"


def load_index():
    gidx = {}
    with GENE_INDEX.open(encoding="utf-8") as fh:
        head = fh.readline().rstrip("\n").split("\t")
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if len(p) < len(head):
                continue
            gidx.setdefault(p[1], set()).add(p[0])
    return gidx


def table(rows, gidx):
    per_lib = {}
    for r in rows:
        panel = {g.upper() for g in (r.get("genes_top") or [])}
        e = per_lib.setdefault(r["library"], {"entries": 0, "cit_rows": 0, "checkable": 0,
                                              "by_index": 0, "entries_with": 0})
        e["entries"] += 1
        hit_any = False
        for c in r.get("citations") or []:
            e["cit_rows"] += 1
            if gidx.get(str(c.get("pmid")), set()) & panel:
                e["checkable"] += 1
                hit_any = True
                if c.get("evidence_source") == "gene index (full text)":
                    e["by_index"] += 1
        e["entries_with"] += int(hit_any)
    return per_lib


def main():
    rows = [json.loads(l) for l in REG.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if r.get("source_kind") == "marker_library"]
    gidx = load_index()
    per_lib = table(rows, gidx)
    tot = {k: sum(v[k] for v in per_lib.values()) for k in
           ("entries", "cit_rows", "checkable", "by_index", "entries_with")}
    lines = ["| library | entries | citation rows | rows whose paper states a marker gene | "
             "of those, found by the index rather than the label search | entries with at least one "
             "checkable citation |",
             "|---|---|---|---|---|---|"]
    for lib in sorted(per_lib, key=lambda x: (-per_lib[x]["entries"], x)):
        v = per_lib[lib]
        pct = 100 * v["checkable"] / max(v["cit_rows"], 1)
        lines.append(f"| {lib} | {v['entries']} | {v['cit_rows']} | {v['checkable']} ({pct:.0f}%) | "
                     f"{v['by_index']} | {v['entries_with']}/{v['entries']} |")
    pct = 100 * tot["checkable"] / max(tot["cit_rows"], 1)
    lines.append(f"| **total** | **{tot['entries']}** | **{tot['cit_rows']}** | "
                 f"**{tot['checkable']} ({pct:.0f}%)** | **{tot['by_index']}** | "
                 f"**{tot['entries_with']}/{tot['entries']}** |")

    circ = subprocess.run(["/home/ubuntu/training-venv/bin/python3",
                           str(REPO / "kb/link_registry/scripts/audit_link_circularity.py"),
                           str(REG)], capture_output=True, text=True, check=True).stdout.strip()
    circ_read = {}
    for ln in circ.splitlines():
        if ":" in ln:
            circ_read[ln.split(":")[0].strip()] = ln.split(":", 1)[1].strip()
    key_b = "B. reachable excluding the registry's own rendered appendix"
    circ_txt = ("%s marker entries, %s reachable at all, %s reachable excluding this registry's own "
                "rendered appendix, %s relying on that appendix alone." % (
                    circ_read.get("entries", "?"), circ_read.get("A. reachable at all", "?"),
                    circ_read.get(key_b, "?"),
                    circ_read.get("of which rely only on that appendix", "?")))

    cur = SUMMARY.read_text(encoding="utf-8")
    head = cur[:cur.index(MARK)]
    tail = [
        MARK, "",
        "A citation counts as checkable when the cited paper's own full text states at least one of "
        "the marker genes of the entry. Same rule applied before and after the full-text index is "
        "wired in.", "",
    ] + lines + [
        "",
        "Table re-taken 2026-12-23 against `LINK_REGISTRY_v2.jsonl` (card t_05e9bfb0): the registry "
        "now covers the whole scope (`all` ∪ `retina_dev`, 108 marker entries), every citation "
        "carries its chunk text, and the rows carry the corpus they were built against. The earlier "
        "columns (80 entries / 3,993 rows) belonged to registry v1 and were left on disk untouched. "
        "The version of this table that preceded the 2026-10-25 re-take read 2,106 citation rows / "
        "1,241 checkable; those row counts were already stale when written. Two libraries entered "
        "after that reading (`onfibro_v13`, `cl56_v15`) and three more with registry v2 "
        "(`choroid_v16`, `optic_nerve_v12`, `retina_dev`).",
        "",
        "Before the index (read at the 2026-10-21 full-text-index wave): 1,489 rows, 624 checkable "
        "(41.9%), 361 distinct papers, 75/80 entries.",
        "After (same wave): 2,106 rows, 1,241 checkable (58.9%), 497 distinct papers, 78/80 entries.",
        "The paper-level detail, with the chunk and section where each marker was found, is in "
        "`ANNOTATION_EVIDENCE_APPENDIX_v1.md` (machine-readable twin: the `.tsv`).",
        "",
        "## Registered gaps",
        "",
        "- Five entries record **no panel at all** in their source library (`face_v6::Fibroblast`, "
        "`face_v6::Myofibroblast`, `retina_dev::BC_precursor`, `retina_dev::glia_precursor`, "
        "`retina_dev::RPE_fetal`), so nothing about them can be checked against a paper's text; "
        "their citations stay at the label level.",
        "- Marker genes that occur nowhere in the corpus are listed in the gene index provenance "
        "(`out/GENE_PAPER_INDEX_v1.json`, `genes_without_hits`).",
        "- Re-taken 2026-12-23, same change as the table above: the current reading of "
        "`scripts/audit_link_circularity.py LINK_REGISTRY_v2.jsonl` is: " + circ_txt,
        "",
        "These are disclosure readings. Nothing here feeds a score, a weighting or a ranking.",
    ]
    SUMMARY.write_text(head + "\n".join(tail) + "\n", encoding="utf-8")
    (Path("/mnt/D/EyeKB/plans/coord_20261223/EVIDCH_FIX/post/SUMMARY_TABLE_v2.json")).write_text(
        json.dumps({"per_library": per_lib, "total": tot, "table_markdown": lines,
                    "circularity": circ_txt}, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(tot))
    print(circ_txt)


if __name__ == "__main__":
    main()
