#!/usr/bin/env python3
"""Assemble a read-only sandbox around one core build, using a data snapshot.

A sandbox is a directory whose layout matches what `eyekb_core.py` expects
(`EYEKB_ROOT = Path(__file__).resolve().parents[1]`), so the core resolves `kb/`, `clients/` and
its sibling modules from inside the sandbox and never touches the serving tree.

Layout produced:
    <sandbox>/mcp_server/{eyekb_core.py, softflags.py, species_route.py, rewrite_cn.py,
                          kbgov_vocab.json.gz}
    <sandbox>/kb       -> <snapshot>/kb        (read-only)
    <sandbox>/clients  -> <snapshot>/clients   (read-only)

Symlinked data is acceptable here because the target is an immutable snapshot with a recorded
tree hash, not a live directory.

Usage:
  build_sandbox.py <core_path> <sandbox_dir> <snapshot_dir> [--sibling-source DIR]
"""
import json
import os
import shutil
import sys

SIBLINGS = ("softflags.py", "species_route.py", "rewrite_cn.py", "kbgov_vocab.json.gz")


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    core, sandbox, snapshot = sys.argv[1], sys.argv[2], sys.argv[3]
    sibling_src = os.path.dirname(os.path.abspath(core))
    for i, a in enumerate(sys.argv):
        if a == "--sibling-source" and i + 1 < len(sys.argv):
            sibling_src = sys.argv[i + 1]

    if not os.path.isfile(os.path.join(snapshot, "TREE_SHA256")):
        raise SystemExit(f"{snapshot} is not a snapshot (no TREE_SHA256); run stage_snapshot.py first")

    os.makedirs(os.path.join(sandbox, "mcp_server"), exist_ok=False)
    dst = os.path.join(sandbox, "mcp_server", "eyekb_core.py")
    shutil.copyfile(core, dst)
    for f in SIBLINGS:
        shutil.copyfile(os.path.join(sibling_src, f), os.path.join(sandbox, "mcp_server", f))

    for part in ("kb", "clients"):
        os.symlink(os.path.join(os.path.abspath(snapshot), part), os.path.join(sandbox, part))

    tree = open(os.path.join(snapshot, "TREE_SHA256")).read().strip()
    info = {"core": os.path.abspath(core), "sandbox": os.path.abspath(sandbox),
            "snapshot": os.path.abspath(snapshot), "snapshot_tree_sha256": tree,
            "sibling_source": os.path.abspath(sibling_src)}
    json.dump(info, open(os.path.join(sandbox, "SANDBOX.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()