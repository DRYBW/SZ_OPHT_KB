#!/usr/bin/env python3
"""Classify every changed line between the two forks as code / comment / blank.

Why: a changed docstring or an extracted helper is not a behaviour change, but a changed
expression is. Wave 0 needs that separation before anything is called a "wave".

Definitions (defined once):
  code line    = a diff line that is not blank and whose stripped form does not start with '#'
                 and is not inside a docstring block (tracked by a simple triple-quote state
                 machine over the whole unit).
  comment line = stripped form starts with '#' (after excluding lines inside a docstring)
  blank line   = empty after strip
A unit is code-different iff it has >=1 code line in the diff.

Output: CODE_DELTA.json
"""
import ast
import json
import difflib

REPO = "/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py"
LIVE = "/mnt/D/EyeKB/mcp_server/eyekb_core.py"


def units(path):
    src = open(path, encoding="utf-8").read()
    lines = src.splitlines()
    out = {}
    for n in ast.parse(src).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out[n.name] = lines[n.lineno - 1:n.end_lineno]
    return out


def docstring_line_numbers(lines):
    """Line indexes (0-based, relative to the slice) that sit inside a docstring or are its quotes."""
    marker = set()
    in_doc = False
    quote = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not in_doc:
            for q in ('"""', "'''", 'r"""', "r'''"):
                if s.startswith(q):
                    if s.count(q) >= 2 and len(s) > len(q) * 2 - 2:
                        pass
                    if s.count(q[1:] if q.startswith("r") else q) >= 2 and len(s) > 3:
                        marker.add(i)
                        break
                    in_doc = True
                    quote = q[-3:]
                    marker.add(i)
                    break
        else:
            marker.add(i)
            if quote and quote in s:
                in_doc = False
                quote = None
    return marker


def classify(name, rlines, llines):
    rdoc = docstring_line_numbers(rlines)
    ldoc = docstring_line_numbers(llines)
    sm = difflib.SequenceMatcher(None, rlines, llines)
    code, comment, blank, doc = [], [], [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        for idx in range(i1, i2):
            ln = rlines[idx]
            if idx in rdoc:
                doc.append(ln)
            elif not ln.strip():
                blank.append(ln)
            elif ln.strip().startswith("#"):
                comment.append(ln)
            else:
                code.append(ln)
        for idx in range(j1, j2):
            ln = llines[idx]
            if idx in ldoc:
                doc.append(ln)
            elif not ln.strip():
                blank.append(ln)
            elif ln.strip().startswith("#"):
                comment.append(ln)
            else:
                code.append(ln)
    return {
        "unit": name,
        "code_lines": len(code),
        "comment_lines": len(comment),
        "docstring_lines": len(doc),
        "blank_lines": len(blank),
        "code_different": len(code) > 0,
        "code_sample": [s.strip() for s in code[:14]],
    }


def main():
    R = units(REPO)
    L = units(LIVE)
    rows = []
    for name in sorted(set(R) & set(L)):
        if R[name] == L[name]:
            continue
        rows.append(classify(name, R[name], L[name]))
    rows.sort(key=lambda r: -r["code_lines"])
    dest = "out/CODE_DELTA.json"
    json.dump(rows, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    hdr = f"{'unit':30s} {'code':>5s} {'cmt':>5s} {'doc':>5s} {'blank':>6s}  verdict"
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        v = "CODE DIFFERS" if r["code_different"] else "no code change"
        print(f"{r['unit']:30s} {r['code_lines']:5d} {r['comment_lines']:5d} "
              f"{r['docstring_lines']:5d} {r['blank_lines']:6d}  {v}")
    cd = sum(1 for r in rows if r["code_different"])
    print(f"\n{cd} of {len(rows)} changed units differ in CODE; "
          f"{len(rows) - cd} differ only in comments/docstrings/whitespace")


if __name__ == "__main__":
    main()