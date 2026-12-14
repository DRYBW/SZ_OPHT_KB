#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wave 1: entry points and dependencies, as facts extracted from the files.

Read-only. Nothing here imports the modules it inspects and nothing is executed; the file is
parsed, so a `sys.path` change or an env read is reported where it is written, not where I
happen to remember it from.

Outputs ENTRY_DEPENDENCY_INVENTORY.json. Every row carries `read_at` (file:line) so a reader
can check the claim without trusting this script.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path("/home/ubuntu/EYEKB_REPO")
MIRROR = Path("/mnt/D/EyeKB")
OUT = REPO / "docs/plans/wave1_20261215"

# the objects the migration is about, plus the replay harness that claims to protect them
TARGETS = {
    "serving_core": MIRROR / "mcp_server/eyekb_core.py",
    "repo_core": REPO / "mcp_server/eyekb_core.py",
    "serving_server": MIRROR / "mcp_server/server.py",
    "repo_server": REPO / "mcp_server/server.py",
    "serving_states": MIRROR / "mcp_server/eyekb_states.py",
    "repo_states": REPO / "mcp_server/eyekb_states.py",
    "serving_tree_matrix": MIRROR / "mcp_server/eyekb_tree_matrix.py",
    "repo_tree_matrix": REPO / "mcp_server/eyekb_tree_matrix.py",
    "gate153": MIRROR / "plans/panel_ops_20261203/GATE153.py",
    "gate82": MIRROR / "plans/panel_ops_20261203/GATE82.py",
    "gate_run": MIRROR / "plans/panel_ops_20261203/gate_run.py",
    "guarded_runner": MIRROR / "plans/optic_v12_ab_20261214/run_gate_guarded.py",
    "anchor_script_head": REPO / "docs/plans/mem_tree_20261211/scripts/s13_anchor_ab.py",
    "anchor_script_fc00a3f": None,  # filled from git
    "anchor_layer": REPO / "pipeline/choroid_tree_engine/anchor_layer.py",
}


def sha256(p) -> str | None:
    p = Path(p)
    if not p.is_file():
        return None
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def scan(path: Path, text: str) -> dict:
    """Facts about one file: imports, path insertions, env reads, module-level side effects."""
    facts = {"path": str(path), "sha256": sha256(path), "bytes": len(text.encode()),
             "imports": [], "sys_path": [], "env_reads": [], "module_level_calls": [],
             "hardcoded_roots": [], "mutates_imported_module": []}
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        m = re.match(r"^(?:import|from)\s+([\w\.]+)", s)
        if m:
            facts["imports"].append({"module": m.group(1), "read_at": f"{path}:{i}"})
        if "sys.path.insert" in s or "sys.path.append" in s:
            facts["sys_path"].append({"line": s, "read_at": f"{path}:{i}"})
        for em in re.finditer(r'os\.environ(?:\.get)?\s*[\(\[]\s*["\']([A-Z0-9_]+)["\'](?:,\s*([^\)\]]+))?', s):
            facts["env_reads"].append({"var": em.group(1), "default": (em.group(2) or "").strip() or None,
                                       "read_at": f"{path}:{i}"})
        if "environ.pop(" in s:
            pm = re.search(r'environ\.pop\(\s*["\']([A-Z0-9_]+)["\']', s)
            if pm:
                facts["env_reads"].append({"var": pm.group(1), "default": "popped (unset for the run)",
                                           "read_at": f"{path}:{i}"})
        if re.search(r're\.search\(r?["\']\^?EYEKB', s) or 'startswith("EYEKB_' in s or "startswith('EYEKB_" in s:
            facts["env_reads"].append({"var": "EYEKB_* (prefix scan)", "default": None, "read_at": f"{path}:{i}"})
        if re.match(r'^(kb|eyekb_core)\._\w+\s*=', s) or re.match(r'^kb\.\w+\s*=', s):
            facts["mutates_imported_module"].append({"line": s, "read_at": f"{path}:{i}"})
        if re.match(r'^[A-Z_]+\s*=\s*(?:Path\()?["\']/', s) or "/mnt/D/EyeKB" in s and "=" in s and not s.startswith("#"):
            facts["hardcoded_roots"].append({"line": s[:120], "read_at": f"{path}:{i}"})
    # module-level calls (executed at import time) that touch the disk
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return facts
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            facts["module_level_calls"].append({"call": ast.unparse(node.value)[:120],
                                                "read_at": f"{path}:{node.lineno}"})
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            fn = ast.unparse(node.value.func)
            if any(k in fn for k in ("load", "open", "read", "gzip", "json")):
                facts["module_level_calls"].append({"call": ast.unparse(node.value)[:120],
                                                    "read_at": f"{path}:{node.lineno}"})
    return facts


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    blob = subprocess.run(["git", "-C", str(REPO), "show",
                           "fc00a3f:docs/plans/mem_tree_20261211/scripts/s13_anchor_ab.py"],
                          capture_output=True, check=True).stdout.decode()
    targets = {}
    for name, path in TARGETS.items():
        if name == "anchor_script_fc00a3f":
            continue
        if path is None or not Path(path).is_file():
            targets[name] = {"path": str(path), "missing": True}
            continue
        targets[name] = scan(Path(path), Path(path).read_text(errors="replace"))
    targets["anchor_script_fc00a3f"] = scan(Path("git:fc00a3f:s13_anchor_ab.py"), blob)

    # every EYEKB_* switch the serving core and the repo core read, with their defaults
    switches = {}
    for side in ("serving_core", "repo_core"):
        for e in targets[side].get("env_reads", []):
            switches.setdefault(e["var"], {}).setdefault(side, []).append(
                {"default": e["default"], "read_at": e["read_at"]})

    # module identity: does anything load the repo core at all?
    loaders = {}
    for name, f in targets.items():
        if "missing" in f:
            continue
        mods = {i["module"].split(".")[0] for i in f["imports"]}
        if "eyekb_core" in mods or "kb" in mods:
            loaders[name] = {"sys_path": f["sys_path"], "read_at": [i["read_at"] for i in f["imports"]
                                                                   if i["module"].startswith(("eyekb_core", "kb"))]}

    doc = {
        "created": "2026-12-15",
        "what_this_is": ("Wave 1 entry/dependency inventory: which entry point loads which file, what it reads at "
                         "import time, which switches decide behaviour, and whether the replay harness actually "
                         "passes through the object that is to be migrated"),
        "method": "files parsed with ast + line scan; nothing imported, nothing executed",
        "repo_head": subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                                    capture_output=True, text=True).stdout.strip(),
        "targets": targets,
        "switch_inventory": switches,
        "core_loaders": loaders,
    }
    p = OUT / "ENTRY_DEPENDENCY_INVENTORY.json"
    json.dump(doc, open(p, "w"), ensure_ascii=False, indent=1)
    print("wrote", p, "sha256", sha256(p))
    for name, f in targets.items():
        if "missing" in f:
            print(f"{name:24s} MISSING {f['path']}")
            continue
        print(f"{name:24s} sys.path={len(f['sys_path'])} env={len(f['env_reads'])} "
              f"modlevel={len(f['module_level_calls'])} mutates={len(f['mutates_imported_module'])}")
    print("loaders of core:", {k: v["sys_path"] for k, v in loaders.items()})


if __name__ == "__main__":
    main()