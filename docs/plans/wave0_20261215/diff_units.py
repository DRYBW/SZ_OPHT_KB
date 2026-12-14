#!/usr/bin/env python3
"""Function-level inventory and differ for the two eyekb_core.py forks.

Wave 0 referee artifact. Read-only: both inputs are opened but never written.

Definitions used (each defined exactly once, used everywhere below):
  unit        = one top-level FunctionDef / AsyncFunctionDef in the module body
  body_hash   = sha256 of ast.dump(unit, include_attributes=False)
                -> ignores line numbers, comments, formatting. Two units with the
                same body_hash are semantically identical modulo whitespace.
  sig_hash    = sha256 of (args + returns + decorator_list) dumped the same way
  mod_hash    = sha256 of ast.dump(Module(body=[non-unit statements]),
                include_attributes=False) -> module-level code other than functions
  changed     = unit present on both sides with different body_hash

Outputs JSON. Every number in the report is derived from this file, nothing typed by hand.
"""
import ast
import hashlib
import json
import sys

REPO = "/home/ubuntu/EYEKB_REPO/mcp_server/eyekb_core.py"
LIVE = "/mnt/D/EyeKB/mcp_server/eyekb_core.py"


def dump(node):
    return hashlib.sha256(
        ast.dump(node, include_attributes=False).encode()
    ).hexdigest()


def split(src):
    """Return (units dict name->info, non-unit statements, total lines)."""
    tree = ast.parse(src)
    units = {}
    rest = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            sig = ast.Module(
                body=[ast.arguments(
                    posonlyargs=node.args.posonlyargs,
                    args=node.args.args,
                    vararg=node.args.vararg,
                    kwonlyargs=node.args.kwonlyargs,
                    kw_defaults=node.args.kw_defaults,
                    kwarg=node.args.kwarg,
                    defaults=node.args.defaults,
                ), node.returns or ast.Constant(None)]
                + list(node.decorator_list),
                type_ignores=[],
            )
            units[node.name] = {
                "lineno": node.lineno,
                "end_lineno": node.end_lineno,
                "nlines": node.end_lineno - node.lineno + 1,
                "body_hash": dump(ast.Module(body=node.body, type_ignores=[])),
                "sig_hash": dump(sig),
                "n_stmts": len(node.body),
                "n_calls": sum(1 for n in ast.walk(node) if isinstance(n, ast.Call)),
                "n_names": len({n.id for n in ast.walk(node) if isinstance(n, ast.Name)}),
                "n_str": sum(1 for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str)),
                "dupe": node.name in units,
            }
        else:
            rest.append(node)
    mod_hash = dump(ast.Module(body=rest, type_ignores=[]))
    return units, mod_hash, len(src.splitlines())


def main():
    out = {"repo_path": REPO, "live_path": LIVE}
    sides = {}
    for key, path in (("repo", REPO), ("live", LIVE)):
        src = open(path, encoding="utf-8").read()
        units, mod_hash, nlines = split(src)
        sides[key] = (units, mod_hash, nlines)
        out[key] = {
            "sha256": hashlib.sha256(src.encode()).hexdigest(),
            "bytes": len(src.encode()),
            "lines": nlines,
            "units": len(units),
            "module_level_hash": mod_hash,
        }

    ru, _, _ = sides["repo"]
    lu, _, _ = sides["live"]
    rn, ln = set(ru), set(lu)

    only_repo = sorted(rn - ln)
    only_live = sorted(ln - rn)
    both = sorted(rn & ln)
    changed = [n for n in both if ru[n]["body_hash"] != lu[n]["body_hash"]]
    same = [n for n in both if ru[n]["body_hash"] == lu[n]["body_hash"]]
    sig_only = [n for n in both if ru[n]["sig_hash"] != lu[n]["sig_hash"]]

    detail = []
    for n in sorted(set(changed) | set(only_repo) | set(only_live)):
        r = ru.get(n, {})
        l = lu.get(n, {})
        detail.append({
            "unit": n,
            "status": ("only_repo" if n in only_repo else
                       "only_live" if n in only_live else "changed"),
            "repo_lines": r.get("nlines"),
            "live_lines": l.get("nlines"),
            "delta_lines": (l.get("nlines", 0) - r.get("nlines", 0))
            if n in ru and n in lu else None,
            "repo_stmts": r.get("n_stmts"),
            "live_stmts": l.get("n_stmts"),
            "repo_calls": r.get("n_calls"),
            "live_calls": l.get("n_calls"),
            "sig_changed": n in sig_only,
            "repo_body_hash": r.get("body_hash", "")[:12],
            "live_body_hash": l.get("body_hash", "")[:12],
            "repo_lineno": r.get("lineno"),
            "live_lineno": l.get("lineno"),
        })

    out["summary"] = {
        "units_repo": len(ru),
        "units_live": len(lu),
        "identical_body": len(same),
        "changed_body": len(changed),
        "only_repo": len(only_repo),
        "only_live": len(only_live),
        "signature_changed": len(sig_only),
        "module_level_identical": sides["repo"][1] == sides["live"][1],
        "identity_ratio": round(len(same) / max(1, len(rn | ln)), 4),
    }
    out["only_repo"] = only_repo
    out["only_live"] = only_live
    out["changed"] = changed
    out["changed_with_signature_change"] = sig_only
    out["detail"] = detail
    out["repo_units"] = {k: {kk: vv for kk, vv in v.items()} for k, v in ru.items()}
    out["live_units"] = {k: {kk: vv for kk, vv in v.items()} for k, v in lu.items()}

    dest = sys.argv[1] if len(sys.argv) > 1 else "FUNCTION_DIFF.json"
    with open(dest, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)

    s = out["summary"]
    print(f"repo {s['units_repo']} units / live {s['units_live']} units")
    print(f"identical body      : {s['identical_body']}")
    print(f"changed body        : {s['changed_body']}")
    print(f"only in repo        : {s['only_repo']}  {only_repo}")
    print(f"only in live        : {s['only_live']}  {only_live}")
    print(f"signature changed   : {s['signature_changed']}  {sig_only}")
    print(f"module-level same   : {s['module_level_identical']}")
    print(f"identity ratio      : {s['identity_ratio']}")


if __name__ == "__main__":
    main()