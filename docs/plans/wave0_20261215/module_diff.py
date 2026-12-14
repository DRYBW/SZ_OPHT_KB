#!/usr/bin/env python3
"""Module-level difference inventory, and which public entry points use each name.

A function with an identical AST can still behave differently because it reads a different module
constant, default list or registry. The function-level inventory cannot see that; this one can.

For each top-level binding (assignment, annotated assignment, import) on either side it records:
  - whether it exists on one side or both
  - the normalised AST hash of the value expression
  - for constants that are tuple/list literals, the literal members (so a whitelist change is
    readable without diffing code)
  - which public entry points reference the name anywhere in their body

Usage: module_diff.py [out.json]
"""
import ast
import hashlib
import json
import sys

REPO = "/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py"
LIVE = "/mnt/D/EyeKB/mcp_server/eyekb_core.py"


def h(node):
    return hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()


def literal_members(val):
    """If the value is a literal list/tuple/set/frozenset(...) of constants, return them."""
    if isinstance(val, (ast.List, ast.Tuple, ast.Set)):
        out = []
        for e in val.elts:
            if isinstance(e, ast.Constant):
                out.append(e.value)
            else:
                return None
        return out
    if isinstance(val, ast.Call) and isinstance(val.func, ast.Name) and val.func.id == "frozenset" \
            and val.args and isinstance(val.args[0], (ast.List, ast.Tuple, ast.Set)):
        return literal_members(val.args[0])
    return None


def module_bindings(path):
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    binds = {}
    other = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(node, ast.Assign):
            for t in node.targets:
                name = t.id if isinstance(t, ast.Name) else ast.dump(t)[:40]
                binds[name] = {"kind": "assign", "hash": h(node.value),
                               "members": literal_members(node.value),
                               "lineno": node.lineno}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            binds[node.target.id] = {"kind": "annassign",
                                     "hash": h(node.value) if node.value else "",
                                     "members": literal_members(node.value) if node.value else None,
                                     "lineno": node.lineno}
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                nm = a.asname or a.name
                binds[nm] = {"kind": "import", "hash": h(node), "members": None,
                             "lineno": node.lineno}
        else:
            other.append({"lineno": getattr(node, "lineno", None), "hash": h(node),
                          "src": ast.unparse(node)[:90]})
    return binds, other, len(src.splitlines())


def public_functions(path):
    src = open(path, encoding="utf-8").read()
    out = {}
    for n in ast.parse(src).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
            names = {x.id for x in ast.walk(n) if isinstance(x, ast.Name)}
            out[n.name] = names
    return out


def main():
    dest = sys.argv[1] if len(sys.argv) > 1 else "out/MODULE_DIFF.json"
    rb, ro, rl = module_bindings(REPO)
    lb, lo, ll = module_bindings(LIVE)
    rp, lp = public_functions(REPO), public_functions(LIVE)
    users = {}
    for fn, names in list(rp.items()) + [(k + "@live", v) for k, v in lp.items()]:
        for nm in names:
            users.setdefault(nm, set()).add(fn)

    rows = []
    for name in sorted(set(rb) | set(lb)):
        r, l = rb.get(name), lb.get(name)
        if r and l and r["hash"] == l["hash"]:
            status = "identical"
        elif r and l:
            status = "changed"
        elif r:
            status = "only_repo"
        else:
            status = "only_live"
        rows.append({
            "name": name, "status": status, "kind": (r or l)["kind"],
            "repo_members": r.get("members") if r else None,
            "live_members": l.get("members") if l else None,
            "used_by_public": sorted(users.get(name, [])),
        })

    changed = [x for x in rows if x["status"] != "identical"]
    out = {
        "repo": {"file": REPO, "module_bindings": len(rb), "other_statements": len(ro),
                 "lines": rl},
        "live": {"file": LIVE, "module_bindings": len(lb), "other_statements": len(lo),
                 "lines": ll},
        "n_bindings_union": len(set(rb) | set(lb)),
        "n_identical": len(rows) - len(changed),
        "n_changed_or_one_sided": len(changed),
        "only_repo": [x["name"] for x in rows if x["status"] == "only_repo"],
        "only_live": [x["name"] for x in rows if x["status"] == "only_live"],
        "changed": [x for x in rows if x["status"] == "changed"],
        "other_statements_only_repo": [o for o in ro if all(o["hash"] != p["hash"] for p in lo)],
        "other_statements_only_live": [p for p in lo if all(o["hash"] != o["hash"] for o in ro)],
        "rows": rows,
    }
    json.dump(out, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(f"module bindings: repo {len(rb)} / live {len(lb)} / union {out['n_bindings_union']}")
    print(f"identical {out['n_identical']}   changed-or-one-sided {out['n_changed_or_one_sided']}")
    print(f"\nonly in repo ({len(out['only_repo'])}): {out['only_repo']}")
    print(f"only in live ({len(out['only_live'])}): {out['only_live']}")
    print(f"\nchanged value ({len(out['changed'])}):")
    for x in out["changed"]:
        print(f"  {x['name']:28s} used_by={x['used_by_public']}")
        if x["repo_members"] is not None or x["live_members"] is not None:
            print(f"      repo members: {x['repo_members']}")
            print(f"      live members: {x['live_members']}")


if __name__ == "__main__":
    main()