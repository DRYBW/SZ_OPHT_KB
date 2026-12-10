#!/usr/bin/env python3
"""Single-source check for marker-label -> Cell Ontology mappings.

Why this exists
---------------
A hand-typed dictionary in an analysis script once said ``"MG": "microglial cell"``.
The knowledge base aligns ``MG`` to CL:0000636 Mueller cell.  That one string moved
1,281 cells (12.7% of the example dataset) from the conflict class into the concordant
class and changed a headline number from 37.2% to 49.9%.  The table was right; the code
was wrong.

The rule enforced here
----------------------
kb/markers/markers_cl_alignment_v2_unified.json is the only place where a marker label is
bound to a cell type.  Any other place that spells the binding out by hand must agree with
that table; a conflict is an error.  Code that needs the mapping reads the table at run
time (see demo_gse165784/build_comparison.py::load_kb_alignment).

Usage
-----
    python pipeline/checks/check_cl_mapping_sources.py
    python pipeline/checks/check_cl_mapping_sources.py --selftest
    python pipeline/checks/check_cl_mapping_sources.py --roots pipeline mcp_server -v

Exit code 0 = clean, 1 = at least one hand-typed mapping disagrees with the table.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

CL_ID = re.compile(r"^CL:\d{7}$")
CJK = re.compile(r"[\u3400-\u9fff]")
SKIP_DIRS = {"__pycache__", ".git", "tests", "test", "docs", "node_modules", ".mypy_cache",
             "plans"}
TABLE_REL = Path("kb/markers/markers_cl_alignment_v2_unified.json")


def norm(s):
    return re.sub(r"[\s_\-]+", " ", s.strip().lower())


def load_table(root):
    with open(Path(root) / TABLE_REL, encoding="utf-8") as f:
        d = json.load(f)
    return {k: {"cl_id": v.get("cl_id"), "cl_label": v.get("cl_label"),
                "status": v.get("status")} for k, v in d["labels"].items()}


def iter_py(roots):
    for root in roots:
        root = Path(root)
        if root.is_file() and root.suffix == ".py":
            yield root
            continue
        for p in root.rglob("*.py"):
            if any(part in SKIP_DIRS for part in p.parts):
                continue
            yield p


def dict_pairs(node):
    pairs = []
    for k, v in zip(node.keys, node.values):
        if isinstance(k, ast.Constant) and isinstance(k.value, str) and \
                isinstance(v, ast.Constant) and isinstance(v.value, str):
            pairs.append((k.value, v.value))
    return pairs


def scan_file(path, table, findings):
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8", errors="replace"))
    except SyntaxError as exc:
        findings.append((str(path), 0, "SYNTAX", "unparsable: %s" % exc.msg, ""))
        return
    for node in ast.walk(tree):
        if not isinstance(node, ast.Dict):
            continue
        pairs = dict_pairs(node)
        if len(pairs) < 2:
            continue
        hits = [(k, v) for k, v in pairs if k in table]
        if len(hits) < max(2, len(pairs) // 2):
            continue
        for k, v in hits:
            if CJK.search(v) or not v.strip():
                continue
            rec = table[k]
            if CL_ID.match(v.strip()):
                if rec["cl_id"] and v.strip() != rec["cl_id"]:
                    findings.append((str(path), node.lineno, k,
                                     "typed id %s but the table says %s" % (v, rec["cl_id"]),
                                     rec["cl_label"] or ""))
                continue
            label = rec["cl_label"] or ""
            if label and norm(v) != norm(label):
                findings.append((str(path), node.lineno, k,
                                 "typed label %r but the table says %r" % (v, label), label))


def run(roots, table, verbose=False):
    findings = []
    files = list(iter_py(roots))
    for f in files:
        scan_file(f, table, findings)
    if verbose:
        print("scanned %d python files" % len(files))
    return findings, len(files)


SELFTEST_BAD = 'KB = {"MG": "microglial cell", "T": "T cell", "Rod": "rod photoreceptor cell"}\n'
SELFTEST_GOOD = ('import json\n'
                 'T = json.load(open("kb/markers/markers_cl_alignment_v2_unified.json"))["labels"]\n'
                 'KB = {k: v["cl_label"] for k, v in T.items()}\n'
                 'KB_CN = {"MG": "\u7f26\u52d2\u80f6\u8d28\u7ec6\u80de", "T": "T\u7ec6\u80de"}\n')


def selftest():
    import os
    tmp = Path("/tmp/cl_check_selftest")
    tmp.mkdir(parents=True, exist_ok=True)
    bad = tmp / "bad_example.py"
    good = tmp / "good_example.py"
    bad.write_text(SELFTEST_BAD, encoding="utf-8")
    good.write_text(SELFTEST_GOOD, encoding="utf-8")
    root = Path(__file__).resolve().parents[2]
    table = load_table(root)
    f_bad, _ = run([bad], table)
    f_good, _ = run([good], table)
    ok = len(f_bad) == 2 and {x[2] for x in f_bad} == {"MG", "Rod"} and not f_good
    print("selftest:", "PASS" if ok else "FAIL")
    print("  historical bug file -> %d finding(s): %s" % (len(f_bad), [x[2] for x in f_bad]))
    print("  table-driven file   -> %d finding(s)" % len(f_good))
    if not ok:
        for x in f_bad + f_good:
            print("   ", x)
    os.remove(bad)
    os.remove(good)
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--roots", nargs="*", default=None)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)
    root = Path(__file__).resolve().parents[2]
    if args.selftest:
        return selftest()
    roots = [Path(r) for r in (args.roots or [root / "pipeline", root / "kbkit",
                                              root / "reports", root / "mcp_server"])]
    roots = [r for r in roots if r.exists()]
    table = load_table(root)
    findings, n = run(roots, table, args.verbose)
    if not findings:
        print("PASS: %d files scanned, every label->CL mapping agrees with %s" % (n, TABLE_REL))
        return 0
    print("FAIL: %d hand-typed mapping(s) disagree with %s" % (len(findings), TABLE_REL))
    for path, line, key, msg, _ in findings:
        print("  %s:%s  %s: %s" % (path, line, key, msg))
    return 1


if __name__ == "__main__":
    sys.exit(main())
