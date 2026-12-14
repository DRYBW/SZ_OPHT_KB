#!/usr/bin/env python3
"""Diff the repository core against the core that actually serves production.

The runtime core lives only on the data mirror (/mnt/D/EyeKB/mcp_server/eyekb_core.py). It is not
an object in this repository's git database, so no checkout reproduces it. This script produces
the evidence for that claim and the two-directional function inventory.

Usage:
    diff_fork.py [--live PATH] [--repo PATH] [--json OUT]

Every number in FORK_INVENTORY.md comes from here; re-run to refresh.
"""
import argparse
import collections
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys

DEF = re.compile(r"^\s*def\s+(\w+)", re.M)
KEYWORDS = ["onfibro", "cl56", "subtype_v14", "subtype", "abstain", "composition", "citation",
            "fallback_widen", "specrank", "tissue_alias", "org_demote", "optic_nerve_v12",
            "choroid_v16", "inc_scope", "gene_evidence_scope", "preprint", "same_study"]


def defs(path):
    return set(DEF.findall(open(path).read()))


def blob_sha1(path):
    return subprocess.run(["git", "hash-object", path], capture_output=True, text=True,
                          cwd=os.path.dirname(os.path.dirname(os.path.abspath(path)))).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", default="/mnt/D/EyeKB/mcp_server/eyekb_core.py")
    ap.add_argument("--repo", default=os.path.join(os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "mcp_server", "eyekb_core.py"),
        help="the core tracked in this repository (default: <repo>/mcp_server/eyekb_core.py)")
    ap.add_argument("--git-repo", default="/home/ubuntu/EYEKB_REPO")
    ap.add_argument("--json", default="out/fork_functions.json")
    a = ap.parse_args()

    live_src = open(a.live).read()
    repo_src = open(a.repo).read()
    d_live, d_repo = defs(a.live), defs(a.repo)
    shared = sorted(d_live & d_repo)

    kw = {}
    for k in KEYWORDS:
        kw[k] = {"repo": len(re.findall(k, repo_src, re.I)), "runtime": len(re.findall(k, live_src, re.I))}

    live_sha1 = blob_sha1(a.live)
    live_sha256 = hashlib.sha256(open(a.live, "rb").read()).hexdigest()
    repo_sha1 = blob_sha1(a.repo)
    repo_sha256 = hashlib.sha256(open(a.repo, "rb").read()).hexdigest()
    exists = subprocess.run(["git", "cat-file", "-e", live_sha1], cwd=a.git_repo,
                            capture_output=True).returncode == 0

    last_repo_commit = subprocess.run(
        ["git", "log", "--format=%h|%ad|%s", "--date=short", "-1", "--", "mcp_server/eyekb_core.py"],
        cwd=a.git_repo, capture_output=True, text=True).stdout.strip()

    # similarity of the runtime file to every committed version, to locate the fork point
    hist = subprocess.run(["git", "log", "--format=%h|%ad", "--date=short", "--",
                           "mcp_server/eyekb_core.py"], cwd=a.git_repo,
                          capture_output=True, text=True).stdout.strip().split("\n")
    live_lines = live_src.splitlines()
    sims = []
    for row in [h for h in hist if h]:
        h, d = row.split("|", 1)
        txt = subprocess.run(["git", "show", f"{h}:mcp_server/eyekb_core.py"], cwd=a.git_repo,
                             capture_output=True, text=True).stdout
        if not txt:
            continue
        sims.append({"commit": h, "date": d, "lines": len(txt.splitlines()),
                     "similarity": round(difflib.SequenceMatcher(None, txt.splitlines(), live_lines).ratio(), 4)})
    sims.sort(key=lambda x: -x["similarity"])

    res = {
        "runtime_core": a.live,
        "runtime_core_git_blob_oid": live_sha1,
        "runtime_core_sha256": live_sha256,
        "runtime_core_present_in_repo_object_db": exists,
        "repo_core": a.repo,
        "repo_core_git_blob_oid": repo_sha1,
        "repo_core_sha256": repo_sha256,
        "repo_last_commit_touching_core": last_repo_commit,
        "functions": {
            "runtime_only": sorted(d_live - d_repo),
            "repo_only": sorted(d_repo - d_live),
            "shared_count": len(shared),
            "runtime_count": len(d_live),
            "repo_count": len(d_repo),
        },
        "keyword_hits": kw,
        "closest_committed_versions": sims[:5],
        "how_checked": {
            "runtime in git": "git hash-object <live core>; git cat-file -e <sha1>",
            "functions": "regex ^\\s*def (\\w+) over both files",
            "similarity": "difflib.SequenceMatcher over lines vs every commit of mcp_server/eyekb_core.py",
        },
    }
    os.makedirs(os.path.dirname(a.json) or ".", exist_ok=True)
    json.dump(res, open(a.json, "w"), ensure_ascii=False, indent=1)

    print("runtime core git blob oid:", live_sha1, "(in repo object DB:", exists, ")")
    print("runtime core sha256:", live_sha256)
    print("repo core sha256:", repo_sha256)
    print("last repo commit touching the core:", last_repo_commit)
    print("functions: runtime %d, repo %d, shared %d" % (len(d_live), len(d_repo), len(shared)))
    print("runtime only (%d): %s" % (len(res["functions"]["runtime_only"]), ", ".join(res["functions"]["runtime_only"])))
    print("repo only (%d): %s" % (len(res["functions"]["repo_only"]), ", ".join(res["functions"]["repo_only"])))
    print("keyword hits (repo/runtime):", ", ".join(f"{k}={v['repo']}/{v['runtime']}" for k, v in kw.items()))
    print("closest committed version:", sims[0] if sims else None)
    print("->", a.json)


if __name__ == "__main__":
    sys.exit(main())