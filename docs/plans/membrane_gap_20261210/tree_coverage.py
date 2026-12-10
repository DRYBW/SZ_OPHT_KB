#!/usr/bin/env python3
"""Reference-tree coverage audit for the fibrovascular-membrane marker library.

Question this answers, without any hand typing: which of the membrane library's classes can the
registered RPE-v7 tree express at all, and where is it coarser than the class?

Four states, decided on the Cell Ontology graph (is_a closure), never on string similarity:

  exact    a leaf carries the same CL term as the class            -> the tree can state the class
  finer    a leaf is a descendant of the class                     -> the tree is more specific
  coarser  a leaf is an ancestor of the class                      -> the tree can only say the parent,
                                                                     so it cannot separate siblings
  none     no leaf shares the term or an ancestor/descendant       -> the tree cannot speak to it

Outputs TREE_COVERAGE.tsv next to this script. Every row is reproducible from the three input files
listed below; the script prints the sha256 of each so a reader can check the run.
"""
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
LIB = REPO / "kb/markers/markers_membrane_v1.json"
ALIGN = REPO / "kb/markers/markers_cl_alignment_v2_unified.json"
LEAF = REPO / "pipeline/choroid_tree_engine/leaf_to_cl_unified.tsv"
OBO = REPO / "kb/ontology/cl/releases/2026-06-08/cl-base.obo"
TREE = "RPE-v7"
OUT = Path(__file__).resolve().parent / "TREE_COVERAGE.tsv"


def parse_obo(path):
    terms, parents, cur = {}, defaultdict(set), {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line == "[Term]":
                cur = {}
            elif line.startswith("id: CL:"):
                cur["id"] = line[4:].strip()
            elif line.startswith("name: ") and cur.get("id"):
                terms[cur["id"]] = line[6:].strip()
            elif line.startswith("is_a: ") and cur.get("id"):
                raw = re.sub(r"\{.*?\}", "", line[6:].split("!")[0]).strip()
                if raw.startswith("CL:"):
                    parents[cur["id"]].add(raw)
            elif line == "" and cur.get("id"):
                cur = {}
    return terms, parents


def closure(cid, parents):
    seen, stack = set(), [cid]
    while stack:
        for p in parents.get(stack.pop(), ()):
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    terms, parents = parse_obo(OBO)
    lib = json.load(open(LIB, encoding="utf-8"))
    align = json.load(open(ALIGN, encoding="utf-8"))["labels"]
    leaves = {}
    with open(LEAF, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["tree_id"] == TREE and r["is_mapped"] == "True":
                leaves[r["cl_id"]] = r["leaf"]

    rows = []
    for name in lib["markers"]:
        rec = align.get(name) or {}
        cid = rec.get("cl_id")
        if not cid:
            rows.append({"class": name, "cl_id": "", "cl_label": "",
                         "state": "no CL term",
                         "leaf": "", "note": rec.get("reason") or "not in the alignment table"})
            continue
        same = [(lid, lf) for lid, lf in leaves.items() if lid == cid]
        finer = [(lid, lf) for lid, lf in leaves.items() if lid != cid and lid in closure(cid, parents)]
        coarser = [(lid, lf) for lid, lf in leaves.items() if cid in closure(lid, parents)]
        if same:
            state, hit, note = "exact", same, "leaf carries the same term"
        elif finer:
            state, hit, note = "finer", finer, "leaf is a descendant of the class"
        elif coarser:
            state, hit, note = ("coarser", coarser,
                                "leaf is an ancestor: the tree cannot separate this class from its "
                                "siblings under that ancestor")
        else:
            state, hit, note = "none", [], "no leaf shares the term or an ancestor/descendant"
        rows.append({"class": name, "cl_id": cid, "cl_label": rec.get("cl_label") or "",
                     "state": state,
                     "leaf": "; ".join(f"{lf}" for _, lf in hit),
                     "note": note})

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["class", "cl_id", "cl_label", "state", "leaf", "note"],
                           delimiter="\t")
        w.writeheader()
        w.writerows(rows)

    tally = defaultdict(int)
    for r in rows:
        tally[r["state"]] += 1
    print(f"tree {TREE}: {len(leaves)} mapped leaves")
    for r in rows:
        print(f"  {r['class']:<22} {r['state']:<12} {r['leaf'][:60]}")
    print("\n" + ", ".join(f"{k}={v}" for k, v in sorted(tally.items())))
    print("\ninputs:")
    for p in (LIB, ALIGN, LEAF, OBO):
        print(f"  {sha(p)[:16]}  {p}")
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()