#!/usr/bin/env python3
"""Extend the 2026-12-14 freeze so that the gate numbers can be replayed off the live mirror.

Step 2 of the reviewer's plan (replay four configurations in an isolated environment) exposed a
gap in the step-0 freeze: the frozen set held the core, the marker libraries, the harness and the
four npz inputs -- but not everything those actually read.

What a run really touches, discovered by instrumenting an import and by reading the harness:

  * mcp_server/{rewrite_cn,softflags,species_route}.py  imported by eyekb_core at import time
  * mcp_server/kbgov_vocab.json.gz                      lazily loaded by the tissue-governance path
  * plans/refmap_plan_20261201/probe_cache/*.tsv        GATE82's only input (hardcoded path)
  * the four configs' per-row outputs                   the reference the replay is compared to

Copies are byte-identical (copyfile, never copy2: /mnt/D cannot chown) and every file is hashed.
Writes FREEZE_MANIFEST_REPLAY_v2.json, which supersedes the step-0 manifest by listing both the
original buckets (re-verified against the archive) and the additions.

Usage: freeze_replay_deps.py [--archive DIR] [--json PATH] [--no-copy]
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time

MIRROR = "/mnt/D/EyeKB"
REPO = "/home/ubuntu/EYEKB_REPO"
V1_MANIFEST = os.path.join(
    REPO, "docs/plans/core_fork_inventory_20261214/out/FREEZE_MANIFEST_20261214.json")

ADDITIONS = {
    "runtime_support": [
        "mcp_server/rewrite_cn.py",
        "mcp_server/softflags.py",
        "mcp_server/species_route.py",
        "mcp_server/kbgov_vocab.json.gz",
        # eyekb_core inserts clients/ocularkb/rag/scripts on sys.path and imports this kernel
        # unconditionally at module level; the step-0 freeze did not hold it, so no off-mirror
        # replay was possible until it was added.
        "clients/ocularkb/rag/scripts/stage3_retrieve.py",
    ],
    "probe_cache": [
        "plans/refmap_plan_20261201/probe_cache/cn.tsv",
        "plans/refmap_plan_20261201/probe_cache/tm.tsv",
        "plans/refmap_plan_20261201/probe_cache/as.tsv",
        "plans/refmap_plan_20261201/probe_cache/ret.tsv",
        "plans/refmap_plan_20261201/probe_cache/rankings.json",
    ],
    "baseline_detail": [
        "plans/optic_v12_ab_20261214/out/g153_AB_ON_P.json",
        "plans/optic_v12_ab_20261214/out/g153_AB_ON_A.json",
        "plans/optic_v12_ab_20261214/out/g153_AB_OFF_P.json",
        "plans/optic_v12_ab_20261214/out/g153_AB_OFF_A.json",
        "plans/optic_v12_ab_20261214/out/g82_AB_ON_P.json",
        "plans/optic_v12_ab_20261214/out/g82_AB_ON_A.json",
        "plans/optic_v12_ab_20261214/out/g82_AB_OFF_P.json",
        "plans/optic_v12_ab_20261214/out/g82_AB_OFF_A.json",
    ],
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record(src, archive, bucket, archive_root):
    st = os.stat(src)
    rec = {
        "source": src,
        "size_bytes": st.st_size,
        "mtime_iso": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(st.st_mtime)),
        "sha256": sha256(src),
    }
    dst = os.path.join(archive, bucket, os.path.basename(src))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst) or sha256(dst) != rec["sha256"]:
        shutil.copyfile(src, dst)
    rec["archived_as"] = os.path.relpath(dst, archive_root)
    rec["archived_sha256"] = sha256(dst)
    if rec["archived_sha256"] != rec["sha256"]:
        raise SystemExit("archive copy differs from source: " + src)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", default=os.path.join(MIRROR, "plans/core_fork_inventory_20261214/FROZEN_ARCHIVE"))
    ap.add_argument("--json", default=os.path.join(
        REPO, "docs/plans/replay_step2_20261214/out/FREEZE_MANIFEST_REPLAY_v2.json"))
    ap.add_argument("--no-copy", action="store_true")
    a = ap.parse_args()

    v1 = json.load(open(V1_MANIFEST))
    manifest = {
        "purpose": "Complete frozen input set for an off-mirror replay of the 2026-12-14 gate numbers",
        "rule": "copies are byte-identical; nothing translated, re-serialised or reordered",
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "supersedes": os.path.relpath(V1_MANIFEST, REPO),
        "mirror_root": MIRROR,
        "archive_root": a.archive,
        "why_v2": "step 2 found that the step-0 freeze did not include the support modules imported "
                  "by the core, the probe cache that GATE82 reads, or the per-row baseline outputs",
        "buckets": {},
        "missing": [],
    }

    # Re-verify the step-0 buckets against the archive (do not re-copy them).
    for bucket, recs in v1["buckets"].items():
        checked = []
        for r in recs:
            dst = os.path.join(a.archive, r["archived_as"])
            if not os.path.exists(dst):
                manifest["missing"].append(r["archived_as"])
                continue
            got = sha256(dst)
            if got != r["sha256"]:
                manifest["missing"].append("SHA MISMATCH " + r["archived_as"])
                continue
            checked.append({"source": r["source"], "sha256": got, "size_bytes": r["size_bytes"],
                            "archived_as": r["archived_as"], "origin": "v1-manifest"})
        manifest["buckets"][bucket] = checked
        print(f"{bucket:26s} {len(checked):3d} files (v1, re-verified)")

    for bucket, rels in ADDITIONS.items():
        recs = []
        for rel in rels:
            src = os.path.join(MIRROR, rel)
            if not os.path.exists(src):
                manifest["missing"].append(rel)
                continue
            recs.append(record(src, a.archive, bucket, a.archive) if not a.no_copy else
                        {"source": src, "sha256": sha256(src), "size_bytes": os.stat(src).st_size})
        manifest["buckets"][bucket] = recs
        print(f"{bucket:26s} {len(recs):3d} files (new)")

    os.makedirs(os.path.dirname(a.json), exist_ok=True)
    json.dump(manifest, open(a.json, "w"), ensure_ascii=False, indent=1)
    total = sum(len(v) for v in manifest["buckets"].values())
    print(f"total {total} files, {len(manifest['missing'])} missing -> {a.json}")
    return 0 if not manifest["missing"] else 1


if __name__ == "__main__":
    sys.exit(main())